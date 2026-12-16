"""Opposition grip, Fable revision. Coordinates are defined in the common hand space, not the camera."""
def mechanism():
    graphite=mat('Glove liner','474156')
    navy=flat('navy seam','2F3D6B')
    axis=Vector((-.13,-.08,1)).normalized()
    for z,r,d,m in [(-500,51,80,graphite),(-477,63,14,brass),(-452,65,42,orange),(-429,53,14,ink),(-417,49,20,brass)]:
        center=Vector((-505,-175,-500))+axis*(z+500)
        disc('Gauntlet collar',center,r,d,m,axis,5)
    for i in range(8):
        t=TAU*i/8
        pos=Vector((-511,-179,-452))+Vector((sin(t)*61,-cos(t)*61,sin(t)*8-cos(t)*5))
        box('Wrist scale',pos,(41,14,41),edge if i%4==0 else orange,6,(0,-.13,t))
        if i%2==0:screw(pos+Vector((sin(t)*8,-cos(t)*8,0)),7,(sin(t),-cos(t),0))

    def chamfer(obj,width,segments=1):
        mod=obj.modifiers.get('Edge')
        if mod:
            mod.width=width
            mod.segments=segments
        return obj

    def sweep(name,rows,m,ref=(0,-1,0),n=28,power=.82,sub=2):
        # Superellipse sections perpendicular to a curved centreline.
        ref=Vector(ref)
        centres=[Vector(row[0]) for row in rows]
        verts=[]
        faces=[]
        for k,(point,rx,ry) in enumerate(rows):
            t=(centres[min(k+1,len(rows)-1)]-centres[max(k-1,0)]).normalized()
            s=ref.cross(t).normalized()
            top=t.cross(s)
            for j in range(n):
                a=TAU*j/n
                ca=cos(a)
                sa=sin(a)
                x=rx*abs(ca)**power*(1 if ca>=0 else -1)
                y=ry*abs(sa)**power*(1 if sa>=0 else -1)
                verts.append(centres[k]+s*x+top*y)
        for k in range(len(rows)-1):
            for j in range(n):
                a=k*n+j
                b=k*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        return mesh(name,verts,faces,m,True,sub)

    def band(name,centre,across,along,normal,half_a,half_b,cut,depth,m):
        # Octagonal gasket that follows a chamfered shell section.
        outline=[(half_a-cut,half_b),(half_a,half_b-cut),(half_a,cut-half_b),(half_a-cut,-half_b),(cut-half_a,-half_b),(-half_a,cut-half_b),(-half_a,half_b-cut),(cut-half_a,half_b)]
        verts=[centre+across*x+along*y+normal*z for z in (-depth/2,depth/2) for x,y in outline]
        faces=[(k,k+8,(k+1)%8+8,(k+1)%8) for k in range(8)]
        faces.extend([tuple(range(8)),tuple(reversed(range(8,16)))])
        return mesh(name,verts,faces,m,False)

    def cheek(name,centre,along,rise,normal,length,height,skew,depth,m):
        # Slanted side guard: a parallelogram plate seated on a shell flank.
        outline=[(skew-length/2,height/2),(skew+length/2,height/2),(length/2-skew,-height/2),(-length/2-skew,-height/2)]
        verts=[centre+along*x+rise*y+normal*z for z in (0,depth) for x,y in outline]
        faces=[(0,1,2,3),(7,6,5,4)]+[(k,k+4,(k+1)%4+4,(k+1)%4) for k in range(4)]
        if along.cross(rise).dot(normal)<0:
            faces=[tuple(reversed(f)) for f in faces]
        obj=mesh(name,verts,faces,m,False)
        mod=obj.modifiers.new('Edge','BEVEL')
        mod.width=.55
        mod.segments=1
        return obj

    def curl(base,lengths,flexion,palmar,lean=(0,0,1)):
        # Planar flexion: every joint of a finger turns about one common axis.
        extended=Vector(lean).normalized()
        inward=Vector(palmar)
        inward=(inward-extended*inward.dot(extended)).normalized()
        pts=[Vector(base)]
        total=0
        for length,angle in zip(lengths,flexion):
            total+=radians(angle)
            pts.append(pts[-1]+(extended*cos(total)+inward*sin(total))*length)
        return pts

    loft('Palm core',[(-421,-515,-181,42,43),(-402,-520,-181,52,57),(-359,-527,-181,56,65),(-305,-536,-182,53,79),(-275,-537,-173,46,76),(-252,-534,-148,42,49),(-239,-530,-125,28,20)],graphite,2,40,.85)
    loft('Dorsal shell',[(-414,-528,-194,33,37),(-400,-539,-195,49,49),(-357,-551,-191,48,59),(-330,-555,-188,45,60),(-293,-559,-170,38,64),(-263,-554,-148,34,48),(-249,-545,-132,20,28)],orange)
    # The heel is a low squared pad; the thenar is a tapered saddle that runs
    # from the carpal root along the thumb metacarpal and stops at its pivot.
    loft('Palm heel pad',[(-402,-492,-190,12,26),(-392,-487,-190,22,38),(-362,-482,-191,27,43),(-330,-483,-192,24,41),(-306,-487,-192,15,32),(-298,-491,-192,7,20)],orange,2,40,.72)
    sweep('Thenar saddle',[((-514,-160,-404),24,28),((-503,-152,-392),33,37),((-491,-146,-380),32,35),((-481,-140,-371),25,27)],brass)
    shield=box('Carpal shield',(-532,-240,-368),(94,34,73),orange,16,(.08,-.19,-.18))
    plane=Euler((.08,-.19,-.18)).to_matrix()
    tube('Stitch • shield seam',[Vector((-532,-240,-368))+plane@Vector(p) for p in [(-28,-17.5,16.5),(6,-17.5,16.5),(19,-17.5,14),(26,-17.5,9)]],1.2,navy)
    tube('Carpal seam',[(-586,-222,-360,.25),(-557,-255,-335,1),(-512,-265,-331,1),(-484,-253,-357,.1)],1.8,ink)
    for i in range(3):
        box('Plate gill',(-561+12*i,-255-i*1.9,-374-i*2),(5,5,30),ink,2,(0,-.19,-.16))
    screw((-504,-264,-371),9)
    for j in range(3):
        tube('Flex tendon',[(-565+10*j,-202+18*j,-404),(-591,-206+22*j,-345),(-590,-204+29*j,-312),(-564,-198+32*j,-264)],3.8,brass)
    for i in range(3):
        a=Vector((-547+11*i,-235-5*i,-349+3*i))
        b=Vector((-525+18*i,-252,-296-9*i))
        tube('Knuckle relief',[a,(a+b)/2+Vector((0,-6,0)),b],2.2,brass)
    nut=Vector((-379,-146,-177))
    tilt=Matrix.Rotation(-.14,3,'Z')@Matrix.Rotation(.16,3,'Y')
    up=tilt@Vector((0,0,1))
    bore=tilt@Vector((0,-1,0))
    tangent=tilt@Vector((1,0,0))
    half=32*cos(pi/6)
    # Each point in these chains is an actual joint centre. Proximal, middle,
    # and distal phalanges are spaced in 3D and rotate about a common flexion axis.
    def digit(name,points,r,opposed=0):
        pts=list(map(Vector,points))
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            last=i==len(pts)-2
            v=(b-a).normalized()
            u=(a-pts[i-1]).normalized() if last else (pts[i+2]-b).normalized()
            hinge=u.cross(v).normalized()
            if hinge.y>0:hinge.negate()
            radial=hinge.cross(v).normalized()
            q=Matrix((radial,hinge,v)).transposed().to_quaternion()
            # The hinge is forced towards the viewer, so the dorsal side is
            # found from the direction the chain curls instead.
            lean=u-v*u.dot(v)
            if last:lean.negate()
            back=-radial if radial.dot(lean)>0 else radial
            side=v.cross(back)
            w=r*(1-i*.094)
            def plate(label,centre,dims,color,pitch,bevel=1.2):
                frame=Matrix.Rotation(pitch,3,side)@Matrix((back,side,v)).transposed()
                obj=box(name+' • '+label,centre,dims,color,bevel)
                obj.rotation_euler=frame.to_euler()
                return chamfer(obj,bevel)
            if i==0:
                ball(name+' • MCP',a,(w*1.04,w*1.01,w*1.05),graphite)
                pitch=.14 if opposed else .34
                outward=Matrix.Rotation(pitch,3,side)@back
                plate('knuckle guard',a+outward*(w*1.07+1.4),(3.4,w*1.46,w*1.5),orange,pitch,1.4)
            disc(name+' • pin',a,w*.83,w*1.92,brass,hinge,3,32)
            for sign in [-1,1]:
                p=a+hinge*(w*.96*sign)
                disc(name+' • bush',p,w*.55,3.2,soot,hinge,1.2,24)
                disc(name+' • axle',p+hinge*sign*1.7,w*.30,3.9,steel,hinge,1,20)
            def segment(p1,p2,dx,dy,color,bevel,label,segments=3):
                obj=box(name+' • '+label,(p1+p2)/2,(dx,dy,(p2-p1).length),color,bevel)
                obj.rotation_euler=q.to_euler()
                return chamfer(obj,bevel,segments)
            segment(a,b-v*(w*.36 if opposed and last else 0),w*1.46,w*1.31,graphite,w*.43,'flexure')
            end=b-v*(w*.42 if not last else (w*.52 if opposed else w*.05))
            start=a+v*w*.54
            span=(end-start).length
            middle=(start+end)/2
            segment(start,end,w*1.88,w*1.85,orange,w*.36,'enamel',1)
            if span>16:
                # Lame: distal edge lifted so each plate overlaps the next joint.
                plate('lame',middle+v*(span*.06)+back*(w*.94+1),(3.6,w*1.12,span*.7),edge,.12)
            if span>40:
                band('Stitch • '+name+' seam',start+v*(w*.36+2.6),radial,hinge,v,w*.94+.6,w*.925+.6,w*.36+.25,2.2,navy)
            reach=span-w*1.12-9
            if i<2 and reach>8:
                for sign in [-1,1]:
                    cheek(name+' • slant guard',middle+v*2.5+hinge*sign*(w*.925-.3),v,back,hinge*sign,reach,w*.8,w*.2,1.7,orange)
            if last:
                if opposed:
                    # The pads are tangent to the parallel flats of the hex nut.
                    pad=box(name+' • contact',b,(28,26,24),rubber,8)
                    pad.rotation_euler=tilt.to_euler()
                else:
                    ball(name+' • grip',b,(w*.8,w*.78,w*.88),rubber,q.to_euler())
                    plate('nail guard',b+v*(w*.36)+back*(w*.76),(2.6,w,w*.92),edge,-.45,1)
        return pts[-1]
    tip=digit('Index',[(-539,-119,-248),(-515,-118,-156),(-451,-133,-105),nut+up*(half+12)],22,1)
    bottom=digit('Thumb',[(-473,-136,-365),(-408,-126,-315),(-376,-134,-261),nut-up*(half+12)],25,-1)
    # Rear fingers cascade: knuckle flexion grows towards the little finger and
    # the distal joint follows at roughly two thirds of the middle joint, which
    # keeps the window between index and thumb open in the portrait view.
    digit('Middle',curl((-546,-165,-264),(82,54,42),(30,85,55),(.97,-.24,0),(0,-.03,1)),21.5)
    digit('Ring',curl((-548,-210,-279),(74,50,39),(40,82,50),(.985,-.17,0),(0,-.06,1)),20)
    digit('Little',curl((-537,-250,-305),(58,40,34),(50,80,46),(.995,-.10,0),(.02,-.10,1)),17.8)
    vertices=[]
    faces=[]
    for y in [-17,17]:
        for r in (32,14):
            for j in range(6):
                a=TAU*j/6
                vertices.append(nut+tilt@Vector((r*cos(a),y,r*sin(a))))
    for i in range(6):
        j=(i+1)%6
        faces.extend([(i,j,j+6,i+6),(i+12,i+18,j+18,j+12),(i,i+12,j+12,j),(i+6,j+6,j+18,i+18)])
    obj=mesh('Held nut',vertices,faces,steel,False)
    mod=obj.modifiers.new('Machined flats','BEVEL')
    mod.width=2.5
    mod.segments=3
    ring(nut+bore*17,16,1.4,ink,bore)
    for coord in range(-14,16,6):
        ring(nut+bore*coord,13,1,soot,bore)
    for point,sign in [(tip,1),(bottom,-1)]:
        assert abs((point-nut).dot(up)*sign-half-12)<.001
        assert abs((point-nut).dot(bore))<.001
    print('GRIP: pads centred, nominal clearance zero')
