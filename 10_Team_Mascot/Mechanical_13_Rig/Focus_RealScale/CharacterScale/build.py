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
center=V((-405,-109,-267))
axis=V((-.19,.36,.914)).normalized()
axisrot=V((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()
def chain(f,gap):
 a=palm@old[f+'.01.R'][0]
 if f not in ('Index','Thumb'):
  return [a]+[a+old[f+'.0%d.R'%i][1]-old[f+'.01.R'][0] for i in (1,2,3)]
 ix=f=='Index'
 l,m,n=(78,52,38) if ix else (70,50,42)
 tip=center+(1 if ix else -1)*axis*(diam*1000+gap)
 last=V((.93,.30,-.26) if ix else (-.09,-.18,.996)).normalized()
 distal=tip-n*last
 u=distal-a;length=u.length;u.normalize()
 cross=V((-u.z,0,u.x)).normalized()*(1 if ix else -1)
 x=(length**2+l*l-m*m)/(2*length)
 assert abs(x)<l,(f,length,x)
 pin=a+x*u+math.sqrt(l*l-x*x)*cross
 return [a,pin,distal,tip]
def geo(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if p.material_index==0])
 finally:ev.to_mesh_clear()
def pos(o):return o.matrix_world.translation
world=before@center
q=(pos(sc.camera)-world).to_track_quat('Z','Y')@Euler((math.pi/2,0,0)).to_quaternion().inverted()@Euler(tuple(map(math.radians,[5,0,-16]))).to_quaternion()
scale=ball.matrix_world.to_scale()*big
ball.matrix_world=Matrix.LocRotScale(world,q,scale)
view.update()
sphere=geo(ball)
gaps={}
for f in ['Thumb','Index']:
 o=D[f+' • contact']
 lo,hi=8.,20.
 for _ in range(13):
  g=(lo+hi)/2
  o.matrix_world=before@T(chain(f,g)[3])@axisrot
  view.update()
  if sphere.overlap(geo(o)):lo=g
  else:hi=g
 gaps[f]=hi+.01
print('offsets',gaps)
chains={f:chain(f,gaps.get(f,0)) for f in ['Index','Middle','Ring','Little','Thumb']}
targets={};rotations={}
for f,pts in chains.items():
 for i,(a,b) in enumerate(zip(pts,pts[1:])):
  name=f+'.0%d.R'%(i+1)
  start,end,z=old[name]
  rot=(end-start).rotation_difference(b-a).to_matrix().to_4x4()
  rotations[name]=rot
  ratio=(b-a).length/(end-start).length
  for o in rig.children:
   if o.parent_bone!=name:continue
   m=rest[o.name]
   if o.name.endswith('contact'):target=T(b)@axisrot
   else:
    along=Matrix.Identity(4)
    if any(k in o.name for k in ['flexure','enamel','lame','slant guard','Stitch']):
     along=Matrix.Scale(ratio,4,(end-start).normalized())
    target=T(a)@rot@along@T(-start)@m
   if o.name in ('Index • enamel.002','Index • lame.002','Stitch • Index seam.002'):target=T(axis*4.7-(b-a).normalized()*1.7)@target
   targets[o.name]=target
bpy.ops.object.select_all(action='DESELECT');view.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for f,pts in chains.items():
 for i,(a,b) in enumerate(zip(pts,pts[1:])):
  name=f+'.0%d.R'%(i+1)
  eb=rig.data.edit_bones[name];eb.head=a;eb.tail=b
  eb.align_roll(rotations[name].to_3x3()@old[name][2])
prop=rig.data.edit_bones['Prop.R'];prop.head=center;prop.tail=center+V((0,0,32))
bpy.ops.object.mode_set(mode='OBJECT');view.update()
for o in rig.children:
 pb=rig.pose.bones[o.parent_bone]
 parent=pb.matrix@T((0,pb.length,0))
 m=targets[o.name] if o!=ball else before.inverted()@Matrix.LocRotScale(world,q,scale)
 o.matrix_parent_inverse=parent.inverted()@m@o.matrix_basis.inverted()
view.update()
print('diameter',tuple(ball.dimensions),'center',pos(ball))
print('lengths',[(f,sum((a-b).length for a,b in zip(pts,pts[1:]))*.5) for f,pts in chains.items()])
sphere=geo(ball)
for o in rig.children:
 if o==ball or o.hide_render:continue
 corners=[o.matrix_world@V(v) for v in o.bound_box]
 if any(min(c[k] for c in corners)>world[k]+.031 or max(c[k] for c in corners)<world[k]-.031 for k in range(3)):continue
 hits=sphere.overlap(geo(o))
 if hits:print('COLLISION',o.name,len(hits))
def px(v):
 p=world_to_camera_view(sc,sc.camera,v);return V((1440*p.x,1800*(1-p.y)))
u=sc.camera.matrix_world.to_quaternion()@V((diam/2,0,0))
info=dict(center=list(px(world)),diameter=(px(world+u)-px(world-u)).length,art_scale=big)
print(info)
(root/'projection.json').write_text(json.dumps(info))
sc.name='Focus | Character scale'
sc.render.filepath='//Focus.png'
bpy.context.preferences.filepaths.save_version=0
rig['Rest pose']='Character Scale / relaxed pinch'
sc.eevee.taa_render_samples=40
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Focus_Character.blend'),compress=True)
sc.render.filepath=str(root/'Focus.png')
bpy.ops.render.render(write_still=True)




ball.hide_render=True
sc.render.filepath=str(root/'CleanPose.png')
bpy.ops.render.render(write_still=True)

ball.hide_render=False
m=bpy.data.materials.new('Occlusion mask')
m.use_nodes=True
nt=m.node_tree
e=nt.nodes.new('ShaderNodeEmission')
e.inputs[0].default_value=(1,0,1,1)
nt.links.new(e.outputs[0],nt.nodes.get('Material Output').inputs[0])
for slot in ball.material_slots:slot.material=m
sc.render.filepath=str(root/'Mask.png')
sc.eevee.taa_render_samples=16
bpy.ops.render.render(write_still=True)

