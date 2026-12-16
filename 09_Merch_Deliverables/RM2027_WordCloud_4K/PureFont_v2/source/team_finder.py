"""RoboMaster 2027 • two roster lookups, 1080p30, built with Blender 2D Kits."""
import json
import sys
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
tools = root.parents[2] / '08_Tools_And_MCP'
sys.path.insert(0,str(tools))
from blender2dkits import core, anim, text

layout=json.loads((root/'source/layout.json').read_text(encoding='utf8'))
output=root/'source/motion'
text.set_raster_dir(output/'raster')
scene=core.new_scene('RM2027 • Team finder',1,144)
core.image_layer('2027 roster',str(root/'Brick_3840x2160.png'),rect=(0,0,1920,1080),z=1)
shade=core.color_layer('Dim roster',(0,0,1920,1080),'#010408',z=2)
for frame,value in [(1,0),(12,0),(24,.89),(65,.89),(73,0),(81,.89),(123,.89),(135,0),(144,0)]:
    core.key_opacity(shade,value,frame,curve='ease-in-out')
cn='C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf'
dji=str(root.parent/'font_lab_24/fonts/Dji-Bold.ttf')
for index,(team,start,stop,color) in enumerate([('初音重工',16,71,'#33E6A2'),('天钺',75,132,'#51BEFF')]):
    row=next(r for r in layout['teams'] if r['team']==team)
    school=row['school']
    sx,y,sw,h=layout['brick'][school]
    tx,_,tw,_=layout['brick'][team]
    left,right=sx*1920-6,(tx+tw)*1920+6
    mid=(left+right)/2
    top,bottom=y*1080-4,(y+h)*1080+4
    base=10+index*10
    items=[]
    def caption(name,content,font,size,cy,ink,order):
        obj=text.text_layer(name+str(index),content,font=font,size_px=size,x=960,y=cy,
                            anchor='ink-center',color=ink,z=base+order)
        items.append(obj)
    caption('Event ', 'RM 2027     /     '+row['events'][0],dji,26,437,color,1)
    caption('Team ',team,cn,108,553,'#F4F7FB',2)
    caption('University ',school,cn,40,667,color,3)
    detail=core.image_layer('Full brightness '+team,str(root/'Brick_3840x2160.png'),rect=(0,0,1920,1080),z=base+4)
    from blender2dkits import mask
    mask.add_mask(detail,'rect',rect=(left+4,top+3,right-left-8,bottom-top-6))
    items.append(detail)
    line_y=bottom+2 if index==0 else top-2
    trace=core.line_layer('Locator '+team,(left,line_y),(right,line_y),2,color,z=base+5)
    anim.key_scale(trace,0,1,start,anchor=(left,line_y),curve='ease-out')
    anim.key_scale(trace,1,1,start+12)
    items.append(trace)
    link_start=top if index==0 else bottom
    link_end=714 if index==0 else 384
    items.append(core.line_layer('Link '+team,(mid,link_start),(960,link_end),2,color,z=base+6))
    for i,item in enumerate(items):
        for frame,val in [(1,0),(start+max(0,3-i),0),(start+11,1),(stop-8,1),(stop,0)]:
            core.key_opacity(item,val,frame,curve='ease-in-out')
    scene.timeline_markers.new(team,frame=start+11)
scene.frame_set(1)
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath and not image.packed_file:
        image.pack()
bpy.context.preferences.filepaths.save_version = 0
core.save(str(root/'RM2027_TeamFinder.blend'))
frames = range(1,145) if '--preview' not in sys.argv else [1,40,100,144]
core.render(scene,frames,str(output/'frames'))

