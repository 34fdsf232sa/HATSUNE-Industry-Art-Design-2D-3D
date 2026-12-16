import bpy
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.render.filepath=str(base/'Posters/03_Focus_Ball_v2/_checks/grip3d.png')
sc.render.use_border=True
sc.render.border_min_x=.26
sc.render.border_max_x=.47
sc.render.border_min_y=.28
sc.render.border_max_y=.46
sc.render.use_crop_to_border=True
bpy.ops.render.render(write_still=True)
