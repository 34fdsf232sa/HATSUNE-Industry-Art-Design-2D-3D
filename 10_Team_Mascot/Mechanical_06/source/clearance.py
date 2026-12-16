# Route the pad over the sweater roll, with room for the double-folded edge.
pad=bpy.data.objects['Shoulder pad']
for i,v in enumerate(pad.data.vertices):
    row=i//2
    v.co.x+=[0,2,12,28,37,45,52,46][row]
    v.co.z+=[0,4,10,26,28,28,31,34][row]
    v.co.y+=[0,0,-8,-12,-5,2,27,84][row]
for side,label in enumerate(('Selvedge.002','Selvedge.003')):
    o=bpy.data.objects[label]
    o.location=pad.location
    for i,pt in enumerate(o.data.splines[0].bezier_points):
        pt.co=pad.data.vertices[2*i+side].co
for label in ['Rib seam']:
    bpy.data.objects[label].hide_render=True
for ob in hair.objects:
    if ob.name.startswith(('Silk','Wisps','Fine fringe')):
        ob.hide_render=True
    if ob.name in ['Nape | lock','Nape | ink']:
        ob.location.x+=16
        ob.location.y-=12
for o in list(scene.objects):
    if o.name=='Lower cuff' or (o.name.startswith('Pressed wool line') and o.type=='CURVE' and o.data.splines[0].bezier_points[0].co.x>0 and o.data.splines[0].bezier_points[0].co.z<-815 and o.data.splines[0].bezier_points[0].co.y<-211):
        o.location.y-=86
    if o.name=='Right wrist':
        o.location.y-=82
    if o.name.startswith(('Hip patch','Hip binding','Slant stitch','Patch fold')):
        o.location.y-=132
        o.location.x-=9
        o.location.z+=29
        def remap(co):
            q=max(0,min(1,(co.x+85)/244))
            co.y=min(co.y,-355+100*(1-q)**6)
            co.z-=q*q*21
            co.x-=25*q*q
        if o.type=='MESH':
            for point in o.data.vertices:remap(point.co)
        else:
            for spline in o.data.splines:
                for point in spline.bezier_points:remap(point.co)

for o in scene.objects:
    if o.name.startswith(('Selvedge.002','Selvedge.003')):
        o.hide_render=True
    if o.name.startswith('Pressed wool line'):
        pts=o.data.splines[0].bezier_points
        if pts[0].co.x>0 and pts[0].co.z<-810 and pts[0].co.x>230:
            o.hide_render=True

