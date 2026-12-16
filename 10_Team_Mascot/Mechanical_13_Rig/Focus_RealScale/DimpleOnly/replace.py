from pathlib import Path
import bpy,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
f=Path(__file__).resolve().parent
bpy.context.preferences.filepaths.save_version=0
src=f/'Studio/ball.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1
s.unit_settings.length_unit='MILLIMETERS'
ob=bpy.data.objects['PosterBall']
scale=.0425/max(ob.dimensions)
for item in s.objects:
 item.location*=scale
 if item.type=='CAMERA':
  item.data.ortho_scale*=scale
  item.data.clip_start=.0001
ob.scale*=scale
bpy.context.view_layer.update()
print('STUDIO mm',max(ob.dimensions)*1000)
assert abs(max(ob.dimensions)-.0425)<1e-6
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True)
bpy.context.view_layer.objects.active=ob
s.render.filepath='//ball.png'
bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
bpy.ops.export_scene.gltf(filepath=str(f/'Studio/ball.glb'),export_format='GLB',use_selection=True,export_yup=True)
bpy.ops.wm.open_mainfile(filepath=str(f.parent/'HH_13_Focus_RealScale.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
o=bpy.data.objects['RoboMaster | official size • 42.5 mm']
with bpy.data.libraries.load(str(src),link=False) as (a,b):
 b.meshes=['PosterBall_mesh']
o.data=b.meshes[0]
bpy.context.view_layer.update()
o.scale*=.0425/max(o.dimensions)
bpy.context.view_layer.update()
center=o.matrix_world.translation
u=s.camera.matrix_world.to_quaternion()@Vector((1,0,0))
def pos(p):return world_to_camera_view(s,s.camera,p)
info=dict(mm=max(o.dimensions)*1000,center=[pos(center).x*1440,(1-pos(center).y)*1800],diameter=1440*(pos(center+u*.02125).x-pos(center-u*.02125).x))
print('POSE',info)
assert abs(info['mm']-42.5)<.001 and abs(info['diameter']-177.06)<.1
(f/'projection.json').write_text(json.dumps(info))
s.render.filepath='//Focus.png'
bpy.ops.wm.save_as_mainfile(filepath=str(f/'HH_13_Focus_RealScale.blend'),compress=True)
s.render.filepath=str(f/'Focus.png')
bpy.ops.render.render(write_still=True)
