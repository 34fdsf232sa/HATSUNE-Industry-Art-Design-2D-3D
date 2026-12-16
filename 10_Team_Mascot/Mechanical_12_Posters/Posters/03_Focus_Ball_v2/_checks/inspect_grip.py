import bpy
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Tilt.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
for obj in sc.objects:
 if obj.parent and 'Glove' in obj.parent.name:print(obj.name)
