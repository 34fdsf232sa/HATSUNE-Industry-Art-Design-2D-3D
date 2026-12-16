"""Twin enamel blade aerials on articulated pivots."""
sys.path.insert(0,str(root.parent/'Mechanical_04/source'))
from studio import box
from mathutils import Euler
crown=bpy.data.objects['Helmet seat']
parts=bpy.data.collections.new('10 • Signal fins')
scene.collection.children.link(parts)
def attach(part,pivot):
    for current in list(part.users_collection):current.objects.unlink(part)
    parts.objects.link(part)
    part.parent=pivot
    return part
def block(name,loc,size,paint,bevel):
    return attach(box(name,loc,size,bpy.data.materials[paint],bevel),pivot)
def pin(name,loc,radius,depth,paint):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius,depth=depth,location=loc,rotation=(pi/2,0,0))
    part=bpy.context.object
    part.name=name
    part.data.materials.append(bpy.data.materials[paint])
    part.modifiers.new('Edge','BEVEL').width=1.5
    return attach(part,pivot)
navy='bakelite • 3B3451'
enamel='baked enamel • F59948'
cream='ivory • FBD5A7'
amber='copper • C77842'
for side in [-1,1]:
    pivot=bpy.data.objects.new('Fin hinge L' if side<0 else 'Fin hinge R',None)
    parts.objects.link(pivot)
    pivot.parent=crown
    pivot.location=(side*154,-34,281)
    pivot.rotation_euler=Euler((radians(8),side*radians(23),side*radians(15)))
    block('Foot',(0,0,-16),(71,77,35),navy,9)
    block('Hinge saddle',(0,0,-7),(65,69,27),amber,7)
    block('Receiver',(0,0,15),(46,47,52),navy,8)
    pin('Pivot',(0,-24,12),19,12,enamel)
    pin('Rivet',(0,-31,12),10,4,navy)
    pin('Bolt',(0,-34,12),5,3,cream)
    block('Fin housing',(0,0,79),(44,32,108),navy,8)
    block('Fin enamel',(0,-2,80),(39,32,101),enamel,7)
    block('Ceramic cap',(0,-2,108),(40,33,21),cream,3)
    block('Cap stripe',(0,-2,93),(40,33,6),navy,2)
    for k in range(3):
        block('Vent',(0,-19,53+10*k),(22,3,4),navy,1.2)
hero=bpy.data.objects['01 | Inspection']
hero.location.z+=.0005*54
hero.data.lens*=.938
