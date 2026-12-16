import bpy, os, math
from mathutils import Vector, Matrix

SRC = r"E:\RoboMaster-GoodSmilingRacing-image\10_Team_Mascot\Mechanical_12_Posters\Poses\03_Focus_Tilt.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Body.blend")

if os.path.normcase(os.path.abspath(bpy.data.filepath)) != os.path.normcase(SRC):
    bpy.ops.wm.open_mainfile(filepath=SRC)

import addon_utils
ARP = [m.__name__ for m in addon_utils.modules() if "auto" in m.__name__.lower() and "rig" in m.__name__.lower()]
print("AUTO_RIG_PRO_INSTALLED", bool(ARP), ARP)

D = bpy.data.objects
W = D["Workshop assembly"]
Wi = W.matrix_world.inverted()
before = {o.name: o.matrix_world.copy() for o in D}

# ---- bones: (name, head, tail, parent, connected, collection, arp reference name), Workshop-local coords
V = lambda *a: Vector(a)
B = [
 ("Root",       V(-3,-15,-1200), V(-3,-15,-1100), None,       False, "Torso", "root"),
 ("Hips",       V(-3,-15,-1150), V(-3,-15,-980),  "Root",     False, "Torso", "root.x"),
 ("Spine",      V(-3,-15,-980),  V(-3,-15,-720),  "Hips",     True,  "Torso", "spine_01.x"),
 ("Chest",      V(-3,-15,-720),  V(-3,-15,-440),  "Spine",    True,  "Torso", "spine_02.x"),
 ("Neck",       V(-3,-15,-440),  V(-7,-18,-150),  "Chest",    True,  "Head",  "neck.x"),
 ("Head",       V(-7,-18,-150),  V(-14,-30,400),  "Neck",     True,  "Head",  "head.x"),
 ("Shoulder.L", V(-20,-15,-460), V(-400,-15,-470),"Chest",    False, "Arm.L", "shoulder.l"),
 ("UpperArm.L", V(-400,-15,-470),V(-495,-125,-760),"Shoulder.L",True,"Arm.L", "arm.l"),
 ("Forearm.L",  V(-495,-125,-760),V(-498,-261,-536),"UpperArm.L",True,"Arm.L","forearm.l"),
 ("Hand.L",     V(-498,-261,-536),V(-400,-310,-385),"Forearm.L",True,"Arm.L", "hand.l"),
 ("Shoulder.R", V(20,-15,-460),  V(250,-20,-460), "Chest",    False, "Arm.R", "shoulder.r"),
 ("UpperArm.R", V(250,-20,-460), V(320,-45,-800), "Shoulder.R",True, "Arm.R", "arm.r"),
 ("Forearm.R",  V(320,-45,-800), V(150,-270,-860),"UpperArm.R",True, "Arm.R", "forearm.r"),
 ("Hand.R",     V(150,-270,-860),V(82,-360,-884), "Forearm.R",True,  "Arm.R", "hand.r"),
]

arm_data = bpy.data.armatures.new("Body rig")
arm = bpy.data.objects.new("Body rig", arm_data)
col = bpy.data.collections.new("16 \u2022 Body rig")
bpy.context.scene.collection.children.link(col)
col.objects.link(arm)
arm.parent = W
arm.matrix_parent_inverse = Matrix.Identity(4)
arm.show_in_front = True
arm_data.display_type = 'OCTAHEDRAL'
arm["rig_status"] = "Native Blender pre-rig; Auto-Rig Pro NOT installed (not used)"
arm["rig_scope"] = "head/neck/torso/apron/shoulders/arms/wrists; fingers handled separately; half body, no leg bones"
arm["rig_space"] = "Workshop assembly local space"

bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
colls = {}
for n in ("Torso", "Head", "Arm.L", "Arm.R"):
    colls[n] = arm_data.collections.new(n)
eb = arm_data.edit_bones
for name, h, t, par, conn, cn, arp in B:
    b = eb.new(name)
    b.head, b.tail = h, t
    b.roll = 0.0
for name, h, t, par, conn, cn, arp in B:
    b = eb[name]
    if par:
        b.parent = eb[par]
        b.use_connect = conn
    colls[cn].assign(b)
bpy.ops.object.mode_set(mode='OBJECT')
for name, h, t, par, conn, cn, arp in B:
    arm_data.bones[name]["arp_ref"] = arp

bpy.context.view_layer.update()

def bone_parent_matrix(bname):
    bn = arm_data.bones[bname]
    # rest pose: armature world * bone rest matrix, translated to the bone tail
    m = arm.matrix_world @ bn.matrix_local
    m = m @ Matrix.Translation((0, bn.length, 0))
    return m

def attach(o, bname):
    K = o.parent.matrix_world @ o.matrix_parent_inverse if o.parent else Matrix.Identity(4)
    o.parent = arm
    o.parent_type = 'BONE'
    o.parent_bone = bname
    o.matrix_parent_inverse = bone_parent_matrix(bname).inverted() @ K

def center(o):
    pts = [Wi @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
    return sum(pts, Vector()) / 8.0

def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length

FORCED = {
    "Wool pullover": "Chest", "Relaxed sleeve": "UpperArm.R", "Lower cuff": "Forearm.R",
    "Left shoulder": "UpperArm.L", "Gathered elbow": "Forearm.L", "Raised cuff": "Forearm.L",
    "Neck": "Neck", "Slouched neckband": "Neck",
}
NEAR = [x for x in B if x[0] not in ("Root", "Head")]
TORSO = [x for x in B if x[0] in ("Hips", "Spine", "Chest")]  # apron/overalls follow torso only
SPECIAL_HEAD = "Head pose"
SPECIAL_WRIST = "Wrist \u2022 pronation"
SKIP_NAMES = {"Workshop assembly", "Drawing | placement", arm.name}

counts = {}
log = []
for o in list(D):
    if o.parent != W or o.name in SKIP_NAMES or o.type in {'LIGHT', 'CAMERA'}:
        continue
    if o.name == SPECIAL_HEAD:
        bn = "Head"
    elif o.name == SPECIAL_WRIST:
        bn = "Hand.L"
    elif o.type in {'MESH', 'CURVE'}:
        base = o.name.split(".")[0] if o.name.split(".")[-1].isdigit() else o.name
        if base in FORCED:
            bn = FORCED[base]
        elif base.startswith("Collar"):
            bn = "Neck"
        else:
            c = center(o)
            cn_ = {x.name[:2] for x in o.users_collection}
            cand = TORSO if cn_ & {"06", "15"} else NEAR
            bn = min(cand, key=lambda x: seg_dist(c, x[1], x[2]))[0]
    else:
        continue
    attach(o, bn)
    counts[bn] = counts.get(bn, 0) + 1
    log.append((o.name, bn))

bpy.context.view_layer.update()
bad = []
for o in D:
    if o.name in before and o.name != arm.name:
        d = max(abs(a - b) for ra, rb in zip(o.matrix_world, before[o.name]) for a, b in zip(ra, rb))
        if d > 1e-3:
            bad.append((o.name, d))
print("PARENTED_PER_BONE", counts)
print("TOTAL_PARENTED", len(log))
print("REST_MATRIX_DRIFT_COUNT", len(bad), bad[:5])
print("WRIST_PARENT", D[SPECIAL_WRIST].parent.name, D[SPECIAL_WRIST].parent_bone,
      "glove_children", len(D["Glove \u2022 local space"].children), "glove_parent", D["Glove \u2022 local space"].parent.name)
print("HEAD_PARENT", D[SPECIAL_HEAD].parent_bone)

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print("SAVED", OUT)
