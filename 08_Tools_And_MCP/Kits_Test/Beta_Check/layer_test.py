from pathlib import Path
import sys, bpy
from math import pi
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'repo'))
from blender2dkits import core,layer3d
import blender2dkits
assert Path(blender2dkits.__file__).resolve().parent==here/'repo/blender2dkits'
source=here.parents[2]/'10_Team_Mascot/Mechanical_02/HH_Assembly.blend'
scene=core.new_scene('Kit 3D test',1,2,800,640)
core.color_layer('Paper',(0,0,800,640),'#fffaf2',z=0)
def helmet(ctx):
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.collections=[name for name in src.collections if name.startswith(('01 ','02 '))]
    assert len(dst.collections)==2
    root=ctx.add('Alignment')
    for group in dst.collections:
        ctx.scene.collection.children.link(group)
        for obj in group.objects:
            if not obj.parent:obj.parent=root
    root.rotation_euler=(-pi/2,0,0)
    root.scale=(13,13,13)
    root.location=(0,-.96,0)
layer=layer3d.scene_layer('Actual helmet',(0,0,800,640),helmet,frames=[1,2],engine='EEVEE',samples=8,cache_dir=str(here/'bake'),cache_token='kit-check-v2',camera={'position':{'1':[400,320,1300],'2':[1120,176,1080]},'target':[400,320,0],'lens':56},z=1)
print('BETA LAYER3D',layer.bake,flush=True)
core.line_layer('2D control',(32,602),(160,602),6,'#E55F38',z=3)
core.save(str(here/'layer_test.blend'))
core.render(scene,[1,2],str(here/'composite'))

