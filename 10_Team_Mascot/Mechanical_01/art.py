"""Mechanical club portrait • 2D Kits layer assembly. Frames are alternate print plates."""
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'08_Tools_And_MCP'))
from blender2dkits import core,mask,text,anim

scene=core.new_scene('初音重工  /  机械组',1,3,width=1400,height=1680)
text.set_raster_dir(ROOT/'text')
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.eevee.taa_render_samples=8
scene.render.filter_size=1.0
scene.timeline_markers.new('纸面展示',frame=1)
scene.timeline_markers.new('透明立绘',frame=2)
paper=core.color_layer('00  Warm paper',(0,0,1400,1680),'#FFFDF7',z=0)
core.key_opacity(paper,1,1)
core.key_opacity(paper,0,2)
core.key_opacity(paper,1,3)
ox,oy=139,112
def coord(x,y):
    return (ox+x,oy+y)
def trace(points):
    return [coord(x,y) for x,y in points]

# Boundaries follow the actual drawn contour. Keep a small trap at shared seams.
cap=trace([(176,26),(817,7),(981,226),(986,380),(949,469),(886,506),(811,491),(778,450),(761,406),(772,369),(777,345),(725,354),(671,313),(660,302),(645,304),(636,281),(605,282),(586,305),(509,315),(430,333),(371,361),(352,378),(357,422),(287,452),(189,344)])
head=trace([(175,13),(851,0),(1015,272),(1012,780),(941,823),(909,824),(894,762),(868,733),(852,693),(812,658),(795,615),(760,594),(759,641),(773,681),(789,683),(744,707),(679,724),(650,733),(624,698),(564,651),(492,606),(450,620),(405,651),(356,590),(308,475),(226,442),(143,320)])
arm=trace([(28,503),(233,388),(357,430),(352,620),(277,792),(274,831),(250,861),(208,878),(167,886),(132,886),(111,880),(87,855),(75,824),(26,801)])
def art(name,z,include=None,exclude=()):
    layer=core.image_layer(name,str(ROOT/'Ink.png'),rect=(ox,oy,1122,1402),z=z)
    if include:
        mask.add_mask(layer,'polygon',points=include,margin=8,expansion=1.0)
    for poly in exclude:
        mask.add_mask(layer,'polygon',points=poly,mode='subtract',margin=8)
    return layer
body=art('01  Knit and overalls',1,exclude=[head,arm])
face=art('02  Face, hair and braid',2,head,[cap])
helmet=art('03  Hardhat and inspection lenses',3,cap)
hand=art('04  Glove and nut',4,arm)

# Screen-printed patch on the front pocket. Graphic follows the slant of the seam.
navy='#342B43'
ivory='#FFEDD2'
orange='#F79849'
patch=core.poly_layer('05  Woven patch',trace([(424,1157),(590,1142),(577,1206),(411,1221)]),navy,z=6)
strip=core.poly_layer('06  Patch tab',trace([(590,1142),(603,1141),(590,1205),(577,1206)]),orange,z=7)
letter=text.text_layer('07  Team name','初音重工',font='C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf',size_px=33,tracking=2,x=ox+501,y=oy+1181,anchor='ink-center',color=ivory,z=8)
anim.key_rotation(letter,-5,1,anchor=coord(501,1181))
for i,(a,b) in enumerate([((431,1163),(581,1150)),((422,1212),(570,1199))]):
    core.line_layer('08  Edge seam '+str(i),coord(*a),coord(*b),1,ivory,dash=dict(pitch=8,duty=.5),opacity=.64,z=9+i)

scene.timeline_markers.new('原画 · 无布标',frame=3)
for obj in list(scene.objects):
    if obj.name.startswith(('05  ','06  ','07  ','08  ')) and obj.type=='MESH':
        core.key_opacity(obj,1,1)
        core.key_opacity(obj,0,3)
scene.frame_set(1)
scene.render.filepath='//renders/'
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath and not im.packed_file:
        im.pack()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='TEXTURE'
core.save(str(ROOT/'HH_Mechanical_01.blend'))
core.render(scene,[1,2,3],str(ROOT/'renders'))
