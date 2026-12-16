"""Poster-decoration white ball (art prop only), Blender 5.3 headless.
Run: blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build_ball_poster.py -- final|draft
Unit sphere (radius 1). Outputs go to Poster_v2 (draft goes to Poster_v2\\_draft).
"""
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Euler

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "final"
DRAFT = MODE == "draft"
PARENT = r"E:\RoboMaster-GoodSmilingRacing-image\11_RM_42mm_Ball"
ROOT = PARENT + r"\Poster_v2"
OUT = ROOT + (r"\_draft" if DRAFT else "")
os.makedirs(OUT, exist_ok=True)
LOGO_SRC = PARENT + r"\Logo\official_announcement713\RoboMaster-mecha-logo-blue.png"
PROGRESS = ROOT + r"\progress.txt"
T0 = time.time()


def F(name):
    return os.path.join(OUT, name)


def log(msg):
    line = "[%s] [%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), MODE, msg)
    print(line, flush=True)
    with open(PROGRESS, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


PNG, BLEND, GLB = F("ball.png"), F("ball.blend"), F("ball.glb")
TEX_OUT, CLOSE = F("ball_print_texture.png"), F("_closeup_raw.png")
if not DRAFT:
    for p in (PNG, BLEND, GLB, TEX_OUT, CLOSE):
        if os.path.exists(p):
            raise SystemExit("refuse to overwrite " + p)

R = 1.0
FREQ = 10                      # geodesic frequency -> 10*f*f+2 = 1002 dimples
SUBDIV = 8
DIMPLE_DEPTH = 0.0105
HOLE_R = 0.09
HOLE_DEPTH = 0.13
WORD_FRAC = 0.60               # wordmark width / ball width in the final view
YAW, PITCH = math.radians(-16), math.radians(5)
TEX_PX = 2048 if DRAFT else 3072
SPAN = 2.4
RES = 1024 if DRAFT else 2048
SAMPLES = 32 if DRAFT else 48
FILL = 0.86

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
log("start, subdiv %d, res %d" % (SUBDIV, RES))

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


P = geodesic(FREQ)
nd = len(P)
steps = 120
for it in range(steps):
    d = P[:, None, :] - P[None, :, :]
    r2 = (d ** 2).sum(-1) + np.eye(nd)
    fr = (d / (r2 ** 1.5)[..., None]).sum(1)
    fr -= (fr * P).sum(1, keepdims=True) * P
    P += (0.02 * (1 - it / steps) + 0.002) * fr / np.linalg.norm(fr, axis=1).max()
    P /= np.linalg.norm(P, axis=1, keepdims=True)
G = np.clip(P @ P.T, -1, 1)
np.fill_diagonal(G, -1)
nn = np.arccos(G.max(1))
theta_r = 0.46 * nn.mean()
log("dimples %d, mean spacing %.4f, dimple radius %.4f (unit sphere)" % (nd, nn.mean(), theta_r))

# ---------------------------------------------------------------- dense sphere + dimples
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=SUBDIV, radius=1.0, calc_uvs=False)
me = bpy.data.meshes.new("PosterBall_mesh")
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
    rn = np.arccos(np.clip(c, -1, 1)) / theta_r
    inside = rn < 1
    prof = np.where(inside, np.clip(1 - rn ** 2, 0, 1) ** 0.75, 0.0)
    disp[s:s + 16384] = -DIMPLE_DEPTH * prof
me.vertices.foreach_set("co", (V * (R + disp)[:, None]).astype(np.float32).ravel())
me.update()
ball = bpy.data.objects.new("PosterBall", me)
sc.collection.objects.link(ball)
bpy.context.view_layer.objects.active = ball
ball.select_set(True)
log("mesh built, verts %d" % nv)

# ---------------------------------------------------------------- hole (chamfered bore)
az, el = math.radians(45), math.radians(26)
hdir = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
q = hdir.to_track_quat('Z', 'Y')
prof = [(0.01, -HOLE_DEPTH), (HOLE_R * 0.33, -HOLE_DEPTH), (HOLE_R * 0.66, -HOLE_DEPTH),
        (HOLE_R, -HOLE_DEPTH)] \
    + [(HOLE_R, -HOLE_DEPTH * f) for f in (0.78, 0.60, 0.45, 0.32, 0.21, 0.11)] \
    + [(HOLE_R + 0.016, 0.0), (HOLE_R + 0.116, 0.10)]
SEG = 64
bmc = bmesh.new()
rings = []
for rad, z in prof:
    rings.append([bmc.verts.new(q @ Vector((rad * math.cos(2 * math.pi * k / SEG),
                                             rad * math.sin(2 * math.pi * k / SEG), R + z)))
                  for k in range(SEG)])
for i in range(len(rings) - 1):
    for k in range(SEG):
        bmc.faces.new((rings[i][k], rings[i][(k + 1) % SEG], rings[i + 1][(k + 1) % SEG], rings[i + 1][k]))
bmc.faces.new(rings[0][::-1])
bmc.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bmc, faces=bmc.faces)
cm = bpy.data.meshes.new("cutter_mesh")
bmc.to_mesh(cm)
bmc.free()
cutter = bpy.data.objects.new("cutter", cm)
sc.collection.objects.link(cutter)
mod = ball.modifiers.new("hole", 'BOOLEAN')
mod.operation = 'DIFFERENCE'
mod.solver = 'EXACT'
mod.object = cutter
mod.use_self = True
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter)
bpy.data.meshes.remove(cm)
me = ball.data
log("hole boolean done, verts %d" % len(me.vertices))

# ---------------------------------------------------------------- print texture
src = bpy.data.images.load(LOGO_SRC)
w, h = src.size
arr = np.empty(w * h * 4, np.float32)
src.pixels.foreach_get(arr)
A0 = arr.reshape(h, w, 4)[:, :, 3].astype(np.float64)
bpy.data.images.remove(src)
wr = A0[:70, :] > 0.5
cols = np.nonzero(wr.any(0))[0]
rows = np.nonzero(wr.any(1))[0]
wx0, wx1 = cols.min(), cols.max() + 1
wyc = (rows.min() + rows.max() + 1) / 2.0


def shift_stack(img, k, op):
    pad = np.pad(img, k, mode='constant', constant_values=0.0 if op is np.maximum else 1.0)
    out = None
    for dy in range(2 * k + 1):
        for dx in range(2 * k + 1):
            win = pad[dy:dy + img.shape[0], dx:dx + img.shape[1]]
            out = win if out is None else op(out, win)
    return out


Ac = shift_stack(shift_stack(A0, 2, np.maximum), 2, np.minimum)
A = np.where(np.arange(h)[:, None] < 100, A0, Ac)

M = Euler((PITCH, 0, YAW), 'XYZ').to_matrix()


def word_width(m):
    xs = []
    for px in (wx0, wx1):
        X, Y = m * (px - w / 2), m * (wyc - h / 2)
        th, ph = math.hypot(X, Y) / R, math.atan2(Y, X)
        d = Vector((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
        xs.append((M @ d).x)
    return xs[1] - xs[0]


lo, hi = 0.0005, 0.004
for _ in range(50):
    mid = (lo + hi) / 2
    if word_width(mid) < WORD_FRAC * 2 * R:
        lo = mid
    else:
        hi = mid
MPX = (lo + hi) / 2
assert MPX * w / 2 < SPAN / 2 * 0.95, "logo exceeds texture span"
log("logo arc width %.3f R (image %dx%d), wordmark projected width %.3f of ball width" %
    (MPX * w, w, h, word_width(MPX) / 2))

val = np.empty((TEX_PX, TEX_PX), np.float32)
xs_ = (np.arange(TEX_PX) + 0.5) * SPAN / TEX_PX - SPAN / 2
for r0 in range(0, TEX_PX, 256):
    r1 = min(TEX_PX, r0 + 256)
    ys_ = ((np.arange(r0, r1) + 0.5) * SPAN / TEX_PX - SPAN / 2)[:, None]
    sx, sy = np.broadcast_arrays(xs_[None, :] / MPX + w / 2 - 0.5, ys_ / MPX + h / 2 - 0.5)
    x0, y0 = np.floor(sx).astype(int), np.floor(sy).astype(int)
    fx, fy = sx - x0, sy - y0

    def g(yy, xx):
        ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
        return np.where(ok, A[np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)], 0.0)

    cov = (g(y0, x0) * (1 - fx) * (1 - fy) + g(y0, x0 + 1) * fx * (1 - fy) +
           g(y0 + 1, x0) * (1 - fx) * fy + g(y0 + 1, x0 + 1) * fx * fy)
    cov = np.clip((cov - 0.25) / 0.5, 0, 1)
    cov = cov * cov * (3 - 2 * cov)
    val[r0:r1] = 0.95 * (1 - cov) + 0.035 * cov
rgba = np.empty((TEX_PX, TEX_PX, 4), np.float32)
rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = val
rgba[..., 3] = 1.0
img = bpy.data.images.new("ball_print_texture", TEX_PX, TEX_PX, alpha=False)
img.colorspace_settings.name = 'sRGB'
img.pixels.foreach_set(rgba.ravel())
img.filepath_raw = TEX_OUT
img.file_format = 'PNG'
img.save()
img.pack()
del rgba, val
log("print texture saved")

# ---------------------------------------------------------------- materials
def set_in(node, names, value):
    for nme in names:
        if nme in node.inputs:
            node.inputs[nme].default_value = value
            return


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    for nd_ in list(m.node_tree.nodes):
        m.node_tree.nodes.remove(nd_)
    o = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    m.node_tree.links.new(b.outputs["BSDF"], o.inputs["Surface"])
    return m, b


mat, bsdf = new_mat("ball_white_print")
nt = mat.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
uvn = nt.nodes.new("ShaderNodeUVMap")
uvn.uv_map = "UVMap"
tex.image = img
tex.extension = 'EXTEND'
nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
rmap = nt.nodes.new("ShaderNodeMapRange")
rmap.inputs["From Min"].default_value = 0.035
rmap.inputs["From Max"].default_value = 0.95
rmap.inputs["To Min"].default_value = 0.9
rmap.inputs["To Max"].default_value = 0.45
nt.links.new(tex.outputs["Color"], rmap.inputs["Value"])
nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
set_in(bsdf, ["Roughness"], 0.45)
set_in(bsdf, ["Specular IOR Level"], 0.4)
set_in(bsdf, ["Sheen Weight"], 0.1)

mat_b, bsdf_b = new_mat("ball_bore_gradient")
cat = mat_b.node_tree.nodes.new("ShaderNodeAttribute")
cat.attribute_name = "BoreGrad"
mat_b.node_tree.links.new(cat.outputs["Color"], bsdf_b.inputs["Base Color"])
set_in(bsdf_b, ["Roughness"], 0.5)
me.materials.clear()
me.materials.append(mat)
me.materials.append(mat_b)

nl = len(me.loops)
lv = np.empty(nl, np.int32)
me.loops.foreach_get("vertex_index", lv)
npoly = len(me.polygons)
ls = np.empty(npoly, np.int32)
me.polygons.foreach_get("loop_start", ls)
cv = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", cv)
cv = cv.reshape(-1, 3).astype(np.float64)
rad = np.linalg.norm(cv, axis=1)
mi = (np.minimum.reduceat(rad[lv], ls) < R - 0.011).astype(np.int32)
me.polygons.foreach_set("material_index", mi)
me.polygons.foreach_set("use_smooth", np.ones(npoly, bool))
me.update()
bmx = bmesh.new()
bmx.from_mesh(me)
bmx.faces.ensure_lookup_table()
seen = set()
for fi in np.nonzero(mi)[0]:
    for e in bmx.faces[int(fi)].edges:
        if e.index in seen or len(e.link_faces) != 2:
            continue
        seen.add(e.index)
        fa, fb = e.link_faces
        if fa.material_index != fb.material_index or e.calc_face_angle(0.0) > math.radians(35):
            e.smooth = False
bmx.to_mesh(me)
bmx.free()
log("bore faces %d, sharp edges %d" % (int(mi.sum()), len(seen)))

# bore gradient colours (bright lip, falling to near black with depth)
ax = cv @ np.array(hdir)
lat = np.linalg.norm(cv - ax[:, None] * np.array(hdir)[None, :], axis=1)
dep = np.clip(np.where((ax > 0) & (lat < HOLE_R + 0.2), R - ax, R - rad), 0, None)
wall = np.where(dep <= 0.008, 1.0,
                np.where(dep < 0.020, 1.0 - 0.28 * (dep - 0.008) / 0.012,
                         0.12 + 0.60 * np.exp(-(dep - 0.020) / 0.06)))
floor = 0.12 + 0.30 * (1 - np.clip(lat / HOLE_R, 0, 1)) ** 1.5
grad = np.where((ax > 0) & (ax < R - HOLE_DEPTH + 0.003), floor, wall)
loop_poly = np.repeat(np.arange(npoly), np.diff(np.append(ls, nl)))
in_bore = np.zeros(len(cv), bool)
in_bore[lv[mi[loop_poly] == 1]] = True
grad = np.where(in_bore, grad, 1.0)
col = np.empty((len(cv), 4), np.float32)
col[:, :3] = grad[:, None]
col[:, 3] = 1.0
ca = me.color_attributes.new("BoreGrad", 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set("color", col.ravel())

# UVs: arc-length projection about the logo axis (-Y)
uv = me.uv_layers.new(name="UVMap")
nrm = cv / np.maximum(rad[:, None], 1e-9)
nlp = nrm[lv]
theta = np.arccos(np.clip(-nlp[:, 1], -1, 1))
phi = np.arctan2(nlp[:, 2], nlp[:, 0])
s_ = np.minimum(R * theta, SPAN / 2 * 0.98)
uv.data.foreach_set("uv", np.stack([0.5 + s_ * np.cos(phi) / SPAN, 0.5 + s_ * np.sin(phi) / SPAN], 1)
                    .astype(np.float32).ravel())
me.update()
ball.rotation_euler = (PITCH, 0, YAW)
hw = M @ hdir
log("hole screen pos x %.2f z %.2f, facing camera %.2f" % (hw.x, hw.z, -hw.y))

# ---------------------------------------------------------------- scene
def add_cam(name, loc, target, ortho_scale):
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = ortho_scale
    cd.clip_start, cd.clip_end = 0.1, 100
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(loc)
    t = bpy.data.objects.new(name + "_t", None)
    t.location = Vector(target)
    sc.collection.objects.link(t)
    cn = ob.constraints.new('TRACK_TO')
    cn.target, cn.track_axis, cn.up_axis = t, 'TRACK_NEGATIVE_Z', 'UP_Y'
    return ob


cam = add_cam("Cam_Front", (0, -10, 0), (0, 0, 0), 2 / FILL)
hpos = M @ hdir * R
hcam = add_cam("Cam_HoleCloseup", tuple(hpos + (M @ hdir) * 6), tuple(hpos), 0.55)


def add_sun(name, pos, strength, angle_deg):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy, ld.angle = strength, math.radians(angle_deg)
    lo_ = bpy.data.objects.new(name, ld)
    lo_.location = Vector(pos)
    sc.collection.objects.link(lo_)
    t = bpy.data.objects.new(name + "_t", None)
    sc.collection.objects.link(t)
    cn = lo_.constraints.new('TRACK_TO')
    cn.target, cn.track_axis, cn.up_axis = t, 'TRACK_NEGATIVE_Z', 'UP_Y'


add_sun("Key_TopLeft", (-5, -6, 6.5), 3.0, 14)
add_sun("Fill_Right", (7, -5, 1), 0.6, 40)
add_sun("Rim_BackRight", (5, 7, 5), 0.9, 12)
wd = bpy.data.worlds.new("Studio")
sc.world = wd
try:
    wd.use_nodes = True
except Exception:
    pass
bg = wd.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 0.35

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
use_optix = False
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == 'OPTIX'
    use_optix = any(dev.use for dev in prefs.devices)
    if use_optix:
        sc.cycles.device = 'GPU'
except Exception as exc:
    log("OptiX setup failed, using CPU: %s" % exc)
log("render device: %s" % ("OptiX GPU" if use_optix else "CPU"))
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPTIX' if use_optix else 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.color_depth = '8'

sc.camera = cam
sc.render.filepath = PNG
bpy.ops.render.render(write_still=True)
log("DONE ball.png (transparent) -> %s  [%.0fs]" % (PNG, time.time() - T0))

if DRAFT:
    sc.camera = hcam
    sc.render.filepath = CLOSE
    bpy.ops.render.render(write_still=True)
    log("draft closeup done")
    raise SystemExit(0)

bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
log("DONE ball.blend -> %s" % BLEND)
bpy.ops.object.select_all(action='DESELECT')
ball.select_set(True)
bpy.context.view_layer.objects.active = ball
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_apply=False,
                          export_yup=True)
log("DONE ball.glb -> %s (%d bytes)" % (GLB, os.path.getsize(GLB)))
sc.camera = hcam
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.cycles.samples = 64
sc.render.filepath = CLOSE
bpy.ops.render.render(write_still=True)
log("DONE closeup raw render, all Blender stages finished [%.0fs]" % (time.time() - T0))
