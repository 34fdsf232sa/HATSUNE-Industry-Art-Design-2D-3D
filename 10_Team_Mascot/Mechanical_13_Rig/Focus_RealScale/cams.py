from pathlib import Path
import bpy
f=Path(__file__).resolve().parent
for p in [f/'HH_13_Focus_RealScale.blend',f.parents[1]/'Mechanical_12_Posters/Poses/03_Focus_Tilt.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
 o=sc.camera
 print(p,tuple(o.location),o.data.lens,o.data.shift_y,o.data.sensor_fit,o.data.sensor_height,tuple(o.rotation_euler),sc.render.resolution_x,sc.render.resolution_y)
