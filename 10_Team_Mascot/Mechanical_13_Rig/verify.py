import sys, bpy
from pathlib import Path
from math import radians
from mathutils import Vector
root=Path(__file__).resolve().parent
scene=bpy.context.scene
objects=bpy.data.objects
view=bpy.context.view_layer
mode=sys.argv[-1]
if mode != 'Source':
    body=objects['Body rig']
    fingers=objects['HH | Finger controls']
    assert objects['Wrist • pronation'].parent_bone == 'Hand.R'
    assert objects['Pocket hand • palm'].parent_bone == 'Hand.L'
    assert objects['Drawing | placement'].parent_bone == 'Spine'
    assert len(body.pose.bones)==14 and len(fingers.pose.bones)==16
    for o in scene.objects:
        if any(m.type=='ARMATURE' for m in o.modifiers):
            assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices),o.name
    print('Weights normalized')
    if mode=='Motion':
        pad_names=['Thumb • contact','Index • contact']
        def pad_distance():
            return (objects[pad_names[0]].matrix_world.translation-objects[pad_names[1]].matrix_world.translation).length
        start=pad_distance()
        initial={o.name:o.matrix_world.copy() for o in scene.objects}
        for control,angles in [('Chest',(0,5,0)),('Head',(-4,-8,-6)),('Forearm.R',(-3,2,15)),('Hand.R',(4,8,2)),('Hand.L',(0,-3,0))]:
            body.pose.bones[control].rotation_euler=tuple(map(radians,angles))
        for digit in ('Middle','Ring','Little'):
            fingers.pose.bones[digit+'.02.R'].rotation_euler.z=radians(-16)
        view.update()
        print('Grip separation tolerance',abs(pad_distance()-start))
        assert abs(pad_distance()-start)<.000001
        for name in ['Head pose','Helmet seat','Index • contact','Raised cuff','Pocket hand • palm']:
            movement=(objects[name].matrix_world.translation-initial[name].translation).length
            print(name,movement)
            assert movement > .0001
scene.camera=objects['01_Front']
cam=scene.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=1.21
cam.location=(-.055,-2.4,-.314)
cam.rotation_euler=(Vector((-.055,0,-.314))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=800
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=10
scene.render.filepath=str(root/'Preview'/(mode+'.png'))
scene.render.film_transparent=True
bpy.ops.render.render(write_still=True)

