"""Rigid finger controls for the HH glove. Run on the posed body file."""
from pathlib import Path
import bpy
from math import radians
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
FINGERS = ('Thumb', 'Index', 'Middle', 'Ring', 'Little')
objects = bpy.data.objects
hand = objects['Glove • local space']
parts = list(hand.children)
scene = bpy.context.scene
view = bpy.context.view_layer
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
view.update()
initial = {o.name: o.matrix_world.copy() for o in parts}


def points(finger):
    """Infer the distal pivot from the midpoint of the straight second link."""
    base = objects[finger + ' • MCP'].location.copy()
    pin = objects[finger + ' • pin.001'].location.copy()
    distal = 2 * objects[finger + ' • flexure.001'].location - pin
    end = 'contact' if finger in ('Index', 'Thumb') else 'grip'
    return [base, pin, distal, objects[finger + ' • ' + end].location.copy()]


def segment(part, finger):
    name = part.name
    if name.startswith('Stitch • ' + finger + ' seam'):
        # Some short segments have no seam, so use the nearest link.
        center = sum((Vector(c) for c in part.bound_box), Vector()) / 8
        center = part.matrix_local @ center
        chain = points(finger)
        return min(range(3), key=lambda i: (center - chain[i].lerp(chain[i+1], .3)).length)
    if not name.startswith(finger + ' • '):
        return None
    label = name.split(' • ')[1]
    kind, _, number = label.partition('.')
    if kind in ('MCP', 'knuckle guard'):
        return 0
    if kind in ('bush', 'pin', 'axle'):
        return 1
    if kind in ('contact', 'grip', 'nail guard', 'rounded fingertip housing'):
        return 2
    if kind == 'slant guard':
        return int(number or 0) // 2
    if kind in ('flexure', 'enamel', 'lame'):
        return int(number or 0)
    raise ValueError(name)


arm = bpy.data.armatures.new('HH • articulated glove')
rig = bpy.data.objects.new('HH | Finger controls', arm)
scene.collection.objects.link(rig)
rig.parent = hand
rig.show_in_front = True
arm.display_type = 'OCTAHEDRAL'
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
view.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
bindings = {}
for finger in FINGERS:
    chain = points(finger)
    names = []
    previous = None
    for i in range(3):
        bone = arm.edit_bones.new(f'{finger}.{i+1:02}.R')
        bone.head, bone.tail = chain[i:i+2]
        bone.parent = previous
        bone.use_connect = previous is not None
        current = chain[i+1] - chain[i]
        if i < 2:
            axis = current.cross(chain[i+2] - chain[i+1])
        else:
            axis = (chain[i] - chain[i-1]).cross(current)
        bone.align_roll(axis.normalized())
        names.append(bone.name)
        previous = bone
    for part in parts:
        link = segment(part, finger)
        if link is not None:
            bindings[part.name] = names[link]
prop = arm.edit_bones.new('Prop.R')
prop.head = (points('Index')[-1]+points('Thumb')[-1])/2
prop.tail = prop.head + Vector((0, 0, 32))
for item in parts:
    if item.name == 'Held nut' or item.name.startswith('Rim.'):
        bindings[item.name] = prop.name
bpy.ops.object.mode_set(mode='OBJECT')
view.update()
for pb in rig.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.lock_scale = (True,)*3
    if pb.name != 'Prop.R':
        pb.lock_location = (True,)*3
        pb.lock_rotation = (not pb.name.endswith('.01.R'), True, False)
        pb.bone.color.palette = 'THEME04' if pb.name.startswith(('Thumb', 'Index')) else 'THEME03'
    else:
        pb.bone.color.palette = 'THEME09'
for name, control in bindings.items():
    part = objects[name]
    bone = arm.bones[control]
    offset = bone.matrix_local @ Matrix.Translation((0,bone.length,0))
    part.parent = rig
    part.parent_type = 'BONE'
    part.parent_bone = control
    part.matrix_parent_inverse = offset.inverted() @ part.matrix_parent_inverse
view.update()


def drift():
    return max((((part.matrix_world @ Vector(c)) - (initial[part.name] @ Vector(c))).length, part.name) for part in parts for c in part.bound_box)


assert len(bindings) == 120, len(bindings)
assert drift()[0] < .000002, drift()
for finger in FINGERS:
    for i in range(3):
        bone = rig.pose.bones[f'{finger}.{i+1:02}.R']
        bone.rotation_euler.z = radians(-8)
        view.update()
        for other in FINGERS:
            end = 'contact' if other in ('Thumb','Index') else 'grip'
            item = objects[other + ' • ' + end]
            delta = (item.matrix_world.translation-initial[item.name].translation).length
            assert delta > .0005 if other == finger else delta < .000002, (other, delta)
        bone.rotation_euler.z = 0
        view.update()
assert drift()[0] < .000002, drift()
print('Hand checks passed',len(bindings), 'parts,', len(arm.bones), 'controls, maximum drift',drift())
rig['Controls'] = 'Local Z bends each joint, local X spreads the base. Prop.R moves the held object separately.'
rig['Rest pose'] = 'FOCUS • Tilt / zero rotation'
rig.select_set(False)
if len([o for o in scene.objects if o.type=='ARMATURE'])>1:
    body = next(o for o in scene.objects if o.type=='ARMATURE' and o!=rig)
    view.objects.active=body
    body.select_set(True)
    rig.select_set(True)
    body.data.display_type = 'STICK'
    bpy.ops.object.mode_set(mode='POSE')
    for area in bpy.context.screen.areas:
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        space.overlay.show_overlays = True
        space.overlay.show_extras = False
        space.overlay.show_relationship_lines = False
        space.overlay.show_floor = False
        space.shading.type = 'SOLID'
        space.shading.color_type = 'MATERIAL'
        region = space.region_3d
        region.view_perspective = 'ORTHO'
        region.view_rotation = Matrix.Rotation(radians(90),3,'X').to_quaternion()
        region.view_location = (-.055, 0, -.31)
        region.view_distance = 1.48
bpy.context.preferences.filepaths.save_version=0
filename = 'HH_13_PreRig.blend' if Path(bpy.data.filepath).stem == 'Body' else 'GloveTest.blend'
scene.render.filepath = '//Preview/HH_13_'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / filename),compress=True)

