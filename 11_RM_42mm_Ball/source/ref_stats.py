import bpy, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
for p in argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ext = os.path.splitext(p)[1].lower()
    if ext == ".glb": bpy.ops.import_scene.gltf(filepath=p)
    elif ext == ".stl": bpy.ops.wm.stl_import(filepath=p)
    tris = 0; verts = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            me = o.data; me.calc_loop_triangles()
            tris += len(me.loop_triangles); verts += len(me.vertices)
            d = o.dimensions
            print("OBJ", o.name, "tris", len(me.loop_triangles), "dims", tuple(round(x,4) for x in d))
    print("FILE", os.path.basename(p), "TOTAL tris", tris, "verts", verts)
