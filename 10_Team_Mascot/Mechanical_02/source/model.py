"""HH workshop. Native geometry in metres, looking towards -Y."""
import sys
from pathlib import Path
from math import pi,sin,cos,radians,sqrt
import bpy
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from studio import loft,mesh,ball,box,mat,flat,tube,rgb,TAU
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='初音重工 • 工坊'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
scene.render.engine='BLENDER_EEVEE'
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.dither_intensity=0
scene.eevee.taa_render_samples=12
scene.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
ink=flat('Indigo','292338')
dark=mat('Bakelite','353246')
steel=mat('Satin nickel','A9A0A3')
gold=mat('Oxidised brass','CD8352')
orange=mat('Helmet enamel','FF994C')
light=mat('Rim','FFBC74')
cream=mat('Ivory plastic','FFE1AD')
ivory=flat('Warm white','FFF9ED')
red=mat('Vermilion','DB5140')
teal=mat('Patina','59BFB9')
hair=mat('Graphite blue','61657F')
deep=mat('Underlayer','464863')
sheen=mat('Silvery blue','898EA5')
skin=mat('Bisque','FFE2D3')
knit=mat('Oatmeal wool','EED1AE')
knitdark=mat('Rib knit','D4AB91')
seam=flat('Stitch','8A5C59')
glass=mat('Blue smoked glass','3D4A64')
lenslight=flat('Glass glint','BDDFE1')


def collect(name,fn):
    before=set(scene.objects)
    fn()
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    for obj in set(scene.objects)-before:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        group.objects.link(obj)
    return group


def cyl(name,point,radius,depth,m,axis=(0,-1,0),bev=.001,n=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=radius,depth=depth,location=point)
    obj=bpy.context.object
    obj.name=name
    obj.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(m)
    if bev:
        mod=obj.modifiers.new('Rolled edge','BEVEL')
        mod.width=bev
        mod.segments=3
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def rod(name,a,b,r,m):
    a,b=Vector(a),Vector(b)
    return cyl(name,(a+b)/2,r,(b-a).length,m,b-a,min(.001,r*.2),24)


def rim(name,point,r,wire,m,axis=(0,-1,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=10,major_radius=r,minor_radius=wire,location=point)
    obj=bpy.context.object
    obj.name=name
    obj.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(m)
    for p in obj.data.polygons:p.use_smooth=True
    return obj


def screw(x,y,z,r=.0035):
    cyl('Screw socket',(x,y,z),r,.0025,dark)
    cyl('Screw face',(x,y-.0014,z),.74*r,.0016,steel,bev=.0004)
    box('Slot',(x,y-.0024,z),(r,.0007,.0008),ink,.0002,(0,-.6,0))


def shell():
    # Wide front bill and an elliptical dome with a rolled, double-lipped edge.
    profile=[(.988,.086), (1.005,.09), (1,.104),(.979,.13),(.935,.155),(.85,.18),(.725,.201),(.54,.219),(.34,.228),(.14,.232),(.012,.233)]
    def point(a,r,z):
        return (.176*r*sin(a),.008-.181*r*cos(a),z-.009*r*max(0,cos(a))**3)
    verts=[point(TAU*i/96,r,z) for r,z in profile for i in range(96)]
    quads=[]
    for j in range(len(profile)-1):
        for i in range(96):
            a=j*96+i
            b=j*96+(i+1)%96
            quads.append((a,b,b+96,a+96))
    quads.append(tuple(range(len(verts)-96,len(verts))))
    cap=mesh('H01 • pressed dome',verts,quads,orange,True,2)
    cap.modifiers.new('Shell thickness','SOLIDIFY').thickness=.004
    for s in [-1,1]:
        for a in [.91,2.16]:
            tube('Pressed rib',[point(s*a,r+.007,z) for r,z in profile[1:-2]],.003,light)
    for r,z,wire,m in [(1,.096,.002,dark),(1,.103,.003,light)]:
        tube('Helmet belt',[point(TAU*i/48,r,z) for i in range(48)],wire,m,True)
    def brim(a,k):
        reach=max(0,cos(a))**4
        return ((.174+.014*k)*sin(a),.008-(.18+.009*k+.045*k*reach)*cos(a),.091-.010*reach-k*(.004+.009*reach))
    pts=[brim(TAU*i/128,k) for k in (0,1) for i in range(128)]
    faces=[(i,i+128,(i+1)%128+128,(i+1)%128) for i in range(128)]
    bill=mesh('H02 • sun bill',pts,faces,orange)
    bill.modifiers.new('Bill thickness','SOLIDIFY').thickness=.005
    for z,r,m in [(0,.0027,light),(-.004,.0016,ink)]:
        tube('Shield hem',[(x,y,h+z) for x,y,h in pts[128::4]],r,m,True)
    for s in [-1,1]:
        for i in range(4):
            angle=s*(1.17+i*.083)
            tube('Vent',[point(angle,r+.007,z) for r,z in [(.978,.13),(.957,.143),(.934,.155)]],.0042,dark)
        # Side support and articulated ear cups, mirrored against the median plane.
        for x,r,d,m in [(.153,.068,.028,dark),(.170,.066,.014,gold),(.183,.061,.019,orange),(.194,.053,.010,cream)]:
            cyl('H03 • hearing cup',(s*x,.005,-.01),r,d,m,(s,0,0),.004)
        rim('Ear seal',(s*.198,.005,-.01),.052,.002,dark,(s,0,0))
        for k in range(3):
            box('Acoustic slit',(s*.199,.005+(k-1)*.011,-.023),(.004,.004,.029),dark,.0017,(.21,0,0))
        for j in [-1,1]:
            arm=[(s*.175,j*.039,.119),(s*.191,j*.059,.069),(s*.197,j*.049,.019)]
            for a,b in zip(arm,arm[1:]):rod('H04 • fork',a,b,.0075,gold)
            for pos in arm:
                cyl('Hinge',pos,.011,.015,dark,(s,0,0))
                cyl('Hinge cap',Vector(pos)+Vector((s*.009,0,0)),.0065,.005,steel,(s,0,0))
        box('Fork base',(s*.165,0,.115),(.028,.103,.032),gold,.007)
        box('Fork pad',(s*.180,0,.115),(.007,.062,.022),orange,.003)
        for j in [-1,1]:
            cyl('Stop',(s*.185,j*.022,.115),.004,.004,ink,(s,0,0))
    for k in [-1,0,1]:
        tube('Crown vent',[(k*.014,-.087,.212),(k*.014,-.057,.221),(k*.014,-.028,.229)],.003,dark)
    box('Rear strap',(0,.184,.11),(.127,.015,.035),dark,.005)
    box('Rear buckle',(0,.194,.11),(.048,.009,.042),cream,.004)


def optics():
    # All axes are local to the bridge. The two linked barrels share dimensions.
    pivot=bpy.data.objects.new('OPTICS • common datum',None)
    scene.collection.objects.link(pivot)
    pivot.empty_display_size=.018
    pivot.location=(0,-.187,.146)
    for s in (-1,1):
        box('Bracket foot',(s*.053,-.154,.13),(.039,.047,.051),gold,.006)
        box('Shoe',(s*.053,-.173,.142),(.033,.032,.059),dark,.004)
    before=set(scene.objects)
    box('G01 • common carrier',(0,.0,0),(.197,.029,.090),dark,.014)
    box('G02 • cast frame',(0,-.008,0),(.192,.029,.085),light,.012)
    box('G03 • front plate',(0,-.023,0),(.178,.005,.073),gold,.008)
    box('G04 • top rail',(0,.0,.046),(.143,.022,.007),orange,.002)
    for s in (-1,1):
        x=s*.045
        tag='L' if s<0 else 'R'
        for y,r,d,m in [(-.027,.038,.009,ink),(-.034,.0365,.012,cream),(-.041,.034,.006,dark),(-.045,.0305,.003,glass)]:
            cyl('Barrel '+tag,(x,y,0),r,d,m,bev=.0015,n=80)
        rim('Inner bezel '+tag,(x,-.047,0),.0298,.00125,steel)
        cyl('Objective '+tag,(x,-.047,0),.0278,.0017,glass,bev=.0005,n=80)
        for offset,radius in [(-.014,.0042),(-.006,.00165)]:
            ball('Catchlight',(x+offset,-.0485,.014), (radius,.0007,radius),lenslight)
        tube('Reflected light',[(x+.024*cos(t),-.0487,.024*sin(t)) for t in (4.8,5.2,5.6,5.95)],.0011,teal)
        for up in (-1,1):
            screw(s*.086,-.025,up*.032)
        cyl('Side cap',(s*.099,0,0),.021,.012,gold,(s,0,0))
        cyl('Side pivot',(s*.106,0,0),.012,.005,dark,(s,0,0))
        cyl('Side bolt',(s*.11,0,0),.007,.004,steel,(s,0,0))
    for obj in set(scene.objects)-before:obj.parent=pivot
    for i in range(3):box('Indicator',(0,-.026,.011*(i-1)),(.007,.002,.004),ink,.0008)
    for obj in set(scene.objects)-before:obj.parent=pivot
    bpy.context.view_layer.update()
    a,b=[bpy.data.objects['Objective '+t].matrix_world for t in 'LR']
    assert abs(a.translation.x+b.translation.x)<1e-6
    assert (Vector(a.translation[1:])-Vector(b.translation[1:])).length<1e-6
    assert (a.to_3x3().col[2]-b.to_3x3().col[2]).length<1e-6
    print('OPTICS CHECK',tuple(a.translation),tuple(b.translation))

def portrait():
    loft('Face',[
        (-.143,0,-.075,.015,.027),(-.133,0,-.068,.050,.052),
        (-.112,0,-.043,.086,.092),(-.082,0,-.021,.116,.123),
        (-.043,0,-.009,.134,.138),(.012,0,0,.143,.149),
        (.077,0,.004,.144,.153),(.133,0,.008,.124,.128),(.17,0,.005,.051,.053)
    ],skin,2,64,.84)
    loft('Neck',[(-.265,0,.012,.079,.07),(-.202,0,.013,.054,.058),(-.136,0,.009,.048,.049),(-.064,0,.008,.066,.061)],skin)
    for s in [-1,1]:
        # Oval eye inlays follow the front cheek tangent.
        center=Vector((s*.060,-.140,-.027))
        rotation=(0,0,s*.31)
        local=Matrix.Rotation(s*.31,3,'Z')
        def at(x,y,z):
            return center+local@Vector((s*x,y,z))
        ball('Eye white',center,(.037,.0075,.029),ivory,rotation)
        for y,w,h,m in [(-.006,.0218,.028,ink),(-.0078,.0201,.026,flat('Iris','778988')),(-.009,.011,.018,flat('Pupil','374051'))]:
            ball('Iris',at(-.002,y,0),(w,.0028,h),m,rotation)
        ball('Sea glass',at(-.002,-.011,-.017),(.014,.002,.007),flat('Lower iris','B0C6AF'),rotation)
        for dx,dz,r in [(-.009*s,.013,.0053),(.011*s,-.009,.0023)]:
            ball('Eye shine',at(dx,-.013,dz),(r,.0018,r),ivory,rotation)
        def stroke(name,pts,width,color):
            tube(name,[(*at(x,-.012,z),r) for x,z,r in pts],width,color)
        stroke('Lash',[(-.038,.003,.16),(-.027,.023,.72),(-.009,.031,1),(.014,.030,1.18),(.033,.018,1.23),(.038,.003,.48),(.037,-.006,.02)],.0043,ink)
        stroke('Wing',[(.026,.022,.8),(.038,.022,.54),(.046,.027,.03)],.0036,ink)
        stroke('Lower lid',[(-.019,-.024,.1),(.002,-.029,.63),(.024,-.021,.55),(.031,-.016,.05)],.0016,ink)
        stroke('Brow',[(-.035,.054,.22),(-.01,.061,1),(.013,.060,.8),(.031,.052,.06)],.0028,deep)
        for i in range(3):
            dx=.011+i*.007
            stroke('Blush',[(dx,-.039,.18),(dx+.002,-.035,.85),(dx+.004,-.031,.05)],.0011,flat('Rouge','E69083'))
    ball('Nose tip',(0,-.145,-.066),(.006,.005,.004),skin)
    tube('Nose mark',[(-.003,-.150,-.065,.2),(0,-.150,-.068,1),(.002,-.149,-.068,.1)],.0012,seam)
    ball('Mouth line',(0,-.143,-.096),(.011,.002,.0066),seam)
    ball('Mouth',(0,-.144,-.0965),(.009,.002,.005),flat('Lip','F8AF99'))


def lock(name,pts,m,depth=.42):
    # Tapered closed ribbons follow a variable width spine.
    verts=[]
    faces=[]
    for i,(x,y,z,w) in enumerate(pts):
        delta=Vector(pts[min(i+1,len(pts)-1)][:3])-Vector(pts[max(0,i-1)][:3])
        side=Vector((-delta.z,0,delta.x)).normalized()
        for j in range(12):
            a=TAU*j/12
            verts.append(Vector((x,y,z))+w*(side*cos(a)+Vector((0,-depth*sin(a),0))))
    for i in range(len(pts)-1):
        for j in range(12):
            a=i*12+j
            b=i*12+(j+1)%12
            faces.append((a,a+12,b+12,b))
    faces.extend([tuple(range(12)),tuple(reversed(range(len(verts)-12,len(verts))))])
    mesh(name,verts,faces,m,True,2)


def haircut():
    ball('Bob core',(0,.048,.005),(.16,.140,.163),deep)
    for s in [-1,1]:
        for i in range(6):
            a=.32+i*.24
            x,y=sin(a)*.15,cos(a)*.135
            lock('Nape',[ (s*x*.73,y*.76,.11,.034),(s*x,y,.037,.046),(s*x,y,-.064,.040),(s*(x+.008),y-.009,-.124,.024),(s*(x+.029),y-.026,-.148+.012*(i%3),.0003)],hair if i%2 else deep,.78)
        for j in [0,1]:
            lock('Side lock',[(s*.115,-.076,.115,.035),(s*(.14-j*.012),-.096,.049,.029),(s*(.143-j*.011),-.094,-.030,.025),(s*(.120-j*.012),-.096,-.087,.011),(s*(.094-j*.005),-.123,-.082-.014*j,.0005)],hair if j else deep,.68)
    bangs=[(-.11,-.115,-.140,-.042),(-.085,-.102,-.124,.003),(-.063,-.075,-.10,.018),(-.054,-.036,-.061,.004),(-.019,-.022,.006,-.031),(.013,.027,-.004,-.017),(.025,.042,.069,.014),(.056,.081,.114,.013),(.091,.107,.128,-.018)]
    for i,(base,mid,end,bottom) in enumerate(bangs):
        y=-.158+.042*(abs(mid)/.12)**2
        z=.002*(i%2)
        lock('Fringe %02d'%i,[(base,-.094,.134,.011),(base,y+.014,.096,.034),(mid,y,.065+z,.031),(mid,y-.006,.027+bottom*.5,.020),(end,y-.013,bottom,.0006)],hair if i%3 else deep,.39)
        if i in (1,3,4,6,7):
            tube('Hair glint',[(mid-.010,y-.011,.058,.02),(mid-.004,y-.014,.051,1),(mid+.003,y-.014,.055,.13)],.0024,sheen)
    for s in (-1,1):
        for k in range(3):
            tube('Flyaway',[(s*.121,.05,-.026,.5),(s*(.148+.002*k),.049,-.095,1),(s*(.178-.005*k),.033,-.111-.012*k,.04)],.002,hair)
    for j in range(3):
        strand=[]
        for i in range(27):
            a=TAU*(i/8+j/3)
            t=i/26
            strand.append((.117+.066*t+.011*cos(a),-.035-.115*t+.012*sin(a),-.068-.172*t,1-.32*t))
        tube('Side plait',strand,.012,hair if j!=1 else deep)
    cyl('Braid tie',(.184,-.151,-.24),.019,.016,red,(.25,-.5,-1),.003)
    lock('Tail',[(.182,-.149,-.244,.010),(.196,-.169,-.263,.021),(.196,-.191,-.289,.012),(.18,-.198,-.308,.0005)],hair,.7)


def clothes():
    loft('Wool pullover',[(-.536,0,0,.213,.131),(-.493,0,0,.226,.141),(-.375,0,-.006,.224,.15),(-.310,0,0,.252,.147),(-.266,0,0,.222,.123),(-.218,0,0,.136,.102),(-.20,0,0,.095,.089)],knit,2,48,.91)
    for s in (-1,1):
        loft('Balloon sleeve',[
          (-.54,s*.269,-.050,.043,.054),(-.529,s*.275,-.052,.095,.106),
          (-.458,s*.280,-.050,.106,.114),(-.429,s*.275,-.04,.106,.111),
          (-.423,s*.264,-.04,.094,.099),(-.403,s*.262,-.038,.100,.106),
          (-.32,s*.225,0,.087,.113),(-.275,s*.207,0,.066,.073),(-.252,s*.19,0,.02,.036)],knit,2)
        for k in (0,1):
            tube('Fold',[(s*.298,-.135,-.446-.026*k,.05),(s*.268,-.155,-.425-.023*k,.77),(s*.239,-.141,-.382-.025*k,.1)],.0023,knitdark)
    loft('Roll neck',[(-.255,0,0,.135,.112),(-.243,0,0,.151,.122),(-.202,0,0,.129,.11),(-.168,0,0,.11,.091),(-.167,0,0,.095,.085)],knitdark)
    for i in range(34):
        a=TAU*i/34
        tube('Neck rib',[(rx*sin(a),-ry*cos(a),z) for z,rx,ry in [(-.248,.133,.110),(-.236,.143,.117),(-.205,.133,.108),(-.175,.113,.093)]],.004,knit)
    loft('Canvas bib',[(-.548,0,-.118,.201,.061),(-.536,0,-.119,.200,.065),(-.381,0,-.127,.169,.052),(-.366,0,-.126,.165,.049),(-.365,0,-.125,.164,.049)],red,2,48,.44)
    tube('Bib edge',[(-.16,-.147,-.368),(-.10,-.172,-.368),(0,-.176,-.368),(.108,-.172,-.368),(.16,-.147,-.368)],.003,gold)
    for s in (-1,1):
        tube('Strap',[(s*.144,-.157,-.380),(s*.170,-.11,-.284),(s*.164,-.007,-.238),(s*.15,.096,-.277),(s*.128,.134,-.475)],.022,red if s<0 else dark)
        cyl('Bib rivet',(s*.142,-.18,-.387),.009,.006,light)
    box('Brass buckle',(.165,-.150,-.320),(.058,.012,.041),gold,.007,(.32,0,0))
    box('Buckle inset',(.165,-.158,-.320),(.043,.009,.026),dark,.004,(.32,0,0))
    box('Chest pocket',(0,-.181,-.485),(.232,.017,.111),red,.013)
    box('Woven tape',(0,-.192,-.483),(.190,.005,.052),dark,.004)
    box('Orange selvage',(.09,-.196,-.483),(.011,.003,.051),orange,.001)
    for z in [-.432,-.536]:
        tube('Topstitch',[(-.106,-.192,z),(.106,-.192,z)],.0012,knitdark)
    for x in (-.1,.1):
        cyl('Pocket stud',(x,-.191,-.442),.0045,.004,light)
    cyl('Workshop drawing',(.053,-.170,-.406),.021,.095,cream,(.22,0,1),.001)
    rim('Paper roll',(.063,-.170,-.359),.016,.0017,gold,(.22,0,1))
    cyl('Hollow tube',(.063,-.170,-.358),.013,.002,knitdark,(.22,0,1))

def hand():
    loft('Raised sleeve',[(-.535,-.27,-.092,.047,.064),(-.519,-.278,-.119,.096,.105),(-.46,-.29,-.14,.107,.112),(-.397,-.303,-.155,.102,.109),(-.35,-.313,-.169,.079,.092),(-.337,-.31,-.169,.087,.09),(-.322,-.307,-.169,.075,.080)],knit)
    cyl('Knit cuff',(-.307,-.172,-.304),.074,.078,knitdark,(0,0,1),.012)
    for k in range(24):
        a=TAU*k/24
        cyl('Rib',(-.307+.072*sin(a),-.172+.072*cos(a),-.304),.007,.068,knit,(0,0,1),.004,12)
    cyl('Wrist liner',(-.307,-.172,-.254),.045,.058,dark,(0,0,1),.005)
    for z,r,m in [(-.24,.059,orange),(-.218,.053,dark),(-.204,.054,gold)]:
        cyl('Cuff ring',(-.307,-.172,z),r,.023,m,(0,0,1),.004)
    box('Palm armor',(-.306,-.175,-.164),(.111,.055,.108),orange,.021,(0,-.08,0))
    box('Dorsal plate',(-.31,-.203,-.17),(.082,.015,.064),light,.012,(0,-.08,0))
    for k in range(3):
        box('Plate groove',(-.331+.012*k,-.212,-.176),(.005,.003,.024),dark,.001,(0,.15,0))
    screw(-.284,-.213,-.186,.007)
    def finger(path):
        for i,(a,b) in enumerate(zip(path,path[1:])):
            axis=Vector(b)-Vector(a)
            obj=box('Articulated phalanx',(Vector(a)+Vector(b))/2,(.023,.026,axis.length+.004),orange if i%2==0 else light,.006)
            obj.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
            cyl('Knuckle',a,.0135,.028,gold,bev=.002)
            screw(a[0],a[1]-.015,a[2],.005)
        ball('Finger pad',path[-1],(.011,.012,.011),dark)
    finger([(-.34,-.173,-.127),(-.34,-.175,-.071),(-.31,-.175,-.028),(-.257,-.175,-.020)])
    finger([(-.264,-.176,-.158),(-.234,-.176,-.119),(-.238,-.175,-.083)])
    for j in range(3):
        x=-.323+.028*j
        y=-.202+j*.007
        finger([(x,y,-.13),(x+.003,y,-.092-.007*j),(x+.017,y+.029,-.097-.006*j),(x+.012,y+.044,-.121-.005*j)])
    verts=[]
    for y in [-.194,-.159]:
        for r in [.028,.013]:
            for k in range(6):
                a=TAU*k/6+.15
                verts.append((-.248+r*cos(a),y,-.052+r*sin(a)))
    faces=[]
    for i in range(6):
        j=(i+1)%6
        faces.extend([(i,j,j+6,i+6),(i+12,i+18,j+18,j+12),(i,i+12,j+12,j),(i+6,j+6,j+18,i+18)])
    nut=mesh('Hex nut',verts,faces,steel,False)
    bevel=nut.modifiers.new('Machined edge','BEVEL')
    bevel.width=.0015
    bevel.segments=2


def camera(name,at,target,span):
    data=bpy.data.cameras.new(name)
    data.type='ORTHO'
    data.ortho_scale=span
    data.clip_start=.005
    obj=bpy.data.objects.new(name,data)
    cameras.objects.link(obj)
    obj.location=at
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj


def render(name,cam,w,h):
    scene.camera=cam
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(ROOT/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)


helmet=collect('01   |   Helmet',shell)
optics_group=collect('02   |   Flip-up optics',optics)
head=collect('03   |   Face',portrait)
hair_group=collect('04   |   Hair',haircut)
body=collect('05   |   Knit and bib',clothes)
glove=collect('06   |   Hand and nut',hand)
cameras=bpy.data.collections.new('07   |   Cameras')
scene.collection.children.link(cameras)
front=camera('Front',(0,-3,.067),(0,0,.067),.5)
side=camera('Side',(3,0,.067),(0,0,.067),.53)
top=camera('Plan',(0,-.026,3),(0,-.026,0),.51)
beauty=camera('Portrait',(.41,-3,.01),(-.034,-.05,-.152),.89)
detail=camera('Three quarter',(1.5,-3,.62),(0,-.018,.059),.55)
for pos,power,size in [((-1,-2,3),98,2),((2,-1,.9),34,1.8),((0,2,1.7),90,1.4)]:
    lamp=bpy.data.lights.new('Study softbox','AREA')
    lamp.energy=power
    lamp.shape='DISK'
    lamp.size=size
    obj=bpy.data.objects.new('Studio',lamp)
    cameras.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
scene.camera=beauty
scene.render.resolution_x=1600
scene.render.resolution_y=1900
scene.render.filepath='//renders/'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'HH_Assembly.blend'))
draft='--draft' in sys.argv
scene.eevee.taa_render_samples=4 if draft else 16
if draft:
    render('draft',beauty,740,880)
else:
    render('portrait',beauty,1600,1900)
for group in [body,glove,head,hair_group]:group.hide_render=True
if draft:
    render('front_test',front,650,520)
    render('side_test',side,650,520)
else:
    render('optics',detail,1500,1190)
    for name,cam in [('front',front),('side',side),('top',top)]:
        render(name,cam,1200,1200)

