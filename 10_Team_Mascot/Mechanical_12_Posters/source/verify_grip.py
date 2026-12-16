import bpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Poses/03_Focus_Ball_v2.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
dep=bpy.context.evaluated_depsgraph_get()
def get(n):
 o=sc.objects[n].evaluated_get(dep)
 m=o.to_mesh()
 geo=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons if p.material_index==0])
 o.to_mesh_clear()
 return geo
b=get('PosterBall')
for n in ('Index • contact','Thumb • contact'):
 pad=get(n)
 center=sc.objects['PosterBall'].matrix_world.translation
 print(n,len(b.overlap(pad)),pad.find_nearest(center)[-1],(pad.find_nearest(center)[-1]-.01345))
