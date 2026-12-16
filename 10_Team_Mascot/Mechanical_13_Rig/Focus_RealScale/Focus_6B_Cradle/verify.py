from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'Focus_6B.blend'),load_ui=False,use_scripts=False)
rig=bpy.data.objects['HH | Finger controls']
ball=next(o for o in rig.children if o.name.startswith('RoboMaster'))
print('model',ball.name,max(ball.dimensions)*1000)
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if p.material_index==0])
 finally:ev.to_mesh_clear()
a=tree(ball)
for ob in rig.children:
 if ob==ball or ob.hide_render:continue
 b=tree(ob)
 assert not a.overlap(b),ob.name
 if ob.name in ('Index • contact','Middle • grip','Thumb • contact'):
  c=ob.matrix_world.translation.copy()
  m=ball.matrix_world.copy()
  near=min(b.find_nearest(m@v.co)[3] for v in ball.data.vertices if (m@v.co-c).length<.014)
  print(ob.name,'clearance',near*1000)
  assert near<.0001
bpy.ops.wm.open_mainfile(filepath=str(root/'Posters/Focus_06B.blend'),load_ui=False,use_scripts=False)
ims=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
print('packed',[(i.name,bool(i.packed_file)) for i in ims])
assert len(ims)==6 and all(i.packed_file for i in ims)
