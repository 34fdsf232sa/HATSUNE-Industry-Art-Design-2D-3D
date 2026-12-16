import bpy
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Tilt.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
for o in sc.objects:
 if 'nut' in o.name.lower() or 'contact' in o.name.lower():
  x,y,z=world_to_camera_view(sc,sc.camera,o.matrix_world.translation)
  print(o.name,tuple(o.dimensions),tuple(o.matrix_world.translation),x*1440,(1-y)*1800,z,o.parent,flush=True)
print(sc.render.engine,sc.render.resolution_percentage)
for name in ['Held nut']+[f'Rim.{i:03}' for i in range(5,11)]:bpy.data.objects[name].hide_render=True
sc.render.filepath=str(base/'Posters/03_Focus_Ball_v2/layers/pose_clean.png')
sc.render.use_border=True
sc.render.border_min_x=.26
sc.render.border_max_x=.47
sc.render.border_min_y=.28
sc.render.border_max_y=.46
sc.render.use_crop_to_border=False
bpy.ops.render.render(write_still=True)

