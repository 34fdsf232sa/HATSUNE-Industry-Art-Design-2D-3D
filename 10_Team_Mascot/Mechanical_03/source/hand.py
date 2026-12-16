"""Opposition grip. Coordinates are defined in the common hand space, not the camera."""
def mechanism():
    from mathutils import Quaternion
    graphite=mat('Glove liner','474156')
    inset=mat('Recess','864537')
    axis=Vector((-.13,-.08,1)).normalized()
    for z,r,d,m in [(-500,51,80,graphite),(-477,63,14,brass),(-452,65,42,orange),(-429,53,14,ink),(-417,49,20,brass)]:
        center=Vector((-505,-175,-500))+axis*(z+500)
        disc('Gauntlet collar',center,r,d,m,axis,5)
    for i in range(8):
        t=TAU*i/8
        pos=Vector((-511,-179,-452))+Vector((sin(t)*61,-cos(t)*61,sin(t)*8-cos(t)*5))
        box('Wrist scale',pos,(41,14,41),edge if i%4==0 else orange,6,(0,-.13,t))
        if i%2==0:screw(pos+Vector((sin(t)*8,-cos(t)*8,0)),7,(sin(t),-cos(t),0))
    loft('Palm core',[(-421,-515,-181,42,43),(-402,-520,-181,52,57),(-359,-527,-181,56,65),(-305,-536,-182,53,79),(-275,-537,-173,46,76),(-252,-534,-148,42,49),(-239,-530,-125,28,20)],graphite,2,40,.85)
    loft('Dorsal shell',[(-414,-528,-194,33,37),(-400,-539,-195,49,49),(-357,-551,-191,48,59),(-330,-555,-188,45,60),(-293,-559,-170,38,64),(-263,-554,-148,34,48),(-249,-545,-132,20,28)],orange)
    ball('Thenar',(-481,-146,-354),(42,48,65),brass,(0,.40,-.1))
    ball('Palm pad',(-493,-181,-337),(39,51,54),orange,(0,.42,-.2))
    shield=box('Carpal shield',(-532,-240,-368),(94,34,73),orange,16,(.08,-.19,-.18))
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
            v=(b-a).normalized()
            u=(pts[i+2]-b).normalized() if i+2<len(pts) else (a-pts[i-1]).normalized()
            hinge=u.cross(v).normalized()
            if hinge.y>0:hinge.negate()
            radial=hinge.cross(v).normalized()
            q=Matrix((radial,hinge,v)).transposed().to_quaternion()
            w=r*(1-i*.094)
            if i==0:
                ball(name+' • MCP',a,(w*1.04,w*1.01,w*1.05),graphite)
            disc(name+' • pin',a,w*.83,w*1.92,brass,hinge,3,32)
            for side in [-1,1]:
                p=a+hinge*(w*.96*side)
                disc(name+' • bush',p,w*.55,3.2,soot,hinge,1.2,24)
                disc(name+' • axle',p+hinge*side*1.7,w*.30,3.9,steel,hinge,1,20)
            def segment(p1,p2,dx,dy,color,bevel,label):
                obj=box(name+' • '+label,(p1+p2)/2,(dx,dy,(p2-p1).length),color,bevel)
                obj.rotation_euler=q.to_euler()
            segment(a,b-v*(w*.36 if opposed and i==len(pts)-2 else 0),w*1.46,w*1.31,graphite,w*.43,'flexure')
            end=b-v*(w*.42 if i<len(pts)-2 else (w*.52 if opposed else w*.05))
            start=a+v*w*.54
            segment(start,end,w*1.88,w*1.85,orange,w*.59,'enamel')
            if (end-start).length>21:
                segment(start+v*6,start+v*8,w*1.64,w*1.62,brass,1.3,'seam')
            if i==len(pts)-2:
                if opposed:
                    # The pads are tangent to the parallel flats of the hex nut.
                    pad=box(name+' • contact',b,(28,26,24),rubber,8)
                    pad.rotation_euler=tilt.to_euler()
                else:
                    ball(name+' • grip',b,(w*.79,w*.76,w*.85),brass)
        return pts[-1]
    tip=digit('Index',[(-539,-119,-248),(-515,-118,-156),(-451,-133,-105),nut+up*(half+12)],22,1)
    bottom=digit('Thumb',[(-473,-136,-365),(-408,-126,-315),(-376,-134,-261),nut-up*(half+12)],25,-1)
    digit('Middle',[(-546,-165,-264),(-489,-184,-206),(-437,-201,-211),(-421,-215,-251)],21.5)
    digit('Ring',[(-548,-210,-279),(-492,-230,-243),(-447,-252,-255),(-443,-241,-296)],20)
    digit('Little',[(-537,-250,-305),(-491,-272,-289),(-451,-291,-312),(-462,-277,-346)],17.8)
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
