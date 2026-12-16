"""Build the editable rolled drawing from the 07 portrait."""
from pathlib import Path
from math import sin, cos, pi, exp
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
scene.name = 'HH 09 | Workshop drawing'
bpy.context.preferences.filepaths.save_version = 0
assembly = bpy.data.objects['Workshop assembly']
bib = bpy.data.objects['Drawing'].users_collection[0]
for name in ['Drawing', 'Paper edge', 'Rim.002', 'Rim.003', 'Rim.004']:
    ob = bib.objects[name]
    bpy.data.objects.remove(ob, do_unlink=True)

paper = bpy.data.collections.new('12 • Rolled drawing')
scene.collection.children.link(paper)
anchor = bpy.data.objects.new('Drawing | placement', None)
paper.objects.link(anchor)
anchor.parent = assembly
anchor.location = (-81, -291, -630)
anchor.empty_display_size = 12

def place(ob):
    paper.objects.link(ob)
    ob.parent = anchor
    return ob

def pigment(name, code):
    color = [int(code[i:i+2],16)/255 for i in (0,2,4)]
    linear = tuple(((v+.055)/1.055)**2.4 for v in color)+(1,)
    material = bpy.data.materials.new(name)
    material.diffuse_color = linear
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    emission = nodes.new('ShaderNodeEmission')
    emission.inputs[0].default_value = linear
    out = nodes.new('ShaderNodeOutputMaterial')
    out.location.x = 300
    material.node_tree.links.new(emission.outputs[0],out.inputs[0])
    return material

cream = pigment('Drawing | warm white','FFFAE9')
shade = pigment('Drawing | turned edge','E4DACA')
inside = pigment('Drawing | inner fold','E0CEB4')
core = pigment('Drawing | deep ochre','9D786E')
outline = pigment('Drawing | graphite','42344D')
width_axis = Vector((.944,0,-.330)).normalized()
down = Vector((-.330,0,-.944)).normalized()
turns = 2.12
span = turns * 2*pi
end_angle = -2.40

def point(angle, depth, offset=0):
    # The cross section flattens where the document enters the pocket.
    winding = (angle - end_angle + span)/span
    flare = exp(-((angle-end_angle)/.30)**2)
    radius = 12 + 34*winding + 4*flare + offset
    distance = depth + 9*(winding-.57) - 6*flare + 1.6*sin(2*angle+.32)
    t = min(1,max(0,distance/126))
    bend = t*t*(3-2*t)
    pitch = .355*(1-bend)+.035
    rear = Vector((.330*pitch,1,.944*pitch)).normalized()
    along = down*distance + Vector((0,29*bend,0))
    return along + width_axis*(radius*cos(angle)*(1-.084*bend)) + rear*(radius*sin(angle)*(.905-.568*bend))

def stroke(name,points,material,width,cyclic=False):
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=width
    data.bevel_resolution=2
    path=data.splines.new('POLY')
    path.points.add(len(points)-1)
    for control,p in zip(path.points,points):
        control.co=(*p,1)
    path.use_cyclic_u=cyclic
    data.materials.append(material)
    return place(bpy.data.objects.new(name,data))

cols,rows=360,48
angles=[end_angle-span+i*span/cols for i in range(cols+1)]
depths=[185*j/rows for j in range(rows+1)]
vertices=[point(a,d) for d in depths for a in angles]
quads=[]
colors=[]
for j in range(rows):
    for i,a in enumerate(angles[:-1]):
        k=j*(cols+1)+i
        quads.append((k,k+cols+1,k+cols+2,k+1))
        if a<end_angle-2*pi:
            colors.append(3 if a<end_angle-3.44*pi or (j>5 and sin(a)>0) else 2)
        elif cos(a)>.64 or sin(a)>.10:
            colors.append(1)
        else:
            colors.append(0)
mesh=bpy.data.meshes.new('Continuous spiral sheet')
mesh.from_pydata(vertices,[],quads)
mesh.update()
sheet=place(bpy.data.objects.new('Drawing | spiral',mesh))
for material in [cream,shade,inside,core,outline]:
    mesh.materials.append(material)
for poly,color in zip(mesh.polygons,colors):
    poly.material_index=color
    poly.use_smooth=True
thickness=sheet.modifiers.new('Paper stock','SOLIDIFY')
thickness.thickness=.78
thickness.offset=0
thickness.material_offset_rim=4
stroke('Drawing | spiral lip',[point(a,0) for a in angles],outline,1.17)
stroke('Drawing | loose edge',[point(end_angle,d) for d in depths],outline,1.30)
for angle in (-pi,-2*pi):
    stroke('Drawing | silhouette',[point(angle,d) for d in depths],outline,1.27)

def evaluated_surface(ob):
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data=evaluated.to_mesh()
    try:
        return BVHTree.FromPolygons([evaluated.matrix_world @ v.co for v in data.vertices],
                                    [list(p.vertices) for p in data.polygons])
    finally:
        evaluated.to_mesh_clear()

bpy.context.view_layer.update()
roll=evaluated_surface(sheet)
for name in ['Gusset pocket','Pocket • double turn','Inner patch','Bib • bias folds','Suspender']:
    contact=roll.overlap(evaluated_surface(bpy.data.objects[name]))
    print(name, len(contact),flush=True)
    assert not contact, name

bpy.ops.object.select_all(action='DESELECT')
anchor.select_set(True)
bpy.context.view_layer.objects.active=anchor
scene.render.filepath='//looks/Studio_'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HH_09_Studio.blend'),compress=True)
scene.render.resolution_percentage=65
scene.render.filepath=str(root/'looks/02_Studio.png')
bpy.ops.render.render(write_still=True)
scene.render.resolution_percentage=100
scene.render.resolution_x=scene.render.resolution_y=840
cam=scene.camera.copy()
cam.data=cam.data.copy()
scene.collection.objects.link(cam)
target=Vector((-112,-268,-696))*.0005
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=36*(target-cam.location).length/(330*.0005)
scene.camera=cam
scene.render.filepath=str(root/'looks/Pocket.png')
bpy.ops.render.render(write_still=True)
