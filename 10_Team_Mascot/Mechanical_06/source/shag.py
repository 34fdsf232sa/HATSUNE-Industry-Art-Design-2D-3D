from mathutils import Vector
sys.path.insert(0,str(root.parent/'Mechanical_04/source'))
from studio import mesh as make_mesh,tube,flat,mat as toon
slate=toon('Dusty slate','77798C')
deep=toon('Undercut','535571')
pencil=flat('Graphite lock','423957')
for item in list(hair.objects):
    if item.name.startswith(('Bangs','Hair light')) or (item.name.startswith('Strand line') and item.data.splines[0].bezier_points[0].co.z==144):
        bpy.data.objects.remove(item,do_unlink=True)
    elif item.type=='MESH':
        if item.data.materials[0].name.startswith('slate'):item.data.materials[0]=slate
        if item.data.materials[0].name.startswith('inner hair'):item.data.materials[0]=deep

def place(ob):
    for c in list(ob.users_collection):c.objects.unlink(ob)
    hair.objects.link(ob)
    ob.parent=head
    return ob

def lock(coords,shade,thickness=.36):
    verts=[]
    count=12
    for i,(x,y,z,w) in enumerate(coords):
        direction=Vector(coords[min(len(coords)-1,i+1)][:3])-Vector(coords[max(0,i-1)][:3])
        side=Vector((-direction.z,0,direction.x)).normalized()
        for j in range(count):
            a=2*pi*j/count
            verts.append(Vector((x,y,z))+w*(side*cos(a)+Vector((0,-thickness*sin(a),0))))
    quads=[]
    for i in range(len(coords)-1):
        for j in range(count):
            a=i*count+j
            b=i*count+(j+1)%count
            quads.append((a,a+count,b+count,b))
    ob=place(make_mesh('Choppy bob',verts,quads,shade,True,2))
    ob.data.materials.append(bpy.data.materials['Ink Edge'])
    mod=ob.modifiers.new('Ink • tapered','SOLIDIFY')
    mod.thickness=-1.34
    mod.offset=-1
    mod.use_flip_normals=True
    mod.use_rim=False
    mod.material_offset=1
    place(tube('Hair pencil',[(x,y-w*thickness-1,z,.04 if i in [0,len(coords)-1] else .92) for i,(x,y,z,w) in enumerate(coords)],1.05,pencil))

for i,(x,u,v,end,w) in enumerate([
    (-164,-178,-230,-40,35),(-156,-169,-191,-122,32),(-125,-149,-182,-55,39),
    (-96,-135,-163,-21,42),(-75,-106,-145,4,26),(-62,-62,-27,-47,37),
    (-54,-26,-8,-95,39),(-20,7,1,-80,32),(-4,22,56,-64,28),
    (15,41,70,-14,25),(39,78,112,1,33),(88,127,160,-35,38),(137,165,141,-97,32)
]):
    y=-250+60*(abs(u)/181)**2
    lock([(x,-138,145,27),(x,y+35,94,w*1.14),(u,y,53,w),
          (u,y-7,(end+61)*.5,w*.83),(.43*u+.57*v,y-9,end+10,w*.37),(v,y+1,end,.6)],
         deep if i in (1,5,9,12) else slate)
for sign in [-1,1]:
    for j,(x,y,z,tip) in enumerate([(161,-177,-126,112),(180,-147,-163,124),(191,-121,-201,141),(211,-84,-212,245),(224,-62,-170,265)]):
        lock([(sign*(x+2),y+17,38,20),(sign*(x+16),y,-42,31),
              (sign*(x+8),y-9,z+36,22),(sign*(x-5),y-15,z+9,13),
              (sign*tip,y-25,z,.3)],slate if j!=1 else deep)
    for j in range(3):
        place(tube('Loose tips',[(sign*(192+7*j),-164,-46,.03),(sign*(212+7*j),-148,-119,1),
                    (sign*(197+11*j),-146,-176,.85),(sign*(173+j*25),-131,-206-j*8,.04)],1.7,pencil))
