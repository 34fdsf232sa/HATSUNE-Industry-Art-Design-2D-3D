import bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'DimpleOnly/HH_13_Focus_RealScale.blend'),load_ui=False,use_scripts=False)
D=bpy.data.objects
h=D['HH | Finger controls']
inv=h.matrix_world.inverted()
for b in h.data.bones:print(b.name,*[tuple(round(x,2) for x in p) for p in (b.head_local,b.tail_local)])
for o in h.children:
 if o.parent_bone.startswith(('Index','Thumb')):
  p=inv@o.matrix_world@(sum(map(Vector,o.bound_box),Vector())/8)
  print(o.name,o.type,o.parent_bone,tuple(round(x,1) for x in p))
for o in D['Glove • local space'].children:print('PALM',o.name,o.type)
print('wrist',inv@D['Wrist • pronation'].matrix_world.translation)
