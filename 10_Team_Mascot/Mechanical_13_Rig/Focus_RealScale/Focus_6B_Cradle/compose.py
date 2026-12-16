from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
folder=Path(__file__).resolve().parent
base=folder.parents[2]/'Mechanical_12_Posters'
out=folder/'Posters'
layers=out/'layers'
layers.mkdir(exist_ok=True,parents=True)
src=base/'Art'
blue=(37,72,237);paper=(255,254,250)
size=(1440,1800)
def clear():return Image.new('RGBA',size)
def ink(a):
 a=np.clip(a,0,1)[...,None]
 return (np.array(paper)+(np.array(blue)-paper)*a+.5).astype('uint8')
def make_hand():
 im=Image.open(src/'03_Focus_Tilt_Screen.png').convert('RGBA')
 box=(0,800,735,1800)
 a=np.array(Image.open(folder/'CleanPose.png').convert('RGBA').crop(box))
 y,x=np.mgrid[box[1]:box[3],box[0]:box[2]]
 g=a[:,:,:3]@[.262,.65,.088]/255
 d=np.hypot((x+y)*.7071%11-5.5,((y-x)*.7071+2200)%11-5.5)
 t=np.sqrt(np.clip((.825-g)*1.86,0,1))*6.55-d+.4
 a[:,:,:3]=ink(np.where(g<.405,1,np.where(g>.817,0,t)))
 im.paste(Image.fromarray(a),box)
 return im
ground=Image.new('RGBA',size,paper)
dr=ImageDraw.Draw(ground)
dr.rectangle((0,0,53,1800),blue)
typeim=Image.open(src/'03_Focus_Tilt_Type.png').convert('RGBA')
hand=make_hand()
def map_eyes():
 box=(780,646,1360,1050)
 a=np.array(Image.open(folder/'CleanPose.png').convert('RGB').crop(box),float)
 matte=np.array(Image.open(folder/'EyeMask.png').convert('RGB').crop(box),float)
 alpha=np.clip((np.minimum(matte[:,:,0],matte[:,:,2])-matte[:,:,1]-16)/230,0,1)
 y,x=np.mgrid[box[1]:box[3],box[0]:box[2]]
 g=a@[.262,.65,.088]
 # Follow the actual iris artwork, including upper shadow, lower fan and two glints.
 density=np.interp(g,[0,44,61,73,97,122,142,167,196,207,226,230,255],[1,1,.91,.80,.68,.53,.39,.25,.15,.11,.018,.0,.0])
 d=np.hypot((x+y)*.7071%4-2,((y-x)*.7071+2200)%4-2)
 screen=np.clip(np.sqrt(density)*2.35-d+.45,0,1)
 density+=.12*(screen-density)*np.sin(density*np.pi)
 eye=np.dstack([ink(density),np.round(alpha*255).astype('uint8')])
 layer=clear()
 layer.paste(Image.fromarray(eye),box)
 # Rebuild the eye surrounds from the 3D pass without the old added pupils.
 hair=(a[:,:,2]>a[:,:,0]+7)&(g<166)
 outer=np.where(hair,np.interp(g,[40,100,135,171],[1,1,.74,.2]),np.interp(g,[0,65,115,135,160,192,255],[1,1,.9,.68,.22,0,0]))
 outer=np.where(alpha>.52,0,outer)
 area=np.maximum(1-((x-932)/149)**2-((y-919)/112)**2,1-((x-1215)/154)**2-((y-780)/134)**2)
 mask=np.clip(area*6,0,1)
 mask[(g<137)&(a[:,:,2]>a[:,:,0]+7)&(alpha<.01)&(area<.36)]=0
 patch=Image.fromarray(ink(outer)).convert('RGBA')
 hand.paste(patch,box,Image.fromarray((mask*255).astype('uint8')))
 return layer
eyes=map_eyes()
eyes.save(layers/'Eyes.png')
import json
proj=json.loads((folder/'projection.json').read_text())
cx,cy=map(round,proj['center'])
diam=round(proj['diameter'])
typeim.paste((0,0,0,0),(350,950,680,1310))
dt=ImageDraw.Draw(typeim)
for i in (-1,1):
 for j in (-1,1):
  dt.line([(cx+i*108,cy+j*134),(cx+i*134,cy+j*134),(cx+i*134,cy+j*108)],fill=blue,width=4)
# A short extension of the original registration dots
for i in range(19):
 for j in range(4):
  x,y=374+18*i,57+18*j
  a=5.7-.26*i
  dr.ellipse((x-a,y-a,x+a,y+a),blue)
# Place registration brackets behind the hand.
mark=np.asarray(typeim).copy()
mark[900:1500,:,3]=(mark[900:1500,:,3].astype(float)*(1-np.asarray(hand)[900:1500,:,3]/255)).astype('uint8')
typeim=Image.fromarray(mark)
def ball_layer():
 im=clear()
 file=folder.parent/'DimpleOnly/Studio/ball.png'
 if not file.exists():file=file.parent/'_draft/ball.png'
 if not file.exists():raise FileNotFoundError(file)
 print('Artwork:',file)
 b=Image.open(file).convert('RGBA')
 b=b.crop(b.getchannel('A').point(lambda v:255 if v>125 else 0).getbbox())
 b=b.resize((720,720),Image.Resampling.LANCZOS)
 a=np.array(b)
 y,x=(np.mgrid[:720,:720]+.5)/360.-1
 gray=a[:,:,:3]@[.262,.65,.088]/255
 rad=np.hypot(x,y)
 dots=np.hypot((x+y)*.7071*60%4-2,(x-y)*.7071*60%4-2)
 from scipy.ndimage import gaussian_filter
 soft=gaussian_filter(gray,8)
 relief=soft-gray
 tone=np.clip((.97-soft)*.89+.055+relief*5.6,0,.87)
 t=np.clip(np.sqrt(tone)*2.55-dots+.08,0,1)
 # Preserve fine negative space in the wordmark at its printed size.
 from scipy.ndimage import map_coordinates,binary_dilation
 from scipy.spatial.transform import Rotation
 # Screen the sphere, then reprint its own artwork without glare.
 tex=np.asarray(Image.open(file.with_name('ball_print_texture.png')).convert('L'))
 v=np.stack((x,-np.sqrt(np.maximum(0,1-rad**2)),-y),-1)@Rotation.from_euler('xyz',[5,0,-16],degrees=True).as_matrix()
 u,w,z=v.transpose(2,0,1)
 scale=np.arccos(np.clip(-w,-1,1))/np.maximum(1e-6,np.hypot(u,z))/2.4
 coords=np.array([.5-z*scale,.5+u*scale])*len(tex)-.5
 glyph=map_coordinates(tex,coords,order=1,mode='nearest')<135
 keep=binary_dilation(glyph,iterations=11)
 mix=np.clip((.88-soft)*1.75,0,.52)
 t=np.where(keep,0,mix*t+(1-mix)*tone)
 t=np.where(glyph,1,t)

 t=np.maximum(t,np.clip((rad-.947)*65,0,1))
 a[:,:,:3]=ink(t)
 b=Image.fromarray(a).resize((diam,diam),Image.Resampling.LANCZOS)
 left,top=cx-diam//2,cy-diam//2
 mask=np.asarray(Image.open(folder/'Mask.png').convert('RGB').crop((left,top,left+diam,top+diam)),float)
 cut=np.clip((np.minimum(mask[:,:,0],mask[:,:,2])-mask[:,:,1]-18)/209,0,1)
 from scipy.ndimage import grey_opening
 cut=grey_opening(cut,size=5)
 b.putalpha(Image.fromarray((np.array(b.getchannel('A'))*cut).astype('uint8')))
 im.alpha_composite(b,(left,top))
 return im
ball=ball_layer()
for name,im in [('Paper',ground),('Portrait',hand),('Ball',ball),('Marks',typeim)]:im.save(layers/(name+'.png'))

title=Image.open(folder.parent/'CharacterScale/Posters/layers/Title_6B.png').convert('RGBA')
title.save(layers/'Title_6B.png')
final=ground.copy()
for item in (title,hand,eyes,ball,typeim):final.alpha_composite(item)
final=final.convert('RGB')
final.save(out/'Focus_06B.png')
final.resize((720,900),Image.Resampling.LANCZOS).save(out/'Preview.png')
for name,box in [('Eyes',(770,640,1340,1090)),('Grip',(30,926,664,1534))]:
 final.crop(box).save(out/(name+'.png'))
