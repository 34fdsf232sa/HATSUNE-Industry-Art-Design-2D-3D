"""Render verification views from the saved asset without rebuilding the model."""
import bpy
from pathlib import Path
from mathutils import Vector
sc=bpy.context.scene
root=Path(bpy.data.filepath).parent
def render(name,cam,w,h):
    sc.camera=cam
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(root/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def shot(name,loc):
    o=bpy.data.objects['03 | Glove'].copy()
    sc.collection.objects.link(o)
    o.data=o.data.copy()
    target=Vector((-480,-170,-290))*.0005
    o.location=Vector(loc)*.0005
    o.data.lens=36*(target-o.location).length/(475*.0005)
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    render(name,o,850,940)
render('Portrait',bpy.data.objects['01 | Inspection'],1700,2040)
render('Turn',bpy.data.objects['02 | Turning'],1150,1380)
cam=bpy.data.objects['01 | Inspection'].copy()
cam.data=cam.data.copy()
sc.collection.objects.link(cam)
cam.location=Vector((-70,-3750,83))*.0005
target=Vector((-107,-45,-72))*.0005
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=36*(target-cam.location).length/(826*.0005)
render('Expression',cam,1650,1375)
for c in sc.collection.children:
    c.hide_render=not c.name.startswith(('00 ','07 '))
for name,loc in [('Grip_Front',(-481,-2200,-290)),('Grip_Inside',(700,-1640,-150)),('Grip_Outside',(-1400,-1790,-130))]:
    shot(name,loc)
for c in sc.collection.children:
    c.hide_render=not c.name.startswith(('00 ','01 ','02 ','08 '))
head=bpy.data.objects['Head pose']
head.rotation_euler=(0,0,0)
head.location=(0,0,0)
for name,key in [('Front','04 | Optical axis'),('Side','05 | Side'),('Top','06 | Top'),('Helmet','07 | Side angle')]:
    render(name,bpy.data.objects[key],1050,1050)
