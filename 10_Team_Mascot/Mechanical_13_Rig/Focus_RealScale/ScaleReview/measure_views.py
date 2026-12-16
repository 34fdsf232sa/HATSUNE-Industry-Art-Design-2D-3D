from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'DimpleOnly/HH_13_Focus_RealScale.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
D=bpy.data.objects;h=D['HH | Finger controls'];body=D['Body rig'];ball=D['RoboMaster | official size • 42.5 mm']
dg=bpy.context.evaluated_depsgraph_get()
def mesh(o):
 ev=o.evaluated_get(dg)
 m=ev.to_mesh()
 p=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',p)
 ev.to_mesh_clear()
 a=np.array(ev.matrix_world);return p.reshape(-1,3)@a[:3,:3].T+a[:3,3]
def loc(o):return o.matrix_world.translation
def point(f,i):return h.matrix_world@h.pose.bones[f+'.0'+str(i)+'.R'].head
def coords(q):return np.round(np.array(q)*1000,2)
def span(o,ax):return np.ptp(mesh(D[o])@np.array(ax))*1000
def depth(pt):return -(sc.camera.matrix_world.inverted()@pt).z
print('units',sc.unit_settings.scale_length,'ball',coords(ball.dimensions),'depth',depth(loc(ball)))
for f in ('Index','Middle','Ring','Little','Thumb'):
 lengths=[(h.matrix_world@h.pose.bones[f+'.0'+str(i)+'.R'].tail-point(f,i)).length for i in range(1,4)]
 print(f,coords(point(f,1)),coords(lengths),sum(lengths)*1000,'wrist to mcp',(loc(D['Wrist • pronation'])-point(f,1)).length*1000)
print('wrist',coords(loc(D['Wrist • pronation'])))
for name in ['UpperArm.R','UpperArm.L','Hand.R','Forearm.R','Forearm.L','Head']:
 b=body.pose.bones[name];print(name,coords(body.matrix_world@b.head),coords(body.matrix_world@b.tail))
l=body.matrix_world@body.pose.bones['UpperArm.L'].head
r=body.matrix_world@body.pose.bones['UpperArm.R'].head
print('shoulder',(l-r).length*1000)
head=D['Head pose'].matrix_world.to_quaternion()
axes=[head@Vector(a) for a in [(1,0,0),(0,1,0),(0,0,1)]]
for name in ['Lapwing | Face','Index • contact','Palm core','Index • MCP','Little • MCP']:
 o=D[name];p=mesh(o)
 print(name,'local',np.round(np.ptp(p@np.array(axes).T,axis=0)*1000,2),'depth',depth(Vector(p.mean(axis=0))))
across=(point('Index',1)-point('Little',1)).normalized()
print('MCP span', (point('Index',1)-point('Little',1)).length*1000)
for n in ['Index • MCP','Little • MCP','Index • knuckle guard','Little • knuckle guard','Palm core','Dorsal shell','Index • contact']:
 pts=mesh(D[n])@np.array(across)*1000;print(n,'across',pts.min(),pts.max(),np.ptp(pts))
print('MCP outside',1000*(max(mesh(D['Index • MCP'])@np.array(across))-min(mesh(D['Little • MCP'])@np.array(across))))
print('perspective diameter',sc.camera.data.lens*1800/sc.camera.data.sensor_height*.0425/depth(loc(ball)))

import json
cam=sc.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=.72
sc.render.resolution_x=1400
sc.render.resolution_y=1600
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.eevee.taa_render_samples=20
def frame(n,center,rot):
 cam.rotation_euler=rot.to_euler()
 cam.location=Vector(center)+rot@Vector((0,0,2))
 bpy.context.view_layer.update()
 sc.render.filepath=str(root/(n+'.png'))
 bpy.ops.render.render(write_still=True)
rot=cam.matrix_world.to_quaternion()
frame('Ortho',(-.080,-.095,-.098),rot)
frame('Front',(-.072,-.095,-.098),Vector((0,1,0)).to_track_quat('-Z','Y'))
sc.render.resolution_x=1200
sc.render.resolution_y=960
cam.data.ortho_scale=.300
frame('Hand',(-.192,-.168,-.166),rot)
def uv(p):
 v=world_to_camera_view(sc,cam,p);return [round(v.x*1200),round((1-v.y)*960)]
data={f:[uv(point(f,i)) for i in range(1,4)]+[uv(h.matrix_world@h.pose.bones[f+'.03.R'].tail)] for f in ('Index','Middle','Thumb')}
data['ball']=uv(loc(ball));data['wrist']=uv(loc(D['Wrist • pronation']))
(root/'points.json').write_text(json.dumps(data))
