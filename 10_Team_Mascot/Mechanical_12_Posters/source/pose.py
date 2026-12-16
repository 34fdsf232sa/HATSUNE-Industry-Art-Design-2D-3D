from pathlib import Path
import sys, math, os
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix, Euler
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
STELLA=ROOT.parent/'Mechanical_12_Stella'
src=ROOT.parent/'Mechanical_11_Textile/HH_11_Apron.blend'
# Name, framing, camera, target, vertical field size, camera roll,
# head pitch, tilt, turn, raised forearm, wrist offset, gaze, focus.
shots={
    '01_Route':((1440,1800),(660,-2870,846),(-322,-30,-590),2700,4,
                (-8,-11,-12),(22,-23,-8),(-9,-14,10),(.089,.114),.48),
    '02_Overdrive':((1440,1800),(-895,-2180,-1020),(-223,-80,-437),2070,-11,
                    (-5,4,-11),(10,-12,2),(-8,-15,-14),(-.042,.008),.16),
    '03_Focus':((1440,1800),(452,-2200,-376),(-219,-100,-144),983,2,
                (15,-22,-17),(10,13,-8),(-9,-9,9),(.145,.192),.34),
    '04_LastShift':((1170,2080),(555,-2730,370),(-120,-90,-490),2250,0,
                    (13,-13,-20),(25,7,8),(-2,-7,10),(.089,.116),.72),
    '05_FieldKit':((1170,2080),(-730,-3220,-135),(-104,-61,-655),2490,0,
                   (-1,-6,-9),(10,0,-9),(-2,6,-10),(-.055,.015),.05),
    '06_Product':((1060,740),(1460,-2490,860),(0,-54,119),686,0,
                  (0,0,0),(0,0,0),(0,0,0),(0,0),0),
    '07_Macro':((1040,1310),(2440,-1220,300),(254,-88,48),386,0,
                (0,0,0),(0,0,0),(0,0,0),(0,0),0),
    '08_Eyes':((1030,960),(-600,-2640,-30),(-77,-175,-58),443,-7,
               (-3,-9,-14),(0,0,0),(0,0,0),(.0,.01),.1)
}

shots['03_Focus_Tilt'] = ((1440,1800),(452,-2200,-376),(-262,-100,-149),1070,2,
                          (15,-22,-17),(18,4,-4),(-2,16,-9),(.165,.188),.34)
shots['04_LastShift_Tilt'] = (*shots['04_LastShift'][:6], (18,-4,6), (-1,23,-4), (.089,.123), .72)

def rot(xyz):
    return Euler(tuple(map(radians,xyz))).to_matrix()
def transform_sleeve(o,pivot,matrix):
    def deform(p):
        return pivot+matrix@(p-pivot)
    where=o.location.copy()
    if o.name=='Gathered elbow':
        for v in o.data.vertices:
            p=v.co+where
            t=min(1,max(0,(p.z+854)/193))
            weight=t*t*(3-2*t)
            v.co=p.lerp(deform(p),weight)-where
        return
    o.location=deform(where)
    o.rotation_euler=(matrix@o.rotation_euler.to_matrix()).to_euler()
def charge():
    import ctypes
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(k,ctypes.c_uint64) for k in ('ram','free','commit','margin','va','vaFree','ext')]
    m=Memory()
    m.length=ctypes.sizeof(m)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        print('RAM free and available commit (MiB)',m.free>>20,m.margin>>20,flush=True)
        if min(m.free,m.margin)<2800*1024**2:
            raise RuntimeError('Memory headroom below 2800 MiB, stop before next scene.')

def frame(key,final):
    size,pos,target,span,roll,attitude,angle,wrist_angle,gaze,focus=shots[key]
    n=int(key[:2])
    home=ROOT if n<4 else STELLA
    sc=bpy.context.scene
    sc.name='HH • '+key
    bpy.context.preferences.filepaths.save_version=0
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.resolution_percentage=100 if final else 39
    sc.eevee.taa_render_samples=(72 if n==4 else 36) if final else 8
    sc.eevee.shadow_pool_size='128'
    if not final:
        sc.render.simplify_subdivision_render=1
    objs=bpy.data.objects
    master=objs['Workshop assembly']
    head=objs['Head pose']
    head.rotation_euler=rot(attitude).to_euler()
    if n==3:
        head['Aim']='Held nut'
    if n in (6,7):
        for c in sc.collection.children:
            c.hide_render=not c.name.startswith(('00 ','01 ','02 ','08 ','10 ','11 '))
        head.location=(0,0,0)
    else:
        # Preserve the socket inside the skull as the head tilts.
        socket=Vector((0,0,-155))
        head.location=Vector((33,-30,-176))-head.rotation_euler.to_matrix()@socket
        face=objs['Lapwing | Face']
        face.data.shape_keys.key_blocks['Focus'].value=focus
        iris=bpy.data.materials['Lapwing | 2D Kits • gouache eyes']
        shift=next(node for node in iris.node_tree.nodes if node.label.startswith('Gaze'))
        shift.inputs[1].default_value=(*gaze,0)
        # Keep the two tangent surfaces numerically distinct after rotating the assembly.
        axis=(objs['Index • contact'].location-objs['Thumb • contact'].location).normalized()
        objs['Index • contact'].location+=.012*axis
        objs['Thumb • contact'].location-=.012*axis
        pivot=Vector((-483,-96,-787))
        rotation=rot(angle)
        wrist=objs['Wrist • pronation']
        wrist.location=pivot+rotation@(wrist.location-pivot)
        wrist.rotation_euler=(rotation@rot(wrist_angle)).to_euler()
        for o in sc.objects:
            if o.name.startswith(('Raised cuff','Rib seam','Fine rib','Gathered elbow')):
                transform_sleeve(o,pivot,rotation)
            elif o.name.startswith(('Knit detail | raised elbow','Knit detail | raised cuff','Pen fold.004','Pen fold.005','Pressed wool line.018','Pressed wool line.019','Pressed wool line.020','Pressed wool line.021','Pressed wool line.022')):
                o.hide_render=True

        if n==4:
            sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.004
            for name,power,color,travel in [('Window | key',1.05,(1,.62,.33),(.65,.42,-.6)),('Bench | fill',.07,(.36,.51,.6),(-.3,.85,.12)),('Skylight | rim',3.25,(1,.77,.47),(.63,-.74,-.36))]:
                ob=objs[name]
                ob.data.energy=power
                ob.data.color=color
                ob.rotation_euler=Vector(travel).to_track_quat('-Z','Y').to_euler()
    if n in (4,6,7):
        # The moody cover and the equipment photographs need reflected highlights.
        for m in list(bpy.data.materials):
            if m.name.startswith(('Ink ','Drawing |')) or m.node_tree is None:continue
            tree=m.node_tree
            output=next((o for o in tree.nodes if o.type=='OUTPUT_MATERIAL'),None)
            if not output or not output.inputs[0].links:continue
            metal=m.name.startswith(('baked enamel','orange rim','copper','brushed alloy','blue grey','bakelite','ivory'))
            if n!=4 and not metal:continue
            emit=next((o for o in tree.nodes if o.type=='EMISSION'),None)
            if not emit:continue
            phys=tree.nodes.new('ShaderNodeBsdfPrincipled')
            phys.location=(1430,660)
            phys.inputs['Base Color'].default_value=m.diffuse_color
            if not metal and emit.inputs[0].is_linked:
                tree.links.new(emit.inputs[0].links[0].from_socket,phys.inputs['Base Color'])
            phys.inputs['Roughness'].default_value=.29 if metal else .78
            phys.inputs['Metallic'].default_value=.34 if metal else .0
            phys.inputs['Coat Weight'].default_value=.32 if metal else .0
            mixed=tree.nodes.new('ShaderNodeMixShader')
            mixed.location=(1800,400)
            mixed.inputs[0].default_value=(.47 if m.name.startswith(('Lapwing','Mouth','apricot')) else .87) if n==4 else .60
            tree.links.new(output.inputs[0].links[0].from_socket,mixed.inputs[1])
            tree.links.new(phys.outputs[0],mixed.inputs[2])
            tree.links.new(mixed.outputs[0],output.inputs[0])
        if n==4:
            for name,loc,color,power,diameter in [('Bench lamp',(.29,-.48,-.18),(1,.64,.36),1.38,.22),('Porthole',(-.24,.29,.24),(1,.69,.29),18,.46)]:
                data=bpy.data.lights.new(name,'AREA')
                data.energy=power
                data.shape='DISK'
                data.size=diameter
                data.color=color
                light=bpy.data.objects.new(name,data)
                bpy.data.collections['11 • Cel lighting'].objects.link(light)
                light.location=loc
                light.rotation_euler=(Vector((0,0,-.1))-light.location).to_track_quat('-Z','Y').to_euler()
    cam=sc.camera
    cam.name='Poster | '+key
    cam.location=Vector(pos)*.0005
    direction=Vector(target)-Vector(pos)
    cam.rotation_euler=(direction.to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_euler()
    cam.data.sensor_height=36
    cam.data.sensor_fit='VERTICAL'
    cam.data.lens=36*direction.length/span
    if key=='03_Focus_Tilt':
        lift=int(os.environ.get('HH_LIFT','0'))
        zoom=float(os.environ.get('HH_ZOOM','1.10'))
        cam.data.lens*=zoom
        cam.data.shift_y=-lift/1800
    else:
        cam.data.shift_y=0
    if final:
        sc.render.resolution_percentage=100
    sc.render.filepath=str((home/'Poses' if final else ROOT/'Draft')/(key+'.png'))
    bpy.context.view_layer.update()
    marks=[]
    for label in ('Index • contact','Thumb • contact','Left optic','Right optic','Drawing | placement','Head pose'):
        p=world_to_camera_view(sc,cam,objs[label].matrix_world.translation)
        marks.append((round(p.x,3),round(1-p.y,3)))
    print(key,marks,flush=True)
    if n<=5:
        # Both grip pads and the nut share the forearm transform.
        deps=bpy.context.evaluated_depsgraph_get()
        def geo(label):
            o=objs[label].evaluated_get(deps)
            mesh=o.to_mesh()
            try:
                return BVHTree.FromPolygons([o.matrix_world @ v.co for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons if f.material_index==0])
            finally:o.to_mesh_clear()
        nut=geo('Held nut')
        for label in ('Index • contact','Thumb • contact'):
            assert not nut.overlap(geo(label))
            assert abs(nut.find_nearest(objs[label].matrix_world.translation)[-1]-.006)<.0001
        print('Contact check passed',key,flush=True)
    if final and key == '03_Focus_Tilt':
        import json
        center = (objs['Index • contact'].matrix_world.translation + objs['Thumb • contact'].matrix_world.translation) / 2
        projected = world_to_camera_view(sc, cam, center)
        anchor = [round(projected.x * size[0]), round((1 - projected.y) * size[1])]
        (home / 'Poses' / (key + '.json')).write_text(json.dumps({'center': anchor}))
    if final and n<=5:
        bpy.ops.wm.save_as_mainfile(filepath=str(home/'Poses'/(key+'.blend')),compress=True)
    bpy.ops.render.render(write_still=True)

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if __name__ == '__main__':
    for idx in [a for a in args if a.isnumeric()]:
        charge()
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
        frame(list(shots)[int(idx)-1],'--final' in args)
