from pathlib import Path
import bpy
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parent
scene = bpy.context.scene
view = bpy.context.view_layer
objects = bpy.data.objects
master = objects['Workshop assembly']
body = objects['Body rig']
inv = master.matrix_world.inverted()
view.update()
rest = {o.name: o.matrix_world.copy() for o in scene.objects}
# Blender uses the character's own left and right, facing -Y.
for part in ['Shoulder', 'UpperArm', 'Forearm', 'Hand']:
    bones = body.data.bones
    bones[part+'.L'].name = part+'.swap'
    bones[part+'.R'].name = part+'.L'
    bones[part+'.swap'].name = part+'.R'
    for side in ['L','R']:
        bone = bones[part+'.'+side]
        bone['arp_ref'] = bone['arp_ref'][:-1] + side.lower()
for side in ['L','R']:
    body.data.collections['Arm.'+side].name = 'Swap.'+side
body.data.collections['Swap.L'].name = 'Arm.R'
body.data.collections['Swap.R'].name = 'Arm.L'
view.update()
assert objects['Wrist • pronation'].parent_bone == 'Hand.R'


def bind_rigid(o, name):
    bone = body.data.bones[name]
    parent = body.matrix_world @ bone.matrix_local @ Matrix.Translation((0,bone.length,0))
    o.parent = body
    o.parent_type = 'BONE'
    o.parent_bone = name
    o.matrix_parent_inverse = parent.inverted() @ rest[o.name] @ o.matrix_basis.inverted()


def ramp(a,b,t):
    f = min(1, max(0, (t-a)/(b-a)))
    return f*f*(3-2*f)


def torso(p):
    top = ramp(-730,-615,p.z)
    low = 1-ramp(-1040,-935,p.z)
    return {'Hips':low, 'Spine':1-low-top, 'Chest':top}


def raised(p):
    shoulder = ramp(-460,-235,p.x)*ramp(-710,-450,p.z)
    return {'UpperArm.R':1-shoulder, 'Chest':shoulder}


def elbow(p):
    blend = ramp(-855,-660,p.z) * ramp(-24,-140,p.y)
    return {'UpperArm.R':1-blend, 'Forearm.R':blend}


def relaxed(p):
    shoulder = ramp(260,100,p.x)*ramp(-710,-450,p.z)
    lower = ramp(-725,-907,p.z)*ramp(10,-182,p.y)
    return {'Chest':shoulder,'UpperArm.L':1-shoulder-lower,'Forearm.L':lower}


def weights(o, profile):
    # Flexible panels and their topstitches share the same rest-space falloff.
    to_local = inv @ rest[o.name]
    if o.type == 'CURVE':
        bounds = [to_local @ Vector(pt) for pt in o.bound_box]
        center = sum(bounds,Vector())/8
        avg = profile(center)
        major = max(avg,key=avg.get)
        if min(profile(pt)[major] for pt in bounds) > .997:
            bind_rigid(o,major)
            return
        deps = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps)
        # Keep the original editable curves in the body source.
        replacement = bpy.data.objects.new(o.name+' • skinned',mesh)
        for collection in o.users_collection:
            collection.objects.link(replacement)
        replacement.matrix_basis = o.matrix_basis.copy()
        replacement.hide_render = o.hide_render
        replacement.hide_viewport = o.hide_viewport
        name = o.name
        bpy.data.objects.remove(o,do_unlink=True)
        replacement.name = name
        o = replacement
    o.parent = master
    o.parent_type = 'OBJECT'
    o.parent_bone = ''
    o.matrix_parent_inverse = to_local @ o.matrix_basis.inverted()
    groups = {}
    for v in o.data.vertices:
        for bn,weight in profile(to_local @ v.co).items():
            if weight <= 0: continue
            if bn not in groups:
                groups[bn] = o.vertex_groups.new(name=bn)
            groups[bn].add([v.index],weight,'REPLACE')
    mod = o.modifiers.new('HH | Fabric weights','ARMATURE')
    mod.object = body
    mod.use_deform_preserve_volume = True
    o.modifiers.move(len(o.modifiers)-1,0)


bind_rigid(objects['Drawing | placement'],'Spine')
bind_rigid(objects['Pocket hand • palm'],'Hand.L')
for o in list(scene.objects):
    if o.parent != body: continue
    name = o.name
    code = o.users_collection[0].name[:2]
    if code in ['06','15'] and name != 'Pocket hand • palm':
        if name.startswith(('Hip ', 'Hem ', 'Side •', 'Skirt ', 'Pocket • brass','Continuous bound')):
            bind_rigid(o,'Hips')
        elif name.startswith(('Gusset pocket','Chest pocket','Pocket ', 'Rounded pocket','Running stitch','Pencil division','Pencil thread')):
            bind_rigid(o,'Spine')
        elif name.startswith('Pressed wool line') and (inv @ rest[name] @ Vector(o.bound_box[0])).x < -425:
            bind_rigid(o,'UpperArm.R')
        else:
            weights(o,torso)
    elif code == '14':
        weights(o,torso)
    elif name == 'Wool pullover': weights(o,torso)
    elif name == 'Gathered elbow': weights(o,elbow)
    elif name == 'Left shoulder': weights(o,raised)
    elif name == 'Relaxed sleeve': weights(o,relaxed)
    elif name.startswith(('Fine rib', 'Rib seam','Raised cuff')): bind_rigid(o,'Forearm.R')
    elif name.startswith(('Collar ', 'Slouched neckband','Knit detail | collar')): bind_rigid(o,'Chest')
for pb in body.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.lock_scale = (True,)*3
    pb.lock_location = (pb.name!='Root',)*3
    pb.bone.color.palette = 'THEME04' if pb.name.endswith('.R') else 'THEME03' if pb.name.endswith('.L') else 'THEME09'
body['rig_scope'] = 'Upper body FK • Hand.R glove • Hand.L inside apron • flexible apron and sleeves'
view.update()
report = max((max(abs(a-b) for row,old in zip(o.matrix_world,rest[o.name]) for a,b in zip(row,old)),o.name) for o in scene.objects)
print('REST MATRIX DRIFT',report)
assert report[0]<.00001
print('Weighted meshes',sum(1 for o in scene.objects if any(m.type=='ARMATURE' for m in o.modifiers)))
exec(compile((root/'hand.py').read_text(encoding='utf8'),str(root/'hand.py'),'exec'))
