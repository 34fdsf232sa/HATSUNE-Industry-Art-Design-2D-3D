"""Blender workshop bust. Author in front-elevation drawing units; convert once at assembly."""
import bpy,sys,math
from math import pi,cos,sin,sqrt,radians
from mathutils import Vector,Matrix,Euler
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from studio import loft,mesh,ball,box,mat,flat,tube,rgb,TAU

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Workshop | Orange No. 3'
sc.render.engine='BLENDER_EEVEE'
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
sc.render.dither_intensity=0
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='MILLIMETERS'
bpy.context.preferences.filepaths.save_version=0
ink=flat('blue black','302747')
faint=flat('hatching','78515A')
white=flat('ivory','FFF5E7')
chalk=flat('glint','FFF7EA')
skin=mat('apricot','FFE2D3')
orange=mat('baked enamel','F59948')
edge=mat('orange rim','FFB761')
brass=mat('copper','C77842')
soot=mat('bakelite','3B3451')
ivory=mat('ivory','FBD5A7')
steel=mat('brushed alloy','BDAEB5')
glass=mat('blue grey glass','515977')
hair=mat('slate','696B87')
shadow=mat('inner hair','474967')
thread=flat('blue pencil','44415F')
sugar=mat('silver locks','87869A')
knit=mat('wool','E8C6A5')
rib=mat('cuff knit','DBB391')
canvas=mat('cotton twill','DF5C4F')
trim=mat('canvas piping','AB423E')
rubber=mat('rubber','4F3A52')
peach=flat('rose','F69D88')
blue=flat('petrol','8CA6AE')
def parent(name,loc=(0,0,0),rot=(0,0,0)):
    ob=bpy.data.objects.new(name,None)
    sc.collection.objects.link(ob)
    ob.empty_display_size=35
    ob.location=loc
    ob.rotation_euler=rot
    return ob

def group(name,base,func):
    was=set(sc.objects)
    func()
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    for o in set(sc.objects)-was:
        if not o.parent:o.parent=base
        for current in list(o.users_collection):current.objects.unlink(o)
        c.objects.link(o)
    return c

def disc(name,p,r,d,m,axis=(0,-1,0),bevel=1.5,count=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=count,radius=r,depth=d,location=p)
    o=bpy.context.object
    o.name=name
    o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Turned edge','BEVEL')
        mod.width=min(bevel,r*.32,d*.44)
        mod.segments=3
        o.modifiers.new('Weighted','WEIGHTED_NORMAL')
    return o

def ring(p,r,w,m,axis=(0,-1,0),name='Rim'):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=10,major_radius=r,minor_radius=w,location=p)
    ob=bpy.context.object
    ob.name=name
    ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(m)
    for f in ob.data.polygons:f.use_smooth=True
    return ob

def beam(a,b,w,d,m,name='Bridge',bevel=3):
    a,b=Vector(a),Vector(b)
    obj=box(name,(a+b)/2,(w,d,(b-a).length),m,bevel)
    obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return obj

def screw(p,r=6,axis=(0,-1,0)):
    v=Vector(axis).normalized()
    disc('Socket',p,r,4,ink,v)
    disc('Slotted fastener',Vector(p)+v*2.5,r*.74,3,steel,v)
    tangent=v.cross(Vector((.5,.2,1))).normalized()
    q=Vector(p)+v*4.1
    tube('Screw slot',[q-tangent*r*.5,q+tangent*r*.5],.86,ink)

def strip(name,rows,m,sub=2):
    # Each row specifies the two edges of a curved cloth or hair panel.
    verts=[p for row in rows for p in row]
    faces=[(j,j+1,j+3,j+2) for j in range(0,len(verts)-2,2)]
    return mesh(name,verts,faces,m,True,sub)

def lathe(name,points,m,n=96):
    verts=[(rx*sin(t*TAU/n),cy-ry*cos(t*TAU/n),z) for z,rx,ry,cy in points for t in range(n)]
    faces=[]
    for j in range(len(points)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(len(verts)-n,len(verts))))
    obj=mesh(name,verts,faces,m,True,2)
    obj.modifiers.new('Lining','SOLIDIFY').thickness=5
    return obj

def dome():
    lathe('Enamel crown',[(55,284,290,0),(63,286,294,0),(100,280,290,2),(174,263,266,4),(236,220,222,9),(286,145,162,14),(305,69,78,15),(309,6,6,16)],orange)
    def bill(a,k):
        front=max(0,cos(a))
        return ((279+23*k)*sin(a),-(290+(19+69*front**5)*k)*cos(a),64-10*front**2-k*(4+16*front**4))
    n=128
    verts=[bill(i*TAU/n,k) for k in (0,1) for i in range(n)]
    faces=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    lip=mesh('Shaped visor',verts,faces,orange)
    lip.modifiers.new('Rolled bill','SOLIDIFY').thickness=8
    for k,z,m,r in [(1,0,edge,4),(1,-7,ink,2.2),(.89,0,brass,1.8)]:
        tube('Visor piping',[(x,y,h+z) for x,y,h in [bill(i*TAU/48,k) for i in range(48)]],r,m,True)
    for z,rx,ry,w,m in [(69,285,294,3.4,brass),(75,285,294,1.5,ink),(82,285,294,3.2,edge)]:
        tube('Belt',[(rx*sin(a*TAU/64),-ry*cos(a*TAU/64),z) for a in range(64)],w,m,True)
    for s in [-1,1]:
        axis=(s,0,0)
        for x,r,d,m in [(238,102,45,soot),(259,100,29,brass),(277,93,33,orange),(293,83,12,ink),(302,80,17,ivory)]:
            disc('Ear cup',(s*x,6,-74),r,d,m,axis,6,72)
        for i in range(-2,3):
            box('Acoustic port',(s*311,6+13*i,-89),(3,6,45-5*abs(i)),soot,1.4,(-.18,0,0))
        for y,z in [(6,-11),(6,-137),(-54,-70),(66,-70)]:
            screw((s*311,y,z),6,axis)
        for j in [-1,1]:
            path=[(s*257,j*72,147),(s*291,j*105,85),(s*300,j*103,-28),(s*313,j*58,-49)]
            for a,b in zip(path,path[1:]):beam(a,b,21,17,brass,'Swivel fork',4)
            for p in path:
                disc('Swivel pin',p,14,23,soot,axis,2)
                screw(Vector(p)+Vector(axis)*13,9,axis)
        tube('Fabric cable',[(s*278,74,107),(s*278,136,31),(s*252,153,-88),(s*259,100,-101)],5.5,soot)
        for a in (.82,2.33):
            pr=[(s*rx*sin(a),cy-ry*cos(a),z) for z,rx,ry,cy in [(84,283,294,0),(154,269,273,3),(224,231,230,7),(270,176,180,12),(297,107,117,14)]]
            tube('Crown swage',pr,4.7,edge)
        for j in range(4):
            a=s*(1.01+.061*j)
            tube('Intake',[(rx*sin(a),cy-ry*cos(a),z) for z,rx,ry,cy in [(116,284,292,2),(134,281,288,4),(152,276,283,4)]],5,soot)
        for i in range(3):
            tube('Top louver',[(s*x,y,z-i*4) for x,y,z in [(37,-90-i*12,301),(74,-85-i*12,297),(99,-78-i*12,293)]],3,brass)
    box('Rear battery',(0,286,115),(151,44,76),brass,12)
    box('Rear label',(0,311,116),(114,6,43),ivory,3)
    for x in [-41,-21,-1,19,39]:
        box('Fins',(x,317,117),(6,6,22),soot,2)
    # Side service panel aligned to the shell tangent.
    for s in [-1,1]:
        a=s*.795
        c=Vector((sin(a)*256,-cos(a)*258,179))
        normal=Vector((sin(a),-cos(a),.38)).normalized()
        rot=Euler((-radians(22),0,a))
        box('Enamel service badge',c,(88,12,65),ivory,5,rot)
        for x in [-34,34]:
            for z in [-23,23]:
                screw(c+rot.to_matrix()@Vector((x,-7,z)),3,normal)
        center=c+normal*8
        for i in range(3):
            t=i*TAU/3
            v=rot.to_matrix()@Vector((sin(t),0,cos(t)))
            ob=ball('Fan blade',center+v*12,(4.8,2,11),soot)
            ob.rotation_euler=(rot.to_matrix()@Matrix.Rotation(t,3,'Y')).to_euler()
        disc('Hub',center,4,4,brass,normal)

def bridge():
    for s in (-1,1):
        box('Saddle',(s*69,-263,164),(65,72,58),brass,8)
        box('Rail',(s*69,-303,180),(48,44,81),soot,6)
        beam((s*70,-288,123),(s*70,-327,164),25,32,edge,'Flip bracket')
        disc('Hinge',(s*70,-303,134),17,55,brass,(1,0,0))
        screw((s*100,-303,134),10,(1,0,0))
    box('Diecast frame',(0,-332,196),(279,53,125),soot,15)
    box('Ivory faceplate',(0,-355,196),(274,20,120),edge,9)
    box('Recess',(0,-366,196),(245,5,99),brass,3)
    for j in range(-6,7):
        box('Focusing teeth',(j*14,-337,259),(6,22,5),brass,1)
    for s,tag in [(-1,'Left'),(1,'Right')]:
        x=s*65
        for y,r,d,m in [(-370,55,12,ink),(-378,51,14,ivory),(-386,46,10,brass),(-392,44,8,soot)]:
            disc(tag+' barrel',(x,y,196),r,d,m,bevel=2,count=80)
        disc(tag+' optic',(x,-397,196),40,4,glass,bevel=1,count=96)
        ring((x,-399,196),38,1.8,steel)
        tube('Sky reflection',[(x+34*cos(t),-400,196+34*sin(t)) for t in (1.63,1.93,2.28,2.58)],2,blue)
        for k in (0,1):
            tube('Lens streak',[(x-26+k*6,-400,190),(x-12+k*6,-400,217)],1.25,blue)
        for dz in [-42,42]:screw((s*123,-365,196+dz),6.8)
        disc('Thumbwheel',(s*142,-333,196),32,13,brass,(1,0,0))
        disc('Axle',(s*151,-333,196),20,8,soot,(1,0,0))
        screw((s*156,-333,196),12,(1,0,0))
    for z in (175,190,205,220):box('Grille',(0,-370,z),(10,5,5),ink,1)
    bpy.context.view_layer.update()
    a,b=[bpy.data.objects[k+' optic'].matrix_world for k in ['Left','Right']]
    assert abs(a.translation.x+b.translation.x)<1e-5
    assert abs(a.translation.z-b.translation.z)<1e-5
    assert abs(a.translation.y-b.translation.y)<1e-5
    assert (a.to_3x3().col[2]-b.to_3x3().col[2]).length<1e-5
    print('Optics alignment PASS',a.translation,b.translation)


def lock(name,points,m,depth=.45,etch=True):
    verts=[]
    N=12
    for i,(x,y,z,w) in enumerate(points):
        d=Vector(points[min(i+1,len(points)-1)][:3])-Vector(points[max(i-1,0)][:3])
        side=Vector((-d.z,0,d.x)).normalized()
        for j in range(N):
            a=TAU*j/N
            verts.append(Vector((x,y,z))+w*(side*cos(a)+Vector((0,-depth*sin(a),0))))
    faces=[]
    for i in range(len(points)-1):
        for j in range(N):
            a=i*N+j
            b=i*N+(j+1)%N
            faces.append((a,a+N,b+N,b))
    faces.extend([tuple(range(N)),tuple(reversed(range(len(verts)-N,len(verts))))])
    mesh(name,verts,faces,m,True,2)
    if etch:
        tube('Strand line',[(x,y-w*depth-1,z, .14 if i==0 or i==len(points)-1 else 1) for i,(x,y,z,w) in enumerate(points)],1.35,thread)

def fringe():
    ball('Back of head',(0,74,1),(244,217,250),shadow)
    for s in [-1,1]:
        for j in range(9):
            a=.13+j*.195
            x,y=s*221*sin(a),223*cos(a)+36
            end=-208+27*cos(j*4+s)
            lock('Shag',[(x*.62,y*.76,159,30),(x,y,40,67),(x*1.035,y,-76,60),
                         (x*.96,y,-143,42),(x+s*5,y-15,end+9,17),(x+s*34,y-30,end,1)],hair if j%3 else shadow,.79)
        for j in range(4):
            x=s*(212-11*j)
            y=-89-30*j
            end=-201+j*27
            lock('Temple',[(x*.82,y+37,88,44),(x,y+8,35,48),(x+s*10,y,-56,38),
                         (x-s*9,y-7,end+24,26),(x-s*49,y-26,end,1)],hair if j%2 else shadow,.56)
        for j in range(3):
            x=s*(222-j*5)
            tube('Wisps',[(x,-122,9,.2),(x+s*20,-116,-86,1),(x+s*20,-124,-129-j*12,.7),(x+s*(46+j*5),-110,-164+j*9,.02)],2.3,shadow)
    bangs=[(-190,-176,-212,-46),(-163,-153,-219,-7),(-128,-139,-161,-76),(-96,-126,-167,-15),(-82,-93,-113,16),(-62,-50,-24,-55),(-44,-28,13,-90),(-15,13,8,-59),(14,42,69,-20),(39,56,102,5),(69,117,157,-26),(105,144,171,-71),(156,180,164,-115)]
    for j,(x,u,v,end) in enumerate(bangs):
        y=-251+69*(abs(u)/183)**2
        w=49 if j in (2,6,9,11) else 35
        lock('Bangs %02d'%j,[(x,-148,144,34),(x,y+30,91,w*1.26),(u,y,57,w),(u,y-9,(end+54)*.5,w*.75),(.37*u+.63*v,y-13,end+10,w*.29),(v,y-7,end,1)],shadow if j in (0,2,4,7,10) else hair,.42)
    for x,y,z in [(-124,-240,43),(-39,-277,28),(23,-275,41),(124,-242,26)]:
        tube('Hair light',[(x-8,y,z+3,.08),(x-2,y,z-2,.85),(x+7,y,z+4,.02)],3.2,sugar)
    for sign in [-1,1]:
        for j in range(4):
            x=sign*(171+9*j)
            tube('Silk',[ (x,-153+7*j,18,.06),(x+sign*(36+j*3),-137+j*5,-63,1),(x+sign*34,-110+6*j,-139-j*6,.68),(x+sign*(12-10*j),-96+7*j,-179-j*8,.05)],2.3,thread)
    for sign in [-1,1]:
        for j in range(3):
            x=sign*(188+11*j)
            tube('Fine fringe',[(x,-163,41,.06),(x+sign*18,-142,-6,1),(x+sign*9,-158,-87,.66),(x-sign*(4+13*j),-169,-116-j*12,.04)],1.5,thread)
    for j in range(3):
        curve=[]
        for i in range(31):
            t=i/30
            a=TAU*(i/8+j/3)
            curve.append((164+66*t-25*sin(t*pi)+17*cos(a),-53-105*t+16*sin(a),-133-253*t,1-.38*t))
        tube('Rope braid',curve,19,hair if j!=1 else shadow)
    for z in (-383,-394):
        disc('Tie',(231,-160,z),26,12,canvas,(.27,-.42,-1),3)
    lock('Tail',[(231,-163,-397,15),(245,-181,-424,30),(249,-196,-461,20),(225,-212,-484,1)],hair,.59)


def face():
    # Superellipse sections through chin, cheeks and brow, plus a local bridge.
    levels=[(-232,21,-124,34),(-222,55,-123,49),(-199,99,-90,100),(-176,145,-51,150),(-136,176,-23,190),(-94,197,-8,213),(-50,213,0,224),(0,221,0,226),(70,224,0,228),(130,205,7,207),(182,154,12,166),(223,70,9,71),(234,4,0,4)]
    def front(x,z):
        for a,b in zip(levels,levels[1:]):
            if z<=b[0]:
                t=(z-a[0])/(b[0]-a[0])
                rx,cy,ry=[u+(v-u)*t for u,v in zip(a[1:],b[1:])]
                break
        nose=12*math.exp(-(x/20)**2-((z+130)/24)**2)
        return cy-ry*max(0,1-abs(x/rx)**2.55)**(1/2.55)-nose
    verts=[]
    faces=[]
    n=128
    for z in range(-232,235,3):
        for a,b in zip(levels,levels[1:]):
            if z<=b[0]:
                t=(z-a[0])/(b[0]-a[0]);rx,cy,ry=[u+(v-u)*t for u,v in zip(a[1:],b[1:])];break
        for i in range(n):
            theta=TAU*i/n
            x=rx*sin(theta)
            y=front(x,z) if cos(theta)>0 else cy-ry*cos(theta)
            verts.append((x,y,z))
    for j in range(len(verts)//n-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    mesh('Head • cheek surface',verts,faces,skin,True,1)
    def patch(name,x,z,rx,rz,m,delta,tilt=0):
        vs=[(x,front(x,z)-delta,z)]
        fs=[]
        for k in range(1,7):
            for i in range(48):
                a=TAU*i/48
                X=x+rx*k*cos(a)/6
                Z=z+rz*k*sin(a)/6+(X-x)*tilt
                vs.append((X,front(X,Z)-delta,Z))
                p=1+(k-1)*48+i;q=1+(k-1)*48+(i+1)%48
                fs.append((0,p,q) if k==1 else (p-48,p,q,q-48))
        mesh(name,vs,fs,m)
    def line(name,pts,thick,m,offset=6):
        tube(name,[(x,front(x,z)-offset,z,w) for x,z,w in pts],thick,m)
    for s in [-1,1]:
        x=83*s
        z=-63
        patch('Almond',x,z,44,32,flat('sclera','FFF3E5'),2,.11*s)
        u=x-11
        patch('Iris edge',u,z,27,32,ink,3)
        patch('Moss iris',u,z-1,25.2,30.8,flat('iris','999788'),4)
        patch('Iris shadow',u,z+8,24,21,flat('iris dark','767681'),5)
        patch('Pupil',u-3,z+4,3.9,9.4,thread,6)
        patch('Light',u-9,z+14,3.4,3.6,white,7)
        patch('Light',u+11,z-18,2.4,2.3,ivory,7)
        def stroke(points,w,m):
            line('Linework',[(x+s*dx,z+dy,r) for dx,dy,r in points],w,m,8)
        stroke([(-46,0,.05),(-36,18,.6),(-18,29,1),(5,33,1.25),(26,29,1.2),(39,20,1),(46,4,.1)],4.1,ink)
        stroke([(29,26,1),(44,23,.78),(55,31,.02)],3.8,ink)
        stroke([(31,22,.3),(46,19,.55),(53,23,.03)],3,ink)
        stroke([(-36,31,.08),(-16,40,.84),(9,42,.5),(33,35,.04)],1.65,faint)
        stroke([(-22,-28,.1),(-3,-32,.76),(19,-29,.86),(35,-19,.04)],1.6,ink)
        for j in (7,16,23):stroke([(j,-30,1),(j+3,-35,.03)],1.6,ink)
        stroke([(-35,76,.18),(-15,83,.94),(10,81,1),(34,71,.05)],3.35,thread)
        for k in range(4):
            stroke([(6+8*k,-63,.04),(12+8*k,-53,1),(16+8*k,-45,.1)],1.9,peach)
        stroke([(-30,-4,.04),(-26,-13,.45),(-20,-22,.03)],1.25,thread)
        stroke([(24,31,.15),(36,31,.6),(42,39,.04)],1.8,ink)
    patch('Tiny mouth',-1,-180,10,7.6,ink,4)
    patch('Soft mouth',-1,-181,8.4,6.3,flat('lips','F9AD97'),5)
    patch('Nose',-6,-129,2.4,2,white,3)
    line('Nose',[(-5,-137,.1),(-1,-139,1),(1,-139,.1)],1.5,faint)
def camera(name,pos,look,scale):
    cam=bpy.data.cameras.new(name)
    cam.type='ORTHO'
    cam.clip_start=.002
    cam.clip_end=100
    cam.ortho_scale=scale*.0005
    o=bpy.data.objects.new(name,cam)
    sc.collection.objects.link(o)
    o.location=Vector(pos)*.0005
    o.rotation_euler=(Vector(look)*.0005-o.location).to_track_quat('-Z','Y').to_euler()
    return o

def render(name,cam,w,h):
    sc.camera=cam
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(ROOT/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

master=parent('Workshop assembly')
master.scale=(.0005,)*3
head=parent('Head pose',(-8,-8,-21),(radians(-3),radians(-17),radians(-24)))
head.parent=master
mount=parent('Helmet seat')
mount.parent=head
helmet=group('01 • Helmet',mount,dome)
optics=group('02 • Paired objectives',mount,bridge)
features=group('03 • Face',head,face)
locks=group('04 • Bob and plait',head,fringe)
sc.world=bpy.data.worlds.new('Paper')
sc.world.color=(1,.97,.91)
sc.render.film_transparent=False
close=camera('Head study',(0,-3400,0),(-35,0,-33),870)
main=camera('Portrait',(-106,-3600,-376),(-106,0,-376),1535)
if '--head' in sys.argv:
    render('Head_check',close,920,880)
    sys.exit(0)

def sleeve(name,sections,m):
    # Variable cross sections perpendicular to a curved sleeve centreline.
    n=48
    verts=[]
    faces=[]
    for k,row in enumerate(sections):
        center=Vector(row[:3])
        axis=Vector(sections[min(k+1,len(sections)-1)][:3])-Vector(sections[max(0,k-1)][:3])
        axis.normalize()
        side=Vector((axis.z,0,-axis.x)).normalized()
        towards=axis.cross(side)
        for j in range(n):
            a=TAU*j/n
            w=1+.034*cos(a*6+.5*k)+.018*sin(9*a+.2*k)
            verts.append(center+side*row[3]*w*cos(a)+towards*row[4]*w*sin(a))
    for k in range(len(sections)-1):
        for i in range(n):
            a=k*n+i;b=k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    return mesh(name,verts,faces,m,True,2)


def outfit():
    loft('Neck',[(-425,-18,0,121,113),(-353,3,0,83,93),(-277,11,0,60,81),(-172,6,0,68,83),(-119,3,0,81,78)],skin)
    loft('Wool pullover',[(-1037,-125,0,252,134),(-1005,-101,0,276,153),(-900,-68,0,271,166),(-825,-43,0,274,177),(-748,-29,-5,267,172),(-635,-25,-10,267,182),(-547,-17,0,264,168),(-463,-7,0,253,139),(-404,4,0,228,122),(-349,10,0,140,99),(-327,8,0,95,85)],knit)
    n=88
    collar=[]
    faces=[]
    def neck(a,rx,ry,z):
        return (rx*sin(a)-3,-ry*cos(a)-15,z-57*max(0,cos(a))**4-15*sin(a))
    profile=[(121,96,-302),(148,109,-314),(166,141,-348),(189,153,-411),(192,147,-430),(182,134,-437)]
    for i,(rx,ry,z) in enumerate(profile):
        collar.extend(neck(TAU*j/n,rx,ry,z) for j in range(n))
        if i:
            for j in range(n):
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                faces.append((a,a+n,b+n,b))
    obj=mesh('Slouched neckband',collar,faces,knit,True,2)
    obj.modifiers.new('Hem','SOLIDIFY').thickness=9
    for i in range(29):
        a=i*TAU/29
        tube('Collar rib',[(*neck(a,rx+1,ry+2,z),t) for (rx,ry,z),t in zip(profile,[.15,.84,1,1,.68,.12])],2.45,rib)
    for k in [0,4]:
        tube('Collar edge',[neck(TAU*i/48,*profile[k]) for i in range(48)],2.2,thread,True)
    sleeve('Left shoulder',[(-175,8,-412,59,73),(-219,8,-452,99,116),(-265,6,-530,106,114),(-325,11,-649,114,116),(-390,-2,-730,124,127),(-466,-14,-803,139,138),(-483,-25,-839,132,120),(-530,-39,-877,91,100)],knit)
    sleeve('Gathered elbow',[(-464,-32,-915,96,80),(-492,-83,-850,161,141),(-497,-99,-771,139,146),(-509,-115,-727,156,143),(-506,-129,-692,146,123),(-505,-137,-655,115,114),(-501,-144,-625,140,126),(-501,-156,-594,114,98),(-498,-161,-566,83,82)],knit)
    sleeve('Raised cuff',[(-498,-154,-648,104,92),(-500,-159,-634,117,102),(-503,-164,-577,112,98),(-507,-169,-507,103,90),(-507,-170,-492,97,86)],knit)
    for j in range(21):
        a=TAU*j/21
        tube('Fine rib',[(x+r*sin(a),y-ry*cos(a),z,weight) for x,y,z,r,ry,weight in [(-499,-158,-639,111,97,.18),(-501,-161,-602,115,103,1),(-505,-166,-556,112,98,.74),(-507,-170,-502,101,90,.12)]],2.4,rib)
    for z,r,ry in [(-496,98,85),(-640,108,96)]:
        tube('Rib seam',[(-506+r*sin(i*TAU/40),-168-ry*cos(i*TAU/40),z+6*sin(i*TAU/40)) for i in range(40)],2,thread,True)
    sleeve('Relaxed sleeve',[(142,5,-402,57,67),(201,0,-445,100,115),(249,15,-544,103,128),(288,16,-632,117,118),(288,5,-675,91,110),(310,-10,-707,133,128),(302,-31,-751,138,125),(294,-51,-812,110,115),(255,-95,-856,120,123),(166,-159,-896,102,106),(136,-176,-905,94,93)],knit)
    sleeve('Lower cuff',[(202,-151,-872,98,86),(178,-177,-885,120,97),(119,-207,-931,119,96),(71,-231,-982,112,89),(57,-240,-994,106,84)],knit)
    for j in range(10):
        a=pi*(j+.4)/10
        tube('Cuff detail',[(173-76*cos(a),-173-97*sin(a),-891+81*cos(a),.15),(127-76*cos(a),-212-102*sin(a),-927+89*cos(a),1),(71-74*cos(a),-235-93*sin(a),-979+84*cos(a),.16)],2,rib)
    sleeve('Right wrist',[(123,-214,-917,63,68),(88,-238,-944,67,63),(61,-262,-977,66,61),(22,-253,-1009,52,48)],skin)
    # Short utility pocket sits over the relaxed hand.
    pouch=loft('Slant pocket',[(-1052,5,-240,113,45),(-1048,3,-241,123,60),(-994,12,-254,128,69),(-969,16,-257,130,70),(-964,18,-254,124,67)],canvas,2,48,.34)
    for v in pouch.data.vertices:
        v.co.z-=.125*v.co.x
    tube('Slant pocket binding',[(-103,-282,-952),(-88,-317,-953),(1,-326,-964),(111,-319,-979),(145,-283,-981)],3,trim)
    for i in range(11):
        x=-86+i*18
        tube('Pocket stitch',[(x,-327,-976-.125*x),(x+10,-327,-977-.125*x)],.96,knit)
    for line in [[(-291,-97,-509),(-257,-120,-549),(-229,-124,-615)],[(-338,-114,-594),(-299,-128,-626),(-263,-129,-672)],[(225,-134,-510),(197,-158,-587),(190,-164,-671)],[(346,-157,-756),(301,-175,-782),(271,-179,-815)],[(-602,-231,-721),(-557,-270,-716),(-522,-271,-701)],[(-588,-218,-833),(-531,-252,-793),(-486,-254,-711)]]:
        tube('Pen fold',[(*p,w) for p,w in zip(line,[.08,1,.04])],2.5,faint)


def overalls():
    loft('Red drill bib',[(-1045,-137,-141,292,99),(-1030,-138,-138,288,100),(-931,-119,-141,269,101),(-849,-114,-147,220,92),(-807,-117,-148,230,87),(-780,-103,-138,204,87),(-641,-67,-122,166,90),(-586,-65,-116,166,93),(-579,-65,-116,166,93)],canvas,2,64,.51)
    def ribbon(name,coords,width,m):
        rows=[]
        for i,(x,y,z) in enumerate(coords):
            previous=coords[max(0,i-1)]
            after=coords[min(len(coords)-1,i+1)]
            normal=Vector((after[2]-previous[2],0,previous[0]-after[0])) if i<3 else Vector((1,0,0))
            if normal.length<1:normal=Vector((1,0,0))
            normal.normalize()
            if normal.x<0:normal=-normal
            rows.append((Vector((x,y,z))-normal*width/2,Vector((x,y,z))+normal*width/2))
        ob=strip(name,rows,m)
        ob.modifiers.new('Binding','SOLIDIFY').thickness=7
        for k in (0,1):
            tube('Selvedge',[tuple(row[k]) for row in rows[:4]],1.65,ink)
    strap=[(26,-225,-663),(38,-221,-611),(67,-193,-510),(94,-166,-441),(151,-108,-410),(169,-54,-399),(173,28,-411),(132,100,-442),(73,145,-557),(22,160,-737)]
    ribbon('Suspender',strap,66,rubber)
    ribbon('Shoulder pad',[(81,-199,-501),(93,-190,-464),(114,-172,-422),(155,-114,-395),(169,-66,-383),(170,-19,-374),(171,35,-392),(154,99,-439)],81,canvas)
    for z,x,y in [(-567,49,-224),(-521,64,-211)]:
        beam((x-42,y,z+12),(x+42,y,z-12),9,11,edge,'Slider')
    beam((15,-224,-534),(95,-224,-556),6,7,brass,'Slider pin')
    for s in [-1,1]:
        beam((49+s*42,-224,-567-12*s),(64+s*42,-211,-521-12*s),9,10,brass,'Slider edge')
    for p in [(29,-235,-638),(-209,-181,-606)]:
        disc('Bib stud',p,16,10,ink)
        disc('Copper button',Vector(p)+Vector((0,-7,0)),13,7,brass)
        screw(Vector(p)+Vector((0,-13,0)),7)
    box('Document pocket',(-147,-249,-846),(278,42,202),canvas,15,(0,-.052,0))
    for z in [-752,-938]:
        tube('Pocket piping',[(-279,-273,z-6),(-151,-273,z-2),(-15,-273,z+6)],2,trim)
        for j in range(16):
            x=-268+j*16
            tube('Stitch',[(x,-273,z+(9 if z<-850 else -9)+.052*(x+145)),(x+9,-273,z+(9 if z<-850 else -9)+.052*(x+145))],.99,knit)
    for z in (-875,-817):
        for j in range(14):
            x=-244+j*14
            tube('Label seam',[(x,-278,z+.052*(x+146)),(x+7,-278,z+.052*(x+146))],.68,knit)
    for x in (-267,-28):
        for z in (-763,-923):screw((x,-273,z+.052*(x+145)),9)
    box('Woven label',(-146,-273,-846),(222,7,76),ink,4,(0,-.052,0))
    box('Label flag',(-36,-277,-840),(11,5,74),orange,1,(0,-.052,0))
    fnt=bpy.data.curves.new('初音重工','FONT')
    fnt.body='初音重工'
    fnt.font=bpy.data.fonts.load(str(ROOT/'fonts/NotoSerifTC.ttf'))
    fnt.align_x='CENTER';fnt.align_y='CENTER'
    fnt.size=92
    fnt.space_character=1.12
    fnt.materials.append(white)
    logo=bpy.data.objects.new('初音重工 | 宋體',fnt)
    sc.collection.objects.link(logo)
    logo.location=(-151,-279,-843)
    logo.rotation_euler=(pi/2,-.052,0)
    axis=Vector((.29,-.325,1)).normalized()
    top=Vector((-60,-223,-646))
    disc('Drawing',top-68*axis,42,136,ivory,axis,1.2)
    for r in (18,33,41):ring(top,r,1.6,faint,axis)
    tube('Paper edge',[(-92,-244,-652),(-108,-231,-706),(-121,-220,-746)],1.6,faint)
    for line in [[(-292,-204,-869),(-300,-224,-943),(-351,-201,-1032)],[(-216,-211,-626),(-233,-213,-694),(-273,-217,-756)],[(72,-215,-663),(64,-228,-699),(42,-222,-761)]]:
        tube('Pocket darts',[(*p,w) for p,w in zip(line,[.06,1,.04])],2.3,trim)


def module(name):
    src=ROOT/'source'/name
    exec(compile(src.read_text(encoding='utf-8-sig'),str(src),'exec'),globals())

module('hand_final.py')
body=group('05 • Sweater',master,outfit)
bib=group('06 • Overalls and badge',master,overalls)
wrist=parent('Wrist • pronation',(-504,-176,-498),(0,0,radians(-21)))
wrist.parent=master
hand_origin=parent('Glove • local space',(504,176,498))
hand_origin.parent=wrist
hand=group('07 • Articulated fingers',hand_origin,mechanism)
module('optics_detail.py')
fine=group('08 • Optics detail',mount,optics_detail)
module('knit_detail.py')
stitches=group('09 • Knit surface',master,knit_detail)
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb('FFF9EF')
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=1
if '--grip' in sys.argv:
    for layer in (features,locks,bib,body,helmet,optics,fine,stitches):layer.hide_render=True
    for name,pos in [('palm',(-490,-2200,-290)),('thumb',(1100,-1530,-145)),('back',(-1900,-1370,-50))]:
        cam=camera(name,pos,(-477,-177,-298),485)
        render(name,cam,600,650)
    sys.exit(0)
def contours():
    line=flat('Edge','362C4A')
    line.use_backface_culling=True
    for group,thickness in [(helmet,2.4),(optics,1.75),(hand,1.75),(body,2.1),(bib,1.8),(locks,1.6),(features,1.9)]:
        for ob in group.objects:
            if ob.type!='MESH' or len(ob.data.vertices)<8 or ob.scale.x!=1:continue
            if group==features and not ob.name.startswith('Head'):continue
            if ob.name.startswith(('Hollow','Stitch','Crown','Screw','Socket','Chamfer','Hair light','Light','Slotted','Contact')):continue
            ob.data.materials.append(line)
            edge_mod=ob.modifiers.new('Ink • contour','SOLIDIFY')
            edge_mod.thickness=-thickness
            edge_mod.offset=-1
            edge_mod.use_flip_normals=True
            edge_mod.use_rim=False
            edge_mod.material_offset=1
contours()





def perspective(name,pos,look,span):
    cam=camera(name,pos,look,span)
    cam.data.type='PERSP'
    cam.data.sensor_fit='VERTICAL'
    cam.data.sensor_height=36
    cam.data.lens=36*(Vector(pos)-Vector(look)).length/span
    return cam

hero=perspective('01 | Inspection',(125,-3690,-160),(-110,-40,-361),1590)
reverse=perspective('02 | Turning',(-1000,-3450,-170),(-110,-10,-365),1660)
detail=perspective('03 | Glove',(-140,-1560,-224),(-478,-170,-299),477)
front=camera('04 | Optical axis',(0,-3400,58),(0,0,58),794)
side=camera('05 | Side',(3400,-53,58),(0,-53,58),845)
plan=camera('06 | Top',(0,-47,3400),(0,-47,0),805)
oblique=camera('07 | Side angle',(1600,-2880,785),(0,-56,53),840)
if '--draft' in sys.argv:
    render('test',hero,865,1024)
    sys.exit(0)
sc.camera=hero
# Parent transforms are stored in the same collection as the assembly when linked.
controls=bpy.data.collections.new('00 • Assembly controls')
sc.collection.children.link(controls)
for node in [master,head,mount,wrist,hand_origin]:
    sc.collection.objects.unlink(node)
    controls.objects.link(node)
sc.render.resolution_x=1700
sc.render.resolution_y=2040
sc.render.filepath='//renders/Workshop_'
sc.frame_start=1
sc.frame_end=1
sc.eevee.taa_render_samples=24
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.region_3d.view_perspective='CAMERA'
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL'
        v.shading.type='SOLID'
        v.shading.show_backface_culling=True
        v.clip_start=.001
        v.region_3d.view_distance=1.15
        v.region_3d.view_location=(0,0,-.16)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=head
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'HH_03.blend'),compress=True)
print('Scene:',len(sc.objects),'objects')
if '--save' in sys.argv:sys.exit(0)
render('Portrait',hero,1700,2040)
render('Turn',reverse,1150,1380)
for layer in (features,locks,bib,body,helmet,optics,fine,stitches):layer.hide_render=True
for name,pos in [('Grip_Front',(-481,-2200,-290)),('Grip_Inside',(700,-1640,-150)),('Grip_Outside',(-1400,-1790,-130))]:
    cam=perspective(name,pos,(-480,-170,-290),475)
    render(name,cam,850,940)
hand.hide_render=True
head.rotation_euler=(0,0,0)
head.location=(0,0,0)
for layer in (helmet,optics,fine):layer.hide_render=False
for key,cam in [('Front',front),('Side',side),('Top',plan),('Helmet',oblique)]:
    render(key,cam,1050,1050)
