import bpy
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Tilt.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
from mathutils import Vector
for o in sc.objects:
 p=o.matrix_world @ (sum((Vector(v) for v in o.bound_box),Vector())/8)
 x,y,z=world_to_camera_view(sc,sc.camera,p)
 if abs(x*1440-518)<70 and abs((1-y)*1800-1134)<80 or 'thread' in o.name.lower():print(o.name, x*1440,(1-y)*1800, o.parent)
