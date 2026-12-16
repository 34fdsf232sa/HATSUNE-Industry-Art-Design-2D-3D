from pathlib import Path
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path(__file__).resolve().parent
out=root/'Halftone'
bpy.ops.wm.open_mainfile(filepath=str(out/'Focus_06B.blend'),load_ui=False,use_scripts=False)
imgs=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
assert len(imgs)==8 and all(i.packed_file for i in imgs)
bpy.ops.wm.open_mainfile(filepath=str(root/'Focus_6B.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
rig=bpy.data.objects['HH | Finger controls']
ball=next(o for o in rig.children if o.name.startswith('RoboMaster'))
d=max(ball.dimensions)
mesh=ball.data
v=np.empty(len(mesh.vertices)*3,dtype=np.float32)
mesh.vertices.foreach_get('co',v)
v=v.reshape(-1,3)
v/=np.linalg.norm(v,axis=1)[:,None]
mesh.vertices.foreach_set('co',v.ravel())
mesh.update()
bpy.context.view_layer.update()
ball.scale*=d/max(ball.dimensions)
mat=ball.active_material
tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
tex.image=bpy.data.images.load(str(out/'Halftone_print.png'))
tex.image.pack()
bpy.context.view_layer.update()
print('diameter before/after',d,max(ball.dimensions),flush=True)
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if p.material_index==0])
 finally:ev.to_mesh_clear()
s=tree(ball)
for ob in rig.children:
 if ob==ball or ob.hide_render:continue
 if s.overlap(tree(ob)):
  assert ob.name in ['Index • contact','Middle • grip','Thumb • contact'],ob.name
  old=ob.matrix_world.copy()
  u=(old.translation-ball.matrix_world.translation).normalized()
  low,high=0,.0005
  for i in range(13):
   gap=(low+high)/2
   m=old.copy();m.translation+=gap*u
   ob.matrix_world=m
   bpy.context.view_layer.update()
   if s.overlap(tree(ob)):low=gap
   else:high=gap
  m=old.copy();m.translation+=(high+.000002)*u
  ob.matrix_world=m
  bpy.context.view_layer.update()
  print('seat',ob.name,high*1000)
  assert not s.overlap(tree(ob))
sc.render.filepath='//Color.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Color_6B.blend'),compress=True)
sc.render.filepath=str(out/'Color.png')
bpy.ops.render.render(write_still=True)
