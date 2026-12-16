"""Same posed assembly, five orthographic cameras. Positive X is on the character's left."""
from pathlib import Path
from math import radians, sin, cos
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
hero=scene.camera
rig=bpy.data.collections.new('13 • Turnaround cameras')
scene.collection.children.link(rig)
views=[('01_Front',0),('02_Right',-90),('03_Left',90),('04_Right45',-45),('05_Left45',45)]
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
points=[]
for ob in scene.objects:
    if ob.hide_render or ob.type not in {'MESH','CURVE'}:
        continue
    item=ob.evaluated_get(deps)
    points.extend(item.matrix_world @ Vector(q) for q in item.bound_box)
bottom=min(p.z for p in points)
top=max(p.z for p in points)
center_z=(top+bottom)/2
cams=[]
width=0
for name,degrees in views:
    a=radians(degrees)
    horizontal=Vector((cos(a),sin(a),0))
    axis=Vector((sin(a),-cos(a),0))
    u=[p.dot(horizontal) for p in points]
    width=max(width,max(u)-min(u))
    center=horizontal*((min(u)+max(u))/2)+Vector((0,0,center_z))
    data=bpy.data.cameras.new(name)
    data.type='ORTHO'
    data.sensor_fit='VERTICAL'
    data.clip_start=.01
    data.clip_end=12
    cam=bpy.data.objects.new(name,data)
    rig.objects.link(cam)
    cam.location=center+2.4*axis
    cam.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
    cams.append(cam)
scale=max(top-bottom,width*1.2)*1.055
for cam in cams:
    cam.data.ortho_scale=scale
print('Height, width, vertical aperture',top-bottom,width,scale,flush=True)
bpy.context.view_layer.update()
for label in ('Index • contact','Thumb • contact','Left optic','Right optic','Drawing | placement'):
    p=world_to_camera_view(scene,hero,bpy.data.objects[label].matrix_world.translation)
    print(label,round(p.x*100,2),round((1-p.y)*100,2))
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//Views/Preview_'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_09_Cameras.blend'),compress=True)
scene.render.resolution_x=1000
scene.render.resolution_y=1200
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=20
for cam in cams:
    scene.camera=cam
    scene.render.filepath=str(root/'Views'/(cam.name+'.png'))
    bpy.ops.render.render(write_still=True)
