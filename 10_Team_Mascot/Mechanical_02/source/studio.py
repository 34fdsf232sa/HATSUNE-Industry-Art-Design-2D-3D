from pathlib import Path
from math import pi, sin, cos, sqrt, radians
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
TAU=2*pi


def rgb(code):
    code=code.strip('#')
    channels=[int(code[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in channels)+(1,)


def mat(name,code):
    color=rgb(code)
    key=name+' • '+code
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    material=bpy.data.materials.new(key)
    material.diffuse_color=color
    material.use_nodes=True
    tree=material.node_tree
    tree.nodes.clear()
    def node(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    surface=node('ShaderNodeNewGeometry',-850,200)
    dot=node('ShaderNodeVectorMath',-620,200)
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.47,-.59,.66)
    tree.links.new(surface.outputs['Normal'],dot.inputs[0])
    scale=node('ShaderNodeMath',-400,200)
    scale.operation='MULTIPLY_ADD'
    scale.inputs[1].default_value=.5
    scale.inputs[2].default_value=.5
    tree.links.new(dot.outputs[1],scale.inputs[0])
    ramp=node('ShaderNodeValToRGB',-210,200)
    cr=ramp.color_ramp
    cr.interpolation='CONSTANT'
    skin=code.lower() in ('ffe2d3','ffdfcc')
    shades=[(0,(.60,.43,.52)),(.28,(.85,.62,.65)),(.51,(1,1,1)),(.89,(1.03,1.03,1.02))] if skin else [(0,(.32,.31,.45)),(.28,(.58,.59,.74)),(.54,(.88,.90,.98)),(.76,(1,1,1)),(.968,(1.17,1.17,1.12))]
    cr.elements.remove(cr.elements[1])
    for t,ratios in shades:
        e=cr.elements[0] if t==0 else cr.elements.new(t)
        e.color=tuple(color[i]*ratios[i] for i in range(3))+(1,)
    tree.links.new(scale.outputs[0],ramp.inputs[0])
    facing=node('ShaderNodeLayerWeight',-400,-120)
    rim=node('ShaderNodeMath',-130,-130)
    rim.operation='GREATER_THAN'
    rim.inputs[1].default_value=.84
    tree.links.new(facing.outputs['Facing'],rim.inputs[0])
    mix=node('ShaderNodeMixRGB',100,140)
    tree.links.new(rim.outputs[0],mix.inputs[0])
    tree.links.new(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=rgb('16152B')
    emit=node('ShaderNodeEmission',320,140)
    tree.links.new(mix.outputs[0],emit.inputs[0])
    out=node('ShaderNodeOutputMaterial',530,140)
    tree.links.new(emit.outputs[0],out.inputs[0])
    return material


def flat(name,code):
    key='Ink '+name
    if key in bpy.data.materials:return bpy.data.materials[key]
    m=bpy.data.materials.new(key)
    m.diffuse_color=rgb(code)
    m.use_nodes=True
    tree=m.node_tree
    emit=tree.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value=m.diffuse_color
    tree.links.new(emit.outputs[0],tree.nodes['Material Output'].inputs[0])
    return m


def mesh(name,verts,faces,m,smooth=True,sub=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.materials.append(m)
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    if smooth:
        for p in data.polygons:p.use_smooth=True
    if sub:
        mod=obj.modifiers.new('Surface','SUBSURF')
        mod.levels=mod.render_levels=sub
    return obj


def tube(name,points,radius,m,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=3
    data.resolution_u=10
    line=data.splines.new('BEZIER')
    line.bezier_points.add(len(points)-1)
    for pt,co in zip(line.bezier_points,points):
        pt.co=co[:3]
        if len(co)>3:pt.radius=co[3]
        pt.handle_left_type=pt.handle_right_type='AUTO'
    line.use_cyclic_u=cyclic
    data.materials.append(m)
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    return obj


def ball(name,loc,axes,m,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc)
    obj=bpy.context.object
    obj.name=name
    obj.scale=axes
    obj.rotation_euler=rotation
    obj.data.materials.append(m)
    for face in obj.data.polygons:face.use_smooth=True
    return obj


def box(name,loc,dims,m,bevel=.004,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    obj=bpy.context.object
    obj.name=name
    for v in obj.data.vertices:
        for i in range(3):v.co[i]*=dims[i]
    obj.rotation_euler=rot
    obj.data.materials.append(m)
    if bevel:
        mod=obj.modifiers.new('Edge','BEVEL')
        mod.width=bevel
        mod.segments=3
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def loft(name,rows,m,sub=2,n=40,power=1):
    verts=[]
    faces=[]
    for z,x,y,rx,ry in rows:
        for i in range(n):
            a=TAU*i/n
            verts.append((x+rx*sin(a)*abs(sin(a))**(power-1) if sin(a) else x,y-ry*cos(a)*abs(cos(a))**(power-1) if cos(a) else y,z))
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    return mesh(name,verts,faces,m,True,sub)


def label(name,string,loc,size,m,angle=0):
    data=bpy.data.curves.new(name,'FONT')
    data.body=string
    data.font=bpy.data.fonts.load('C:/Windows/Fonts/JetBrainsMono-ExtraBold.ttf',check_existing=True)
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=size
    data.shear=.22
    data.extrude=.00045
    data.materials.append(m)
    obj=bpy.data.objects.new(name,data)
    obj.location=loc
    obj.rotation_euler=(pi/2,0,angle)
    bpy.context.collection.objects.link(obj)
    return obj
