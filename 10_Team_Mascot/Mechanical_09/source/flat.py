"""A real 3D subscene is rendered first, then composited in 2D Kits."""
from pathlib import Path
import bpy, hashlib, sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT.parents[1]/'08_Tools_And_MCP/Kits_Test/Beta_Check/repo'
sys.path.insert(0,str(KIT))
from blender2dkits import core,layer3d
source=ROOT/'HH_09_Studio.blend'
W,H=1700,2040
scene=core.new_scene('初音重工 · Workshop / 2D Kits',1,2,width=W,height=H)
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.timeline_markers.new('紙面',frame=1)
scene.timeline_markers.new('透明',frame=2)


def assembly(ctx):
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.collections=list(src.collections)
        dst.objects=['01 | Inspection']
    for group in dst.collections:
        ctx.scene.collection.children.link(group)
    ctx.scene.collection.objects.link(dst.objects[0])
    ctx.scene.camera=dst.objects[0]
    ctx.scene.world=bpy.data.worlds.new('Cel ambient')
    ctx.scene.world.use_nodes=True
    ctx.scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(1,.979,.94,1)
    ctx.scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.012
    assert len(ctx.scene.objects)>600
    print('Real mesh count',sum(x.type=='MESH' for x in ctx.scene.objects),flush=True)


with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    dst.texts=['CREDITS']
bpy.data.texts['CREDITS'].use_fake_user=True
paper=core.color_layer('Warm stock',(0,0,W,H),'#FFFBF4',z=0)
core.key_opacity(paper,1,1)
core.key_opacity(paper,0,2)
plate=layer3d.scene_layer('Workshop • ink and enamel',(0,0,W,H),assembly,frames=[1,2],
    engine='EEVEE',samples=36,cache_dir=str(ROOT/'bake'),cache_token=hashlib.sha256(source.read_bytes()).hexdigest(),z=1)
print('3D render',plate.bake,flush=True)
# The graphite grain is its own procedural texture, independent of the model.
rng=np.random.default_rng(2307)
dust=np.clip(rng.normal(245,14,(H,W)),28,255).astype(np.uint8)
grain=core.image_layer('Paper tooth',array=dust,rect=(0,0,W,H),z=2,opacity=.032,blend='multiply')
core.key_opacity(grain,.032,1)
core.key_opacity(grain,0,2)
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath and not im.packed_file:
        im.pack()
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//Final/'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='TEXTURE'
core.save(str(ROOT/'HH_09_Studio_2DKits.blend'))
core.render(scene,[1,2],str(ROOT/'Final'))





