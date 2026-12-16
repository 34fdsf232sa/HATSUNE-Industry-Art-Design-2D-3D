from pathlib import Path
import bpy
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'CharacterScale/Focus_Character.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
iris=bpy.data.materials['Lapwing | 2D Kits • gouache eyes']
shift=next(n for n in iris.node_tree.nodes if n.label.startswith('Gaze'))
print('gaze',shift.inputs[1].default_value[:])
sc.render.use_border=sc.render.use_crop_to_border=True
sc.render.border_min_x,sc.render.border_max_x=770/1440,1340/1440
sc.render.border_min_y,sc.render.border_max_y=1-1090/1800,1-640/1800
sc.eevee.taa_render_samples=7
for i,(x,y) in enumerate([(.185,.03),(.195,.06),(.202,.01),(.165,.07)]):
 shift.inputs[1].default_value=(x,y,0)
 sc.render.filepath=str(root/f'look{i}.png')
 bpy.ops.render.render(write_still=True)

