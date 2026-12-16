from pathlib import Path
import bpy, json, struct, sys, tempfile
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / 'Sources'
OUT = ROOT / 'Preview'
OUT.mkdir(exist_ok=True)
scene = bpy.context.scene
head = bpy.data.objects['Head pose']
faces = next(c for c in scene.collection.children if c.name.startswith('03 '))
for old in list(faces.objects):
    bpy.data.objects.remove(old, do_unlink=True)


def material(label, info, image):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    link = mat.node_tree.links.new
    def node(kind,x,y):
        item=nodes.new('ShaderNode'+kind)
        item.location=(x,y)
        return item
    tex=node('TexImage',-850,120)
    tex.image=image
    tint=node('MixRGB',-520,120)
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1
    link(tex.outputs['Color'],tint.inputs[1])
    tint.inputs[2].default_value=info['pbrMetallicRoughness']['baseColorFactor']
    if any(tag in label for tag in ('Eyeline','Eyelash','Brow')):
        tint.inputs[2].default_value=(.096,.071,.145,1)
    color=tint.outputs[0]
    if 'SKIN' in label:
        tint.inputs[2].default_value=(1.025,.952,.914,1)
        geo=node('NewGeometry',-860,-330)
        light=node('VectorMath',-620,-320)
        light.operation='DOT_PRODUCT'
        link(geo.outputs['Normal'],light.inputs[0])
        light.inputs[1].default_value=(-.47,-.59,.66)
        mask=node('Math',-395,-320)
        mask.operation='LESS_THAN'
        mask.inputs[1].default_value=-.045
        link(light.outputs['Value'],mask.inputs[0])
        shade=node('MixRGB',-170,100)
        shade.blend_type='MULTIPLY'
        link(mask.outputs[0],shade.inputs[0])
        link(color,shade.inputs[1])
        shade.inputs[2].default_value=(.95,.755,.806,1)
        color=shade.outputs[0]
    emit=node('Emission',65,125)
    link(color,emit.inputs[0])
    shader=emit.outputs[0]
    if info['alphaMode']!='OPAQUE':
        trans=node('BsdfTransparent',60,-90)
        mix=node('MixShader',300,60)
        link(tex.outputs['Alpha'],mix.inputs[0])
        link(trans.outputs[0],mix.inputs[1])
        link(shader,mix.inputs[2])
        shader=mix.outputs[0]
    link(shader,node('OutputMaterial',560,90).inputs[0])
    return mat


def read_face(slug,label):
    raw=(SOURCES/(slug+'.vrm')).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    buf=memoryview(raw)[28+n:]
    def view(i):
        record=doc['bufferViews'][i]
        start=record.get('byteOffset',0)
        return buf[start:start+record['byteLength']]
    def array(i):
        a=doc['accessors'][i]
        cols={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),dtype=dtype,offset=a.get('byteOffset',0),count=a['count']*cols).reshape(-1,cols)
    parts=next(m for m in doc['meshes'] if m['name'].startswith('Face.'))['primitives']
    base=parts[0]
    assert all(p['attributes']==base['attributes'] for p in parts)
    # A VRM 0.x face looks down -Z with +Y up. Rotate to the workshop's -Y, +Z.
    def orient(points):
        return points[:,[0,2,1]]*np.array([-1.,1.,1.])
    original=orient(array(base['attributes']['POSITION']))
    slots=[array(p['indices']).reshape(-1,3) for p in parts]
    skin=original[np.unique(slots[7])]
    eyes=original[np.unique(slots[5])]
    scale=383/np.ptp(skin[:,0])
    center=np.array([skin[np.argmin(skin[:,2]),0],skin[:,1].min(),np.mean(eyes[:,2])])
    verts=(original-center)*scale+[0,-228,-58]
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(verts.tolist(),[],np.vstack(slots).tolist())
    mesh.update()
    uv=array(base['attributes']['TEXCOORD_0']).copy()
    uv[:,1]=1-uv[:,1]
    layer=mesh.uv_layers.new(name='Face UV')
    layer.data.foreach_set('uv',uv[np.vstack(slots).ravel()].ravel())
    obj=bpy.data.objects.new(label,mesh)
    faces.objects.link(obj)
    obj.parent=head
    meta=doc['extensions']['VRM']['meta']
    obj['Source']=slug+'.vrm'
    obj['Author']=meta['author']
    obj['License']=meta.get('otherLicenseUrl') or meta['licenseName']
    obj['SourceUrl']='https://opengameart.org/content/vroid-studio-cc0-models'
    images={}
    with tempfile.TemporaryDirectory() as td:
        for p,indices in zip(parts,slots):
            info=doc['materials'][p['material']]
            tex_idx=info['pbrMetallicRoughness']['baseColorTexture']['index']
            image_idx=doc['textures'][tex_idx]['source']
            if image_idx not in images:
                data=doc['images'][image_idx]
                dest=Path(td)/(slug+'_'+str(image_idx)+'.png')
                dest.write_bytes(view(data['bufferView']))
                image=bpy.data.images.load(str(dest))
                image.pack()
                image.filepath='//textures/'+dest.name
                images[image_idx]=image
            name=info['name'].split('_00_',1)[-1]
            mesh.materials.append(material(label+' '+name,info,images[image_idx]))
            obj.vertex_groups.new(name=name).add(np.unique(indices).tolist(),1,'REPLACE')
    mesh.polygons.foreach_set('material_index',np.repeat(np.arange(len(parts),dtype=np.int32),[len(s) for s in slots]))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    mesh.normals_split_custom_set_from_vertices(orient(array(base['attributes']['NORMAL'])).tolist())
    obj.shape_key_add(name='Basis')
    for name,morph in zip(base['extras']['targetNames'],base['targets']):
        key=obj.shape_key_add(name=name.split('Fcl_')[-1],from_mix=False)
        key.value=0.0
        delta=orient(array(morph['POSITION']))*scale
        key.data.foreach_set('co',np.asarray(verts+delta,dtype=np.float32).ravel())
    assert all(k.value==0 for k in mesh.shape_keys.key_blocks[1:])
    # Limit the ink shell to the outer skin, keeping it off eyelashes and irises.
    line=bpy.data.materials['Ink Edge']
    mesh.materials.append(line)
    inkgroup=obj.vertex_groups.new(name='Outline')
    inkgroup.add(np.unique(slots[7]).tolist(),1,'REPLACE')
    edge=obj.modifiers.new('Skin outline','SOLIDIFY')
    edge.vertex_group=inkgroup.name
    edge.thickness=-1.6
    edge.offset=-1
    edge.use_flip_normals=True
    edge.use_rim=False
    edge.material_offset=10
    obj.asset_mark()
    obj.asset_data.author=meta['author']
    obj.asset_data.description='VRoid / '+meta['title']+' / '+str(len(base['targets']))+' expression shapes'
    print(label,len(mesh.vertices),len(mesh.polygons),obj.asset_data.description,flush=True)
    return obj


presets=[('base_female','A Base Female'),('sendagaya_shino','B Shino'),('avatarsample_f','C Vita'),('avatarsample_g','D Victoria'),('avatarsample_e','E Vivi')]
models=[read_face(*pair) for pair in presets]

def select(index):
    for i,obj in enumerate(models):
        obj.hide_render=obj.hide_viewport=i!=index

cam=bpy.data.objects['01 | Inspection'].copy()
cam.data=cam.data.copy()
scene.collection.objects.link(cam)
cam.name='08 | Face test'
cam.location=Vector((-70,-3750,83))*.0005
target=Vector((-39,-65,-88))*.0005
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=36*(target-cam.location).length/(608*.0005)
scene.camera=cam
scene.render.resolution_x=scene.render.resolution_y=850
scene.eevee.taa_render_samples=10
bpy.context.preferences.filepaths.save_version=0
select(0)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=models[0]
models[0].select_set(True)
scene.render.filepath='//Preview/Face_'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Face_Studio.blend'),compress=True)
for i,obj in enumerate(models):
    select(i)
    scene.render.filepath=str(OUT/(obj.name[0]+'.png'))
    bpy.ops.render.render(write_still=True)

