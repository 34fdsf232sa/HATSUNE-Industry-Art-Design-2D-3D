"""Tailor a full work apron from the bib seam to the bottom turnback."""
from math import exp,cos,sin,pi,sqrt
from pathlib import Path
import sys,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'Mechanical_04/source'))
from studio import mesh,flat,loft,tube,box
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
body=bpy.data.objects['Workshop assembly']
cloth=bpy.data.materials['Brick | work twill']
web=bpy.data.materials['Umber | woven webbing']
edge=bpy.data.materials['Ink Workwear outline']
redline=flat('Skirt edge','723432')
thread=flat('Sienna stitch','F1A274')
metal=flat('Stud • brass','D6904C')
glint=flat('Stud • light','F7CC8B')
lining=flat('Pocket lining','652D32')
group=bpy.data.collections.new('15 • Full apron')
scene.collection.children.link(group)
for obj in list(scene.objects):
    if obj.name.startswith(('Hip patch','Hip binding','Slant stitch','Patch fold','Side pocket •','Apron • hem','Hem thread','Hem fold','Rolled hem')):
        bpy.data.objects.remove(obj,do_unlink=True)

def dress(obj):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    group.objects.link(obj)
    obj.parent=body
    return obj

def uv(data):
    layer=data.uv_layers.new(name='Grainline')
    xy=[]
    for loop in data.loops:
        x,y,z=data.vertices[loop.vertex_index].co
        xy.append(((x+.22*y)/640,z/640))
    layer.data.foreach_set('uv',np.array(xy,dtype=np.float32).ravel())
    layer.active_render=True

def grid_data(name,rows,mat):
    n=len(rows[0])
    vertices=[tuple(p) for row in rows for p in row]
    faces=[(i,i+n,i+n+1,i+1) for j in range(len(rows)-1) for i in range(n*j,n*j+n-1)]
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    data.update()
    uv(data)
    return data

def panel(name,fn,w=40,h=26,thickness=4,mat=cloth):
    rows=[[fn(i/w,j/h) for i in range(w+1)] for j in range(h+1)]
    ob=bpy.data.objects.new(name,grid_data(name,rows,mat))
    group.objects.link(ob)
    ob.parent=body
    sub=ob.modifiers.new('Cloth drape','SUBSURF')
    sub.levels=sub.render_levels=1
    if thickness:
        m=ob.modifiers.new('Folded ply','SOLIDIFY')
        m.thickness=thickness
        m.offset=0
    return ob

def path(name,fn,width=1.5,material=redline,steps=60):
    return dress(tube(name,[fn(i/steps) for i in range(steps+1)],width,material))

def stitch(name,fn,num,material=thread,radius=.8):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=1
    for i in range(num):
        seg=data.splines.new('POLY')
        seg.points.add(3)
        for j,pt in enumerate(seg.points): pt.co=(*fn((i+.1+j*.197)/num),1)
    data.materials.append(material)
    ob=bpy.data.objects.new(name,data)
    group.objects.link(ob)
    ob.parent=body

def profile(u,t):
    # Two wide weight folds from the waist, and a shallow return at each hip.
    a=2*u-1
    width=298+24*sin(pi*t*.78)+42*t
    x=-146+21*t+width*a+5*sin(4*t)*sin(pi*u)
    y=-235-18*sin(t*pi*.95)-25*t+83*abs(a)**4
    y+=sin(t*pi*.76)*(12*sin(a*10+2*t)+5*sin(a*20-t)+12*exp(-((a+.08-.18*t)/.165)**2))
    z=-1044-655*t+10*a+11*t**3*sin(3*pi*u+.45)+5*t**4*cos(9*pi*u)
    y+=14*exp(-((a-.56-.14*t)/.11)**2)*sin(pi*t*.95)**1.4
    y-=12*exp(-((a+.61-.12*t)/.115)**2)*sin(pi*t*.94)**1.4
    return Vector((x,y,z))

def back(u,t):
    a=2*u-1
    x=-127+8*t+(278+62*t+22*sin(pi*t))*a
    y=152+34*(1-exp(-4*t))+9*sin(7*a+4*t)*t+27*(1-a*a)
    z=-1037-645*t+10*t*sin(2*pi*u)
    return Vector((x,y,z))

# Compress the lower sweater under the waist facing.
pullover=bpy.data.objects['Wool pullover']
for v in pullover.data.vertices:
    amount=min(1,max(0,(-v.co.z-856)/116))
    if v.co.x>0:
        v.co.x*=1-.155*amount
    v.co.y*=1-.075*amount
panels={'Bib • bias folds':97,'Apron • back panel':49,'Apron • side return':25,'Apron • side return.001':25}
base={name:[v.co.copy() for v in list(bpy.data.objects[name].data.vertices)[-n:]] for name,n in panels.items()}
# Continue the back seam past the pullover instead of pinching it shut at its end cap.
for name in ['Apron • back panel','Apron • side return','Apron • side return.001']:
    ob=bpy.data.objects[name]
    n=panels[name]
    for j,p in enumerate(ob.data.vertices):
        u=(j%n)/(n-1)
        t=max(0,min(1,(-p.co.z-806)/195))
        gain=t*t*(3-2*t)
        if name=='Apron • back panel':
            y=166+15*sin(pi*u)
        else:
            y=-157+323*u
        p.co.y+=gain*(y-p.co.y)
    base[name]=[v.co.copy() for v in list(ob.data.vertices)[-n:]]
def join(name,u,t):
    pts=base[name]
    f=u*(len(pts)-1)
    k=min(int(f),len(pts)-2)
    p=pts[k].lerp(pts[k+1],f-k)
    target=profile if name=='Bib • bias folds' else back
    return target(u,t)+(p-target(u,0))*exp(-t*11)
def fore(u,t):return join('Bib • bias folds',u,t)
def rear(u,t):return join('Apron • back panel',u,t)
def flank(s,u,t):
    a=fore(s,t)
    b=rear(s,t)
    v=a.lerp(b,u)
    v.x+=(s*2-1)*(21+18*t)*sin(pi*u)**.75
    return v
funcs=[fore,rear,lambda u,t:flank(0,u,t),lambda u,t:flank(1,u,t)]
for (name,n),fn in zip(panels.items(),funcs):
    ob=bpy.data.objects[name]
    pts=[v.co.copy() for v in ob.data.vertices]
    rows=[pts[j:j+n] for j in range(0,len(pts),n)]
    rows.extend([[fn(i/(n-1),j/60) for i in range(n)] for j in range(1,61)])
    ob.data=grid_data(name+' | extended',rows,cloth)
    path('Continuous bound hem',lambda u:fn(u,1),2.0,edge)
    direction={'Bib • bias folds':(0,-2,0),'Apron • back panel':(0,5,0),'Apron • side return':(-4,0,0),'Apron • side return.001':(4,0,0)}[name]
    path('Hem • turned facing',lambda u:fn(u,.947)+Vector(direction),1.35)
    stitch('Hem • double needle',lambda u:fn(u,.965)+Vector(direction),int(n*.58))
for side in (0,1):
    path('Side • bound edge',lambda t:fore(side,t),1.9,edge)
    stitch('Side • needle',lambda t:fore(.02+.96*side,t)+Vector((0,-3,0)),45)
    path('Side • inner fold',lambda t:fore(.035+.93*side,t)+Vector((0,-2,0)),1.18)

# A garment-space depth query keeps the pocket sides attached to the apron.
bpy.context.view_layer.update()
def surface(ob):
    dep=bpy.context.evaluated_depsgraph_get()
    o=ob.evaluated_get(dep)
    m=o.to_mesh()
    matrix=body.matrix_world.inverted() @ o.matrix_world
    try:
        return BVHTree.FromPolygons([matrix@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons if f.material_index==0])
    finally:o.to_mesh_clear()
apron=surface(bpy.data.objects['Bib • bias folds'])
def apron_y(x,z):
    hit=apron.ray_cast((x,-700,z),(0,1,0))[0]
    return hit.y if hit else -172

def belt(u,t):
    x=-140+285*(2*u-1)
    z=-945-43*t+6*(2*u-1)+3*sin(6*u)
    return Vector((x,apron_y(x,z)-7,z))
panel('Waist • faced band',belt,90,6,6,web)
for t in [0,1]:
    path('Waist • bound edge',lambda u:belt(u,t)+Vector((0,-4,0)),1.7,edge)
    stitch('Waist • stitch',lambda u:belt(u,.19+.62*t)+Vector((0,-4,0)),42)
for s in (0,1):
    def wrap(u,t):
        a=belt(s,t)
        b=Vector((-125+(2*s-1)*278,177,-945-43*t))
        p=a.lerp(b,u)
        p.x+=(2*s-1)*sin(pi*u)**.8*(49 if s else 35)
        return p
    panel('Waist • side',wrap,35,5,7,web)
    path('Waist • side edge',lambda u:wrap(u,.05),1.6,edge)
panel('Waist • back',lambda u,t:Vector((-125+278*(2*u-1),177+16*sin(pi*u),-945-43*t)),58,6,6,web)
for x in (-344,-177,43):
    def loop(u,t):
        z=-931-73*t
        xx=x+30*u-6*t
        return Vector((xx,apron_y(xx,z)-13-6*sin(pi*t),z))
    panel('Waist • belt loop',loop,6,12,6)
    for t in [.085,.91]:
        path('Loop • bartack',lambda u:loop(u,t)+Vector((0,-4,0)),1.5,thread,10)

# The wrist continues below the lip into a relaxed, enclosed hand.
old=bpy.data.objects['Right wrist']
skin=old.data.materials[0]
bpy.data.objects.remove(old,do_unlink=True)
cuff=bpy.data.objects['Lower cuff']
delta=Vector((15,47,37))
cuff.location+=delta
for o in scene.objects:
    if o.name.startswith('Pressed wool line') and o.location.y<-60:
        o.location+=delta
hand=dress(loft('Pocket hand • palm',[(-1195,-25,-288,6,8),(-1181,-24,-289,36,20),
    (-1140,-15,-293,51,25),(-1100,-7,-295,59,31),(-1065,2,-298,63,33),
    (-1036,11,-305,61,35),(-1010,21,-312,52,35),(-985,31,-321,54,40),
    (-956,45,-326,53,45),(-929,64,-322,50,49),(-904,81,-311,54,51),
    (-862,119,-277,52,50),(-843,136,-260,38,38)],skin,2,44))
hand.data.materials.append(bpy.data.materials['Ink Edge'])
ink=hand.modifiers.new('Drawn edge','SOLIDIFY')
ink.use_flip_normals=True
ink.use_rim=False
ink.material_offset=1
ink.offset=-1
ink.thickness=-1.37

def rivet(loc):
    for size,dy,mat in [(8.5,0,edge),(6.8,-2.5,metal),(3.2,-4,glint)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=size,depth=3,location=loc+Vector((0,dy,0)),rotation=(pi/2,0,0))
        o=dress(bpy.context.object)
        o.name='Pocket • brass rivet'
        o.data.materials.append(mat)
        o.modifiers.new('Edge','BEVEL').width=1.1

def pocket(side):
    occupied=side==1
    prefix='Hip right' if occupied else 'Hip left'
    def xy(u,t):
        across=(u if occupied else 1-u)
        outer=across*2-1
        low=t**12
        x=-142+side*151+side*(119-16*low)*outer+side*16*(1-t)
        z=-992-76*across-12*sin(pi*across)-t*(331-76*across-12*sin(pi*across))
        z+=low*13*abs(outer)**9+9*side*across
        return x,z
    def face(u,t):
        x,z=xy(u,t)
        yy=apron_y(x,z)
        ease=(1-t**2.4)
        y=yy-9-(11+8*sin(pi*u))*ease
        if occupied:
            fullness=1/(1+exp((t-.65)*9))
            y=min(y,y*(1-fullness)+(-381+47*t+5*sin(3*pi*u+t*1.3)*sin(pi*t))*fullness)
            y+=(81*(1-u)**4+94*u**4)*fullness
        y-=4*sin(11*u+t*4)*sin(pi*t)
        return Vector((x,y,z))
    panel(prefix+' • face',face,55,48,4.5)
    def gusset(u,t,q):
        a=face(u,t)
        b=Vector((a.x,apron_y(a.x,a.z)+1,a.z))
        return a.lerp(b,q)
    for u in [0,1]:
        panel(prefix+' • gusset',lambda q,t:gusset(u,t,q),16,48,3)
        path(prefix+' • return',lambda q:gusset(u,0,q),1.6,edge)
        path(prefix+' • seam',lambda t:face(u,t)+Vector((0,-3,0)),1.65,edge)
        stitch(prefix+' • side seam',lambda t:face(.04+.92*u,.08+t*.88)+Vector((0,-4,0)),22)
    panel(prefix+' • bottom',lambda u,q:gusset(u,1,q),55,5,3)
    panel(prefix+' • turned lip',lambda u,t:face(u,.082*t)+Vector((0,-4,0)),55,6,4.8)
    path(prefix+' • opening',lambda u:face(u,0)+Vector((0,-7,0)),2.0,edge)
    path(prefix+' • facing',lambda u:face(u,.082)+Vector((0,-6,0)),1.4)
    path(prefix+' • bottom seam',lambda u:face(u,1)+Vector((0,-3,0)),1.85,edge)
    stitch(prefix+' • lip stitch',lambda u:face(u,.049)+Vector((0,-7,0)),18)
    stitch(prefix+' • bottom stitch',lambda u:face(u,.96)+Vector((0,-3,0)),18)
    for u in (.048,.952):rivet(face(u,.047)+Vector((0,-8,0)))
    if not occupied:
        path('Pencil seam',lambda t:face(.26,t)+Vector((0,-4,0)),1.3)
        stitch('Pencil stitch',lambda t:face(.29,t)+Vector((0,-4,0)),23)
    return face
left=pocket(-1)
right=pocket(1)
# Stiffen the two side plackets and give the long skirt two darts from the hip bags.
for side in [-1,1]:
    def dart(v):
        u=.5+side*(.318+.045*v)
        return fore(u,.444+.25*v)+Vector((0,-3,0))
    dress(tube('Skirt • dart',[(*dart(i/20),sin(pi*i/20)**.75) for i in range(21)],1.35,redline))
for u in [.075,.925]:
    path('Skirt • reinforcement',lambda t:fore(u,t)+Vector((0,-4,0)),1.1)
bpy.context.view_layer.update()
for name in ['Hip right • face','Hip right • turned lip','Hip right • gusset','Hip right • gusset.001','Hip right • bottom']:
    geo=surface(bpy.data.objects[name])
    print(name,[(n,len(geo.overlap(surface(bpy.data.objects[n])))) for n in ['Pocket hand • palm','Lower cuff']],flush=True)
hero=scene.camera
hero.location.z-=.155
hero.data.lens=54.5
for camera in scene.collection.children['13 • Turnaround cameras'].objects:
    camera.location.z=-.317
    camera.data.ortho_scale=1.153
scene.render.resolution_x=1700
scene.render.resolution_y=2550
scene.render.filepath='//Views/Apron_'
if '--save' in sys.argv:
    scene.eevee.taa_render_samples=64
    bpy.ops.object.select_all(action='DESELECT')
    apron=bpy.data.objects['Bib • bias folds']
    apron.select_set(True)
    bpy.context.view_layer.objects.active=apron
    scene.name='HH 11 | Full workshop apron'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_11_Apron.blend'),compress=True)
if '--save' in sys.argv:
    scene.eevee.taa_render_samples=32
else:
    scene.eevee.taa_render_samples=12
scene.render.resolution_percentage=60 if '--save' in sys.argv else 45
for cam,name in [('01 | Inspection','Apron'),('05_Left45','Apron45'),('03_Left','ApronSide'),('04_Right45','ApronRearHand'),('02_Right','ApronRight'),('01_Front','ApronFront')]:
    scene.camera=bpy.data.objects[cam]
    scene.render.filepath=str(root/'Views'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

