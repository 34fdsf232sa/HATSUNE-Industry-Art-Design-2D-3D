import bpy,math,json,os
from pathlib import Path
from mathutils import Matrix,Vector,Euler
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
V=Vector;T=Matrix.Translation
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'DimpleOnly/HH_13_Focus_RealScale.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;D=bpy.data.objects;view=bpy.context.view_layer
rig=D['HH | Finger controls'];glove=rig.parent;ball=next(o for o in rig.children if o.name.startswith('RoboMaster'))
big=204.32/155.7
diam=.0425*big
ball.name='RoboMaster | stylized prop'
D['Head pose']['Aim']=ball.name
for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
view.update()
body=D['Body rig']
body.data.bones['Hand.R'].inherit_scale='NONE'
arm=body.pose.bones['Forearm.R']
arm.scale.y=1.16
view.update()
def about(p,m):return T(p)@m@T(-p)
arm.matrix=about(arm.head.copy(),Matrix.Rotation(math.radians(2.7),4,'Y'))@arm.matrix
view.update()
before=rig.matrix_world.copy()
print('hand scale',tuple(before.to_scale()))
rest={o.name:before.inverted()@o.matrix_world for o in rig.children}
old={b.name:(b.head_local.copy(),b.tail_local.copy(),b.z_axis.copy()) for b in rig.data.bones}
def about(p,m):return T(p)@m@T(-p)
palm=about(V((-516,-166,-418)),Matrix.Diagonal((1,.966,.815,1)))
for o in glove.children:
 if o==rig or o.name.startswith(('Gauntlet','Wrist')):continue
 if o.name.startswith(('Socket','Slotted','Screw')) and int(o.name[-3:])<50:continue
 o.matrix_parent_inverse=palm@o.matrix_parent_inverse


for o in rig.children:
 if o.name.startswith(('Middle','Ring')) and o.parent_bone.endswith('03.R'):
  print(o.name,o.hide_render,tuple(rest[o.name].translation),tuple(rest[o.name]@(sum(map(V,o.bound_box),V())/8)),tuple(o.dimensions),[(m.name) for m in o.data.materials])
