from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
folder=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder/'HH_13_Focus_RealScale.blend'),load_ui=False,use_scripts=False)
D=bpy.data.objects
ball=D['RoboMaster | official size • 42.5 mm']
assert abs(max(ball.dimensions)*bpy.context.scene.unit_settings.scale_length-.0425)<.000001
assert 'Held nut' not in D and ball.parent_bone=='Prop.R'
print('diameter (mm)',max(ball.dimensions)*1000)
def geo(o):
 obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 mesh=obj.to_mesh()
 tree=BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons if f.material_index==0])
 obj.to_mesh_clear()
 return tree
a=geo(ball)
for n in ['Index','Thumb']:
 b=geo(D[n+' • contact'])
 assert not a.overlap(b)
 x=ball.matrix_world.translation
 for _ in range(10):
  y=b.find_nearest(x)[0]
  x=a.find_nearest(y)[0]
 mw=ball.matrix_world.copy();tip=D[n+' • contact'].matrix_world.translation.copy()
 print(n,'gap upper bound mm',1000*min(b.find_nearest(ball.matrix_world@v.co)[-1] for v in ball.data.vertices if (mw@v.co-tip).length<.011))
for n in ['01','04','06','06B']:
 path=folder/'Posters'/('Focus_'+n+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 images=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
 assert len(images)==5 and all(i.packed_file for i in images)
 print(n,'all 5 layers packed')



