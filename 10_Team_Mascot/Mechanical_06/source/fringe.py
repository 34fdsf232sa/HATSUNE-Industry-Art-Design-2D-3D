# Use the actual overlapping fringe islands of the source hairstyle.
def lapwing_fringe():
    p=doc['meshes'][4]['primitives'][0]
    positions=read(p['attributes']['POSITION'])
    tris=read(p['indices']).reshape(-1,3)
    roots=np.arange(len(positions))
    for a,b in zip(tris.ravel(),np.roll(tris,1,axis=1).ravel()):
        while roots[a]!=a:a=roots[a]
        while roots[b]!=b:b=roots[b]
        if a!=b:roots[max(a,b)]=min(a,b)
    while not np.array_equal(roots,roots[roots]):roots=roots[roots]
    islands=[np.where(roots==i)[0] for i in np.unique(roots)]
    chosen=[g for g in islands if positions[g,2].min()>1.85 and positions[g,1].min()>61.4 and positions[g,1].min()<63.45]
    ids=np.concatenate(chosen)
    valid=np.isin(tris[:,0],ids)
    ix=np.full(len(positions),-1)
    ix[ids]=np.arange(len(ids))
    points=(positions[ids][:,[0,2,1]]-[-.0127,4.362,62.21])*[54,-54,54]+[0,-238,-31]
    # Sweep the hidden roots inside the helmet crown.
    root_blend=np.clip((points[:,2]-28)/125,0,1)
    points[:,1]+=root_blend*root_blend*(3-2*root_blend)*66
    data=bpy.data.meshes.new('Lapwing fringe')
    data.from_pydata(points.tolist(),[],ix[tris[valid]].tolist())
    data.update()
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    data.materials.append(bpy.data.materials['slate • 696B87'])
    data.materials.append(bpy.data.materials['Ink Edge'])
    bangs=bpy.data.objects.new('Lapwing | Fringe',data)
    hair.objects.link(bangs)
    bangs.parent=head
    mod=bangs.modifiers.new('Contour','SOLIDIFY')
    mod.offset=-1
    mod.thickness=-1.1
    mod.use_flip_normals=True
    mod.use_rim=False
    mod.material_offset=1
    for o in list(hair.objects):
        if o.name.startswith(('Bangs','Hair light')) or (o.name.startswith('Strand line') and o.data.splines[0].bezier_points[0].co.z==144):
            bpy.data.objects.remove(o,do_unlink=True)
lapwing_fringe()
