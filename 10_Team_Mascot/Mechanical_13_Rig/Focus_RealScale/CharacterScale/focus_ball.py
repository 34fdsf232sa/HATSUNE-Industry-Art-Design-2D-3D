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
 box=(0,820,720,1800)
 a=np.array(Image.open(folder/'CleanPose.png').convert('RGBA').crop(box))
 y,x=np.mgrid[box[1]:box[3],box[0]:box[2]]
 g=a[:,:,:3]@[.262,.65,.088]/255
 d=np.hypot((x+y)*.7071%11-5.5,((y-x)*.7071+2200)%11-5.5)
 t=np.sqrt(np.clip((.825-g)*1.86,0,1))*6.55-d+.4
 a[:,:,:3]=ink(np.where(g<.405,1,np.where(g>.817,0,t)))
 im.paste(Image.fromarray(a),box)
 return im
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
def square(ch,paths):
 # Display lettering on a 100-unit grid. Flat ends and square counters.
 im=Image.new('L',(1000,1000))
 d=ImageDraw.Draw(im)
 def r(x,y,w,h,c=255):
  paths.append(f'M{x} {y}h{w}v{h}h{-w}Z' if c else f'M{x} {y}v{h}h{w}v{-h}Z')
  d.rectangle((10*x,10*y,10*(x+w)-1,10*(y+h)-1),fill=c)
 def p(v):
  paths.append('M'+'L'.join(f'{x} {y}' for x,y in v)+'Z')
  d.polygon([(10*x,10*y) for x,y in v],fill=255)
 if ch=='工':
  r(4,4,92,23);r(0,73,100,23);r(37,23,26,55)
 if ch=='重':
  r(6,0,88,10);r(0,13,100,10);r(6,26,88,40)
  r(24,35,52,6,0);r(24,51,52,6,0)
  r(5,69,90,10);r(0,82,100,12);r(39,8,22,80)
 if ch=='音':
  r(39,0,22,7);r(4,7,92,14);r(17,19,19,13);r(64,19,19,13);r(0,30,100,14)
  r(7,48,86,51);r(27,60,46,7,0);r(27,79,46,7,0)
 if ch=='初':
  r(14,0,17,13);r(1,13,40,16)
  p([(22,28),(41,28),(30,48),(1,68),(1,48),(13,40)])
  r(14,45,17,55)
  p([(28,42),(34,47),(39,39),(47,46),(40,55),(45,60),(38,73),(28,61)])
  r(45,3,54,18);r(80,20,19,79);r(68,81,15,18)
  p([(52,20),(71,20),(70,54),(65,78),(50,100),(34,89),(47,70),(51,50)])
 return im.crop(im.getbbox())
def title(n):
 f={1:'dotgothic16',4:'trainone',6:'delagothicone'}[n]
 font=ImageFont.truetype(str(next((base/'Draft/_fonts2'/f).glob('*.ttf'))),900)
 im=clear()
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="238" height="832" viewBox="92 42 238 832" fill="#2548ed">']
 ft=TTFont(next((base/'Draft/_fonts2'/f).glob('*.ttf')))
 gs=ft.getGlyphSet()
 for i,ch in enumerate('初音重工'):
  g=Image.new('L',(1200,1200))
  ImageDraw.Draw(g).text((600,600),ch,font=font,anchor='mm',fill=255)
  g=g.crop(g.getbbox())
  if n==6:
   paths=[]
   g=square(ch,paths)
   path=''.join(paths)
   left,top,gw,gh=[(1,0,98,100),(0,0,100,99),(0,0,100,94),(0,4,100,92)][i]
  else:
   glyph=gs[ft.getBestCmap()[ord(ch)]]
   pen=SVGPathPen(gs)
   glyph.draw(pen)
   path=pen.getCommands()
   bounds=BoundsPen(gs)
   glyph.draw(bounds)
   left,low,right,top=bounds.bounds
   gw,gh=right-left,low-top
  w,h=(218,188) if n!=6 else (208,185)
  if i==3:h=int(.89*h)
  svg.append(f'<path id="glyph-{ch}" transform="translate({211-w//2} {145+i*209-h//2}) scale({w/gw} {h/gh}) translate({-left} {-top})" d="{path}"/>')
  g=g.resize((w,h),Image.Resampling.LANCZOS)
  im.paste(blue+(255,),(211-w//2,145+i*209-h//2,211-w//2+w,145+i*209-h//2+h),g)
 (out/'Type').mkdir(exist_ok=True)
 (out/'Type'/f'Title_0{n}.svg').write_text('\n'.join(svg+['</svg>']),encoding='utf8')
 return im
ground=Image.new('RGBA',size,paper)
dr=ImageDraw.Draw(ground)
dr.rectangle((0,0,53,1800),blue)
typeim=Image.open(src/'03_Focus_Tilt_Type.png').convert('RGBA')
hand=make_hand()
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
panels=[]
for n in (1,4,6):
 t=title(n)
 t.save(layers/f'Title_{n}.png')
 final=ground.copy()
 for im in [t,hand,ball,typeim]:final.alpha_composite(im)
 final.convert('RGB').save(out/f'Focus_0{n}.png')
 panels.append(final.resize((432,540),Image.Resampling.LANCZOS))
compare=Image.new('RGB',(432*3+16*4,605),'#e6e8ed')
d=ImageDraw.Draw(compare)
for i,(pic,name) in enumerate(zip(panels,['01   DotGothic16','04   Train One','06   Dela Gothic One  /  Squared'])):
 x=16+448*i
 compare.paste(pic,(x,16))
 d.text((x,570),name,font=ImageFont.truetype(str(base/'source/fonts/SpaceMono.ttf'),17),fill=blue)
compare.save(out/'Compare.png')

detail=final.convert('RGB').crop((cx-252,cy-192,cx+252,cy+192))
detail.resize((1050,800),Image.Resampling.LANCZOS).save(out/'Grip.png')



