"""Build one self-contained 2D Kits document per poster from its flat artwork and posed render."""
import bpy, os, json, sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
kit=root.parents[1]/'08_Tools_And_MCP/Kits_Test/Beta_Check/repo'
sys.path.insert(0,str(kit))
from blender2dkits import core,fx,gradefx

key=os.environ['HH_POSTER_KEY']
home=root if int(key[:2])<=3 else root.parent/'Mechanical_12_Stella'
sheet=json.loads((home/'Art'/(key+'.json')).read_text(encoding='utf8'))
scene=core.new_scene('初音重工 • '+key,1,1,width=sheet['w'],height=sheet['h'])
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
bpy.context.preferences.filepaths.save_version=0
labels={'Ground':'Background graphic','Type':'Display lettering','Screen':'Cobalt screenprint',
        'Bench':'Foreground • workbench','07_Macro':'Housing detail','06_Product':'Helmet study',
        '08_Eyes':'Visor crop'}
for z,layer in enumerate(sheet['layers']):
    label=labels.get(layer['name'],'Workshop portrait')
    effects=None
    if layer['name']==key and key.startswith('04'):
        effects=[fx.lumetri(exposure=-.42,contrast=8,vibrance=-12,temperature=3)]
    if layer['name']==key and key.startswith('02'):
        effects=[fx.lumetri(contrast=9,vibrance=8,temperature=-5)]
    core.image_layer(label,path=str(home/layer['file']),rect=layer['rect'],fit=layer['fit'],z=z,effects=effects)
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath and not im.packed_file:im.pack()
with bpy.data.libraries.load(str(root.parent/'Mechanical_11_Textile/HH_11_Apron.blend'),link=False) as (src,dst):
    dst.texts=['CREDITS']
credits=bpy.data.texts['CREDITS']
credits.use_fake_user=True
credits.write('\nHH 12 / '+key+'\nOriginal camera and pose in Poses/'+key+'.blend\n')
if key.startswith('04'):
    credits.write('Observatory background: generated for this illustration.\n')
scene.frame_set(1)
scene.render.filepath='//Output/'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=0
        space.overlay.show_overlays=False
        space.shading.color_type='TEXTURE'
        space.shading.type='SOLID'
folder=home/'Posters'/key
folder.mkdir(exist_ok=True)
core.save(str(folder/(key+'.blend')))
core.render(scene,[1],str(folder/'Output'))
