import math
import bpy
import bmesh
from mathutils import Vector, Matrix
from studio import mat


def _get_materials():
    return {
        "carbon": mat("碳黑", "222638"),
        "dark": mat("深色", "121725"),
        "cyan": mat("青绿", "00D6C4"),
        "white": mat("白", "F4F5FF"),
        "pink": mat("粉", "FF277D"),
    }


def _link_bmesh(name, bm, material=None, smooth=True):
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.shade_smooth()
    if material is not None:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _bevel_all(bm, offset, segments=2):
    if offset <= 0 or not bm.edges:
        return
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=offset,
        segments=segments,
        affect="EDGES",
        clamp_overlap=True,
    )


def _lathe_x(bm, profile_rx, center, sign=1, segments=48):
    cx, cy, cz = center
    rings = []
    caps = []
    for r, dx in profile_rx:
        x = cx + sign * dx
        if r <= 1e-6:
            v = bm.verts.new((x, cy, cz))
            caps.append((len(rings), v))
            rings.append(None)
        else:
            ring = []
            for i in range(segments):
                ang = 2.0 * math.pi * i / segments
                y = cy + r * math.cos(ang)
                z = cz + r * math.sin(ang)
                ring.append(bm.verts.new((x, y, z)))
            rings.append(ring)
            caps.append(None)
    for idx in range(len(rings) - 1):
        r0 = rings[idx]
        r1 = rings[idx + 1]
        if r0 is None and r1 is not None:
            v_center = caps[idx][1]
            for i in range(segments):
                j = (i + 1) % segments
                bm.faces.new((v_center, r1[i], r1[j]))
        elif r0 is not None and r1 is None:
            v_center = caps[idx + 1][1]
            for i in range(segments):
                j = (i + 1) % segments
                bm.faces.new((r0[i], v_center, r0[j]))
        elif r0 is not None and r1 is not None:
            for i in range(segments):
                j = (i + 1) % segments
                bm.faces.new((r0[i], r1[i], r1[j], r0[j]))


def _sweep_profile(bm, points, profile_uv, up_hint=None, cap_ends=True, closed=False):
    n_pts = len(points)
    n_prof = len(profile_uv)
    rings = []
    prev_t = None
    prev_u = None

    for idx, pt in enumerate(points):
        if closed:
            t = (points[(idx + 1) % n_pts] - points[(idx - 1) % n_pts]).normalized()
        elif idx == 0:
            t = (points[1] - points[0]).normalized()
        elif idx == n_pts - 1:
            t = (points[-1] - points[-2]).normalized()
        else:
            t = (points[idx + 1] - points[idx - 1]).normalized()

        if up_hint is not None:
            u = up_hint.normalized()
            if abs(t.dot(u)) > 0.98:
                u = Vector((1.0, 0.0, 0.0))
            v = t.cross(u).normalized()
            u = v.cross(t).normalized()
        elif prev_t is None:
            ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
            u = t.cross(ref).normalized()
            v = t.cross(u).normalized()
        else:
            rot = prev_t.rotation_difference(t)
            u = (rot @ prev_u).normalized()
            v = t.cross(u).normalized()

        prev_t, prev_u = t, u
        ring = [bm.verts.new(pt + u * pu + v * pv) for pu, pv in profile_uv]
        rings.append(ring)

    seg_count = n_pts if closed else n_pts - 1
    for idx in range(seg_count):
        r0 = rings[idx]
        r1 = rings[(idx + 1) % n_pts]
        for j in range(n_prof):
            k = (j + 1) % n_prof
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))

    if cap_ends and not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def _rounded_rect_profile(half_w, half_h, radius, corner_segs=3):
    r = min(radius, half_w * 0.95, half_h * 0.95)
    pts = []
    corners = [
        (half_w - r, half_h - r, 0.0),
        (-half_w + r, half_h - r, math.pi * 0.5),
        (-half_w + r, -half_h + r, math.pi),
        (half_w - r, -half_h + r, math.pi * 1.5),
    ]
    for cx, cz, start_ang in corners:
        for s in range(corner_segs + 1):
            ang = start_ang + (math.pi * 0.5) * (s / corner_segs)
            pts.append((cx + r * math.cos(ang), cz + r * math.sin(ang)))
    return pts


def _circle_profile(radius, segs=16):
    return [
        (radius * math.cos(2.0 * math.pi * i / segs), radius * math.sin(2.0 * math.pi * i / segs))
        for i in range(segs)
    ]


def _cubic_bezier(p0, p1, p2, p3, steps):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pt = (
            (mt ** 3) * p0
            + 3.0 * (mt ** 2) * t * p1
            + 3.0 * mt * (t ** 2) * p2
            + (t ** 3) * p3
        )
        pts.append(pt)
    return pts


def _add_box(bm, center, size_xyz, bevel=0.0, rot_euler=None):
    sx, sy, sz = size_xyz
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    mat_scale = Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.transform(bm, matrix=mat_scale, verts=verts)
    if rot_euler is not None:
        bmesh.ops.transform(bm, matrix=rot_euler.to_matrix().to_4x4(), verts=verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=verts)
    if bevel > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel,
            segments=2,
            affect="EDGES",
            clamp_overlap=True,
        )


def _chamfer_oct_loop_xz(cx, cz, width, height, chamfer):
    hw = width * 0.5
    hh = height * 0.5
    c = min(chamfer, hw * 0.85, hh * 0.85)
    return [
        (cx + hw - c, cz + hh),
        (cx - hw + c, cz + hh),
        (cx - hw, cz + hh - c),
        (cx - hw, cz - hh + c),
        (cx - hw + c, cz - hh),
        (cx + hw - c, cz - hh),
        (cx + hw, cz - hh + c),
        (cx + hw, cz + hh - c),
    ]


def _add_chamfer_oct_prism(bm, center, width, height, depth, chamfer, bevel=0.0):
    cx, cy, cz = center
    hd = depth * 0.5
    loop_xz = _chamfer_oct_loop_xz(cx, cz, width, height, chamfer)
    front_verts = [bm.verts.new((x, cy - hd, z)) for x, z in loop_xz]
    back_verts = [bm.verts.new((x, cy + hd, z)) for x, z in loop_xz]
    bm.faces.new(front_verts)
    bm.faces.new(list(reversed(back_verts)))
    n = len(loop_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front_verts[j], front_verts[i], back_verts[i], back_verts[j]))
    if bevel > 0.0:
        _bevel_all(bm, bevel, segments=2)


def _add_chamfer_oct_frame(bm, cx, cz, y_front, y_back, outer_w, outer_h, outer_c, thickness, bevel=0.0006):
    outer_pts = _chamfer_oct_loop_xz(cx, cz, outer_w, outer_h, outer_c)
    inner_c = max(0.004, outer_c - thickness * 0.55)
    inner_pts = _chamfer_oct_loop_xz(cx, cz, outer_w - 2.0 * thickness, outer_h - 2.0 * thickness, inner_c)

    fo = [bm.verts.new((x, y_front, z)) for x, z in outer_pts]
    fi = [bm.verts.new((x, y_front, z)) for x, z in inner_pts]
    bo = [bm.verts.new((x, y_back, z)) for x, z in outer_pts]
    bi = [bm.verts.new((x, y_back, z)) for x, z in inner_pts]

    n = len(outer_pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fo[i], fo[j], fi[j], fi[i]))
        bm.faces.new((bo[j], bo[i], bi[i], bi[j]))
        bm.faces.new((fo[j], fo[i], bo[i], bo[j]))
        bm.faces.new((fi[i], fi[j], bi[j], bi[i]))

    if bevel > 0.0:
        _bevel_all(bm, bevel, segments=2)


def _build_headband(mats):
    objs = []
    steps = 32
    arch_pts = []
    for i in range(steps + 1):
        t = -1.0 + 2.0 * (i / steps)
        ang = t * (math.pi * 0.5)
        x = 0.172 * math.sin(ang)
        z = 1.744 + 0.123 * (math.cos(ang) ** 0.82)
        y = 0.002 + 0.010 * (math.cos(ang) ** 1.2)
        arch_pts.append(Vector((x, y, z)))

    # Outer carbon shell (top reaches z = 1.873 at crown: 1.744 + 0.123 + 0.006 = 1.873)
    bm_band = bmesh.new()
    band_prof = _rounded_rect_profile(0.018, 0.006, 0.003, corner_segs=3)
    _sweep_profile(bm_band, arch_pts, band_prof, up_hint=Vector((0.0, 1.0, 0.0)), cap_ends=True)
    objs.append(_link_bmesh("Headset_Headband_Shell", bm_band, mats["carbon"]))

    # Inner cushioned pad
    pad_steps = 20
    pad_pts = []
    for i in range(pad_steps + 1):
        t = -0.68 + 1.36 * (i / pad_steps)
        ang = t * (math.pi * 0.5)
        x = 0.172 * math.sin(ang)
        z = 1.737 + 0.122 * (math.cos(ang) ** 0.82)
        y = 0.002 + 0.010 * (math.cos(ang) ** 1.2)
        pad_pts.append(Vector((x, y, z)))

    bm_pad = bmesh.new()
    pad_prof = _rounded_rect_profile(0.014, 0.005, 0.003, corner_segs=3)
    _sweep_profile(bm_pad, pad_pts, pad_prof, up_hint=Vector((0.0, 1.0, 0.0)), cap_ends=True)
    objs.append(_link_bmesh("Headset_Headband_Pad", bm_pad, mats["dark"]))

    # Sliders, pink accent clips, forked yokes, and pivot bosses
    for sign in (-1, 1):
        side_tag = "R" if sign < 0 else "L"
        bm_slider = bmesh.new()
        _add_box(bm_slider, (sign * 0.172, 0.002, 1.744), (0.014, 0.036, 0.024), bevel=0.002)
        objs.append(_link_bmesh(f"Headset_Slider_{side_tag}", bm_slider, mats["carbon"]))

        bm_rail = bmesh.new()
        _add_box(bm_rail, (sign * 0.173, 0.002, 1.726), (0.007, 0.022, 0.020), bevel=0.001)
        objs.append(_link_bmesh(f"Headset_SliderRail_{side_tag}", bm_rail, mats["dark"]))

        bm_clip = bmesh.new()
        _add_box(bm_clip, (sign * 0.1795, 0.002, 1.746), (0.003, 0.018, 0.007), bevel=0.0008)
        objs.append(_link_bmesh(f"Headset_SliderPinkAccent_{side_tag}", bm_clip, mats["pink"]))

        bm_yoke = bmesh.new()
        for y_sign in (-1, 1):
            p0 = Vector((sign * 0.173, y_sign * 0.008, 1.720))
            p1 = Vector((sign * 0.190, y_sign * 0.028, 1.714))
            p2 = Vector((sign * 0.196, y_sign * 0.056, 1.698))
            p3 = Vector((sign * 0.193, y_sign * 0.064, 1.676))
            arm_pts = _cubic_bezier(p0, p1, p2, p3, 14)
            arm_prof = _rounded_rect_profile(0.0045, 0.003, 0.0015, corner_segs=2)
            _sweep_profile(bm_yoke, arm_pts, arm_prof, cap_ends=True)
        objs.append(_link_bmesh(f"Headset_Yoke_{side_tag}", bm_yoke, mats["carbon"]))

        bm_pivot = bmesh.new()
        for y_sign in (-1, 1):
            pivot_prof = [
                (0.0, 0.0),
                (0.008, 0.0),
                (0.008, 0.006),
                (0.005, 0.008),
                (0.0, 0.008),
            ]
            _lathe_x(
                bm_pivot,
                pivot_prof,
                (sign * 0.188, y_sign * 0.064, 1.676),
                sign=sign,
                segments=24,
            )
        objs.append(_link_bmesh(f"Headset_YokePivots_{side_tag}", bm_pivot, mats["dark"]))

    return objs


def _build_earcup(sign, mats):
    objs = []
    side_tag = "R" if sign < 0 else "L"
    center = (sign * 0.169, 0.0, 1.676)

    # 1. Plush ear cushion (dark 121725) facing inward toward head
    bm_pad = bmesh.new()
    pad_profile = [
        (0.033, -0.020),
        (0.036, -0.033),
        (0.044, -0.040),
        (0.056, -0.040),
        (0.065, -0.034),
        (0.068, -0.022),
        (0.067, -0.015),
        (0.035, -0.015),
        (0.033, -0.020),
    ]
    _lathe_x(bm_pad, pad_profile, center, sign=sign, segments=48)
    objs.append(_link_bmesh(f"Headset_EarPad_{side_tag}", bm_pad, mats["dark"]))

    # Inner driver baffle plate
    bm_baffle = bmesh.new()
    baffle_profile = [
        (0.0, -0.018),
        (0.036, -0.018),
        (0.036, -0.013),
        (0.0, -0.013),
    ]
    _lathe_x(bm_baffle, baffle_profile, center, sign=sign, segments=36)
    objs.append(_link_bmesh(f"Headset_DriverBaffle_{side_tag}", bm_baffle, mats["carbon"]))

    # 2. Main carbon earcup shell (exact outer radius 0.069)
    bm_shell = bmesh.new()
    shell_profile = [
        (0.0, -0.014),
        (0.068, -0.014),
        (0.069, -0.008),
        (0.069, 0.006),
        (0.065, 0.013),
        (0.058, 0.014),
        (0.058, 0.009),
        (0.043, 0.009),
        (0.043, 0.015),
        (0.0, 0.015),
    ]
    _lathe_x(bm_shell, shell_profile, center, sign=sign, segments=56)
    objs.append(_link_bmesh(f"Headset_Shell_{side_tag}", bm_shell, mats["carbon"]))

    # 3. Outer cyan-green ring (00D6C4)
    bm_ring_out = bmesh.new()
    ring_out_profile = [
        (0.0575, 0.012),
        (0.0630, 0.012),
        (0.0635, 0.0155),
        (0.0580, 0.0155),
        (0.0575, 0.012),
    ]
    _lathe_x(bm_ring_out, ring_out_profile, center, sign=sign, segments=56)
    objs.append(_link_bmesh(f"Headset_CyanRingOuter_{side_tag}", bm_ring_out, mats["cyan"]))

    # 4. Recessed dark bezel ring between the two cyan rings
    bm_bezel = bmesh.new()
    bezel_profile = [
        (0.0430, 0.009),
        (0.0575, 0.009),
        (0.0575, 0.0135),
        (0.0430, 0.0135),
        (0.0430, 0.009),
    ]
    _lathe_x(bm_bezel, bezel_profile, center, sign=sign, segments=56)
    objs.append(_link_bmesh(f"Headset_Bezel_{side_tag}", bm_bezel, mats["dark"]))

    # 5. Inner cyan-green ring (00D6C4)
    bm_ring_in = bmesh.new()
    ring_in_profile = [
        (0.0375, 0.013),
        (0.0430, 0.013),
        (0.0430, 0.0170),
        (0.0380, 0.0170),
        (0.0375, 0.013),
    ]
    _lathe_x(bm_ring_in, ring_in_profile, center, sign=sign, segments=56)
    objs.append(_link_bmesh(f"Headset_CyanRingInner_{side_tag}", bm_ring_in, mats["cyan"]))

    # 6. Central cap plate (222638)
    bm_cap = bmesh.new()
    cap_profile = [
        (0.0, 0.014),
        (0.0380, 0.014),
        (0.0370, 0.0180),
        (0.0310, 0.0195),
        (0.0, 0.0195),
    ]
    _lathe_x(bm_cap, cap_profile, center, sign=sign, segments=48)
    objs.append(_link_bmesh(f"Headset_CenterCap_{side_tag}", bm_cap, mats["carbon"]))

    # 7. Personalized pink small badge (FF277D) on outer cap
    bm_badge = bmesh.new()
    _add_box(bm_badge, (sign * 0.1890, -0.008, 1.686), (0.0025, 0.018, 0.006), bevel=0.0006)
    _add_box(bm_badge, (sign * 0.1890, 0.008, 1.677), (0.0025, 0.010, 0.004), bevel=0.0005)
    objs.append(_link_bmesh(f"Headset_PinkBadge_{side_tag}", bm_badge, mats["pink"]))

    return objs


def _build_microphone(mats):
    objs = []
    # Mic pod mounted on lower-front of +X earcup
    pod_center = Vector((0.185, -0.044, 1.638))
    bm_pod = bmesh.new()
    pod_prof = [
        (0.0, 0.0),
        (0.010, 0.0),
        (0.011, 0.008),
        (0.008, 0.012),
        (0.0, 0.012),
    ]
    _lathe_x(bm_pod, pod_prof, pod_center, sign=1, segments=28)
    objs.append(_link_bmesh("Headset_MicPod", bm_pod, mats["carbon"]))

    # Small cyan accent collar on mic pod
    bm_collar = bmesh.new()
    collar_prof = [
        (0.0085, 0.009),
        (0.0112, 0.009),
        (0.0112, 0.0115),
        (0.0085, 0.0115),
        (0.0085, 0.009),
    ]
    _lathe_x(bm_collar, collar_prof, pod_center, sign=1, segments=28)
    objs.append(_link_bmesh("Headset_MicCollar", bm_collar, mats["cyan"]))

    # Curved boom arm from mic pod to (0.058, -0.164, 1.608)
    p0 = Vector((0.188, -0.046, 1.638))
    p1 = Vector((0.172, -0.115, 1.616))
    p2 = Vector((0.118, -0.158, 1.606))
    p3 = Vector((0.058, -0.164, 1.608))
    boom_pts = _cubic_bezier(p0, p1, p2, p3, 24)

    bm_boom = bmesh.new()
    boom_prof = _circle_profile(0.0038, segs=14)
    _sweep_profile(bm_boom, boom_pts[:-1], boom_prof, cap_ends=True)
    objs.append(_link_bmesh("Headset_MicBoom", bm_boom, mats["dark"]))

    # Foam windscreen capsule at (0.058, -0.164, 1.608)
    tip_dir = (p3 - boom_pts[-3]).normalized()
    head_pts = [p3 - tip_dir * 0.018, p3 - tip_dir * 0.009, p3]
    bm_head = bmesh.new()
    head_prof = _circle_profile(0.0085, segs=18)
    _sweep_profile(bm_head, head_pts, head_prof, cap_ends=True)
    _bevel_all(bm_head, 0.0035, segments=3)
    objs.append(_link_bmesh("Headset_MicHead", bm_head, mats["dark"]))

    return objs


def headset():
    mats = _get_materials()
    objs = []
    objs.extend(_build_headband(mats))
    objs.extend(_build_earcup(-1, mats))
    objs.extend(_build_earcup(1, mats))
    objs.extend(_build_microphone(mats))
    return objs


def _build_hh_emblem(cx, cz, y_front, mats):
    bm = bmesh.new()
    lean = 0.28
    bar_w = 0.0046
    bar_h = 0.022
    depth = 0.0025
    y_mid = y_front - depth * 0.5

    x_offsets = (-0.0155, -0.0055, 0.0055, 0.0155)
    for x_off in x_offsets:
        shear_dx = lean * bar_h * 0.5
        pts = [
            (cx + x_off - bar_w * 0.5 - shear_dx, cz - bar_h * 0.5),
            (cx + x_off + bar_w * 0.5 - shear_dx, cz - bar_h * 0.5),
            (cx + x_off + bar_w * 0.5 + shear_dx, cz + bar_h * 0.5),
            (cx + x_off - bar_w * 0.5 + shear_dx, cz + bar_h * 0.5),
        ]
        fv = [bm.verts.new((x, y_mid - depth * 0.5, z)) for x, z in pts]
        bv = [bm.verts.new((x, y_mid + depth * 0.5, z)) for x, z in pts]
        bm.faces.new(fv)
        bm.faces.new(list(reversed(bv)))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((fv[j], fv[i], bv[i], bv[j]))

    _add_box(bm, (cx, y_mid, cz), (0.036, depth, 0.0042), bevel=0.0005)
    return _link_bmesh("Pouch_HH_Emblem", bm, mats["white"])


def pouch():
    mats = _get_materials()
    objs = []

    # Center: (0.176, -0.113, 0.907), W = 0.146, H = 0.126, D = 0.069
    cx, _, cz = 0.176, -0.113, 0.907

    # 1. Rear main compartment body (carbon 222638)
    bm_main = bmesh.new()
    _add_chamfer_oct_prism(
        bm_main,
        center=(cx, -0.1025, cz),
        width=0.142,
        height=0.124,
        depth=0.048,
        chamfer=0.022,
        bevel=0.004,
    )
    objs.append(_link_bmesh("Pouch_MainBody", bm_main, mats["carbon"]))

    # 2. Recessed zipper gusset seam (dark 121725)
    bm_seam = bmesh.new()
    _add_chamfer_oct_prism(
        bm_seam,
        center=(cx, -0.1255, cz),
        width=0.136,
        height=0.118,
        depth=0.010,
        chamfer=0.020,
        bevel=0.0015,
    )
    objs.append(_link_bmesh("Pouch_ZipperGusset", bm_seam, mats["dark"]))

    # 3. Front pocket shell (carbon 222638) reaching y = -0.1475
    bm_front = bmesh.new()
    _add_chamfer_oct_prism(
        bm_front,
        center=(cx, -0.1375, cz),
        width=0.132,
        height=0.114,
        depth=0.020,
        chamfer=0.020,
        bevel=0.003,
    )
    objs.append(_link_bmesh("Pouch_FrontPocket", bm_front, mats["carbon"]))

    # 4. Cyan-green chamfered octagonal trim/edging on front face (00D6C4)
    bm_trim = bmesh.new()
    _add_chamfer_oct_frame(
        bm_trim,
        cx=cx,
        cz=cz,
        y_front=-0.1490,
        y_back=-0.1460,
        outer_w=0.118,
        outer_h=0.100,
        outer_c=0.017,
        thickness=0.0055,
        bevel=0.0008,
    )
    objs.append(_link_bmesh("Pouch_CyanTrim", bm_trim, mats["cyan"]))

    # 5. Subtle recessed dark inner face inside cyan border
    bm_panel = bmesh.new()
    _add_chamfer_oct_prism(
        bm_panel,
        center=(cx, -0.1470, cz),
        width=0.104,
        height=0.086,
        depth=0.0025,
        chamfer=0.014,
        bevel=0.0006,
    )
    objs.append(_link_bmesh("Pouch_FrontInnerPanel", bm_panel, mats["dark"]))

    # 6. White "HH" emblem on front face
    objs.append(_build_hh_emblem(cx, cz, -0.1482, mats))

    # 7. Zipper teeth track along top seam + metallic slider + pink pull tab
    bm_teeth = bmesh.new()
    for i in range(18):
        t = i / 17.0
        tx = (cx - 0.048) * (1.0 - t) + (cx + 0.048) * t
        _add_box(bm_teeth, (tx, -0.1255, cz + 0.0595), (0.0025, 0.0045, 0.0025), bevel=0.0004)
    objs.append(_link_bmesh("Pouch_ZipperTeeth", bm_teeth, mats["white"]))

    bm_slider = bmesh.new()
    _add_box(bm_slider, (cx + 0.061, -0.130, cz + 0.036), (0.009, 0.012, 0.011), bevel=0.0012)
    _add_box(bm_slider, (cx + 0.063, -0.132, cz + 0.028), (0.004, 0.007, 0.008), bevel=0.0008)
    objs.append(_link_bmesh("Pouch_ZipperSlider", bm_slider, mats["white"]))

    bm_pull = bmesh.new()
    _add_box(bm_pull, (cx + 0.063, -0.133, cz - 0.001), (0.0045, 0.011, 0.050), bevel=0.0012)
    objs.append(_link_bmesh("Pouch_PinkPullTab", bm_pull, mats["pink"]))

    # 8. Side tool/pen holster (-X), D-ring (+X), and rear belt straps (+Y)
    bm_holster = bmesh.new()
    _add_box(bm_holster, (cx - 0.069, -0.112, cz - 0.010), (0.012, 0.024, 0.064), bevel=0.003)
    objs.append(_link_bmesh("Pouch_SideHolster", bm_holster, mats["dark"]))

    bm_dring_tab = bmesh.new()
    _add_box(bm_dring_tab, (cx + 0.069, -0.104, cz - 0.028), (0.010, 0.018, 0.016), bevel=0.002)
    objs.append(_link_bmesh("Pouch_DRingTab", bm_dring_tab, mats["dark"]))

    bm_dring = bmesh.new()
    dring_pts = [
        Vector((cx + 0.072, -0.104, cz - 0.030)),
        Vector((cx + 0.081, -0.104, cz - 0.036)),
        Vector((cx + 0.080, -0.104, cz - 0.048)),
        Vector((cx + 0.071, -0.104, cz - 0.046)),
    ]
    _sweep_profile(bm_dring, dring_pts, _circle_profile(0.0022, segs=12), cap_ends=False, closed=True)
    objs.append(_link_bmesh("Pouch_DRing", bm_dring, mats["white"]))

    bm_straps = bmesh.new()
    for sx in (-0.036, 0.036):
        _add_box(bm_straps, (cx + sx, -0.081, cz), (0.022, 0.006, 0.108), bevel=0.0015)
    objs.append(_link_bmesh("Pouch_BeltStraps", bm_straps, mats["dark"]))

    return objs
