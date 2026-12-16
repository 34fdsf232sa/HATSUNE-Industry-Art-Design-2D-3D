from pathlib import Path
import bpy,numpy as np,json
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
folder=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder.parent/'HH_13_PreRig.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.camera.data.lens=82.51776885986328
view=bpy.context.view_layer
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
D=bpy.data.objects
rig=D['HH | Finger controls']
bpy.ops.object.select_all(action='DESELECT')
for o in list(rig.children):
 if o.parent_bone=='Prop.R':bpy.data.objects.remove(o,do_unlink=True)
view.update()
with bpy.data.libraries.load(str(folder.parents[1]/'Mechanical_12_Posters/Poses/03_Focus_Ball_v2.blend'),link=False) as (src,dst):
 dst.objects=['PosterBall']
ball=dst.objects[0]
sc.collection.objects.link(ball)
ball.name='RoboMaster | official size • 42.5 mm'
A,B=[D[f+' • contact'] for f in ('Index','Thumb')]
def pos(o):return o.matrix_world.translation.copy()
center=(pos(A)+pos(B))*.5
axis=(pos(A)-pos(B)).normalized()
ball.parent=rig
ball.parent_type='BONE'
ball.parent_bone='Prop.R'
ball.matrix_parent_inverse=Matrix.Identity(4)
view.update()
# The original prop faces the poster camera. Match the orientation of the existing studio print.
from mathutils import Euler
q=(pos(sc.camera)-center).to_track_quat('Z','Y')@Euler((np.pi/2,0,0)).to_quaternion().inverted()@Euler(tuple(np.radians([5.,0.,-16.]))).to_quaternion()
diam=.0425/sc.unit_settings.scale_length
size=max(max(v.co[k] for v in ball.data.vertices)-min(v.co[k] for v in ball.data.vertices) for k in range(3))
ball.matrix_world=Matrix.LocRotScale(center,q,Vector((diam/size,)*3))
view.update()
print('size',tuple(ball.dimensions),'error', (pos(ball)-center).length)
D['Head pose']['Aim']=ball.name
def geo(o,outer=False):
 dep=bpy.context.evaluated_depsgraph_get()
 obj=o.evaluated_get(dep)
 m=obj.to_mesh()
 try:
  return BVHTree.FromPolygons([obj.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons if not outer or f.material_index==0])
 finally:obj.to_mesh_clear()
sphere=geo(ball)
def solve(pad,sign):
 name=pad.name.split()[0]
 parts=[rig.pose.bones[f'{name}.0{i}.R'] for i in range(1,4)]
 x0=pos(pad)
 def apply(t):
  for p,a in zip(parts,t):p.rotation_euler.z=float(a)
  parts[0].rotation_euler.x=float(t[3])
  view.update()
  return pos(pad)
 def fit(delta):
  target=np.array(x0+sign*delta*axis)
  t=np.zeros(4)
  for _ in range(5):
   x=np.array(apply(t))
   if np.linalg.norm(target-x)<.000001:break
   j=np.column_stack([(np.array(apply(t+e*.001))-x)*1000 for e in np.eye(4)])
   t+=j.T@np.linalg.solve(j@j.T+np.eye(3)*1e-6,target-x)
  apply(t)
  return t
 lo,hi=.003,.012
 for _ in range(12):
  mid=(lo+hi)/2
  fit(mid)
  if sphere.overlap(geo(pad,True)):lo=mid
  else:hi=mid
 angles=fit(hi+.000003)
 print(name,'angles',np.degrees(angles),'pad moves mm',hi*1000,'overlap',len(sphere.overlap(geo(pad,True))))
solve(A,1);solve(B,-1)
for o in rig.children:
 if o==ball or o.type not in ('MESH','CURVE') or o.hide_render:continue
 corners=[o.matrix_world@Vector(v) for v in o.bound_box]
 if any(min(c[k] for c in corners)>center[k]+.023 or max(c[k] for c in corners)<center[k]-.023 for k in range(3)):continue
 hits=sphere.overlap(geo(o,True))
 if hits:print('COLLISION',o.name,len(hits))
def project(pt):
 p=world_to_camera_view(sc,sc.camera,pt)
 return np.array([p.x*1440,(1-p.y)*1800])
u=sc.camera.matrix_world.to_quaternion()@Vector((1,0,0))
info=dict(center=project(center).tolist(),diameter=float(np.linalg.norm(project(center+u*diam/2)-project(center-u*diam/2))),mm=1000*max(ball.dimensions))
print(info,flush=True)
(folder/'projection.json').write_text(json.dumps(info))
sc.name='Focus • Pinch | 1:1'
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1440,1800,100
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
sc.eevee.taa_render_samples=36
sc.render.filepath='//Focus.png'
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file and im.users:im.pack()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active
  s.overlay.show_overlays=False
  s.region_3d.view_perspective='CAMERA'
  s.region_3d.view_camera_zoom=0
  s.shading.color_type='MATERIAL'
  s.shading.type='SOLID'
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'HH_13_Focus_RealScale.blend'),compress=True)
sc.render.filepath=str(folder/'Focus.png')
bpy.ops.render.render(write_still=True)
ball.hide_render=True
sc.render.filepath=str(folder/'CleanPose.png')
bpy.ops.render.render(write_still=True)

ball.hide_render=False
m=bpy.data.materials.new('Occlusion mask')
m.use_nodes=True
nt=m.node_tree
e=nt.nodes.new('ShaderNodeEmission')
e.inputs[0].default_value=(1,0,1,1)
nt.links.new(e.outputs[0],nt.nodes.get('Material Output').inputs[0])
for slot in ball.material_slots:slot.material=m
sc.render.filepath=str(folder/'Mask.png')
sc.eevee.taa_render_samples=16
bpy.ops.render.render(write_still=True)
