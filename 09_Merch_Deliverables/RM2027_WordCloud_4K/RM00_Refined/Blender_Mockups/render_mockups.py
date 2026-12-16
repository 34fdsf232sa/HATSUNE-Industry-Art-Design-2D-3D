from math import cos, pi, sin, radians, hypot
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parent
PREVIEW = '--draft' in sys.argv


def shader(name, color, roughness, metallic=0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    return material, bsdf


def noise_bump(mat, bsdf, scale, strength, distance):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    uv = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 2
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = distance
    links.new(uv.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])


def image(name):
    asset = bpy.data.images.load(str(name), check_existing=True)
    asset.alpha_mode = 'STRAIGHT'
    return asset


def mousepad_material():
    fabric, bsdf = shader('Dye-sublimated black micro-weave', (.006,.006,.007), .68)
    bsdf.inputs['Specular IOR Level'].default_value = .035
    bsdf.inputs['Sheen Weight'].default_value = .045
    bsdf.inputs['Sheen Roughness'].default_value = .67
    nodes, links = fabric.node_tree.nodes, fabric.node_tree.links
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image(ROOT.parent/'Pad_3840x1707.png')
    tex.extension = 'EXTEND'
    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    noise_bump(fabric,bsdf,1700,.20,.00017)
    return fabric


def acrylic_materials():
    clear, bsdf = shader('Clear cast acrylic / IOR 1.49',(.993,.997,1),.027)
    bsdf.inputs['IOR'].default_value = 1.49
    bsdf.inputs['Transmission Weight'].default_value = 1
    printed, ink = shader('Rear UV color with localized white ink',(.75,.75,.75),.52)
    ink.inputs['Emission Strength'].default_value = .28
    nodes, links = printed.node_tree.nodes, printed.node_tree.links
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image(ROOT/'UV_color.png')
    tex.extension = 'CLIP'
    links.new(tex.outputs['Color'],ink.inputs['Base Color'])
    links.new(tex.outputs['Color'],ink.inputs['Emission Color'])
    transparent = nodes.new('ShaderNodeBsdfTransparent')
    mix = nodes.new('ShaderNodeMixShader')
    links.new(tex.outputs['Alpha'],mix.inputs[0])
    links.new(transparent.outputs[0],mix.inputs[1])
    links.new(ink.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0], nodes.get('Material Output').inputs['Surface'])
    return clear, printed


def outline(width, height, radius, steps=12):
    vertices = []
    for corner in range(4):
        start = corner*pi/2
        cx = (width/2-radius)*(1 if corner in (0,3) else -1)
        cy = (height/2-radius)*(1 if corner in (0,1) else -1)
        vertices.extend((cx+radius*cos(start+pi*i/(2*steps)),cy+radius*sin(start+pi*i/(2*steps)))
                        for i in range(steps+1))
    return vertices


def part(name, vertices, faces, materials):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    for mat in materials:
        mesh.materials.append(mat)
    return obj


def uv_xy(obj, width, height):
    uv = obj.data.uv_layers.new(name='Trim UV')
    for loop in obj.data.loops:
        x,y,_ = obj.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (x/width+.5,y/height+.5)


def slab(name, width, height, depth, radius, bevel, material, top=None):
    points = outline(width,height,radius)
    count = len(points)
    vertices = [(x,y,z) for z in (-depth/2,depth/2) for x,y in points]
    faces = [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    faces.extend((tuple(reversed(range(count))),tuple(range(count,2*count))))
    obj = part(name,vertices,faces,[material,top] if top else [material])
    for polygon in obj.data.polygons[:count]:
        polygon.use_smooth = True
    if top:
        obj.data.polygons[-1].material_index = 1
    uv_xy(obj,width,height)
    edge = obj.modifiers.new('Soft edge','BEVEL')
    edge.width,edge.segments,edge.limit_method = bevel,4,'ANGLE'
    edge.material = 0
    edge.harden_normals = True
    obj.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL').keep_sharp = True
    return obj


def stitches(mat):
    centerline = outline(.8974,.3974,.0087,18)
    pairs = list(zip(centerline,centerline[1:]+centerline[:1]))
    stitches = bpy.data.curves.new('Individual overlock stitches','CURVE')
    stitches.dimensions = '3D'
    stitches.bevel_depth = .00017
    stitches.bevel_resolution = 2
    next_stitch = .0007
    for (x,y),(ex,ey) in pairs:
        lengths = hypot(ex-x,ey-y)
        tx,ty = (ex-x)/lengths,(ey-y)/lengths
        while next_stitch < lengths:
            px,py = x+tx*next_stitch,y+ty*next_stitch
            s = stitches.splines.new('POLY')
            s.points.add(2)
            for point, along, outward, z in zip(s.points,(-.00040,0,.00039),(-.00082,.00018,.001),(.00403,.00416,.00347)):
                point.co = (px+along*tx+outward*ty,py+along*ty-outward*tx,z,1)
            next_stitch += .00215
        next_stitch -= lengths
    obj = bpy.data.objects.new('Black overlock stitching',stitches)
    bpy.context.scene.collection.objects.link(obj)
    stitches.materials.append(mat)


def make_pad():
    fabric = mousepad_material()
    rubber, bsdf = shader('Black rubber binding',(.012,.014,.017),.73)
    noise_bump(rubber,bsdf,510,.23,.00028)
    yarn, bsdf = shader('Black polyester thread',(.027,.030,.035),.61)
    bsdf.inputs['Sheen Weight'].default_value = .25
    pad=slab('Mousepad · 900 × 400 × 4 mm',.900,.400,.004,.010,.00072,rubber,fabric)
    pad.location.z = .002
    stitches(yarn)


def make_brick(x, y, angle, incline=0):
    clear, ink = acrylic_materials()
    solid = slab('Acrylic brick · 160 × 90 × 20 mm',.160,.090,.020,.002,.00045,clear)
    uv_outline = outline(.160,.090,.002)
    decal = part('Back-printed V2 artwork',[(a,b,-.01004) for a,b in uv_outline],
                 [tuple(range(len(uv_outline)))],[ink])
    uv_xy(decal,.160,.090)
    tilt = radians(incline)
    for obj in (solid,decal):
        obj.rotation_euler = Euler((pi/2-tilt,0,radians(angle)),'XYZ')
        obj.location = (x,y,.045*cos(tilt)+.010*sin(tilt)+.00010)


def area(name, location, target, power, sx, sy, color):
    data = bpy.data.lights.new(name,'AREA')
    data.energy, data.shape, data.size, data.size_y, data.color = power,'RECTANGLE',sx,sy,color
    light = bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(light)
    light.location = location
    light.rotation_euler = (Vector(target)-light.location).to_track_quat('-Z','Y').to_euler()


def scene_for(name, camera_at, target, span, delivered_size, studio_scale, brick=None, pad=False):
    scene = bpy.data.scenes.new(name)
    bpy.context.window.scene = scene
    scene.unit_settings.system = 'METRIC'
    if pad:
        make_pad()
    if brick:
        make_brick(*brick)
    table, bsdf = shader('Graphite studio surface',(.023,.028,.035),.63)
    noise_bump(table,bsdf,135,.22,.00028)
    r=6
    part('Studio surface',[(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[(0,1,2,3)],[table])
    world = bpy.data.worlds.new(name+' ambient')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.17,.20,.26,1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .24
    scene.world = world
    k=studio_scale
    for light_name,point,watts,sx,sy,color in [
        ('Key softbox',(-.65,-.60,1.05),72,.95,.63,(.83,.91,1)),
        ('Right bounce',(.81,-.07,.58),37,.39,.88,(.72,.83,1)),
        ('Back rim',(-.18,.81,.85),96,.99,.26,(.57,.75,1)),
        ('Warm front fill',(.35,-.80,.54),13,.52,.29,(1,.86,.71)),
    ]:
        area(light_name,tuple(v*k for v in point),(0,0,.025),.52*watts*k*k,sx*k,sy*k,color)
    cam = bpy.data.cameras.new(name)
    cam.type,cam.ortho_scale,cam.clip_start = 'ORTHO',span,.004
    camera=bpy.data.objects.new(name+' camera',cam)
    scene.collection.objects.link(camera)
    camera.location=camera_at
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera=camera
    scene.render.engine='CYCLES'
    scene.cycles.device='GPU'
    scene.cycles.samples=24 if PREVIEW else 112
    scene.cycles.max_bounces=14
    scene.cycles.transmission_bounces=10
    scene.cycles.transparent_max_bounces=12
    scene.cycles.use_denoising=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.12
    scene.render.resolution_x,scene.render.resolution_y=delivered_size
    scene.render.resolution_percentage=46 if PREVIEW else 100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath = str(ROOT/'draft_'/(name+'.png')) if PREVIEW else '//'+name+'.png'
    return scene


bpy.ops.wm.read_factory_settings(use_empty=True)
initial=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for device in prefs.devices:
    device.use=device.type=='OPTIX'
scenes=[
    scene_for('01_Desk_Set',(.23,-.95,.99),(.0,.082,0),1.115,(2560,1664),1.0,brick=(.235,.269,20,9),pad=True),
    scene_for('02_Mousepad',(.20,-.69,1.18),(0,0,0),1.043,(2560,1480),1.0,pad=True),
    scene_for('03_Acrylic',(.235,-.46,.128),(0,0,.046),.235,(2160,1440),.28,brick=(0,0,2)),
]
bpy.data.scenes.remove(initial)
bpy.context.window.scene=scenes[0]
for screen in bpy.data.screens:
    for view in screen.areas:
        if view.type=='VIEW_3D':
            view.spaces.active.region_3d.view_perspective='CAMERA'
if not PREVIEW:
    bpy.ops.file.pack_all()
    for asset in bpy.data.images:
        if asset.packed_file and asset.source == 'FILE':
            asset.filepath = '//' + Path(asset.filepath).name
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'RM2027_Product_Mockups.blend'))
for scene in scenes:
    bpy.context.window.scene=scene
    bpy.ops.render.render(scene=scene.name,write_still=True)
