"""Reopen check for the native 3D asset; test mirrored optical datum and nut clearance."""
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import combinations
root=Path(bpy.data.filepath).parent
sc=bpy.context.scene
bpy.context.view_layer.update()
mount=bpy.data.objects['Helmet seat'].matrix_world
a,b=[mount.inverted() @ bpy.data.objects[k+' optic'].matrix_world for k in ['Left','Right']]
assert (a.to_3x3().col[2]-b.to_3x3().col[2]).length<1e-4
assert abs(a.translation.x+b.translation.x)<.001
assert abs(a.translation.y-b.translation.y)<.001 and abs(a.translation.z-b.translation.z)<.001
print('Coincident height and parallel lens axes PASS')
assert not any(ob.type=='MESH' and ob.data.uv_layers and ob.name.startswith('Workshop_Ink') for ob in sc.objects)
print('3D object count',len(sc.objects),'packed fonts',[f.name for f in bpy.data.fonts if f.packed_file])
deps=bpy.context.evaluated_depsgraph_get()
def surface(ob):
    tmp=ob.evaluated_get(deps)
    mesh=tmp.to_mesh()
    try:
        # Base surface only. The inverted ink shell is a non-physical outline.
        return BVHTree.FromPolygons([tmp.matrix_world @ v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons if p.material_index==0])
    finally:
        tmp.to_mesh_clear()
held=surface(bpy.data.objects['Held nut'])
fingers=['Index','Middle','Ring','Little','Thumb']
shells=[]
for ob in sc.objects:
    if ob.type!='MESH' or ob.name.split(' ')[0] not in fingers:continue
    tested=surface(ob)
    if held.overlap(tested):print('NUT overlap',ob.name)
    if 'contact' in ob.name:
        print('Finger centre to nut (mm)',ob.name,round(1000*held.find_nearest(ob.matrix_world.translation)[-1],4))
    if any(term in ob.name for term in ('housing','pin','bush','axle','enamel','contact','grip','lame','nail guard','slant guard','knuckle guard')):
        shells.append((ob.name,tested))
for (name,mesh),(other,second) in combinations(shells,2):
    if name.split(' ')[0]!=other.split(' ')[0] and mesh.overlap(second):
        print('Digit intersection',name,other)

for name,bvh in shells:
    if not name.startswith(('Middle','Ring','Little')) or not any(k in name for k in ['grip','nail guard','housing']):continue
    for palm in ['Carpal shield','Palm heel pad','Thenar saddle','Dorsal shell','Palm core']:
        if bvh.overlap(surface(bpy.data.objects[palm])):print('PALM overlap',name,palm)

assert not any(o.type=='FONT' or o.name.startswith(('Woven label','Label seam','Label flag')) for o in sc.objects)
print('Chest nameplate removed: PASS')
print('Camera',sc.camera.name,sc.camera.data.lens)

for digit in fingers:
    parts=[o for o in sc.objects if o.name.startswith(digit+' • ')]
    print(digit,[(part,len([o for o in parts if part in o.name])) for part in ['pin','bush','axle','housing']])
