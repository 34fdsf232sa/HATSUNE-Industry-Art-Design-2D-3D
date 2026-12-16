from pathlib import Path
from math import sin, cos, pi, radians, exp
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source'))
scene=bpy.context.scene
master=bpy.data.objects['Workshop assembly']
bpy.context.preferences.filepaths.save_version=0
scale=master.matrix_world.inverted()
def collider(obj):
    evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=evaluated.to_mesh()
    try:
        tr=scale @ evaluated.matrix_world
        return BVHTree.FromPolygons([tr@v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons if not mesh.materials[p.material_index].name.startswith('Ink Edge')])
    finally:
        evaluated.to_mesh_clear()
wear=['Wool pullover','Slouched neckband','Relaxed sleeve','Bib • bias folds']
bpy.context.view_layer.update()
shells={name:collider(bpy.data.objects[name]) for name in wear}
def sample(x,theta):
    radial=Vector((0,-cos(theta),sin(theta)))
    center=Vector((x,-8,-563))
    hits=[]
    for name,tree in shells.items():
        hit=tree.ray_cast(center+radial*450,-radial,430)[0]
        if hit is not None:hits.append(((hit-center).dot(radial),name))
    return max(hits,default=(0,'none'))
if '--survey' in sys.argv:
    for angle in range(-20,221,10):
        print(angle,' '.join(str(int(rad))+n[0] for rad,n in [sample(x,radians(angle)) for x in [30,70,100,125,152,180,206,232,254]]))
    for o in scene.collection.children:
        if o.name.startswith(('05 ','06 ')):print(sorted(set(p.name.split('.')[0] for p in o.objects)))
    sys.exit(0)
sys.path.insert(0,str(root.parent/'Mechanical_04/source'))
from studio import box,mesh,tube,flat,rgb
from fable_light import setup,FABRIC
setup(scene)
scene.eevee.shadow_pool_size='256'
scene.eevee.shadow_resolution_scale=1.0
scene.render.use_simplify=True
scene.render.simplify_subdivision_render=2
for curve in bpy.data.curves:
    curve.bevel_resolution=min(curve.bevel_resolution,2)
    curve.resolution_u=min(curve.resolution_u,8)
scene.render.use_compositing=False
scene.render.use_sequencer=False
scene.eevee.use_raytracing=False

def group(name):
    collection=bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection

strap_group=group('14 • Shoulder webbing')
def move(ob,collection=strap_group):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    collection.objects.link(ob)
    ob.parent=master
    return ob

def edge(ob,width):
    idx=len(ob.data.materials)
    ob.data.materials.append(bpy.data.materials['Ink Edge'])
    outline=ob.modifiers.new('Ink silhouette','SOLIDIFY')
    outline.use_flip_normals=True
    outline.use_rim=False
    outline.offset=-1
    outline.thickness=-width
    outline.material_offset=idx
    return ob

def uv_map(data,coords):
    layer=data.uv_layers.new(name='Tailor UV')
    layer.data.foreach_set('uv',np.asarray(coords,dtype=np.float32).ravel())
    layer.active_render=True

def sleeve_uv(ob,cols,circumference,repeat,vertical):
    data=ob.data
    positions=np.array([v.co[:] for v in data.vertices]).reshape(-1,cols,3)
    distances=np.linalg.norm(np.diff(positions,axis=0),axis=2).mean(axis=1)
    lengths=np.cumsum(np.r_[0,distances])
    coords=[]
    for face in data.polygons:
        ids=list(face.vertices)
        wrap=any(i%cols==0 for i in ids) and any(i%cols==cols-1 for i in ids)
        for i in ids:
            row,col=divmod(i,cols)
            if wrap and col==0:col=cols
            coords.append((col/cols*circumference/repeat,vertical*lengths[row]/repeat))
    uv_map(data,coords)

def grid_uv(ob,repeat):
    coords=[]
    for loop in ob.data.loops:
        x,y,z=ob.data.vertices[loop.vertex_index].co
        coords.append(((x+.13*y)/repeat,z/repeat))
    uv_map(ob.data,coords)

def grid(name,rows,material,depth,bevel=1.4,collection=strap_group):
    n=len(rows[0])
    verts=[p for row in rows for p in row]
    faces=[(i,i+1,i+n+1,i+n) for j in range(len(rows)-1) for i in range(j*n,j*n+n-1)]
    ob=move(mesh(name,verts,faces,material,True,1),collection)
    wall=ob.modifiers.new('Layer thickness','SOLIDIFY')
    wall.offset=0
    wall.thickness=depth
    if bevel:
        finish=ob.modifiers.new('Rolled edge','BEVEL')
        finish.width=bevel
        finish.segments=3
    return ob

exec(compile((root/'source/relief.py').read_text(encoding='utf8'),'relief.py','exec'))
exec(compile((root/'source/weaves.py').read_text(encoding='utf8'),'weaves.py','exec'))
exec(compile((root/'source/tailor.py').read_text(encoding='utf8'),'tailor.py','exec'))
exec(compile((root/'source/strap.py').read_text(encoding='utf8'),'strap.py','exec'))

credits=bpy.data.texts.get('CREDITS') or bpy.data.texts.new('CREDITS')
credits.use_fake_user=True
credits.write('''

HH 11 | Textile and light study
Yarn and twill maps / ambientCG
https://ambientcg.com/view?id=Fabric016
https://ambientcg.com/view?id=Fabric068
https://ambientcg.com/view?id=Fabric077
Reference boards
https://www.pinterest.com/hardmill/hardmill-rugged-aprons/
https://www.pinterest.com/carhartt/on-wednesdays-we-wear-bibs/
https://www.pinterest.com/aranwoollenmills/the-aran-collection/
Lighting and palette study with Claude Code Fable 5.2
''')
scene.name='HH 11 | Textile studio'
scene.render.filepath='//Views/Camera_'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.eevee.taa_render_samples=64
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
web.select_set(True)
bpy.context.view_layer.objects.active=web
scene.render.resolution_x=1700
scene.render.resolution_y=2040
scene.render.resolution_percentage=100
for camera in scene.collection.children['13 • Turnaround cameras'].objects:
    camera.data.ortho_scale=.833
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='CAMERA'
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
if '--save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_11.blend'),compress=True)
if '--save-only' in sys.argv:sys.exit(0)
scene.eevee.taa_render_samples=20
scene.render.resolution_percentage=53
for cam,name in [('01 | Inspection','Main'),('05_Left45','Angle'),('03_Left','Left')]:
    scene.camera=bpy.data.objects[cam]
    scene.render.filepath=str(root/'Views'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
