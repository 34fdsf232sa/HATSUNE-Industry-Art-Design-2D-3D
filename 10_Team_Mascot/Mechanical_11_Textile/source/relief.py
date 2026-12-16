"""Subdivide and gather the knit where the elbows bend and the cuffs turn back."""

def shape_knit(name,cols,folds):
    ob=bpy.data.objects[name]
    data=ob.data
    base=np.array([v.co[:] for v in data.vertices]).reshape(-1,cols,3)
    oldrows=len(base)
    centers=base.mean(axis=1)
    # Preserve the original end rings where the sleeve passes into the cuff.
    stride=5
    points=[]
    for j in range((oldrows-1)*stride+1):
        value=j/stride
        i=min(int(value),oldrows-2)
        t=value-i
        def curve(a):
            p0,p1,p2,p3=a[max(0,i-1)],a[i],a[i+1],a[min(i+2,oldrows-1)]
            return p1+t*(.5*(p2-p0)+t*(p0-2.5*p1+2*p2-.5*p3+t*(-.5*p0+1.5*p1-1.5*p2+.5*p3)))
        row=curve(base)
        center=curve(centers)
        along=value/(oldrows-1)
        for k,pt in enumerate(row):
            a=k*2*pi/cols
            outward=Vector(pt-center).normalized()
            wave=0
            for start,tilt,depth,spread,azimuth in folds:
                v=along-start-tilt*sin(a-azimuth)
                weight=(.5+.5*cos(a-azimuth))**1.7
                wave+=weight*depth*(.58*exp(-((v+.058)/(spread*1.7))**2)-exp(-(v/spread)**2))
            if name in ('Raised cuff','Lower cuff','Slouched neckband'):
                wave+=2.1*cos(a*(22 if cols>60 else 16))*sin(pi*along)**.7
            points.append(Vector(pt)+outward*wave*(sin(pi*along)**.65))
    faces=[]
    for j in range(len(points)//cols-1):
        for k in range(cols):
            a=j*cols+k
            b=j*cols+(k+1)%cols
            faces.append((a,b,b+cols,a+cols))
    if name!='Slouched neckband':
        faces.extend([tuple(reversed(range(cols))),tuple(range(len(points)-cols,len(points)))])
    else:
        faces=[tuple(reversed(f)) for f in faces]
    new=bpy.data.meshes.new(name+' • knit drape')
    new.from_pydata(points,[],faces)
    for mat in data.materials:new.materials.append(mat)
    new.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    new.update()
    ob.data=new

shape_knit('Relaxed sleeve',48,[(.33,.086,10,.032,-1.65),(.505,-.124,17,.044,-1.12),(.62,.105,19,.043,-1.6),(.75,.096,13,.042,-2.4)])
shape_knit('Gathered elbow',48,[(.26,.12,11,.05,-1.95),(.446,.16,14,.039,-1.1),(.67,-.12,16,.042,-1.48),(.715,.103,11,.044,-2.52)])
shape_knit('Left shoulder',48,[(.42,-.12,13,.044,-1.15),(.58,.068,10,.037,-2.31)])
for name,cols in [('Raised cuff',48),('Lower cuff',48),('Slouched neckband',88)]:
    shape_knit(name,cols,[])
bpy.context.view_layer.update()
shells={name:collider(bpy.data.objects[name]) for name in wear}
# Place drawn crease accents back onto the reshaped wool.
targets={name:collider(bpy.data.objects[name]) for name in ['Lower cuff','Gathered elbow','Relaxed sleeve','Left shoulder','Wool pullover']}
for ob in scene.objects:
    if not ob.name.startswith(('Pressed wool line','Pen fold')) or ob.hide_render:continue
    if ob.name.startswith('Pressed wool line') and ob.data.splines[0].bezier_points[0].co.x>180:
        ob.hide_render=True
        continue
    for spline in ob.data.splines:
        for pt in spline.bezier_points:
            p=pt.co+ob.location
            hits=[tree.ray_cast(Vector((p.x,-630,p.z)),Vector((0,1,0)))[0] for tree in targets.values()]
            best=min([h for h in hits if h],key=lambda h:abs(h.y-p.y),default=None)
            if best is not None and abs(p.y-best.y)<48:
                pt.co.y=best.y-ob.location.y-1
