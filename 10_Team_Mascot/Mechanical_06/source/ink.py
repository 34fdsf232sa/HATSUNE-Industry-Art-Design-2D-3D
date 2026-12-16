"""A second UV set for manga marks and a separate gaze control for the eyes."""
kit=root.parents[1]/'08_Tools_And_MCP/Kits_Test/Beta_Check/repo'
sys.path.insert(0,str(kit))
from blender2dkits import canvas, core

def as_texture(name,paint,w,h):
    rgba=canvas.paint_to_layer(paint,h,w,'layer')
    core.write_png(str(root/'source'/(name+'.png')),rgba)
    values=rgba.astype(np.float32)/255
    rgb=values[:,:,:3]
    values[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return core.data_image(name,values)

def eye_paint(rgb):
    # Each eye has its own UV origin. The pupil follows the gaze slider.
    y,x=np.mgrid[:512,:1024]
    x=(x-512)/8
    y=(y-256)/8
    r=(x/26.1)**2+(y/32.5)**2
    rgb[:]=[1,.973,.928]
    rgb[y<-9]=[.908,.854,.877]
    rgb[r<1]=[.185,.153,.259]
    rgb[r<.82]=[.299,.306,.389]
    rgb[(r<.78)&(y>-6+.009*x*x)]=[.492,.535,.502]
    rgb[(r<.76)&(y>8+.012*x*x)]=[.578,.617,.541]
    rgb[(r<.72)&(y>16+.011*x*x)]=[.719,.737,.609]
    rgb[(x/5.3)**2+((y+3)/13.1)**2<1]=[.172,.142,.236]
    rgb[(x/3.2)**2+((y+5)/8.5)**2<1]=[.31,.289,.414]
    for j in range(8):
        a=.68+j*.245
        x0,y0=512+155*cos(a),256+191*sin(a)
        canvas.draw_line_aa(rgb,(x0,y0),(x0-25*cos(a),y0-30*sin(a)),(255,234,193),width=5,alpha=.34)
    for dx,dy,radius in [(-10,-10,2.3),(11,10,1.1)]:
        canvas.draw_filled_disc(rgb,512+dx*8,256+dy*8,radius*8,(255,252,237))

    return rgb

def marks(rgb):
    for s in (-1,1):
        for j in range(6):
            x=87+6*j
            y=105+abs(2-j)*1.25
            canvas.draw_line_aa(rgb,(800+4*s*x,4*(y+9)),(800+4*s*(x+5),4*(y+j%3)),(222,112,105),width=4,alpha=.70)
        for j in range(12):
            a=59+j*4.3
            z=95-.006*(a-76)**2
            canvas.draw_line_aa(rgb,(800+4*s*a,4*z),(800+4*s*(a+4.4),4*(95-.006*(a+4.4-76)**2)),(143,76,83),width=3,alpha=.44)
    canvas.draw_filled_disc(rgb,779,496,7.4,(255,255,245))
    y,x=np.mgrid[668:780,680:920]
    cover=np.clip((1-((x-800)/117)**2-((y-724)/53)**2)*2.4,0,1)[:,:,None]
    rgb[668:780,680:920]=rgb[668:780,680:920]*(1-cover)+np.array([1,.932,.886])*cover
    canvas.draw_filled_disc(rgb,800,724,34,(67,47,71))
    canvas.draw_filled_disc(rgb,800,724,28,(216,134,119))
    canvas.draw_filled_disc(rgb,798,729,21,(246,177,151))

    return rgb

def map_coords(name,values):
    layer=mesh.uv_layers.new(name=name)
    layer.data.foreach_set('uv',np.asarray(values[triangles.ravel()],dtype=np.float32).ravel())

def mapped_texture(nodes_tree,img,uvname):
    mapping=node(nodes_tree,'UVMap',-1180,345)
    mapping.uv_map=uvname
    image_node=node(nodes_tree,'TexImage',-850,355)
    image_node.image=img
    image_node.extension='EXTEND'
    nodes_tree.links.new(mapping.outputs[0],image_node.inputs[0])
    return image_node

face_uv=np.column_stack([.5+xyz[:,0]/400,1+xyz[:,2]/220])
map_coords('Ink accents',face_uv)
paint=mapped_texture(tree,as_texture('Cheek pencil',marks,1600,880),'Ink accents')
overlay=node(tree,'MixRGB',-320,415)
link(paint.outputs[1],overlay.inputs[0])
link(tint.outputs[0],overlay.inputs[1])
link(paint.outputs[0],overlay.inputs[2])
link(overlay.outputs[0],mix.inputs[1])

map_coords('Iris drawing',np.column_stack([.5+(xyz[:,0]-np.sign(xyz[:,0])*83)/128,.5+(xyz[:,2]+60)/64]))
iris_mat=bpy.data.materials.new('Lapwing | 2D Kits • gouache eyes')
iris_mat.use_nodes=True
eye_tree=iris_mat.node_tree
eye_tree.nodes.clear()
eye_tex=mapped_texture(eye_tree,as_texture('Iris ink',eye_paint,1024,512),'Iris drawing')
shift=node(eye_tree,'VectorMath',-1030,10)
shift.operation='ADD'
shift.label='Gaze • horizontal / vertical'
shift.inputs[1].default_value=(.038,.017,0)
eye_tree.links.new(eye_tex.inputs[0].links[0].from_socket,shift.inputs[0])
eye_tree.links.new(shift.outputs[0],eye_tex.inputs[0])
eye_emit=node(eye_tree,'Emission',-435,355)
eye_tree.links.new(eye_tex.outputs[0],eye_emit.inputs[0])
eye_tree.links.new(eye_emit.outputs[0],node(eye_tree,'OutputMaterial',-134,355).inputs[0])
mesh.materials.pop(index=1)
mesh.materials.append(iris_mat)
mesh.materials.append(bpy.data.materials['Ink Edge'])
edge.material_offset=2
eye_patches=np.concatenate([groups[i] for i in (103,109,113,114,115,116,125,126,127,128,129,130,131,132,133,134,135)])
mesh.polygons.foreach_set('material_index',np.isin(triangles[:,0],eye_patches).astype(np.int32))
mesh.uv_layers[0].active_render=True
mesh.uv_layers.active_index=0

# Deform the lips and their original linework together, including the mouth corners.
obj.shape_key_add(name='Basis')
smile=obj.shape_key_add(name='Quiet smile',from_mix=False)
for i,(x,y,z) in enumerate(xyz):
    if abs(x)<60 and -206<z<-135 and y<-157:
        lift=5.4*(abs(x)/22)**2*np.exp(-((abs(x)/28)**4)-((z+173)/14)**2)
        smile.data[i].co.z+=float(lift)
smile.value=0
lid=obj.shape_key_add(name='Focus',from_mix=False)
for i,(x,y,z) in enumerate(xyz):
    if 20<abs(x)<169 and -68<z<2 and y<-109:
        falloff=np.exp(-((abs(x)-89)/53)**4-((z+37)/19)**2)
        lid.data[i].co.z-=float(7*falloff)
lid.value=.04

# Smooth, conformal drawing surface over the recessed lip geometry.
# Its UV coordinates are in the same head-local space as the cheek marks.
def mouth_patch():
    width,height=41,23
    coords=[]
    coords_uv=[]
    quads=[]
    for row,z in enumerate(np.linspace(-197,-164,height)):
        for col,x in enumerate(np.linspace(-36,36,width)):
            y=-202.8+.009*x*x-.32*(z+181)
            coords.append((x,y,z))
            coords_uv.append((.5+x/400,1+z/220))
            if row and col:
                k=row*width+col
                quads.append((k-width-1,k-width,k,k-1))
    patch=make_mesh('Lapwing | Mouth ink',coords,quads,mat)
    for collection in list(patch.users_collection):collection.objects.unlink(patch)
    faces.objects.link(patch)
    patch.parent=head
    indices=np.array(quads).ravel()
    for label in ['Lapwing UV','Ink accents']:
        uv_layer=patch.data.uv_layers.new(name=label)
        samples=np.array(coords_uv,dtype=np.float32)[indices]
        if label=='Lapwing UV':samples[:]=(.59,.31)
        uv_layer.data.foreach_set('uv',samples.ravel())
    patch.data.uv_layers[0].active_render=True
mouth_patch()
