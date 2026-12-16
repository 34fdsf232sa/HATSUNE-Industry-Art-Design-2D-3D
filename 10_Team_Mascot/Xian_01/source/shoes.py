import math
import bpy
import bmesh
from mathutils import Vector, Matrix
from studio import mat


PALETTE = {
    "carbon": ("鞋_碳黑", "222638"),
    "dark": ("鞋_深色", "121725"),
    "cyan": ("鞋_青绿", "00D6C4"),
    "white": ("鞋_白", "F4F5FF"),
    "pink": ("鞋_粉", "FF277D"),
}

MAT_KEYS = ["white", "carbon", "dark", "cyan", "pink"]


def _get_materials():
    return [mat(*PALETTE[k]) for k in MAT_KEYS]


def _mat_idx(key):
    return MAT_KEYS.index(key)


def _smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _foot_half_width(y):
    """Return outer half-width (in meters) along shoe length y in [-0.203, 0.074]."""
    # Normalize y from toe (-0.203) to heel (+0.074)
    if y < -0.145:
        # Rounded toe tip
        t = max(0.0, min(1.0, (y - (-0.203)) / 0.058))
        return 0.016 + 0.042 * math.sin(t * math.pi * 0.5) ** 0.72
    elif y < -0.065:
        # Forefoot widest region (~0.120-0.122 total width)
        t = (y - (-0.145)) / 0.080
        return 0.058 + 0.003 * math.sin(t * math.pi)
    elif y < 0.015:
        # Midfoot slight waist
        t = (y - (-0.065)) / 0.080
        return 0.058 - 0.006 * math.sin(t * math.pi)
    else:
        # Heel cup
        t = max(0.0, min(1.0, (y - 0.015) / 0.059))
        return 0.056 * math.cos(t * math.pi * 0.48) ** 0.65


def _foot_center_x(y):
    """Slight anatomical asymmetry: medial arch curves inward, lateral side fuller."""
    # Positive X is lateral (outer) for the base left shoe
    if y < -0.05:
        return 0.002 * _smoothstep(-0.20, -0.08, y)
    return 0.002 * (1.0 - _smoothstep(-0.05, 0.05, y))


def _add_lofted_shell(bm, rings, mat_index, cap_start=True, cap_end=True):
    """Loft a list of closed vertex-position rings (each a list of Vector) into bm."""
    n_rings = len(rings)
    n_seg = len(rings[0])
    vert_rings = []
    for ring in rings:
        vert_rings.append([bm.verts.new(p) for p in ring])

    for r in range(n_rings - 1):
        r0 = vert_rings[r]
        r1 = vert_rings[r + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_index
            f.smooth = True

    if cap_start and len(vert_rings[0]) >= 3:
        f = bm.faces.new(list(reversed(vert_rings[0])))
        f.material_index = mat_index
        f.smooth = True

    if cap_end and len(vert_rings[-1]) >= 3:
        f = bm.faces.new(vert_rings[-1])
        f.material_index = mat_index
        f.smooth = True

    return vert_rings


def _add_box_beveled(bm, center, size, mat_index, rot_euler=(0.0, 0.0, 0.0), bevel_amt=0.002, segments=2):
    """Create a local beveled box transformed into bm."""
    sub = bmesh.new()
    bmesh.ops.create_cube(sub, size=1.0)
    for v in sub.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]

    if bevel_amt > 0.0:
        bmesh.ops.bevel(
            sub,
            geom=list(sub.edges),
            offset=bevel_amt,
            segments=segments,
            profile=0.5,
            affect='EDGES',
        )

    rot = Matrix.Euler(rot_euler, 'XYZ').to_4x4()
    trans = Matrix.Translation(center)
    xform = trans @ rot
    bmesh.ops.transform(sub, matrix=xform, verts=sub.verts)

    vert_map = {}
    for v in sub.verts:
        vert_map[v] = bm.verts.new(v.co)
    for f in sub.faces:
        nf = bm.faces.new([vert_map[v] for v in f.verts])
        nf.material_index = mat_index
        nf.smooth = True
    sub.free()


def _add_tube_along_points(bm, pts, radius, mat_index, segs=10, cap_ends=True):
    """Sweep a circular cross-section along a polyline pts."""
    if len(pts) < 2:
        return
    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i, p in enumerate(pts):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()

        if abs(tangent.dot(prev_up)) > 0.95:
            prev_up = Vector((1.0, 0.0, 0.0))
        side = tangent.cross(prev_up).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            offset = side * (math.cos(ang) * radius) + up * (math.sin(ang) * radius)
            ring.append(p + offset)
        rings.append(ring)

    _add_lofted_shell(bm, rings, mat_index, cap_start=cap_ends, cap_end=cap_ends)


def _catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def _sample_spline(ctrl_pts, subdivisions=6):
    if len(ctrl_pts) < 2:
        return list(ctrl_pts)
    padded = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    out = []
    for i in range(1, len(padded) - 2):
        for j in range(subdivisions):
            out.append(_catmull_rom(padded[i - 1], padded[i], padded[i + 1], padded[i + 2], j / subdivisions))
    out.append(ctrl_pts[-1])
    return out


def _build_sole_and_midsole(bm):
    """Build segmented cyan outsole lugs, dark sole core, and sculpted white midsole."""
    # Build sole base as extruded footprint slice
    def footprint_ring(y_min, y_max, z_bot, z_top, width_scale=1.0, n_y=10):
        pts_top = []
        pts_bot = []
        # Trace perimeter: right side (front->back), then left side (back->front)
        perim_2d = []
        for i in range(n_y + 1):
            t = i / n_y
            y = y_min + t * (y_max - y_min)
            hw = _foot_half_width(y) * width_scale
            cx = _foot_center_x(y)
            perim_2d.append((cx + hw, y))
        for i in range(n_y, -1, -1):
            t = i / n_y
            y = y_min + t * (y_max - y_min)
            hw = _foot_half_width(y) * width_scale
            cx = _foot_center_x(y)
            perim_2d.append((cx - hw, y))

        ring_bot = [Vector((px, py, z_bot)) for (px, py) in perim_2d]
        ring_mid = [Vector((px * 1.01, py, 0.5 * (z_bot + z_top))) for (px, py) in perim_2d]
        ring_top = [Vector((px * 0.98, py, z_top)) for (px, py) in perim_2d]
        return [ring_bot, ring_mid, ring_top]

    # Dark outsole base plate
    base_rings = footprint_ring(-0.194, 0.068, 0.005, 0.020, width_scale=0.95, n_y=14)
    _add_lofted_shell(bm, base_rings, _mat_idx("dark"))

    # 2. Cyan outsole lug pods (touching z = 0.0)
    # Toe cap pod (-0.203 to -0.142) with upward front bumper lip
    toe_rings = footprint_ring(-0.203, -0.142, 0.0, 0.017, width_scale=1.01, n_y=8)
    for v in toe_rings[2]:
        if v.y < -0.185:
            v.z += 0.014 * _smoothstep(-0.185, -0.203, v.y)
    _add_lofted_shell(bm, toe_rings, _mat_idx("cyan"))

    # Toe bumper tread blocks (3 sculpted blocks at front tip)
    for bx in (-0.018, 0.0, 0.018):
        _add_box_beveled(
            bm,
            center=Vector((bx, -0.196, 0.010)),
            size=(0.013, 0.016, 0.018),
            mat_index=_mat_idx("cyan"),
            bevel_amt=0.002,
        )

    # Forefoot cyan lug pod (-0.135 to -0.052)
    ff_rings = footprint_ring(-0.135, -0.052, 0.0, 0.015, width_scale=1.02, n_y=8)
    _add_lofted_shell(bm, ff_rings, _mat_idx("cyan"))

    # Lateral & medial forefoot tread teeth
    for y_tooth in (-0.120, -0.095, -0.070):
        hw = _foot_half_width(y_tooth)
        cx = _foot_center_x(y_tooth)
        for side in (-1.0, 1.0):
            _add_box_beveled(
                bm,
                center=Vector((cx + side * (hw * 0.96), y_tooth, 0.008)),
                size=(0.012, 0.018, 0.014),
                mat_index=_mat_idx("cyan"),
                bevel_amt=0.002,
            )

    # Heel cyan lug pod (0.012 to 0.074)
    heel_rings = footprint_ring(0.012, 0.074, 0.0, 0.017, width_scale=1.02, n_y=8)
    _add_lofted_shell(bm, heel_rings, _mat_idx("cyan"))

    for y_tooth in (0.025, 0.050):
        hw = _foot_half_width(y_tooth)
        cx = _foot_center_x(y_tooth)
        for side in (-1.0, 1.0):
            _add_box_beveled(
                bm,
                center=Vector((cx + side * (hw * 0.96), y_tooth, 0.009)),
                size=(0.012, 0.018, 0.015),
                mat_index=_mat_idx("cyan"),
                bevel_amt=0.002,
            )

    # 3. Sculpted White Chunky Midsole (z = 0.015 .. 0.044)
    mid_rings_bot = []
    mid_rings_mid = []
    mid_rings_top = []
    n_y = 18
    perim_y = []
    for i in range(n_y + 1):
        y = -0.196 + (i / n_y) * (0.072 - (-0.196))
        hw = _foot_half_width(y)
        cx = _foot_center_x(y)
        perim_y.append((cx + hw, y))
    for i in range(n_y, -1, -1):
        y = -0.196 + (i / n_y) * (0.072 - (-0.196))
        hw = _foot_half_width(y)
        cx = _foot_center_x(y)
        perim_y.append((cx - hw, y))

    for px, py in perim_y:
        # Dynamic wave height along y
        heel_lift = 0.010 * _smoothstep(-0.04, 0.06, py)
        arch_dip = -0.004 * math.exp(-((py + 0.02) / 0.035) ** 2)
        z_bot = 0.015 + 0.003 * _smoothstep(-0.06, 0.04, py)
        z_top = 0.036 + heel_lift + arch_dip
        mid_rings_bot.append(Vector((px * 0.98, py, z_bot)))
        mid_rings_mid.append(Vector((px * 1.03, py, 0.5 * (z_bot + z_top))))
        mid_rings_top.append(Vector((px * 0.94, py, z_top)))

    _add_lofted_shell(bm, [mid_rings_bot, mid_rings_mid, mid_rings_top], _mat_idx("white"))

    # 4. Dark Geometric Midsole Wedge Inserts (lateral & medial midfoot-to-heel)
    for side in (-1.0, 1.0):
        _add_box_beveled(
            bm,
            center=Vector((side * 0.052, 0.008, 0.028)),
            size=(0.016, 0.066, 0.018),
            mat_index=_mat_idx("dark"),
            rot_euler=(0.08, 0.0, side * -0.06),
            bevel_amt=0.003,
        )
        # Small dark front midsole accent
        _add_box_beveled(
            bm,
            center=Vector((side * 0.051, -0.118, 0.024)),
            size=(0.014, 0.032, 0.012),
            mat_index=_mat_idx("dark"),
            rot_euler=(-0.05, 0.0, side * 0.14),
            bevel_amt=0.002,
        )


def _build_upper_and_collar(bm):
    """Build the main white upper last, inner ankle cavity (calf r=0.041), and collar."""
    # Lower foot last from y=-0.194 to y=0.068, z=0.032..0.105
    # Cross-sections along y
    y_stations = [
        (-0.192, 0.032, 0.058, 0.65),
        (-0.165, 0.032, 0.072, 0.85),
        (-0.125, 0.032, 0.086, 0.94),
        (-0.080, 0.032, 0.102, 0.95),
        (-0.035, 0.033, 0.122, 0.92),
        (0.010, 0.034, 0.130, 0.90),
        (0.045, 0.036, 0.126, 0.88),
        (0.066, 0.038, 0.115, 0.72),
    ]
    n_arc = 20
    last_rings = []
    for y, z_bot, z_top, w_scale in y_stations:
        hw = _foot_half_width(y) * w_scale * 0.90
        cx = _foot_center_x(y)
        ring = []
        for i in range(n_arc):
            ang = 2.0 * math.pi * i / n_arc
            # Upper half is rounder arch, bottom is flat
            sx = math.cos(ang) * hw
            sz_raw = math.sin(ang)
            if sz_raw >= 0:
                sz = z_bot + (z_top - z_bot) * (sz_raw ** 0.75)
            else:
                sz = z_bot + 0.004 * sz_raw
            ring.append(Vector((cx + sx, y, sz)))
        last_rings.append(ring)
    _add_lofted_shell(bm, last_rings, _mat_idx("white"))

    # High-top ankle shaft (z = 0.085 to z = 0.190) around ankle center (0, 0, 0.13)
    # Outer shaft (white) + Inner lining (carbon black) with r_inner >= 0.046 (calf r = 0.041)
    n_cyl = 28
    # Build continuous tube from inner top -> inner bottom -> outer bottom -> outer top
    # Actually, build outer shell and inner lining cleanly connected at top rim (z=0.19)
    def collar_profile_pt(ang, z, is_inner):
        # Front of collar opens slightly for tongue (-Y region: ang near -pi/2)
        # In polar coords: x = cos(ang), y = sin(ang), so -Y is ang = -pi/2 (3*pi/2)
        # Back is +Y (ang = +pi/2)
        sin_a = math.sin(ang)
        cos_a = math.cos(ang)
        # Dipped rear Achilles notch at +Y (sin_a > 0) near top
        notch = 0.020 * max(0.0, sin_a) ** 2 * _smoothstep(0.14, 0.19, z)
        # Slight forward tilt of ankle shaft
        y_shift = -0.012 * _smoothstep(0.08, 0.19, z) + 0.010

        if is_inner:
            rx = 0.046 + 0.002 * _smoothstep(0.14, 0.19, z)
            ry = 0.050 + 0.003 * _smoothstep(0.14, 0.19, z)
        else:
            # Padded outer collar
            pad = 0.011 + 0.003 * math.sin(_smoothstep(0.09, 0.19, z) * math.pi)
            rx = 0.046 + pad
            ry = 0.050 + pad * 1.15

        zz = z - notch
        return Vector((cos_a * rx, y_shift + sin_a * ry, zz))

    # Outer collar (white) from z=0.088 to z=0.190
    outer_z = [0.088, 0.115, 0.145, 0.172, 0.188, 0.190]
    outer_rings = []
    for z in outer_z:
        outer_rings.append([collar_profile_pt(2.0 * math.pi * i / n_cyl, z, False) for i in range(n_cyl)])
    _add_lofted_shell(bm, outer_rings, _mat_idx("white"), cap_start=True, cap_end=False)

    # Inner collar lining (carbon black) from z=0.190 down to z=0.095, bridging top rim
    inner_z = [0.190, 0.186, 0.165, 0.135, 0.095]
    inner_rings = [outer_rings[-1]]
    for z in inner_z:
        inner_rings.append([collar_profile_pt(2.0 * math.pi * i / n_cyl, z, True) for i in range(n_cyl)])
    _add_lofted_shell(bm, inner_rings, _mat_idx("carbon"), cap_start=False, cap_end=True)


def _build_panels_and_accents(bm):
    """Build toe mudguard, quarter side panels, cyan stripe, heel counter, and heel tab."""
    # 1. Dark Toe Mudguard U-panel wrapping around front (-0.196 to -0.110)
    n_u = 16
    mud_rings = []
    for i in range(n_u + 1):
        ang = -math.pi * 0.92 + (i / n_u) * (math.pi * 1.84)
        x = math.sin(ang) * 0.048
        y = -0.155 - math.cos(ang) * 0.041
        hw = _foot_half_width(y) * 0.94
        x = max(-hw, min(hw, x))
        p_bot = Vector((x * 0.96, y, 0.036))
        p_mid = Vector((x * 1.02, y - 0.002 * math.cos(ang), 0.047))
        p_top = Vector((x * 0.92, y + 0.004 * math.cos(ang), 0.056))
        p_in_top = Vector((x * 0.86, y + 0.006, 0.055))
        p_in_bot = Vector((x * 0.86, y + 0.006, 0.036))
        mud_rings.append([p_bot, p_mid, p_top, p_in_top, p_in_bot])
    _add_lofted_shell(bm, mud_rings, _mat_idx("carbon"))

    # 2. Geometric Dark Quarter Side Overlay Panels + Cyan Diagonal Accent (both sides)
    for side in (1.0, -1.0):
        # Bold angular racing overlay on midfoot-to-heel side
        _add_box_beveled(
            bm,
            center=Vector((side * 0.047, -0.005, 0.072)),
            size=(0.010, 0.076, 0.042),
            mat_index=_mat_idx("carbon"),
            rot_euler=(0.18, side * -0.10, side * -0.08),
            bevel_amt=0.0025,
        )
        # Cyan diagonal accent stripe along the upper-rear edge of the quarter panel
        _add_box_beveled(
            bm,
            center=Vector((side * 0.049, 0.018, 0.095)),
            size=(0.007, 0.050, 0.009),
            mat_index=_mat_idx("cyan"),
            rot_euler=(0.45, side * -0.08, side * -0.06),
            bevel_amt=0.0015,
        )

    # 3. Structured Dark Heel Counter Cup (wrapping back of heel z=0.042..0.118)
    n_h = 14
    h_rings = []
    for z, r_scale in [(0.042, 1.02), (0.078, 1.04), (0.112, 0.98)]:
        ring = []
        for i in range(n_h + 1):
            ang = -0.35 * math.pi + (i / n_h) * (0.70 * math.pi)
            # Back is +Y
            x = math.sin(ang) * 0.050 * r_scale
            y = 0.028 + math.cos(ang) * 0.043 * r_scale
            ring.append(Vector((x, y, z)))
        # Close inner back of heel cup
        for i in range(n_h, -1, -1):
            ang = -0.35 * math.pi + (i / n_h) * (0.70 * math.pi)
            x = math.sin(ang) * 0.042
            y = 0.028 + math.cos(ang) * 0.036
            ring.append(Vector((x, y, z)))
        h_rings.append(ring)
    _add_lofted_shell(bm, h_rings, _mat_idx("carbon"))

    # 4. White Vertical Heel Tab / Spine + Small Pink Pull Loop
    _add_box_beveled(
        bm,
        center=Vector((0.0, 0.064, 0.115)),
        size=(0.022, 0.012, 0.092),
        mat_index=_mat_idx("white"),
        rot_euler=(-0.10, 0.0, 0.0),
        bevel_amt=0.0025,
    )
    _add_box_beveled(
        bm,
        center=Vector((0.0, 0.059, 0.166)),
        size=(0.014, 0.012, 0.014),
        mat_index=_mat_idx("pink"),
        rot_euler=(-0.10, 0.0, 0.0),
        bevel_amt=0.002,
    )


def _build_strap_and_buckle(bm):
    """Build wrap-around ankle strap and lateral rectangular buckle at z=0.146..0.172."""
    n_seg = 28
    strap_rings = []
    for z, r_off in [(0.146, 0.003), (0.159, 0.006), (0.172, 0.003)]:
        ring = []
        for i in range(n_seg):
            ang = 2.0 * math.pi * i / n_seg
            rx = 0.059 + r_off
            ry = 0.062 + r_off
            y_shift = -0.004
            # Slight dip at rear
            zz = z - 0.010 * max(0.0, math.sin(ang)) ** 2
            ring.append(Vector((math.cos(ang) * rx, y_shift + math.sin(ang) * ry, zz)))
        strap_rings.append(ring)
    _add_lofted_shell(bm, strap_rings, _mat_idx("carbon"), cap_start=False, cap_end=False)

    # Lateral rectangular buckle / clasp (+X side for left shoe)
    _add_box_beveled(
        bm,
        center=Vector((0.063, -0.008, 0.158)),
        size=(0.012, 0.034, 0.030),
        mat_index=_mat_idx("dark"),
        rot_euler=(0.0, 0.0, -0.06),
        bevel_amt=0.0025,
    )
    # Inner buckle latch plate + cyan accent bar
    _add_box_beveled(
        bm,
        center=Vector((0.067, -0.008, 0.158)),
        size=(0.006, 0.020, 0.018),
        mat_index=_mat_idx("carbon"),
        rot_euler=(0.0, 0.0, -0.06),
        bevel_amt=0.0015,
    )
    _add_box_beveled(
        bm,
        center=Vector((0.068, -0.018, 0.158)),
        size=(0.005, 0.005, 0.022),
        mat_index=_mat_idx("cyan"),
        rot_euler=(0.0, 0.0, -0.06),
        bevel_amt=0.001,
    )


def _build_tongue_eyestays_and_laces(bm):
    """Build padded carbon tongue, eyestay strips, eyelets, and criss-cross white laces."""
    # 1. Padded Tongue (carbon black) rising from vamp (-0.115, 0.072) to top (-0.044, 0.190)
    t_pts = [
        (-0.118, 0.072, 0.030),
        (-0.095, 0.096, 0.032),
        (-0.072, 0.125, 0.034),
        (-0.056, 0.156, 0.035),
        (-0.046, 0.188, 0.032),
    ]
    t_rings = []
    n_w = 10
    for y, z, hw in t_pts:
        ring = []
        # Front arc
        for i in range(n_w + 1):
            u = -1.0 + 2.0 * (i / n_w)
            x = u * hw
            curve_y = -0.008 * (1.0 - u * u)
            ring.append(Vector((x, y + curve_y, z)))
        # Back arc (thickness 0.010)
        for i in range(n_w, -1, -1):
            u = -1.0 + 2.0 * (i / n_w)
            x = u * hw * 0.92
            curve_y = -0.008 * (1.0 - u * u) + 0.010
            ring.append(Vector((x, y + curve_y, z - 0.003)))
        t_rings.append(ring)
    _add_lofted_shell(bm, t_rings, _mat_idx("carbon"))

    # White emblem tab on top front of tongue
    _add_box_beveled(
        bm,
        center=Vector((0.0, -0.056, 0.174)),
        size=(0.022, 0.008, 0.016),
        mat_index=_mat_idx("white"),
        rot_euler=(0.35, 0.0, 0.0),
        bevel_amt=0.0015,
    )

    # 2. Eyestay strips & 6 pairs of eyelets
    eyelet_pairs = []
    n_eyelets = 6
    for k in range(n_eyelets):
        t = k / (n_eyelets - 1)
        y = -0.115 + t * 0.070
        z = 0.074 + t * 0.092
        half_gap = 0.022 + 0.008 * t
        eyelet_pairs.append((Vector((-half_gap, y, z)), Vector((half_gap, y, z))))

        # Small dark eyelet rings on both sides
        for side_pt in eyelet_pairs[-1]:
            _add_box_beveled(
                bm,
                center=side_pt,
                size=(0.008, 0.008, 0.006),
                mat_index=_mat_idx("dark"),
                rot_euler=(0.55, 0.0, 0.0),
                bevel_amt=0.0015,
            )

    # Eyestay side strips
    for side in (-1.0, 1.0):
        _add_box_beveled(
            bm,
            center=Vector((side * 0.030, -0.080, 0.118)),
            size=(0.015, 0.024, 0.108),
            mat_index=_mat_idx("carbon"),
            rot_euler=(-0.68, side * -0.12, 0.0),
            bevel_amt=0.0025,
        )

    # 3. Criss-Cross White Laces (3D swept tubes over the tongue)
    lace_r = 0.0032
    # Bottom horizontal bar
    p_bl, p_br = eyelet_pairs[0]
    mid_bot = 0.5 * (p_bl + p_br) + Vector((0.0, -0.008, 0.003))
    _add_tube_along_points(bm, _sample_spline([p_bl, mid_bot, p_br], 5), lace_r, _mat_idx("white"))

    for k in range(n_eyelets - 1):
        l0, r0 = eyelet_pairs[k]
        l1, r1 = eyelet_pairs[k + 1]
        # Left-to-Right diagonal (slightly lower at crossing)
        mid_lr = 0.5 * (l0 + r1) + Vector((0.0, -0.010, 0.004))
        _add_tube_along_points(bm, _sample_spline([l0, mid_lr, r1], 5), lace_r, _mat_idx("white"))
        # Right-to-Left diagonal (passes cleanly over mid_lr)
        mid_rl = 0.5 * (r0 + l1) + Vector((0.0, -0.015, 0.008))
        _add_tube_along_points(bm, _sample_spline([r0, mid_rl, l1], 5), lace_r, _mat_idx("white"))

    # Top knot & twin hanging lace loops/ends
    tl, tr = eyelet_pairs[-1]
    knot_pt = 0.5 * (tl + tr) + Vector((0.0, -0.014, 0.006))
    _add_tube_along_points(bm, _sample_spline([tl, knot_pt, tr], 4), lace_r, _mat_idx("white"))
    _add_box_beveled(
        bm,
        center=knot_pt,
        size=(0.014, 0.010, 0.010),
        mat_index=_mat_idx("white"),
        bevel_amt=0.003,
    )
    for side in (-1.0, 1.0):
        end_pts = _sample_spline([
            knot_pt,
            knot_pt + Vector((side * 0.018, -0.012, -0.008)),
            knot_pt + Vector((side * 0.024, -0.016, -0.028)),
        ], 5)
        _add_tube_along_points(bm, end_pts, lace_r * 0.9, _mat_idx("white"))
        # Subtle pink aglet tip
        _add_tube_along_points(bm, [end_pts[-2], end_pts[-1]], lace_r * 0.95, _mat_idx("pink"))


def _create_single_shoe(name, location, rot_z_deg, mirror_x, materials):
    bm = bmesh.new()
    _build_sole_and_midsole(bm)
    _build_upper_and_collar(bm)
    _build_panels_and_accents(bm)
    _build_strap_and_buckle(bm)
    _build_tongue_eyestays_and_laces(bm)

    if mirror_x:
        bmesh.ops.scale(bm, vec=(-1.0, 1.0, 1.0), verts=bm.verts)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    for m in materials:
        mesh.materials.append(m)

    for poly in mesh.polygons:
        poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    bpy.context.collection.objects.link(obj)
    return obj


def build():
    """Build left and right high-top sneakers at character ankle coordinates."""
    materials = _get_materials()
    # Character faces -Y, Z up: +X is Left (+7 deg toe-out), -X is Right (-7 deg toe-out)
    shoe_l = _create_single_shoe(
        name="Shoe_L",
        location=(0.146, 0.0, 0.0),
        rot_z_deg=7.0,
        mirror_x=False,
        materials=materials,
    )
    shoe_r = _create_single_shoe(
        name="Shoe_R",
        location=(-0.146, 0.0, 0.0),
        rot_z_deg=-7.0,
        mirror_x=True,
        materials=materials,
    )
    return (shoe_l, shoe_r)


if __name__ == "__main__":
    build()
