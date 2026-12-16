import bpy, sys, os
from pathlib import Path
folder=Path(__file__).resolve().parent
base=folder.parents[2]/'Mechanical_12_Posters'
out=folder/'Final_6E'
sys.path.insert(0,str(base.parents[1]/'08_Tools_And_MCP/Kits_Test/Beta_Check/repo'))
from blender2dkits import core
n='6B'
key='Focus_0'+str(n)
scene=core.new_scene('初音重工 • '+key,1,1,width=1440,height=1800)
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
bpy.context.preferences.filepaths.save_version=0
for z,(file,label) in enumerate([('Paper','Paper and dot strip'),('Title_'+str(n),'初音重工 / '+{1:'DotGothic16',4:'Train One',6:'Squared lettering','6B':'Right-angle lettering'}[n]),('Portrait','Portrait / clean glove'),('Eyes','Gaze / iris tones'),('Ball','Sphere / paper and outline'),('Dots','Halftone / graduated dots'),('Print','RoboMaster / lettering'),('Marks','Registration and side type')]):
 core.image_layer(label,path=str(out/'layers'/(file+'.png')),rect=[0,0,1440,1800],fit='fill',z=z)
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file:im.pack()
with bpy.data.libraries.load(str(base.parent/'Mechanical_11_Textile/HH_11_Apron.blend'),link=False) as (src,dst):
 dst.texts=['CREDITS']
credits=bpy.data.texts['CREDITS']
credits.use_fake_user=True
credits.write('\nFocus / '+key+' | poster character scale. RoboMaster mark from official announcement 713.\n')
scene.frame_set(1)
scene.render.filepath='//Output/'+key+'/'
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active
  s.region_3d.view_perspective='CAMERA'
  s.region_3d.view_camera_zoom=0
  s.overlay.show_overlays=False
  s.shading.color_type='TEXTURE'
  s.shading.type='SOLID'
core.save(str(out/(key+'.blend')))
core.render(scene,[1],str(out/'Output'/key))




