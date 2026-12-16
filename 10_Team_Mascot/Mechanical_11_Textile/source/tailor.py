"""Finish the garment around the far side of the torso and the pocket return."""
apron=bpy.data.objects['Bib • bias folds']
bib_group=apron.users_collection[0]
body_tree=shells['Wool pullover']
def patch(name,rows,material,repeat=600):
    ob=grid(name,rows,material,4,1,collection=bib_group)
    grid_uv(ob,repeat)
    return ob

# Fold the apron around the torso along the original selvage, then across the back.
def perimeter(j,side):
    return apron.data.vertices[j*97+(96 if side>0 else 0)].co.copy()
back_rows=[]
for j in range(73):
    t=j/72
    a,b=perimeter(j,-1),perimeter(j,1)
    row=[]
    for i in range(49):
        u=i/48
        x=-(72+55*t)+(2*u-1)*(175+103*t)
        z=-688-349*t+10*sin(2*pi*u)*(1-t)
        hit=body_tree.ray_cast(Vector((x,400,z)),Vector((0,-1,0)))[0]
        y=max(65,(hit.y if hit else 70)+15+6*sin(5*u*pi+t))
        if u>.64:z+=36*(1-t)*sin(pi*(u-.64)/.36)
        row.append(Vector((x,y,z)))
    back_rows.append(row)
patch('Apron • back panel',back_rows,canvas)
for side in (-1,1):
    rows=[]
    for j in range(73):
        t=j/72
        a=perimeter(j,side)
        b=back_rows[j][0 if side==-1 else -1]
        row=[]
        for i in range(25):
            u=i/24
            v=a.lerp(b,u)
            armhole=sin(pi*u)**.67
            v.z-=182*(1-t)**1.62*armhole
            ray=Vector((side*650,v.y,v.z))
            hit=body_tree.ray_cast(ray,Vector((-side,0,0)))[0]
            taper=sin(pi*u)**.75
            target=side*v.x+21*taper
            if hit is not None:
                target=max(target,side*hit.x+6)
            if side==1:
                # Let the armhole run behind the sleeve until the waist seam.
                blend=max(0,min(1,(-v.z-735)/92))
                target=(1-blend)*(side*v.x-16*taper)+blend*target
            v.x+=side*(target-side*v.x)*min(1,4*taper)

            row.append(v)
        rows.append(row)
    patch('Apron • side return',rows,canvas)
    move(tube('Apron • woven binding',rows[0],2,flat('Brick binding','612E34')),bib_group)
    move(tube('Apron • hem',[tuple(v) for v in rows[-1]],1.5,flat('Brick binding','612E34')),bib_group)

# Give the slant pocket enough depth to fit the inserted wrist.
hip=bpy.data.objects['Hip patch']
for o in list(bib_group.objects):
    if o.name.startswith(('Hip binding','Hip patch','Patch fold','Slant stitch')):
        o.location.y+=30
        def tuck(point):
            k=max(0,min(1,(point.x+o.location.x+106)/235))
            point.y+=151*(1-k)**4
            point.z-=18*(1-k)**3
        if o.type=='MESH':
            for v in o.data.vertices:tuck(v.co)
        elif o.type=='CURVE':
            for spline in o.data.splines:
                for control in spline.bezier_points:tuck(control.co)
def hip_edge(i,j):
    return hip.location+hip.data.vertices[j*37+i].co
def on_apron(pt):
    hit=shells['Bib • bias folds'].ray_cast(Vector((pt.x,-600,pt.z)),Vector((0,1,0)))[0]
    return Vector((pt.x,hit.y+1 if hit else -209,pt.z))
def seam(a,b):
    return [a.lerp(b,k/12) for k in range(13)]
for side in [0,36]:
    rows=[]
    for j in range(11):
        a=hip_edge(side,j)
        b=on_apron(a)
        row=seam(a,b)
        for i,v in enumerate(row):
            v.x+=(-1 if side==0 else 1)*sin(pi*i/12)*6
        rows.append(row)
    patch('Side pocket • gore',rows,canvas)
    move(tube('Side pocket • rolled seam',rows[0],1.42,flat('Brick binding','612E34')),bib_group)
base=[]
for i in range(37):
    a=hip_edge(i,10)
    b=on_apron(a)
    row=seam(a,b)
    for k,v in enumerate(row):
        v.x+=6*(i/18-1)*sin(pi*k/12)
        v.z-=3*sin(pi*i/36)*sin(pi*k/12)
    base.append(row)
patch('Side pocket • folded base',base,canvas)

# Join the raised chest pocket to the bib with tailored gussets.
pocket=bpy.data.objects['Gusset pocket']
for side in [0,65]:
    rows=[]
    for j in range(45):
        a=pocket.data.vertices[j*66+side].co.copy()
        rows.append(seam(a,on_apron(a)))
    patch('Chest pocket • flanks',rows,canvas)
base=[seam(p.co,on_apron(p.co)) for p in list(pocket.data.vertices)[-66:]]
patch('Chest pocket • base',base,canvas)
