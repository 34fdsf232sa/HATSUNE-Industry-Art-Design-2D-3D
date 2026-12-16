import bpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
dep=bpy.context.evaluated_depsgraph_get()
ball=sc.objects["PosterBall"]
center=ball.matrix_world.translation.copy()
def get(n,k=1):
 o=sc.objects[n].evaluated_get(dep)
 m=o.to_mesh()
 geo=BVHTree.FromPolygons([center+(o.matrix_world@v.co-center)/k for v in m.vertices],[tuple(p.vertices) for p in m.polygons if p.material_index==0])
 o.to_mesh_clear()
 return geo
b=get('PosterBall')
def fit(n):
 lo,hi=1.,1.08
 for i in range(14):
  mid=(lo+hi)/2
  if b.overlap(get(n,mid)):hi=mid
  else:lo=mid
 print(n,lo,hi)
 return lo
k=min(fit(n) for n in ('Index • contact','Thumb • contact'))
ball.scale*=k-.00002
bpy.context.view_layer.update()
b=get('PosterBall')
for n in ('Index • contact','Thumb • contact'):
 assert not b.overlap(get(n))
print('fit without intersections',k)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),compress=True)
