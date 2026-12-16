"""Editable cutout and backdrop for the flat-ink design."""
from pathlib import Path
import sys
import bpy
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parents[1]/'08_Tools_And_MCP/Kits_Test/Beta_Check/repo'))
from blender2dkits import core
scene=core.new_scene('HH 06 | Flat ink',1,2,width=1200,height=1500)
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
paper=core.color_layer('Ivory',(0,0,1200,1500),'#FFFCF5',z=0)
core.key_opacity(paper,1,1)
core.key_opacity(paper,0,2)
core.image_layer('Flat ink | Character',path=str(root/'Final/HH_06_FlatInk.png'),rect=(39,49,1122,1402),z=1)
scene.timeline_markers.new('象牙白背景',frame=1)
scene.timeline_markers.new('透明背景',frame=2)
scene.frame_set(1)
scene.render.filepath='//Final/FlatInk/'
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath and not im.packed_file: im.pack()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='TEXTURE'
with bpy.data.libraries.load(str(root/'HH_06_Studio.blend'),link=False) as (src,dst):
    dst.texts=['CREDITS']
bpy.data.texts['CREDITS'].use_fake_user=True
bpy.data.texts['CREDITS'].write('\nFlat digital redraw based on the HH model and supplied illustration.\n')
core.save(str(root/'HH_06_FlatInk_2DKits.blend'))
core.render(scene,[1,2],str(root/'Final/FlatInk'))
