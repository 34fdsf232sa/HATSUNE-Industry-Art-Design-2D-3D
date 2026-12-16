"""Render the three check views from RM_42mm_Ball.blend (Blender 5.3, headless).
Run: blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P render_previews.py
"""
import bpy, os
BASE = r"E:\RoboMaster-GoodSmilingRacing-image\11_RM_42mm_Ball"
bpy.ops.wm.open_mainfile(filepath=BASE + r"\RM_42mm_Ball.blend")
sc = bpy.context.scene
for cam, name in (("Cam_Hero", "01_hero_logo.png"),
                  ("Cam_ThreeQuarter", "02_three_quarter_dimples_hole.png"),
                  ("Cam_Closeup", "03_closeup_print.png")):
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(BASE, "Preview", name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
