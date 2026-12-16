import math
import bpy
import bmesh
from mathutils import Vector
from studio import mat


def _smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _lerp(a, b, t):
    return a + (b - a) * t


def _interp_keys(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t0 <= t <= t1:
            u = _smoothstep(t0, t1, t)
            return _lerp(v0, v1, u)
    return keys[-1][1]


def _torso_open_half_x(v):
    """Half-width of the front center opening (-Y) for v in [0, 1.25]."""
    return _interp_keys([
        (0.00, 0.042),
        (0.25, 0.048),
        (0.65, 0.054),
        (1.00, 0.058),
        (1.25, 0.062),
    ], v)


def _torso_point(u, v, fold_scale=1.0):
    """
    Parametric torso + stand collar surface.
    u in [-1, 1]: 0 is +Y (center back), +1 is +X->-Y (left front), -1 is -X->-Y (right front).
    v in [0, 1.0]: hem (z=1.00) to shoulder line (z=1.428)
    v in [1.0, 1.12]: shoulder slope up to collar base (z=1.452)
    v in [1.12, 1.25]: stand collar up to z=1.520
    """
    if v <= 1.0:
        z = _lerp(1.00, 1.428, v)
        rx = _interp_keys([
            (0.00, 0.170),
            (0.11, 0.184),
            (0.45, 0.194),
            (0.82, 0.214),
            (1.00, 0.224),
        ], v)
        ry_front = _interp_keys([
            (0.00, 0.125),
            (0.11, 0.136),
            (0.72, 0.148),
            (1.00, 0.140),
        ], v)
        ry_back = _interp_keys([
            (0.00, 0.125),
            (0.11, 0.128),
            (0.55, 0.120),
            (1.00, 0.115),
        ], v)
    elif v <= 1.12:
        t = (v - 1.0) / 0.12
        s = _smoothstep(0.0, 1.0, t)
        z = _lerp(1.428, 1.452, s)
        rx = _lerp(0.224, 0.092, s)
        ry_front = _lerp(0.140, 0.090, s)
        ry_back = _lerp(0.115, 0.090, s)
    else:
        t = (v - 1.12) / 0.13
        z = _lerp(1.452, 1.520, t)
        rx = _lerp(0.092, 0.094, t)
        ry_front = _lerp(0.090, 0.092, t)
        ry_back = _lerp(0.090, 0.092, t)

    x_open = _torso_open_half_x(v)
    theta_open = math.asin(min(0.95, x_open / max(0.05, rx)))
    theta_max = math.pi - theta_open
    theta = u * theta_max

    sin_t = math.sin(theta)
    cos_t = math.cos(theta)

    sx = math.copysign(abs(sin_t) ** 0.88, sin_t)
    cy = math.copysign(abs(cos_t) ** 0.92, cos_t)

    x = rx * sx
    ry = ry_back if cos_t >= 0.0 else ry_front
    y = ry * cy

    if v > 1.0:
        t_col = min(1.0, (v - 1.0) / 0.12)
        y += 0.008 * _smoothstep(0.0, 1.0, t_col)

    if fold_scale > 0.0 and 0.10 < v < 0.92:
        hem_env = math.exp(-((v - 0.16) / 0.09) ** 2)
        fold_hem = 0.0028 * hem_env * math.sin(theta * 9.0 + 0.4)
        arm_env = math.exp(-((v - 0.72) / 0.14) ** 2) * math.exp(-((abs(u) - 0.55) / 0.18) ** 2)
        fold_arm = 0.0022 * arm_env * math.sin(v * 34.0)
        r_mod = (fold_hem + fold_arm) * fold_scale
        x += sx * r_mod
        y += cy * r_mod

    return Vector((x, y, z))


def _torso_normal(u, v):
    eps_u = 0.004
    eps_v = 0.004
    p_u1 = _torso_point(min(1.0, u + eps_u), v, 0.0)
    p_u0 = _torso_point(max(-1.0, u - eps_u), v, 0.0)
    p_v1 = _torso_point(u, min(1.25, v + eps_v), 0.0)
    p_v0 = _torso_point(u, max(0.0, v - eps_v), 0.0)
    du = p_u1 - p_u0
    dv = p_v1 - p_v0
    n = du.cross(dv)
    if n.length < 1e-8:
        return Vector((0.0, -1.0, 0.0))
    n.normalize()
    p = _torso_point(u, v, 0.0)
    radial = Vector((p.x, p.y, 0.0))
    if n.dot(radial) < 0.0:
        n = -n
    return n


def _create_mesh_object(name, bm, materials=None, smooth=True):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    if materials:
        for m in materials:
            obj.data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return obj


def _build_torso_shell(mats):
    """Build the main jacket torso + collar with real outer shell, inner lining, and front closure."""
    bm = bmesh.new()
    n_u = 88
    n_v = 56

    u_vals = [_lerp(-1.0, 1.0, i / n_u) for i in range(n_u + 1)]
    v_vals = []
    for j in range(n_v + 1):
        t = j / n_v
        if t <= 0.72:
            v_vals.append(_lerp(0.0, 1.0, t / 0.72))
        elif t <= 0.86:
            v_vals.append(_lerp(1.0, 1.12, (t - 0.72) / 0.14))
        else:
            v_vals.append(_lerp(1.12, 1.25, (t - 0.86) / 0.14))

    outer_grid = []
    inner_grid = []
    for v in v_vals:
        row_out = []
        row_in = []
        thickness = 0.0055 if v <= 1.12 else 0.0045
        for u in u_vals:
            p = _torso_point(u, v, 1.0)
            n = _torso_normal(u, v)
            row_out.append(bm.verts.new(p))
            row_in.append(bm.verts.new(p - n * thickness))
        outer_grid.append(row_out)
        inner_grid.append(row_in)

    for j in range(n_v):
        v_mid = 0.5 * (v_vals[j] + v_vals[j + 1])
        for i in range(n_u):
            f_out = bm.faces.new((
                outer_grid[j][i],
                outer_grid[j][i + 1],
                outer_grid[j + 1][i + 1],
                outer_grid[j + 1][i],
            ))
            f_out.material_index = 2 if v_mid > 1.12 else 0

            f_in = bm.faces.new((
                inner_grid[j][i],
                inner_grid[j + 1][i],
                inner_grid[j + 1][i + 1],
                inner_grid[j][i + 1],
            ))
            f_in.material_index = 1

    for j in range(n_v):
        f_r = bm.faces.new((
            outer_grid[j][0],
            outer_grid[j + 1][0],
            inner_grid[j + 1][0],
            inner_grid[j][0],
        ))
        f_r.material_index = 1
        f_l = bm.faces.new((
            outer_grid[j][n_u],
            inner_grid[j][n_u],
            inner_grid[j + 1][n_u],
            outer_grid[j + 1][n_u],
        ))
        f_l.material_index = 1

    for i in range(n_u):
        f_bot = bm.faces.new((
            outer_grid[0][i],
            inner_grid[0][i],
            inner_grid[0][i + 1],
            outer_grid[0][i + 1],
        ))
        f_bot.material_index = 1
        f_top = bm.faces.new((
            outer_grid[n_v][i],
            outer_grid[n_v][i + 1],
            inner_grid[n_v][i + 1],
            inner_grid[n_v][i],
        ))
        f_top.material_index = 2

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object(
        "Jacket_Torso",
        bm,
        [mats["charcoal"], mats["dark"], mats["white"]],
        smooth=True,
    )


def _build_ribbed_hem(mats):
    """Build the elastic ribbed waistband at z=1.00..1.045."""
    bm = bmesh.new()
    n_u = 112
    n_v = 6
    u_vals = [_lerp(-1.0, 1.0, i / n_u) for i in range(n_u + 1)]
    v_vals = [_lerp(0.0, 0.105, j / n_v) for j in range(n_v + 1)]

    out_grid = []
    in_grid = []
    for v in v_vals:
        row_o = []
        row_i = []
        for i, u in enumerate(u_vals):
            p = _torso_point(u, v, 0.0)
            n = _torso_normal(u, v)
            rib = 0.0014 * (0.5 + 0.5 * math.cos(i * math.pi))
            row_o.append(bm.verts.new(p + n * (0.0015 + rib)))
            row_i.append(bm.verts.new(p - n * 0.003))
        out_grid.append(row_o)
        in_grid.append(row_i)

    for j in range(n_v):
        for i in range(n_u):
            bm.faces.new((out_grid[j][i], out_grid[j][i + 1], out_grid[j + 1][i + 1], out_grid[j + 1][i]))
            bm.faces.new((in_grid[j][i], in_grid[j + 1][i], in_grid[j + 1][i + 1], in_grid[j][i + 1]))
    for j in range(n_v):
        bm.faces.new((out_grid[j][0], out_grid[j + 1][0], in_grid[j + 1][0], in_grid[j][0]))
        bm.faces.new((out_grid[j][n_u], in_grid[j][n_u], in_grid[j + 1][n_u], out_grid[j + 1][n_u]))
    for i in range(n_u):
        bm.faces.new((out_grid[0][i], in_grid[0][i], in_grid[0][i + 1], out_grid[0][i + 1]))
        bm.faces.new((out_grid[n_v][i], out_grid[n_v][i + 1], in_grid[n_v][i + 1], in_grid[n_v][i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_HemBand", bm, [mats["dark"]], smooth=True)


def _add_torso_panel(bm, u_range_fn, v_min, v_max, nu, nv, mat_idx, offset=0.0016, depth=0.0022):
    """Add a conforming 3D color-block panel onto the torso surface."""
    out_grid = []
    back_grid = []
    for j in range(nv + 1):
        v = _lerp(v_min, v_max, j / nv)
        u0, u1 = u_range_fn(v)
        row_o = []
        row_b = []
        for i in range(nu + 1):
            u = _lerp(u0, u1, i / nu)
            p = _torso_point(u, v, 1.0)
            n = _torso_normal(u, v)
            row_o.append(bm.verts.new(p + n * offset))
            row_b.append(bm.verts.new(p + n * (offset - depth)))
        out_grid.append(row_o)
        back_grid.append(row_b)

    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((out_grid[j][i], out_grid[j][i + 1], out_grid[j + 1][i + 1], out_grid[j + 1][i]))
            f.material_index = mat_idx
            fb = bm.faces.new((back_grid[j][i], back_grid[j + 1][i], back_grid[j + 1][i + 1], back_grid[j][i + 1]))
            fb.material_index = mat_idx

    for j in range(nv):
        for side_i, flip in ((0, False), (nu, True)):
            verts = (
                (out_grid[j][side_i], out_grid[j + 1][side_i], back_grid[j + 1][side_i], back_grid[j][side_i])
                if not flip else
                (out_grid[j][side_i], back_grid[j][side_i], back_grid[j + 1][side_i], out_grid[j + 1][side_i])
            )
            f = bm.faces.new(verts)
            f.material_index = mat_idx
    for i in range(nu):
        f0 = bm.faces.new((out_grid[0][i], back_grid[0][i], back_grid[0][i + 1], out_grid[0][i + 1]))
        f0.material_index = mat_idx
        f1 = bm.faces.new((out_grid[nv][i], out_grid[nv][i + 1], back_grid[nv][i + 1], back_grid[nv][i]))
        f1.material_index = mat_idx


def _build_torso_panels(mats):
    """Build all torso color-block panels: cyan shoulders, white chest, white back V-yoke, cyan stripes."""
    bm = bmesh.new()

    for side in (-1.0, 1.0):
        def shoulder_u(v, s=side):
            if v <= 1.0:
                u_center = s * _lerp(0.62, 0.54, (v - 0.72) / 0.28)
                half_w = _lerp(0.16, 0.24, (v - 0.72) / 0.28)
            else:
                u_center = s * _lerp(0.54, 0.44, (v - 1.0) / 0.12)
                half_w = _lerp(0.24, 0.22, (v - 1.0) / 0.12)
            return (u_center - half_w, u_center + half_w)

        _add_torso_panel(bm, shoulder_u, 0.72, 1.115, 18, 16, mat_idx=0, offset=0.0020)

    def right_chest_white_u(v):
        t = (v - 0.42) / (0.86 - 0.42)
        u_inner = _lerp(-0.98, -0.78, t)
        u_outer = _lerp(-0.96, -0.58, t)
        return (min(u_inner, u_outer), max(u_inner, u_outer))

    _add_torso_panel(bm, right_chest_white_u, 0.42, 0.86, 14, 16, mat_idx=1, offset=0.0016)

    def back_yoke_u(v):
        if v <= 0.44:
            return (-0.01, 0.01)
        t = min(1.0, (v - 0.44) / (1.00 - 0.44))
        half_u = _lerp(0.015, 0.42, t ** 0.9)
        return (-half_u, half_u)

    _add_torso_panel(bm, back_yoke_u, 0.44, 1.115, 24, 22, mat_idx=1, offset=0.0016)

    for side in (-1.0, 1.0):
        def front_stripe_u(v, s=side):
            t = (v - 0.24) / (0.56 - 0.24)
            u_c = s * _lerp(0.84, 0.56, t)
            return (u_c - 0.022, u_c + 0.022)

        _add_torso_panel(bm, front_stripe_u, 0.24, 0.56, 6, 14, mat_idx=0, offset=0.0019)

    for side in (-1.0, 1.0):
        def back_stripe_u(v, s=side):
            t = (v - 0.16) / (0.48 - 0.16)
            u_c = s * _lerp(0.22, 0.44, t)
            return (u_c - 0.020, u_c + 0.020)

        _add_torso_panel(bm, back_stripe_u, 0.16, 0.48, 6, 14, mat_idx=0, offset=0.0019)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_Panels", bm, [mats["cyan"], mats["white"]], smooth=True)


def _build_front_zipper(mats):
    """Build crisp white front-edge zipper piping, teeth track, and bottom slider."""
    bm = bmesh.new()
    n_v = 48
    for side in (-1.0, 1.0):
        u_edge = side * 0.996
        ring_verts = []
        for j in range(n_v + 1):
            v = _lerp(0.01, 1.245, j / n_v)
            p = _torso_point(u_edge, v, 1.0)
            n = _torso_normal(u_edge, v)
            tang_x = Vector((side * 0.0045, 0.0, 0.0))
            pts = [
                p + n * 0.0025 - tang_x * 0.4,
                p + n * 0.0025 + tang_x * 0.7,
                p - n * 0.0050 + tang_x * 0.7,
                p - n * 0.0050 - tang_x * 0.4,
            ]
            ring_verts.append([bm.verts.new(pt) for pt in pts])

        for j in range(n_v):
            for k in range(4):
                kn = (k + 1) % 4
                f = bm.faces.new((
                    ring_verts[j][k],
                    ring_verts[j][kn],
                    ring_verts[j + 1][kn],
                    ring_verts[j + 1][k],
                ))
                f.material_index = 0
        bm.faces.new(ring_verts[0][::-1]).material_index = 0
        bm.faces.new(ring_verts[n_v]).material_index = 0

    p_sl = _torso_point(-0.995, 0.035, 1.0) + Vector((0.0, -0.005, 0.0))
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts[-8:]:
        v.co = Vector((
            p_sl.x + v.co.x * 0.009,
            p_sl.y + v.co.y * 0.006,
            p_sl.z + v.co.z * 0.014,
        ))
    for f in bm.faces[-6:]:
        f.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_Zipper", bm, [mats["white"], mats["charcoal"]], smooth=False)


def _build_pockets(mats):
    """Build front lower zippered pockets and the hot-pink zipper pull tab on +X."""
    bm = bmesh.new()

    for j in range(12):
        v0 = _lerp(0.22, 0.40, j / 12)
        v1 = _lerp(0.22, 0.40, (j + 1) / 12)
        u0 = _lerp(0.76, 0.72, j / 12)
        u1 = _lerp(0.76, 0.72, (j + 1) / 12)
        p0 = _torso_point(u0, v0, 1.0) + _torso_normal(u0, v0) * 0.0022
        p1 = _torso_point(u1, v1, 1.0) + _torso_normal(u1, v1) * 0.0022
        n = _torso_normal(u0, v0)
        side_vec = Vector((0.006, 0.0, 0.0))
        v_list = [
            bm.verts.new(p0 - side_vec),
            bm.verts.new(p0 + side_vec),
            bm.verts.new(p1 + side_vec),
            bm.verts.new(p1 - side_vec),
            bm.verts.new(p0 - side_vec - n * 0.003),
            bm.verts.new(p0 + side_vec - n * 0.003),
            bm.verts.new(p1 + side_vec - n * 0.003),
            bm.verts.new(p1 - side_vec - n * 0.003),
        ]
        bm.faces.new((v_list[0], v_list[1], v_list[2], v_list[3])).material_index = 0
        bm.faces.new((v_list[0], v_list[4], v_list[5], v_list[1])).material_index = 0
        bm.faces.new((v_list[1], v_list[5], v_list[6], v_list[2])).material_index = 0
        bm.faces.new((v_list[2], v_list[6], v_list[7], v_list[3])).material_index = 0
        bm.faces.new((v_list[3], v_list[7], v_list[4], v_list[0])).material_index = 0

    p_tab = _torso_point(0.735, 0.34, 1.0) + _torso_normal(0.735, 0.34) * 0.007
    n_tab = _torso_normal(0.735, 0.34)
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts[-8:]:
        v.co = p_tab + Vector((v.co.x * 0.007, v.co.y * 0.005, v.co.z * 0.009))
    for f in bm.faces[-6:]:
        f.material_index = 1

    p_pink = p_tab + Vector((0.0, -0.003, -0.028)) + n_tab * 0.002
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts[-8:]:
        v.co = p_pink + Vector((v.co.x * 0.011, v.co.y * 0.0045, v.co.z * 0.046))
    for f in bm.faces[-6:]:
        f.material_index = 2

    for j in range(10):
        v0 = _lerp(0.20, 0.36, j / 10)
        v1 = _lerp(0.20, 0.36, (j + 1) / 10)
        u0 = _lerp(-0.74, -0.68, j / 10)
        u1 = _lerp(-0.74, -0.68, (j + 1) / 10)
        p0 = _torso_point(u0, v0, 1.0) + _torso_normal(u0, v0) * 0.0020
        p1 = _torso_point(u1, v1, 1.0) + _torso_normal(u1, v1) * 0.0020
        n = _torso_normal(u0, v0)
        side_vec = Vector((0.0055, 0.0, 0.0))
        v_list = [
            bm.verts.new(p0 - side_vec),
            bm.verts.new(p0 + side_vec),
            bm.verts.new(p1 + side_vec),
            bm.verts.new(p1 - side_vec),
            bm.verts.new(p0 - side_vec - n * 0.003),
            bm.verts.new(p0 + side_vec - n * 0.003),
            bm.verts.new(p1 + side_vec - n * 0.003),
            bm.verts.new(p1 - side_vec - n * 0.003),
        ]
        bm.faces.new((v_list[0], v_list[1], v_list[2], v_list[3])).material_index = 0
        bm.faces.new((v_list[1], v_list[5], v_list[6], v_list[2])).material_index = 0
        bm.faces.new((v_list[3], v_list[7], v_list[4], v_list[0])).material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_Pockets", bm, [mats["dark"], mats["white"], mats["pink"]], smooth=False)


def _sleeve_frame(side, s):
    """
    Return (center, tangent, radial_x, radial_y) along the sleeve centerline s in [0, 1].
    Shoulder: (side*0.195, 0, 1.39)
    Elbow:    (side*0.276, -0.015, 1.13)
    Cuff:     (side*0.320, -0.060, 0.917)
    """
    p0 = Vector((side * 0.195, 0.000, 1.390))
    p1 = Vector((side * 0.276, -0.015, 1.130))
    p2 = Vector((side * 0.320, -0.060, 0.917))

    def _raw_c(sv):
        if sv <= 0.52:
            tv = sv / 0.52
            return (1 - tv) * p0 + tv * p1
        tv = (sv - 0.52) / 0.48
        return (1 - tv) * p1 + tv * p2

    c = _raw_c(s)
    ds = 0.005
    tang = (_raw_c(min(1.0, s + ds)) - _raw_c(max(0.0, s - ds))).normalized()
    up_ref = Vector((0.0, 1.0, 0.0))
    rx = tang.cross(up_ref).normalized()
    ry = rx.cross(tang).normalized()
    return c, tang, rx, ry


def _sleeve_point(side, s, phi, fold_scale=1.0):
    """Parametric point on sleeve surface for s in [0, 1], phi in [0, 2*pi)."""
    c, _, rx, ry = _sleeve_frame(side, s)
    r_base = _interp_keys([
        (0.00, 0.088),
        (0.18, 0.076),
        (0.52, 0.070),
        (0.76, 0.080),
        (0.88, 0.076),
        (0.92, 0.047),
        (1.00, 0.047),
    ], s)

    r_a = r_base * (1.06 if s < 0.25 else 1.0)
    r_b = r_base * (0.94 if s < 0.25 else 1.0)

    fold = 0.0
    if fold_scale > 0.0 and 0.12 < s < 0.91:
        elbow_env = math.exp(-((s - 0.50) / 0.10) ** 2)
        blouse_env = math.exp(-((s - 0.84) / 0.06) ** 2)
        fold = (
            0.0028 * elbow_env * math.sin(s * 55.0 + phi * 2.0)
            + 0.0032 * blouse_env * math.sin(phi * 7.0 + 0.5)
        ) * fold_scale

    if s >= 0.925:
        fold += 0.0012 * (0.5 + 0.5 * math.cos(phi * 20.0))

    cos_p = math.cos(phi)
    sin_p = math.sin(phi)
    return c + rx * ((r_a + fold) * cos_p) + ry * ((r_b + fold) * sin_p)


def _sleeve_normal(side, s, phi):
    c, _, _, _ = _sleeve_frame(side, s)
    p = _sleeve_point(side, s, phi, 0.0)
    n = p - c
    if n.length < 1e-8:
        return Vector((side, 0.0, 0.0))
    return n.normalized()


def _build_sleeve(side, name, mats):
    """Build one complete sleeve with cyan shoulder cap, white sleeve, ribbed dark cuff, and forearm pocket."""
    bm = bmesh.new()
    n_phi = 40
    n_s = 44
    s_vals = [_lerp(0.0, 1.0, j / n_s) for j in range(n_s + 1)]
    phi_vals = [2.0 * math.pi * i / n_phi for i in range(n_phi)]

    out_grid = []
    for s in s_vals:
        row = []
        for phi in phi_vals:
            row.append(bm.verts.new(_sleeve_point(side, s, phi, 1.0)))
        out_grid.append(row)

    cuff_in_grid = []
    s_cuff_vals = [_lerp(0.89, 1.0, j / 6) for j in range(7)]
    for s in s_cuff_vals:
        row = []
        for phi in phi_vals:
            p = _sleeve_point(side, s, phi, 0.0)
            n = _sleeve_normal(side, s, phi)
            row.append(bm.verts.new(p - n * 0.005))
        cuff_in_grid.append(row)

    for j in range(n_s):
        s_mid = 0.5 * (s_vals[j] + s_vals[j + 1])
        for i in range(n_phi):
            inext = (i + 1) % n_phi
            f = bm.faces.new((
                out_grid[j][i],
                out_grid[j][inext],
                out_grid[j + 1][inext],
                out_grid[j + 1][i],
            ))
            if s_mid >= 0.92:
                f.material_index = 2
            elif s_mid <= 0.16:
                f.material_index = 1
            else:
                f.material_index = 0

    for j in range(6):
        for i in range(n_phi):
            inext = (i + 1) % n_phi
            f = bm.faces.new((
                cuff_in_grid[j][i],
                cuff_in_grid[j + 1][i],
                cuff_in_grid[j + 1][inext],
                cuff_in_grid[j][inext],
            ))
            f.material_index = 2

    for i in range(n_phi):
        inext = (i + 1) % n_phi
        f = bm.faces.new((
            out_grid[n_s][i],
            out_grid[n_s][inext],
            cuff_in_grid[6][inext],
            cuff_in_grid[6][i],
        ))
        f.material_index = 2

    phi_pocket = 0.0 if side > 0 else math.pi
    for j in range(8):
        s0 = _lerp(0.60, 0.78, j / 8)
        s1 = _lerp(0.60, 0.78, (j + 1) / 8)
        p0 = _sleeve_point(side, s0, phi_pocket, 1.0)
        p1 = _sleeve_point(side, s1, phi_pocket, 1.0)
        n = _sleeve_normal(side, s0, phi_pocket)
        w_vec = Vector((0.0, 0.0055, 0.0))
        v_list = [
            bm.verts.new(p0 + n * 0.0022 - w_vec),
            bm.verts.new(p0 + n * 0.0022 + w_vec),
            bm.verts.new(p1 + n * 0.0022 + w_vec),
            bm.verts.new(p1 + n * 0.0022 - w_vec),
            bm.verts.new(p0 - n * 0.0015 - w_vec),
            bm.verts.new(p0 - n * 0.0015 + w_vec),
            bm.verts.new(p1 - n * 0.0015 + w_vec),
            bm.verts.new(p1 - n * 0.0015 - w_vec),
        ]
        bm.faces.new((v_list[0], v_list[1], v_list[2], v_list[3])).material_index = 2
        bm.faces.new((v_list[1], v_list[5], v_list[6], v_list[2])).material_index = 2
        bm.faces.new((v_list[3], v_list[7], v_list[4], v_list[0])).material_index = 2

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object(name, bm, [mats["white"], mats["cyan"], mats["dark"]], smooth=True)


def _build_sleeve_checkerboard(side, mats):
    """Build a 3-row racing checkerboard band around the sleeve."""
    bm = bmesh.new()
    n_cols = 16
    n_rows = 3
    s_start, s_end = 0.36, 0.47

    for r in range(n_rows):
        s0 = _lerp(s_start, s_end, r / n_rows)
        s1 = _lerp(s_start, s_end, (r + 1) / n_rows)
        for c in range(n_cols):
            phi0 = 2.0 * math.pi * c / n_cols
            phi1 = 2.0 * math.pi * (c + 1) / n_cols
            mat_idx = (r + c) % 2
            pts_out = [
                _sleeve_point(side, s0, phi0, 1.0) + _sleeve_normal(side, s0, phi0) * 0.0018,
                _sleeve_point(side, s0, phi1, 1.0) + _sleeve_normal(side, s0, phi1) * 0.0018,
                _sleeve_point(side, s1, phi1, 1.0) + _sleeve_normal(side, s1, phi1) * 0.0018,
                _sleeve_point(side, s1, phi0, 1.0) + _sleeve_normal(side, s1, phi0) * 0.0018,
            ]
            pts_in = [
                _sleeve_point(side, s0, phi0, 1.0) - _sleeve_normal(side, s0, phi0) * 0.0010,
                _sleeve_point(side, s0, phi1, 1.0) - _sleeve_normal(side, s0, phi1) * 0.0010,
                _sleeve_point(side, s1, phi1, 1.0) - _sleeve_normal(side, s1, phi1) * 0.0010,
                _sleeve_point(side, s1, phi0, 1.0) - _sleeve_normal(side, s1, phi0) * 0.0010,
            ]
            vo = [bm.verts.new(p) for p in pts_out]
            vi = [bm.verts.new(p) for p in pts_in]
            bm.faces.new(vo).material_index = mat_idx
            bm.faces.new(vi[::-1]).material_index = mat_idx
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((vo[k], vi[k], vi[kn], vo[kn])).material_index = mat_idx

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_Sleeve_Checker", bm, [mats["dark"], mats["white"]], smooth=False)


def _add_extruded_poly_on_surface(bm, poly_2d, map_fn, thickness=0.0016, mat_idx=0):
    """Map a 2D polygon [(x, y), ...] onto a curved surface via map_fn(x, y) -> (pos, normal)."""
    front_verts = []
    back_verts = []
    for x, y in poly_2d:
        p, n = map_fn(x, y)
        front_verts.append(bm.verts.new(p + n * thickness))
        back_verts.append(bm.verts.new(p - n * 0.0010))

    f_front = bm.faces.new(front_verts)
    f_front.material_index = mat_idx
    f_back = bm.faces.new(back_verts[::-1])
    f_back.material_index = mat_idx
    m = len(poly_2d)
    for k in range(m):
        kn = (k + 1) % m
        f_side = bm.faces.new((front_verts[k], back_verts[k], back_verts[kn], front_verts[kn]))
        f_side.material_index = mat_idx


def _glyph_2_polys(ox, oy, scale, slant=0.22):
    """Return list of polygons forming a bold racing '2'."""
    def pt(x, y):
        return (ox + (x + y * slant) * scale, oy + y * scale)

    return [
        [pt(0.00, 0.78), pt(0.55, 0.78), pt(0.55, 1.00), pt(0.05, 1.00)],
        [pt(0.34, 0.48), pt(0.56, 0.48), pt(0.56, 0.80), pt(0.34, 0.80)],
        [pt(0.00, 0.22), pt(0.55, 0.48), pt(0.55, 0.68), pt(0.00, 0.42)],
        [pt(0.00, 0.00), pt(0.22, 0.00), pt(0.22, 0.42), pt(0.00, 0.42)],
        [pt(0.00, 0.00), pt(0.56, 0.00), pt(0.56, 0.22), pt(0.00, 0.22)],
    ]


def _glyph_7_polys(ox, oy, scale, slant=0.22):
    """Return list of polygons forming a bold racing '7'."""
    def pt(x, y):
        return (ox + (x + y * slant) * scale, oy + y * scale)

    return [
        [pt(0.00, 0.78), pt(0.58, 0.78), pt(0.58, 1.00), pt(0.00, 1.00)],
        [pt(0.10, 0.00), pt(0.32, 0.00), pt(0.58, 0.82), pt(0.36, 0.82)],
    ]


def _glyph_hh_polys(ox, oy, scale, slant=0.28):
    """Return list of polygons forming the slanted racing 'HH' chest emblem."""
    def pt(x, y):
        return (ox + (x + y * slant) * scale, oy + y * scale)

    return [
        [pt(0.00, 0.00), pt(0.14, 0.00), pt(0.14, 1.00), pt(0.00, 1.00)],
        [pt(0.42, 0.00), pt(0.56, 0.00), pt(0.56, 1.00), pt(0.42, 1.00)],
        [pt(0.08, 0.42), pt(0.48, 0.42), pt(0.48, 0.58), pt(0.08, 0.58)],
        [pt(0.68, 0.00), pt(0.82, 0.00), pt(0.82, 1.00), pt(0.68, 1.00)],
        [pt(1.10, 0.00), pt(1.24, 0.00), pt(1.24, 1.00), pt(1.10, 1.00)],
        [pt(0.76, 0.42), pt(1.16, 0.42), pt(1.16, 0.58), pt(0.76, 0.58)],
    ]


def _build_emblems(mats):
    """Build 3D conforming emblems: chest HH, back large 27, and left sleeve 27."""
    bm = bmesh.new()

    def map_chest(lx, ly):
        u = 0.72 + lx * 3.8
        v = 0.77 + ly * 2.2
        return _torso_point(u, v, 1.0), _torso_normal(u, v)

    for poly in _glyph_hh_polys(-0.020, -0.012, 0.024):
        _add_extruded_poly_on_surface(bm, poly, map_chest, thickness=0.0024, mat_idx=0)

    def map_back(lx, ly):
        u = -lx * 4.6
        v = 0.72 + ly * 2.35
        return _torso_point(u, v, 1.0), _torso_normal(u, v)

    for poly in _glyph_2_polys(-0.072, -0.062, 0.115):
        _add_extruded_poly_on_surface(bm, poly, map_back, thickness=0.0026, mat_idx=1)
    for poly in _glyph_7_polys(0.005, -0.062, 0.115):
        _add_extruded_poly_on_surface(bm, poly, map_back, thickness=0.0026, mat_idx=1)

    def map_left_sleeve(lx, ly):
        phi = -0.35 + lx * 9.5
        s = 0.30 - ly * 2.1
        return _sleeve_point(1.0, s, phi, 1.0), _sleeve_normal(1.0, s, phi)

    for poly in _glyph_2_polys(-0.042, -0.032, 0.056):
        _add_extruded_poly_on_surface(bm, poly, map_left_sleeve, thickness=0.0022, mat_idx=1)
    for poly in _glyph_7_polys(0.002, -0.032, 0.056):
        _add_extruded_poly_on_surface(bm, poly, map_left_sleeve, thickness=0.0022, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _create_mesh_object("Jacket_Emblems", bm, [mats["white"], mats["dark"]], smooth=False)


def build():
    """Build the complete RoboMaster racing team jacket at world origin."""
    mats = {
        "charcoal": mat("Jacket_Charcoal", "222638"),
        "dark": mat("Jacket_Dark", "121725"),
        "cyan": mat("Jacket_Cyan", "00D6C4"),
        "white": mat("Jacket_White", "F4F5FF"),
        "pink": mat("Jacket_Pink", "FF277D"),
    }

    _build_torso_shell(mats)
    _build_ribbed_hem(mats)
    _build_torso_panels(mats)
    _build_front_zipper(mats)
    _build_pockets(mats)
    _build_sleeve(1.0, "Jacket_Sleeve_L", mats)
    _build_sleeve(-1.0, "Jacket_Sleeve_R", mats)
    _build_sleeve_checkerboard(-1.0, mats)
    _build_emblems(mats)

