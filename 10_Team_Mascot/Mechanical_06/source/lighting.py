"""Relight the saved mesh with a real EEVEE key and a two-stage cel response."""
from pathlib import Path
import sys, bpy
from mathutils import Vector
from math import radians
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
scene.eevee.taa_render_samples=12
scene.render.resolution_percentage=60
scene.render.image_settings.color_mode='RGBA'
light_group=bpy.data.collections.new('11 • Cel lighting')
scene.collection.children.link(light_group)
sun=bpy.data.lights.new('Window | key','SUN')
sun.energy=3.14
sun.angle=radians(1.2)
sun.use_shadow=True
sun.use_shadow_jitter=True
lamp=bpy.data.objects.new('Window | key',sun)
light_group.objects.link(lamp)
lamp.location=(-1,-1,1.5)
lamp.rotation_euler=Vector((.38,.84,-.44)).to_track_quat('-Z','Y').to_euler()
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=0
scene.render.film_transparent=True

def item(tree,kind,label,x,y):
    n=tree.nodes.new('ShaderNode'+kind)
    n.name=n.label=label
    n.location=(x,y)
    return n

def color_mix(tree,label,color,mask,shade,x,y,blend='MULTIPLY'):
    mix=item(tree,'MixRGB',label,x,y)
    mix.blend_type=blend
    tree.links.new(color,mix.inputs[1])
    tree.links.new(mask,mix.inputs[0])
    mix.inputs[2].default_value=(*shade,1)
    return mix.outputs[0]

def test_shading(material):
    name=material.name
    if not material.use_nodes or name.startswith('Ink '):return
    t=material.node_tree
    link=t.links.new
    emit=next((n for n in t.nodes if n.type=='EMISSION'),None)
    if emit is None or not emit.inputs[0].is_linked:return
    skin=name.startswith(('Lapwing','apricot'))
    eye='eyes' in name
    metal=any(k in name for k in ('enamel','orange','copper','glass','ivory','brushed','bakelite','rim'))
    hair=any(k in name for k in ('slate','Undercut','hair','locks'))
    diffuse=item(t,'BsdfDiffuse','White diffuse',0,-980)
    diffuse.inputs['Color'].default_value=(1,1,1,1)
    light=item(t,'ShaderToRGB','Cast shadows',230,-980)
    link(diffuse.outputs[0],light.inputs[0])
    ramp=item(t,'ValToRGB','Cel • occlusion',475,-930)
    link(light.outputs[0],ramp.inputs[0])
    cr=ramp.color_ramp
    cr.interpolation='EASE'
    cr.elements[0].position=.035
    cr.elements[0].color=(1,1,1,1)
    cr.elements[1].position=.115 if skin else .205
    cr.elements[1].color=(0,0,0,1)
    base=emit.inputs[0].links[0].from_socket
    shade=(.69,.66,.82)
    if hair:shade=(.60,.62,.795)
    if skin:shade=(.963,.793,.838) if not eye else (.88,.83,.93)
    if metal:shade=(.76,.625,.695)
    source=color_mix(t,'Blue violet shade',base,ramp.outputs[0],shade,790,170)
    tone=item(t,'ValToRGB','Cel • sun',460,-1200)
    link(light.outputs[0],tone.inputs[0])
    tone.color_ramp.interpolation='EASE'
    tone.color_ramp.elements[0].position=.58
    tone.color_ramp.elements[1].position=.68
    light_tint=(1.15,1.092,1.035) if not skin else (1.012,1.02,1.01)
    source=color_mix(t,'Sunlit edge',source,tone.outputs[0],light_tint,1020,180)
    emit.location=(1300,170)
    next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(1530,170)
    link(source,emit.inputs[0])

for material in list(bpy.data.materials):
    test_shading(material)
# Edge shells should not throw an enlarged shadow onto their own surface.
ink=bpy.data.materials['Ink Edge'].node_tree
out=next(n for n in ink.nodes if n.type=='OUTPUT_MATERIAL')
path=item(ink,'LightPath','Shadow rays',0,-400)
trans=item(ink,'BsdfTransparent','Invisible to key',240,-400)
selector=item(ink,'MixShader','Contour only',570,70)
ink.links.new(path.outputs['Is Shadow Ray'],selector.inputs[0])
ink.links.new(out.inputs[0].links[0].from_socket,selector.inputs[1])
ink.links.new(trans.outputs[0],selector.inputs[2])
ink.links.new(selector.outputs[0],out.inputs[0])
out.location=(840,70)
import math
from math import pi, sin, cos
sys.path.insert(0,str(root.parent/'Mechanical_04/source'))
from studio import loft,mesh,tube,flat,mat
head=bpy.data.objects['Head pose']
body=bpy.data.objects['Workshop assembly']
neck=bpy.data.objects['Neck']
sweater=neck.users_collection[0]
hair=bpy.data.objects['Back of head'].users_collection[0]
def place(obj,collection,parent):
    for old in list(obj.users_collection):old.objects.unlink(obj)
    collection.objects.link(obj)
    obj.parent=parent
    return obj
def contour(obj,width):
    obj.data.materials.append(bpy.data.materials['Ink Edge'])
    mod=obj.modifiers.new('Ink contour','SOLIDIFY')
    mod.offset=-1
    mod.thickness=-width
    mod.use_flip_normals=True
    mod.use_rim=False
    mod.material_offset=1
    return obj
skin=neck.data.materials[0]
bpy.data.objects.remove(neck,do_unlink=True)
rows=[(-425,-21,0,123,113),(-388,-12,-3,110,102),(-350,0,-9,86,89),
      (-326,7,-13,67,79),(-304,13,-18,57,75),(-270,21,-23,54,71),
      (-231,32,-37,55,74),(-200,43,-50,59,79),(-172,50,-62,62,78),
      (-116,46,-61,76,79)]
neck=place(contour(loft('Neck',rows,skin,2,64),1.65),sweater,body)
back=bpy.data.objects['Back of head']
back.scale.z=205
back.location.z=27
# Articulated nape wisps bridge the underside of the bob with the braid.
def nape(path,shade):
    verts=[]
    faces=[]
    for i,(x,y,z,w) in enumerate(path):
        for j in range(12):
            a=j*pi/6
            verts.append((x+w*cos(a),y+.54*w*sin(a),z))
            if i:
                k=12*(i-1)+j
                b=12*(i-1)+(j+1)%12
                faces.append((k,k+12,b+12,b))
    strand=mesh('Nape | lock',verts,faces,shade,True,2)
    place(contour(strand,1.25),hair,head)
    place(tube('Nape | ink',[(x,y-.54*w-1,z,t) for (x,y,z,w),t in zip(path,[.04,.84,1,.6,.03])],1.35,bpy.data.materials['Ink Graphite lock']),hair,head)
slate=bpy.data.materials['Dusty slate • 77798C']
deep=bpy.data.materials['Undercut • 535571']
nape([(122,-38,-72,40),(119,-58,-144,39),(107,-68,-205,33),(80,-76,-247,18),(42,-75,-272,.4)],deep)
nape([(118,-97,-81,32),(118,-110,-143,30),(100,-119,-200,24),(72,-117,-230,13),(50,-118,-238,.3)],slate)
nape([(153,-34,-91,31),(139,-48,-149,30),(129,-63,-205,23),(117,-65,-238,12),(121,-69,-261,.3)],slate)
nape([(158,1,-71,39),(150,-5,-138,30),(149,-28,-186,23),(141,-46,-212,11),(127,-54,-229,.3)],deep)
# Ink decal is not an independent opaque light blocker.
mouth=bpy.data.objects['Lapwing | Mouth ink']
mouth.visible_shadow=False
decal=mouth.data.materials[0].copy()
decal.name='Mouth • print'
mouth.data.materials[0]=decal
tree=decal.node_tree
output=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
mask=item(tree,'LightPath','Ray mask',0,-1460)
trans=item(tree,'BsdfTransparent','Shadow passthrough',300,-1460)
switch=item(tree,'MixShader','No cast',1500,-180)
tree.links.new(mask.outputs['Is Shadow Ray'],switch.inputs[0])
tree.links.new(output.inputs[0].links[0].from_socket,switch.inputs[1])
tree.links.new(trans.outputs[0],switch.inputs[2])
tree.links.new(switch.outputs[0],output.inputs[0])
# Tuck the wrist behind a sloped apron opening.
canvas=bpy.data.materials['Washed red • DA6155']
bib=bpy.data.objects['Gusset pocket'].users_collection[0]
def slot(u,t):
    x=-85+244*u-35*t
    y=-375+119*(2*u-1)**4+41*t**3
    z=-950-14*u-20*sin(pi*u)-t*(69+17*u-16*sin(pi*u))
    return x,y,z
verts=[slot(i/36,j/10) for j in range(11) for i in range(37)]
polys=[(a,a+37,a+38,a+1) for j in range(10) for i in range(36) for a in [37*j+i]]
place(contour(mesh('Hip patch',verts,polys,canvas,True,1),2),bib,body)
for t in [0,1]:
    place(tube('Hip binding',[slot(i/32,t) for i in range(33)],1.9,bpy.data.materials['Ink Workwear outline']),bib,body)
for i in range(14):
    pts=[(x,y-2,z-9) for x,y,z in [slot((i+.1)/14,0),slot((i+.65)/14,0)]]
    place(tube('Slant stitch',pts,1,bpy.data.materials['Ink Flax']),bib,body)
for s in (0,1):
    place(tube('Patch fold',[slot(s,i/20) for i in range(21)],1.6,bpy.data.materials['Ink Workwear outline']),bib,body)
for o in list(bib.objects):
    if o.name.startswith(('Suspender','Slider','Shoulder pad','Selvedge')):
        o.location.y+=8
    if o.name.startswith('Shoulder pad'):
        o.location.y-=14
        o.location.z+=5
for o in [bpy.data.objects['Right wrist']]:
    o.location.z+=26
    o.location.y+=24
exec(compile((root/'source/clearance.py').read_text(encoding='utf8'),'clearance.py','exec'))
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.012
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(1,.979,.94,1)
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.filepath='//renders/Studio_'
scene.eevee.taa_render_samples=32
scene.name='HH | Cel portrait'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_06_Studio.blend'),compress=True)
if '--check' in sys.argv:sys.exit(0)
scene.render.resolution_percentage=65
scene.eevee.taa_render_samples=12
scene.render.filepath='//looks/02_Studio.png'
bpy.ops.render.render(write_still=True)

for cam,label in [('09 | Front','StudioFront'),('10 | Turn','StudioTurn')]:
    scene.camera=bpy.data.objects[cam]
    scene.render.resolution_percentage=100
    scene.render.resolution_x=scene.render.resolution_y=1060
    scene.render.filepath='//renders/'+label+'.png'
    bpy.ops.render.render(write_still=True)
