"""RoboMaster 42 mm projectile - procedural build (Blender 5.3, headless).

Units: 1 Blender unit = 1 mm (scene unit scale 0.001).
Run:  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build_rm42_ball.py

Spec basis (RMUC 2025 Rules Manual V2.0.0, Table 4-2, p.73): 42.5 +/- 0.5 mm, 44.5 +/- 0.5 g, TPE.
Dimple layout: icosahedral geodesic frequency 6 (362 points) relaxed by spherical repulsion.
Holes: 4 blind 2.5 mm bores at tetrahedral directions (UNVERIFIED against photos, see report).
Logo: official RoboMaster PNG (announcement 713), alpha used as black print, mapped with an
azimuthal-equidistant (arc-length) projection around the logo axis, so no stretch at the edges.
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

BASE = r"E:\RoboMaster-GoodSmilingRacing-image\11_RM_42mm_Ball"
LOGO_SRC = BASE + r"\Logo\official_announcement713\RoboMaster-mecha-logo-blue.png"
TEX_OUT = BASE + r"\Logo\RM_print_texture_2048.png"
BLEND_OUT = BASE + r"\RM_42mm_Ball.blend"
GLB_OUT = BASE + r"\RM_42mm_Ball.glb"

D = 42.5            # mm
R = D / 2
SUBDIV = 8          # bmesh icosphere subdivisions -> 327,680 tris (7 gives 81,920)
DIMPLE_DEPTH = 0.22  # mm, shallow like the retail photos
HOLE_D = 2.5
HOLE_DEPTH = 3.0
LOGO_W = 15.0       # mm printed width (about 1/3 of the ball diameter)
TEX_PX = 2048
TEX_MM = 24.0       # texture covers 24 x 24 mm of arc length around the logo axis
LOGO_AXIS = np.array([0.0, -1.0, 0.0])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

# ---------------------------------------------------------------- dimple centres
def geodesic(freq):
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
         (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
         (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
         (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    pts = {}
    for tri in f:
        a, b, c = (np.array(v[i], float) for i in tri)
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                k = freq - i - j
                p = (i * a + j * b + k * c) / freq
                p /= np.linalg.norm(p)
                pts[tuple(np.round(p, 5))] = p
    return np.array(list(pts.values()))

P = geodesic(6)
n_dimples = len(P)
steps = 150
for it in range(steps):
    d = P[:, None, :] - P[None, :, :]
    r2 = (d ** 2).sum(-1) + np.eye(n_dimples)
    f = (d / (r2 ** 1.5)[..., None]).sum(1)
    f -= (f * P).sum(1, keepdims=True) * P
    step = 0.02 * (1 - it / steps) + 0.002
    P += step * f / np.linalg.norm(f, axis=1).max()
    P /= np.linalg.norm(P, axis=1, keepdims=True)

G = np.clip(P @ P.T, -1, 1)
np.fill_diagonal(G, -1)
nn_ang = np.arccos(G.max(1))
min_sp, mean_sp = nn_ang.min() * R, nn_ang.mean() * R
dimple_r = min(1.85, 0.47 * min_sp)   # keep dimples from overlapping
theta_r = dimple_r / R
print(f"DIMPLES {n_dimples}  nn spacing min {min_sp:.2f} mean {mean_sp:.2f} max {nn_ang.max()*R:.2f} mm  "
      f"dimple dia {2*dimple_r:.2f} mm depth {DIMPLE_DEPTH} mm")

# ---------------------------------------------------------------- dense sphere + displacement
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=SUBDIV, radius=1.0, calc_uvs=False)
me = bpy.data.meshes.new("RM42_ball_mesh")
bm.to_mesh(me)
bm.free()
nv = len(me.vertices)
co = np.empty(nv * 3, np.float32)
me.vertices.foreach_get("co", co)
V = co.reshape(-1, 3).astype(np.float64)
V /= np.linalg.norm(V, axis=1, keepdims=True)
disp = np.zeros(nv)
for s in range(0, nv, 16384):
    c = (V[s:s + 16384] @ P.T).max(1)
    th = np.arccos(np.clip(c, -1, 1))
    t = np.clip(1 - th / theta_r, 0, 1)
    disp[s:s + 16384] = -DIMPLE_DEPTH * (3 * t * t - 2 * t * t * t)
Vout = V * (R + disp)[:, None]
me.vertices.foreach_set("co", Vout.astype(np.float32).ravel())
me.update()

ball = bpy.data.objects.new("RM42_Ball", me)
sc.collection.objects.link(ball)
bpy.context.view_layer.objects.active = ball
ball.select_set(True)

# ---------------------------------------------------------------- holes (tetrahedral)
a0 = math.radians(35)
hole_dirs = [np.array([0, 1.0, 0])]
for k in range(3):
    al = a0 + math.radians(120 * k)
    hole_dirs.append(np.array([math.sqrt(8) / 3 * math.cos(al), -1 / 3, math.sqrt(8) / 3 * math.sin(al)]))
bmc = bmesh.new()
for h in hole_dirs:
    q = Vector(h).to_track_quat('Z', 'Y')
    m = Matrix.Translation(Vector(h) * R) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bmc, cap_ends=True, cap_tris=False, segments=48, radius1=HOLE_D / 2,
                          radius2=HOLE_D / 2, depth=2 * HOLE_DEPTH, matrix=m)
cm = bpy.data.meshes.new("cutter_mesh")
bmc.to_mesh(cm)
bmc.free()
cutter = bpy.data.objects.new("cutter", cm)
sc.collection.objects.link(cutter)
mod = ball.modifiers.new("holes", 'BOOLEAN')
mod.operation = 'DIFFERENCE'
mod.solver = 'EXACT'
mod.object = cutter
mod.use_self = True
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter)
bpy.data.meshes.remove(cm)
me = ball.data

# ---------------------------------------------------------------- materials / print texture
def make_texture():
    src = bpy.data.images.load(LOGO_SRC)
    w, h = src.size
    arr = np.empty(w * h * 4, np.float32)
    src.pixels.foreach_get(arr)
    A = arr.reshape(h, w, 4)[:, :, 3].astype(np.float64)
    print(f"LOGO alpha: size {w}x{h}, frac partial alpha {((A>0.02)&(A<0.98)).mean():.4f}, "
          f"frac opaque {(A>=0.98).mean():.3f}")
    # The official PNG has hairline transparent gaps inside the R where its gradient layers meet.
    # Grayscale closing (dilate then erode, 5x5) fills gaps narrower than 5 px and leaves outer
    # edges and larger counters untouched. Artwork shapes are not redrawn.
    def _shift_stack(img, k, op):
        pad = np.pad(img, k, mode='constant', constant_values=0.0 if op is np.maximum else 1.0)
        out = None
        for dy in range(2 * k + 1):
            for dx in range(2 * k + 1):
                win = pad[dy:dy + img.shape[0], dx:dx + img.shape[1]]
                out = win if out is None else op(out, win)
        return out
    A0 = A
    Ac = _shift_stack(_shift_stack(A, 2, np.maximum), 2, np.minimum)
    # Only the R mark is cleaned. Pixel rows are bottom-up; the wordmark occupies the lowest
    # ~68 rows (its thin letter gaps are part of the typeface), so rows < 100 stay exactly as supplied.
    keep = np.arange(h)[:, None] < 100
    A = np.where(keep, A0, Ac)
    print(f"LOGO closing: pixels changed >0.05: {(np.abs(A - A0) > 0.05).sum()}, "
          f"filled to opaque: {((A0 < 0.5) & (A > 0.95)).sum()}")
    Hmm = LOGO_W * h / w
    jj, ii = np.meshgrid(np.arange(TEX_PX), np.arange(TEX_PX))
    x_mm = (jj + 0.5) * TEX_MM / TEX_PX - TEX_MM / 2
    y_mm = (ii + 0.5) * TEX_MM / TEX_PX - TEX_MM / 2      # row 0 = bottom
    sx = (x_mm / LOGO_W + 0.5) * w - 0.5
    sy = (y_mm / Hmm + 0.5) * h - 0.5
    x0 = np.floor(sx).astype(int); y0 = np.floor(sy).astype(int)
    fx = sx - x0; fy = sy - y0
    def g(yy, xx):
        ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
        return np.where(ok, A[np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)], 0.0)
    cov = (g(y0, x0) * (1 - fx) * (1 - fy) + g(y0, x0 + 1) * fx * (1 - fy) +
           g(y0 + 1, x0) * (1 - fx) * fy + g(y0 + 1, x0 + 1) * fx * fy)
    white, black = 0.92, 0.02     # sRGB-encoded values
    val = white * (1 - cov) + black * cov
    rgba = np.empty((TEX_PX, TEX_PX, 4), np.float32)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = val
    rgba[..., 3] = 1.0
    img = bpy.data.images.new("RM_print_texture", TEX_PX, TEX_PX, alpha=False)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = TEX_OUT
    img.file_format = 'PNG'
    img.save()
    img.pack()
    bpy.data.images.remove(src)
    print(f"TEXTURE {TEX_PX}px over {TEX_MM} mm -> {TEX_PX/TEX_MM:.1f} px/mm; print {LOGO_W} x {Hmm:.2f} mm")
    return img

img = make_texture()

def set_in(node, names, value):
    for nme in names:
        if nme in node.inputs:
            node.inputs[nme].default_value = value
            return

mat = bpy.data.materials.new("RM42_TPE_white_print")
mat.use_nodes = True
nt = mat.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
out = nt.nodes.new("ShaderNodeOutputMaterial")
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
tex = nt.nodes.new("ShaderNodeTexImage")
uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
tex.image = img; tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
set_in(bsdf, ["Roughness"], 0.52)
set_in(bsdf, ["Specular IOR Level"], 0.35)
set_in(bsdf, ["Subsurface Weight"], 0.08)
set_in(bsdf, ["Subsurface Scale"], 0.6)
set_in(bsdf, ["Sheen Weight"], 0.1)
set_in(bsdf, ["Sheen Roughness"], 0.5)

mat_hole = bpy.data.materials.new("RM42_hole_dark")
mat_hole.use_nodes = True
hb = mat_hole.node_tree.nodes["Principled BSDF"]
set_in(hb, ["Base Color"], (0.015, 0.015, 0.015, 1))
set_in(hb, ["Roughness"], 0.7)
me.materials.clear()
me.materials.append(mat)
me.materials.append(mat_hole)

# hole interior faces -> dark material, rim edges sharp, rest smooth
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
nbore = 0
for fc in bm.faces:
    fc.smooth = True
    if min(v.co.length for v in fc.verts) < R - 0.4:
        fc.material_index = 1
        nbore += 1
    else:
        fc.material_index = 0
for e in bm.edges:
    if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index:
        e.smooth = False
bm.to_mesh(me)
bm.free()
print(f"BORE faces {nbore}")

# ---------------------------------------------------------------- UVs: arc-length projection about logo axis
uv = me.uv_layers.new(name="UVMap")
nl = len(me.loops)
lvi = np.empty(nl, np.int32)
me.loops.foreach_get("vertex_index", lvi)
cv = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", cv)
cv = cv.reshape(-1, 3).astype(np.float64)
nrm = cv / np.maximum(np.linalg.norm(cv, axis=1, keepdims=True), 1e-9)
nl_ = nrm[lvi]
theta = np.arccos(np.clip(nl_ @ LOGO_AXIS, -1, 1))
phi = np.arctan2(nl_[:, 2], nl_[:, 0])
s = np.minimum(R * theta, 26.0)
u = 0.5 + s * np.cos(phi) / TEX_MM
v = 0.5 + s * np.sin(phi) / TEX_MM
uvarr = np.stack([u, v], 1).astype(np.float32)
uv.data.foreach_set("uv", uvarr.ravel())
me.update()

me.calc_loop_triangles()
tris = len(me.loop_triangles)
rr = np.linalg.norm(cv, axis=1)
bb = ball.dimensions
print(f"MESH verts {len(me.vertices)} tris {tris} radius min {rr.min():.3f} max {rr.max():.3f} "
      f"bbox {bb.x:.3f} x {bb.y:.3f} x {bb.z:.3f} mm")
print("HOLE_DIRS", [tuple(round(float(x), 3) for x in h) for h in hole_dirs])

# ---------------------------------------------------------------- studio scene
ball.rotation_euler = (0, 0, 0)
tgt = bpy.data.objects.new("target", None)
sc.collection.objects.link(tgt)

def add_cam(name, loc, look_at, lens=85):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 1; cd.clip_end = 3000
    co_ = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co_)
    co_.location = Vector(loc)
    t = bpy.data.objects.new(name + "_t", None)
    t.location = Vector(look_at)
    sc.collection.objects.link(t)
    c = co_.constraints.new('TRACK_TO')
    c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return co_

add_cam("Cam_Hero", (0, -143, 0), (0, 0, 0))
h0 = hole_dirs[1]
d3 = Vector(h0) * 0.7 + Vector((0, -0.5, 0))
d3.normalize()
add_cam("Cam_ThreeQuarter", d3 * 143, (0, 0, 0))
dc = Vector((0.05, -1, 0.04)); dc.normalize()
add_cam("Cam_Closeup", dc * 56, (0, -R + 0.3, 0))

def add_sun(name, rot_deg, strength, angle_deg, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength; ld.angle = math.radians(angle_deg); ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = [math.radians(a) for a in rot_deg]
    sc.collection.objects.link(lo)

add_sun("Key", (-55, 0, -35), 3.0, 18)      # from front-left-top
add_sun("Fill", (-70, 0, 55), 1.0, 30)
add_sun("Rim", (-120, 0, 160), 1.6, 12)

w = bpy.data.worlds.new("Studio")
sc.world = w
try:
    w.use_nodes = True
except Exception:
    pass
bgn = w.node_tree.nodes.get("Background")
bgn.inputs["Color"].default_value = (0.18, 0.18, 0.19, 1)
bgn.inputs["Strength"].default_value = 0.8

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6
sc.render.resolution_x = 1600
sc.render.resolution_y = 1600
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.camera = bpy.data.objects["Cam_Hero"]

# ---------------------------------------------------------------- save, then export GLB (metres) from a scaled copy
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
print("SAVED", BLEND_OUT)

dup = ball.copy()
dup.data = ball.data.copy()
dup.name = "RM42_Ball_glb"
sc.collection.objects.link(dup)
bpy.ops.object.select_all(action='DESELECT')
dup.select_set(True)
bpy.context.view_layer.objects.active = dup
dup.scale = (0.001, 0.001, 0.001)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', use_selection=True,
                          export_apply=False, export_yup=True)
print("EXPORTED", GLB_OUT, os.path.getsize(GLB_OUT), "bytes")
