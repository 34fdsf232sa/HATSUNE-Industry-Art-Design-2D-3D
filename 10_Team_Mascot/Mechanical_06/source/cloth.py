"""Draped workwear. The pocket and seams follow the same cloth coordinates."""
from studio import mesh as surface_mesh, tube, mat as toon, flat
from math import exp, sqrt
bib=next(c for c in scene.collection.children if c.name.startswith('06 '))
assembly=bpy.data.objects['Workshop assembly']
for part in list(bib.objects):
    if part.name.startswith(('Suspender','Shoulder pad','Selvedge','Slider','Drawing','Rim','Paper edge')):
        continue
    bpy.data.objects.remove(part,do_unlink=True)

def dress(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    bib.objects.link(o)
    o.parent=assembly
    return o

def cotton(name,hexcode):
    fabric=toon(name,hexcode)
    graph=fabric.node_tree
    connect=graph.links.new
    output=next(n for n in graph.nodes if n.type=='EMISSION')
    base=output.inputs[0].links[0].from_socket
    tex=node(graph,'TexCoord',-780,-610)
    warp=node(graph,'TexWave',-460,-610)
    warp.bands_direction='X'
    warp.inputs['Scale'].default_value=53
    warp.inputs['Distortion'].default_value=1.9
    connect(tex.outputs['Generated'],warp.inputs[0])
    weft=node(graph,'TexWave',-460,-1000)
    weft.bands_direction='Z'
    weft.inputs['Scale'].default_value=45
    weft.inputs['Distortion'].default_value=2.0
    connect(tex.outputs['Generated'],weft.inputs[0])
    weave=node(graph,'Math',-190,-640)
    weave.operation='MULTIPLY'
    connect(warp.outputs[0],weave.inputs[0])
    connect(weft.outputs[0],weave.inputs[1])
    yarn=node(graph,'MixRGB',40,-545)
    yarn.blend_type='MULTIPLY'
    connect(weave.outputs[0],yarn.inputs[0])
    connect(base,yarn.inputs[1])
    yarn.inputs[2].default_value=(.84,.74,.76,1)
    connect(yarn.outputs[0],output.inputs[0])
    return fabric
red=cotton('Vermilion duck','D65C50')
pocket_red=cotton('Washed red','DA6155')
binding=cotton('Folded vermilion','D96553')
wine=flat('Seam depth','8C393D')
thread=flat('Flax','843949')
flash=flat('Crease glint','F57E60')
border=flat('Workwear outline','483047')
bib.objects['Shoulder pad'].data.materials[0]=red

def panel(name,fn,color,n,m,thick):
    verts=[fn(i/n,j/m) for j in range(m+1) for i in range(n+1)]
    quads=[]
    for j in range(m):
        for i in range(n):
            a=j*(n+1)+i
            quads.append((a,a+n+1,a+n+2,a+1))
    sheet=dress(surface_mesh(name,verts,quads,color,True,1))
    hem=sheet.modifiers.new('Cotton thickness','SOLIDIFY')
    hem.thickness=thick
    hem.offset=-1
    return sheet

def path(name,fn,color,r,count=32,dashes=0,depth=1.4):
    def point(t):
        x,y,z=fn(t)
        return (x,y-depth,z)
    if dashes:
        for i in range(dashes):
            dress(tube(name,[point((i+.12)/dashes),point((i+.69)/dashes)],r,color))
    else:
        dress(tube(name,[point(i/count) for i in range(count+1)],r,color))

def drape(u,t):
    a=u*2-1
    width=174+124*t**1.32+9*sin(4*pi*t)*t
    x=-76-70*t+width*a-14*(1-u)**3*sin(3*pi*t)
    z=-565-479*t-20*(1-a*a)*(1-t)**5-9*a*(1-t)+10*a*t
    z-=28*(1-u)**3*(1-t)**3+7*sin(3*pi*u+2)*exp(-8*t)
    y=-211-29*t+78*abs(a)**4.6
    # Bias folds radiate from the strap socket and bunch below the patch pocket.
    y+=13*exp(-((a-.63+.83*t)/.080)**2-(t/.26)**2)
    y-=8*exp(-((a-.47+.61*t)/.145)**2-(t/.3)**2)
    y+=13*exp(-((a+.70-.48*t)/.088)**2-((t-.15)/.19)**2)
    y-=9*exp(-((a+.57-.47*t)/.134)**2-((t-.21)/.20)**2)
    y+=7*sin(16*a+4*t)*t**2
    y+=12*exp(-((t-.82+.16*a)/.038)**2-((a+.56)/.44)**2)
    y-=9*exp(-((t-.87+.15*a)/.045)**2-((a+.56)/.41)**2)
    y+=12*exp(-((t-.48-.24*a)/.045)**2-((a-.72)/.32)**2)
    return Vector((x,y,z))

panel('Bib • bias folds',drape,red,96,72,8)
for side in (0,1):
    path('Bound side',lambda t:drape(side,t),border,2.3)
    path('Felled edge',lambda t:drape(.024+.952*side,t),wine,1.1)
    path('Edge stitch',lambda t:drape(.039+.922*side,t),thread,.98,dashes=32)
path('Rolled hem',lambda u:drape(u,1),border,2.25)
path('Top rim',lambda u:drape(u,0),border,2.35)
path('Turnback',lambda u:drape(u,.048),wine,1.42)
path('Topstitch',lambda u:drape(u,.032),thread,1.02,dashes=24)
path('Fold light',lambda u:drape(u,.009),flash,1.28)
path('Hem fold',lambda u:drape(u,.957),wine,1.3)
path('Hem thread',lambda u:drape(u,.971),thread,.74,dashes=38)

def pocket(u,t):
    a=2*u-1
    x=-135+137*a-45*t-13*a*t**8
    z=-740+9*a-9*(1-a*a)*(1-t)**3-180*t+10*abs(a)**9*t**6
    y=-274+32*abs(a)**3+11*t-10*(1-a*a)*cos(1.9*t)
    y+=5*sin(10*a+t*3)*(.2+.8*t*t)
    y-=9*exp(-((a-.3)/.34)**2-3*t*t)
    y+=9*exp(-((a+.77-.56*t)/.12)**2-((t-.18)/.34)**2)
    return Vector((x,y,z))

panel('Gusset pocket',pocket,pocket_red,65,44,6)
panel('Pocket • double turn',lambda u,t:pocket(u,.125*t)+Vector((0,-4,0)),binding,48,6,4)
for s in (0,1):
    path('Side welt',lambda t:pocket(s,t),border,1.95,depth=3)
    path('Pocket topstitch',lambda t:pocket(.036+.928*s,.05+.896*t),thread,1.02,dashes=15,depth=6)
path('Rounded pocket base',lambda u:pocket(u,1),border,2.1)
path('Pocket shadow',lambda u:pocket(u,.122),wine,1.6,depth=6)
path('Pocket fold',lambda u:pocket(u,0),border,2.1,depth=6)
path('Pocket highlight',lambda u:pocket(u,.018),flash,1.15,depth=6)
for t in (.084,.943):
    path('Running stitch',lambda u:pocket(.035+.93*u,t),thread,1.1,dashes=21,depth=6)
path('Pencil division',lambda t:pocket(.35,t),wine,1.28,depth=6)
path('Pencil thread',lambda t:pocket(.364,t),thread,.74,dashes=15,depth=6)
def button(pos,r):
    for depth,scale,paint in [(3,1,border),(6,.82,bpy.data.materials[amber]),(8,.42,bpy.data.materials[cream])]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=r*scale,depth=4,location=pos+Vector((0,-depth,0)),rotation=(pi/2,0,0))
        riv=dress(bpy.context.object)
        riv.name='Brass rivet'
        riv.data.materials.append(paint)
        riv.modifiers.new('Edge','BEVEL').width=1.2
for s in (.05,.95):
    button(pocket(s,.061)+Vector((0,-5,0)),7)
button(Vector((29,-248,-638)),15)
button(drape(.055,.075)+Vector((0,-5,0)),10)


# The upper patch sits behind the document roll and tucks into the lower pouch.
def inner(u,t):
    x=-231+204*u-35*t
    z=-650+8*u-11*sin(u*pi)-128*t
    y=-228+19*(1-u)**3-10*t-6*sin(u*pi)
    return Vector((x,y,z))
panel('Inner patch',inner,red,38,24,4)
path('Inner edge',lambda u:inner(u,0),border,1.55)
path('Inner piping',lambda t:inner(0,t),wine,1.5)
path('Inner stitch',lambda t:inner(.08,t),thread,.92,dashes=10)
path('Inner lip',lambda u:inner(.17+.83*u,.17),wine,1.05)
button(inner(.057,.09)+Vector((0,-6,0)),9)
button(pocket(.054,.90)+Vector((0,-5,0)),6)
for o in bib.objects:
    if o.name.startswith(('Drawing','Rim','Paper edge')):
        o.location+=Vector((-14,-39,0))
    if o.name.startswith(('Suspender','Slider','Selvedge','Shoulder pad')):
        o.location.y-=12
    if o.name.startswith('Drawing'):
        o.data.materials[0]=flat('Paper roll','FFF1CF')
for k,coords in enumerate([
    [(.055,.93),(.112,.79),(.146,.744)],
    [(.64,.024),(.594,.116),(.55,.147)],
    [(.921,.194),(.89,.293),(.847,.38)],
    [(.30,.931),(.397,.904),(.491,.933)],
    [(.07,.36),(.085,.409),(.082,.442)],
    [(.94,.72),(.852,.797),(.79,.934)]
]):
    dress(tube('Apron crease',[(*(drape(u,t)+Vector((0,-2,0))),w) for (u,t),w in zip(coords,[.04,1,.12])],1.67,wine))
body=next(c for c in scene.collection.children if c.name.startswith('05 '))
for o in list(body.objects):
    if o.name.startswith(('Slant pocket','Pocket stitch','Cuff detail')):
        bpy.data.objects.remove(o,do_unlink=True)
    elif o.name.startswith(('Cuff detail','Lower cuff','Right wrist')):
        o.location.y-=38
        if o.name.startswith(('Lower cuff','Cuff detail')):
            o.location.x+=5
            o.location.z+=4
        if o.name.startswith('Right wrist'):
            o.location.x-=9
            o.location.z-=28
            for vertex in o.data.vertices:
                if vertex.co.z<-962:
                    vertex.co.z=-1021+.23*(vertex.co.z+1007)
                    vertex.co.x+=8
    elif o.name.startswith(('Raised cuff','Fine rib','Rib seam')):
        o.location.z-=24
    elif o.name.startswith('Pen fold'):
        o.data.materials[0]=flat('Knit ink','59485E')

# Raycast the seam lines onto the evaluated garment. End each pen stroke at its own silhouette.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
def draw_on_sleeve(name,segments,radius,ink_color):
    ob=bpy.data.objects[name]
    tree=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    for control in segments:
        start,middle,end=[Vector((x,-620,z)) for x,z in control]
        points=[]
        for t in np.linspace(0,1,28):
            ray=(1-t)**2*start+2*(1-t)*t*middle+t*t*end
            hit,normal,face_index,dist=tree.ray_cast(ray-ob.location,Vector((0,1,0)))
            if hit is not None:
                points.append((*(hit+ob.location+Vector((0,-1,0))),.18+.82*sin(pi*t)**.52))
        if len(points)>4:
            dress(tube('Pressed wool line',points,radius,ink_color))
wool_pen=flat('Indigo wool shadow','645064')
draw_on_sleeve('Lower cuff',[[(x,-891-.82*(x-157)),(x-48,-914-.82*(x-157)),(x-79,-967-.82*(x-157))] for x in range(76,261,18)],1.5,wool_pen)
draw_on_sleeve('Relaxed sleeve',[
    [(108,-820),(208,-717),(348,-716)],[(126,-819),(197,-763),(330,-791)],
    [(183,-780),(326,-817),(361,-874)],[(243,-652),(268,-586),(275,-541)],
    [(157,-750),(191,-678),(242,-660)],[(297,-900),(321,-892),(354,-914)],
    [(296,-690),(325,-641),(370,-642)]],1.75,wool_pen)
draw_on_sleeve('Gathered elbow',[
    [(-572,-680),(-622,-731),(-599,-810)],[(-579,-831),(-522,-844),(-515,-874)],
    [(-466,-703),(-436,-744),(-471,-832)],[(-508,-724),(-442,-665),(-387,-693)],
    [(-561,-859),(-532,-865),(-515,-889)]],1.65,wool_pen)
draw_on_sleeve('Wool pullover',[
    [(-230,-486),(-174,-539),(-153,-563)],[(-149,-546),(-97,-486),(-35,-475)],
    [(-40,-523),(-27,-508),(-10,-493)]],1.46,wool_pen)
