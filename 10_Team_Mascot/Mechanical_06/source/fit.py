from pathlib import Path
import bpy, numpy as np, struct, json, sys
from mathutils import Vector
from math import radians, sin, cos, pi

root=Path(__file__).resolve().parents[1]
raw=(root/'source/vrc_lapwing.glb').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+size])
data=memoryview(raw)[28+size:]
def view(i):
    item=doc['bufferViews'][i]
    start=item.get('byteOffset',0)
    return data[start:start+item['byteLength']]
def read(i):
    a=doc['accessors'][i]
    kind={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    count={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    return np.frombuffer(view(a['bufferView']),dtype=kind,count=a['count']*count,offset=a.get('byteOffset',0)).reshape(-1,count)

scene=bpy.context.scene
head=bpy.data.objects['Head pose']
head.rotation_euler.x=radians(3.2)
head.rotation_euler.y=radians(-21)
head.rotation_euler.z=radians(-26)
faces=next(c for c in scene.collection.children if c.name.startswith('03 '))
hair=next(c for c in scene.collection.children if c.name.startswith('04 '))
for o in list(faces.objects):
    bpy.data.objects.remove(o,do_unlink=True)

def node(tree,name,x,y):
    item=tree.nodes.new('ShaderNode'+name)
    item.location=(x,y)
    return item

primitive=doc['meshes'][5]['primitives'][0]
attrs=primitive['attributes']
v=read(attrs['POSITION'])
triangles=read(primitive['indices']).reshape(-1,3)
uv=read(attrs['TEXCOORD_0']).copy()
uv[:,1]=1-uv[:,1]
xyz=(v[:,[0,2,1]]-[-.0127,4.362,62.21])*[54,-54,54]+[0,-238,-59]
mesh=bpy.data.meshes.new('Lapwing | Head • original topology')
mesh.from_pydata(xyz.tolist(),[],triangles.tolist())
mesh.update()
layer=mesh.uv_layers.new(name='Lapwing UV')
layer.data.foreach_set('uv',uv[triangles.ravel()].ravel())
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
obj=bpy.data.objects.new('Lapwing | Face',mesh)
faces.objects.link(obj)
obj.parent=head
credits=doc['asset']['extras']
for k,s in credits.items(): obj[k]=s
obj['Modifications']='Face extracted, fitted to HH workshop. New eye and cheek UV artwork, cel shader and expression keys.'
bpy.data.texts.new('CREDITS').write(json.dumps(credits,indent=2,ensure_ascii=False)+'\n'+obj['Modifications'])
arr=np.arange(len(v))
for a,b in zip(triangles.ravel(),np.roll(triangles,1,axis=1).ravel()):
    while arr[a]!=a:a=arr[a]
    while arr[b]!=b:b=arr[b]
    if a!=b:arr[max(a,b)]=min(a,b)
while not np.array_equal(arr,arr[arr]):arr=arr[arr]
groups=[np.where(arr==i)[0] for i in np.unique(arr)]
skin=max(groups,key=len)
def group(name,inds):
    obj.vertex_groups.new(name=name).add(inds.tolist(),1,'REPLACE')
group('Face contour',skin)
irises=[g for g in groups if len(g)==161 and v[g,1].mean()>61]
eye_ids=np.concatenate(irises)
group('Iris pair',eye_ids)

texfile=root/'source/Lapwing_face.jpg'
texfile.write_bytes(view(doc['images'][1]['bufferView']))
image=bpy.data.images.load(str(texfile))
image.pack()
mat=bpy.data.materials.new('Lapwing | paper and ink')
mat.use_nodes=True
tree=mat.node_tree
tree.nodes.clear()
link=tree.links.new
tex=node(tree,'TexImage',-750,80)
tex.image=image
tint=node(tree,'MixRGB',-390,80)
tint.blend_type='MULTIPLY'
tint.inputs[0].default_value=1
link(tex.outputs[0],tint.inputs[1])
tint.inputs[2].default_value=(1.13,.994,.924,1)
emit=node(tree,'Emission',120,80)
geo=node(tree,'NewGeometry',-720,-310)
dot=node(tree,'VectorMath',-500,-300)
dot.operation='DOT_PRODUCT'
dot.inputs[1].default_value=(-.54,-.67,.51)
link(geo.outputs['Normal'],dot.inputs[0])
threshold=node(tree,'Math',-290,-310)
threshold.operation='LESS_THAN'
threshold.inputs[1].default_value=-.12
link(dot.outputs['Value'],threshold.inputs[0])
mix=node(tree,'MixRGB',-95,70)
mix.blend_type='MULTIPLY'
link(threshold.outputs[0],mix.inputs[0])
link(tint.outputs[0],mix.inputs[1])
mix.inputs[2].default_value=(.965,.795,.815,1)
link(mix.outputs[0],emit.inputs[0])
link(emit.outputs[0],node(tree,'OutputMaterial',340,80).inputs[0])
mesh.materials.append(mat)
mesh.materials.append(bpy.data.materials['Ink Edge'])
edge=obj.modifiers.new('Contour | skin only','SOLIDIFY')
edge.vertex_group='Face contour'
edge.offset=-1
edge.thickness=-1.7
edge.use_flip_normals=True
edge.use_rim=False
edge.material_offset=1

exec(compile((root/'source/shag.py').read_text(encoding='utf8'),'shag.py','exec'))

for part in ['ink.py','aerial.py','cloth.py']:
    exec(compile((root/'source'/part).read_text(encoding='utf8'),part,'exec'))
def camera(name,pos,target,span):
    cam=bpy.data.objects['01 | Inspection'].copy()
    cam.data=cam.data.copy()
    scene.collection.objects.link(cam)
    cam.name=name
    cam.location=Vector(pos)*.0005
    aim=Vector(target)*.0005
    cam.data.lens=36*(aim-cam.location).length/(span*.0005)
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    return cam
close=camera('08 | Lapwing',(-70,-3750,83),(-68,-45,6),903)
front=camera('09 | Front',(-1350,-3400,40),(-34,-55,7),876)
turn=camera('10 | Turn',(1510,-2970,-30),(-45,-63,8),905)
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//renders/Workshop_'
scene.name='HH 06 | Lapwing'
scene.camera=bpy.data.objects['01 | Inspection']
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_06.blend'),compress=True)
if '--sample' in sys.argv:
    scene.eevee.taa_render_samples=10
    scene.render.resolution_x,scene.render.resolution_y=1240,1488
    scene.render.filepath=str(root/'renders/Sample.png')
    bpy.ops.render.render(write_still=True)
    sys.exit(0)
if '--save' in sys.argv: sys.exit(0)
scene.eevee.taa_render_samples=24
for cam,key in [(close,'Face'),(front,'Front'),(turn,'Turn')]:
    scene.camera=cam
    scene.render.resolution_x=scene.render.resolution_y=1400
    scene.render.filepath=str(root/'renders'/(key+'.png'))
    bpy.ops.render.render(write_still=True)
