"""Simplify the glove of the saved cel portrait, keeping the exact contact pose."""
import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
scene.name = 'HH 07 | Inspection'
bpy.context.preferences.filepaths.save_version = 0
fingers = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
enamel = bpy.data.materials['baked enamel • F59948']
ink = bpy.data.materials['Ink Edge']

def part(finger, name, number):
    suffix = f'.{number:03d}' if number else ''
    return bpy.data.objects[f'{finger} • {name}{suffix}']

def cover_tip(finger, pivot):
    # A smooth rounded return on the last segment replaces the concentric hardware.
    shell = part(finger, 'enamel', 2)
    radius = max(v.co.z for v in pivot.data.vertices) / .96
    bpy.ops.mesh.primitive_cube_add(size=2)
    cap = bpy.context.object
    cap.name = finger + ' • rounded fingertip housing'
    for collection in list(cap.users_collection):
        collection.objects.unlink(cap)
    shell.users_collection[0].objects.link(cap)
    cap.parent = shell.parent
    cap.rotation_euler = shell.rotation_euler
    axis = shell.rotation_euler.to_matrix().col[2]
    cap.location = pivot.location + axis * radius * .22
    for vertex in cap.data.vertices:
        vertex.co.x *= radius * .86
        vertex.co.y *= radius * .89
        vertex.co.z *= radius * .95
    cap.data.materials.append(enamel)
    cap.data.materials.append(ink)
    bevel = cap.modifiers.new('Enamel return','BEVEL')
    bevel.width = radius * .56
    bevel.segments = 5
    cap.modifiers.new('Panel normals','WEIGHTED_NORMAL')
    contour = cap.modifiers.new('Ink • contour','SOLIDIFY')
    contour.offset = -1
    contour.thickness = -1.15
    contour.use_flip_normals = True
    contour.use_rim = False
    contour.material_offset = 1

for finger in fingers:
    joints = [part(finger,'pin',i) for i in range(3)]
    retired = []
    for joint, pivot in enumerate(joints):
        ends = [part(finger,kind,2*joint+side)
                for kind in ('bush','axle') for side in range(2)]
        assert all(min(joints, key=lambda pin: (pin.location-end.location).length) == pivot
                   for end in ends)
        if joint == 1:
            for cap in ends:
                cap.scale.x = cap.scale.y = .74
            continue
        if joint == 2:
            cover_tip(finger, pivot)
        retired.extend([*ends,pivot])
    for ob in retired:
        bpy.data.objects.remove(ob,do_unlink=True)
    knuckle = part(finger,'MCP',0)
    knuckle.data.materials[0] = bpy.data.materials['copper • C77842']
    assert len([o for o in scene.objects if o.name.startswith(finger+' • pin')]) == 1

bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = part('Index','pin',1)
bpy.context.view_layer.objects.active.select_set(True)
scene.render.filepath = '//looks/Studio_'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_07_Studio.blend'),compress=True)
scene.render.resolution_percentage = 65
scene.eevee.taa_render_samples = 12
scene.render.filepath = str(root/'looks/02_Studio.png')
bpy.ops.render.render(write_still=True)
scene.camera = bpy.data.objects['03 | Glove']
scene.render.resolution_percentage = 100
scene.render.resolution_x = 820
scene.render.resolution_y = 920
scene.render.filepath = str(root/'looks/Glove.png')
bpy.ops.render.render(write_still=True)
