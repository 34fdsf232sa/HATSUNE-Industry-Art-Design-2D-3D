# A single arclength path drives all layers, the raised selvage and the adjustment buckle.
for ob in list(scene.objects):
    if ob.name.startswith(('Suspender','Shoulder pad','Selvedge','Slider')) or ob.name in ('Brass rivet.006','Brass rivet.007','Brass rivet.008'):
        bpy.data.objects.remove(ob,do_unlink=True)

profiles=np.array([
    (-24,23,230),(-18,29,223),(-9,39,212),(0,53,196),(9,66,174),
    (20,89,164),(34,119,177),(49,153,180),(60,176,183),(76,190,190),
    (90,197,194),(103,197,195),(116,192,191),(130,179,179),
    (144,160,165),(159,139,157),(177,112,163),(196,88,177),(218,64,213),(229,51,253)
],float)
def smooth(samples,half=5):
    w=np.hanning(2*half+3)[1:-1]
    return np.convolve(np.pad(samples,half,mode='edge'),w/w.sum(),mode='valid')
angles=np.linspace(-24,229,254)
across=np.linspace(-1,1,17)
centers=smooth(np.interp(angles,profiles[:,0],profiles[:,1]))
floor=smooth(np.interp(angles,profiles[:,0],profiles[:,2]))
radii=np.zeros((len(angles),len(across)))
for j,(a,x) in enumerate(zip(angles,centers)):
    for i,u in enumerate(across):
        r,part=sample(x+u*37,radians(a))
        # Ease away from the ribbed collar, following the sleeve at the outside.
        radii[j,i]=max(r+6.0,floor[j]-2*u)+3.0*exp(-((a+6)/7)**2)
minimum=radii.copy()
for _ in range(8):
    radii=np.stack([smooth(col,7) for col in radii.T],axis=1)
    radii=np.array([smooth(row,3) for row in radii])
    radii=np.maximum(minimum-1,radii)
radii+=1.2

def band(a,u,lift=0):
    i=np.clip(a+24,0,253)
    j=min(int(i),252)
    t=i-j
    radius=(1-t)*np.interp(u,across,radii[j])+t*np.interp(u,across,radii[j+1])
    radius+=lift+1.35*(1-u*u)
    radius+=2.4*exp(-((a-4)/2.8)**2)
    x=(1-t)*centers[j]+t*centers[j+1]+37*u
    return Vector((x,-8-radius*cos(radians(a)),-563+radius*sin(radians(a))))

def ribbon(name,a1,a2,width,height,depth,material):
    lines=np.linspace(a1,a2,1+int((a2-a1)/2))
    rows=[]
    for a in lines:
        def pos(u):
            # Round the tab ends in the plane of the textile.
            e=2.25*abs(u)**5*(exp(-(a-a1)/4)-exp(-(a2-a)/4))
            return band(a+e,u*width,height)
        rows.append([pos(u) for u in across])
    ob=grid(name,rows,material,depth)
    pts=[band(a,0) for a in lines]
    length=np.cumsum([0]+[(b-a).length for a,b in zip(pts,pts[1:])])
    coords=[]
    for loop in ob.data.loops:
        j,i=divmod(loop.vertex_index,len(across))
        coords.append((across[i]*width*37/245,length[j]/245))
    uv_map(ob.data,coords)
    return ob

web=ribbon('Shoulder • continuous web',-24,229,.82,0,6,webbing)
pad=ribbon('Shoulder • double duck',18,148,1,7,8,canvas)
border=flat('Oxblood welt','572C2D')
thread=flat('Saddle thread','E2AC77')
dark_thread=flat('Woven selvedge','897867')
for side in [-1,1]:
    for a,b,w,h,mat in [(20,146,.83,11.65,thread),(-21,18,.66,3.55,dark_thread),(148,224,.66,3.55,dark_thread)]:
        # One curve with disjoint splines keeps the topstitch editable.
        curve=bpy.data.curves.new('Lockstitch','CURVE')
        curve.dimensions='3D'
        curve.bevel_depth=.66
        curve.bevel_resolution=2
        for start in np.arange(a,b-1,3.5):
            segment=curve.splines.new('POLY')
            segment.points.add(3)
            for k,control in enumerate(segment.points):
                control.co=(*band(start+k*.61,side*w,h),1)
        curve.materials.append(mat)
        stitches=bpy.data.objects.new('Shoulder • thread',curve)
        strap_group.objects.link(stitches)
        stitches.parent=master
    move(tube('Rolled piping',[band(a,side*.98,10) for a in range(20,148,2)],1.32,border))
    move(tube('Web piping',[band(a,side*.81,2.5) for a in range(-22,20,2)],1.12,border))
for a in (19,147):
    move(tube('Reinforced edge',[band(a+(.95 if a==19 else -.95)*abs(u)**5,u,11) for u in across],1.2,border))

brass=flat('Aged brass','AC7342')
shine=flat('Champagne brass','E8B56B')
def frame_at(angle):
    tangent=(band(angle+.2,0)-band(angle-.2,0)).normalized()
    crosswise=(band(angle,.82)-band(angle,-.82)).normalized()
    out=crosswise.cross(tangent).normalized()
    right=tangent.cross(out).normalized()
    return Matrix((right,-out,tangent)).transposed()
frame=frame_at(5)
origin=band(5,0,9.0)
def bar(name,xyz,size,mat,r):
    part=move(box(name,origin+frame@Vector(xyz),size,mat,r))
    part.rotation_euler=frame.to_euler()
    return part if 'bevel' in name else edge(part,1.0)
for s in (-1,1):
    bar('Adjustment • crossbar',(0,0,s*22),(82,10,9),brass,3)
    bar('Adjustment • side',(s*37,0,0),(9,10,48),brass,3)
    bar('Adjustment • bevel',(0,-4.60,s*22+1.5),(72,3.8,2.6),shine,.8)
bar('Adjustment • tongue',(0,0,0),(69,8,6),brass,2.4)
for angle in (-18,220):
    for radius,h,mat in [(13,4,border),(10,7,brass),(6,9,shine)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=radius,depth=4,location=band(angle,0,h))
        part=move(bpy.context.object)
        part.name='Shoulder • rivet'
        part.rotation_euler=frame_at(angle).col[1].to_track_quat('Z','Y').to_euler()
        part.data.materials.append(mat)
        part.modifiers.new('Brass roll','BEVEL').width=1.6

bpy.context.view_layer.update()
for ob in [web,pad]:
    bvh=collider(ob)
    crossings={name:len(bvh.overlap(tree)) for name,tree in shells.items()}
    print('Clearance',ob.name,crossings,flush=True)
    if any(crossings.values()):
        print('Check strap profile before delivery',flush=True)
