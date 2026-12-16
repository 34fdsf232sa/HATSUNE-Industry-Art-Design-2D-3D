import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

depsgraph = bpy.context.evaluated_depsgraph_get()

obj_data = {}
for obj in sorted(bpy.data.objects, key=lambda o: o.name):
    if obj.name not in ['Shoulder pad','Wool pullover','Slouched neckband','Relaxed sleeve','Lower cuff','Right wrist','Hip patch','Bib • bias folds','Neck','Nape | lock','Nape | lock.001','Nape | lock.002','Nape | lock.003']:continue
    if obj.type != 'MESH' or obj.hide_viewport or obj.hide_render:
        continue
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    mesh.calc_loop_triangles()
    mat_names = [m.name if m else "" for m in mesh.materials]
    mw = eval_obj.matrix_world
    world_verts = [mw @ v.co for v in mesh.vertices]
    tris = []
    used = set()
    for tri in mesh.loop_triangles:
        m_idx = tri.material_index
        m_name = mat_names[m_idx] if 0 <= m_idx < len(mat_names) else ""
        if m_name == "Ink Edge" or m_name.startswith("Ink Edge."):
            continue
        v_ids = tuple(tri.vertices)
        tris.append(v_ids)
        used.update(v_ids)
    eval_obj.to_mesh_clear()
    if not tris:
        continue
    xs = [world_verts[i].x for i in used]
    ys = [world_verts[i].y for i in used]
    zs = [world_verts[i].z for i in used]
    obj_data[obj.name] = {
        "verts": world_verts,
        "tris": tris,
        "used": used,
        "aabb_min": Vector((min(xs), min(ys), min(zs))),
        "aabb_max": Vector((max(xs), max(ys), max(zs))),
        "bvh": BVHTree.FromPolygons(world_verts, tris, all_triangles=True),
    }


for a,others in [('Shoulder pad',['Wool pullover','Slouched neckband','Relaxed sleeve']),('Neck',[n for n in obj_data if n.startswith('Nape')]),('Hip patch',['Lower cuff','Right wrist']),('Bib • bias folds',['Lower cuff','Right wrist'])]:
    for b in others:
        A,B=obj_data[a],obj_data[b]
        contacts=A['bvh'].overlap(B['bvh'])
        pts=[A['verts'][v]*2000 for i,j in contacts for v in A['tris'][i]]
        print(a,b,len(contacts),[(round(min(q[i] for q in pts)),round(max(q[i] for q in pts))) for i in range(3)] if pts else '')
