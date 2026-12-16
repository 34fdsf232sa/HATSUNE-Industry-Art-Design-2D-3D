"""UV-aware yarn height, tangent normal and roughness from ambientCG fabrics."""
def cloth(label,style,asset,normal_power,contrast):
    settings=FABRIC[style]
    if style=='webbing':
        settings=dict(settings,base='554037',shadow='332633',light='755142')
    material=bpy.data.materials.new(label)
    material.diffuse_color=rgb(settings['base'])
    material.use_nodes=True
    tree=material.node_tree
    tree.nodes.clear()
    link=tree.links.new
    def new(kind,tag,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.name=n.label=tag
        n.location=(x,y)
        return n
    def tex(kind,y):
        name='Fabric'+asset+'_2K-JPG_'+kind+'.jpg'
        image=bpy.data.images.get(name)
        if image is None:
            image=bpy.data.images.load(str(root/'Materials'/name))
            image.colorspace_settings.name='Non-Color'
            if '--save' in sys.argv:
                image.pack()
            else:
                image.scale(768,768)
        n=new('TexImage',kind,-1080,y)
        n.image=image
        return n.outputs['Color']
    normal=new('NormalMap','Woven surface',-760,300)
    normal.inputs['Strength'].default_value=normal_power
    link(tex('NormalGL',350),normal.inputs['Color'])
    diffuse=new('BsdfDiffuse','Diffuse key',-530,300)
    diffuse.inputs['Color'].default_value=(1,1,1,1)
    link(normal.outputs[0],diffuse.inputs['Normal'])
    link(tex('Roughness',-50),diffuse.inputs['Roughness'])
    light=new('ShaderToRGB','Irradiance',-320,300)
    link(diffuse.outputs[0],light.inputs[0])
    ramp=new('ValToRGB','Dyed yarn in light',-80,330)
    cr=ramp.color_ramp
    cr.interpolation='EASE'
    cr.elements[0].position=.015
    cr.elements[0].color=rgb(settings['shadow'])
    cr.elements[1].position=.94
    cr.elements[1].color=rgb(settings['light'])
    cr.elements.new(.56).color=rgb(settings['base'])
    link(light.outputs[0],ramp.inputs[0])
    relief=new('Math','Thread depth',-650,-300)
    relief.operation='MULTIPLY_ADD'
    relief.inputs[1].default_value=contrast
    relief.inputs[2].default_value=1-(.69 if asset=='016' else .5)*contrast
    link(tex('Displacement',-385),relief.inputs[0])
    weave=new('MixRGB','Fibre variation',250,280)
    weave.blend_type='MULTIPLY'
    weave.inputs[0].default_value=1
    link(ramp.outputs[0],weave.inputs[1])
    link(relief.outputs[0],weave.inputs[2])
    bsdf=new('BsdfPrincipled','Soft fabric',-280,-310)
    link(normal.outputs[0],bsdf.inputs['Normal'])
    bsdf.inputs['Base Color'].default_value=rgb(settings['base'])
    bsdf.inputs['Roughness'].default_value=settings['roughness']
    bsdf.inputs['Sheen Weight'].default_value=.28 if style=='wool' else .12
    bsdf.inputs['Sheen Tint'].default_value=rgb(settings['light'])
    bounce=new('ShaderToRGB','Grazing sheen',30,-235)
    link(bsdf.outputs[0],bounce.inputs[0])
    mix=new('MixRGB','Fibre finish',510,235)
    mix.inputs[0].default_value=.20
    link(weave.outputs[0],mix.inputs[1])
    link(bounce.outputs[0],mix.inputs[2])
    emit=new('Emission','Finish',740,225)
    link(mix.outputs[0],emit.inputs[0])
    link(emit.outputs[0],new('OutputMaterial','Output',970,225).inputs['Surface'])
    return material
wool=cloth('Aran | worsted wool','wool','016',.25,.42)
canvas=cloth('Brick | work twill','canvas','077',.21,.36)
webbing=cloth('Umber | woven webbing','webbing','068',.27,.36)
sleeves={
    'Wool pullover':(40,1400,610,1),'Left shoulder':(48,740,568,-1),
    'Raised cuff':(48,670,650,1),'Relaxed sleeve':(48,724,575,-1),
    'Lower cuff':(48,650,650,-1),'Gathered elbow':(48,915,575,1),
    'Slouched neckband':(88,908,680,-1)}
for name,args in sleeves.items():
    ob=bpy.data.objects[name]
    ob.data.materials[0]=wool
    sleeve_uv(ob,*args)
    for mod in ob.modifiers:
        if mod.type=='SOLIDIFY' and 'Ink' in mod.name:mod.thickness=-1.25
for name in ['Gusset pocket','Pocket • double turn','Bib • bias folds','Inner patch','Hip patch']:
    o=bpy.data.objects[name]
    o.data.materials[0]=canvas
    grid_uv(o,640)
for ob in scene.objects:
    if ob.type!='CURVE':continue
    if ob.name.startswith(('Pen fold','Pressed wool line','Collar rib','Rib seam','Fine rib')):
        ob.data.bevel_depth*=.52
    if ob.name.startswith(('Pocket stitch','Inner stitch','Running stitch','Edge stitch','Topstitch')):
        ob.data.materials[0]=flat('Russet cotton thread','D28963')
        ob.data.bevel_depth*=.82
