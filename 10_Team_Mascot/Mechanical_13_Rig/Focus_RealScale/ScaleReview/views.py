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
