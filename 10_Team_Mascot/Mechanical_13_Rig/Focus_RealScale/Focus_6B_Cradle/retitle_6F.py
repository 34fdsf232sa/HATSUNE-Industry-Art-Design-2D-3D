"""Taller 重 (two-step stroke, looser spacing); 工 moves down by the added height.
Usage: python retitle_tall.py [GH]   -> writes Final_6E"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,sys,shutil
src=Path(__file__).resolve().parent
old=src/'Final_6B'
out=src/'Final_6F'
blue=(37,72,237)
X0,Y0,W=107,471,208
PX=185/94                      # vertical px per unit of the earlier glyph: stroke weights stay the same
GH=108
H=round(GH*PX);SHIFT=H-185
fill=[(6,30,94,74)]
holes=[(24,39,76,47),(24,57,76,65)]
over=[(6,0,94,10),(0,15,100,25),(39,8,61,100),(5,80,95,90),(0,96,100,108)]  # original straight strokes, wider gaps
def draw(S=8):
 im=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(im)
 def r(b,c):d.rectangle((b[0]*W*S/100,b[1]*H*S/GH,b[2]*W*S/100-1,b[3]*H*S/GH-1),fill=c)
 for b in fill:r(b,255)
 for b in holes:r(b,0)
 for b in over:r(b,255)
 return im.resize((W,H),Image.Resampling.LANCZOS)
t=Image.open(old/'layers/Title_6B.png').convert('RGBA')
a=np.asarray(t.getchannel('A'))
rows=np.where(a[:,92:330].any(1))[0]
runs=np.split(rows,np.where(np.diff(rows)>1)[0]+1)
print('title rows',[(int(r[0]),int(r[-1])) for r in runs])
ys,xs=np.where(a>0);print('title layer bbox',xs.min(),ys.min(),xs.max(),ys.max())
gy0=int(runs[-1][0]);gy1=int(runs[-1][-1])+1      # 工
assert gy0>Y0+185
gong=t.crop((92,gy0,330,gy1))
t.paste((0,0,0,0),(92,Y0-8,330,gy1+SHIFT+4))
t.paste(blue+(255,),(X0,Y0,X0+W,Y0+H),draw())
t.paste(gong,(92,gy0+SHIFT))
print('H',H,'shift',SHIFT,'工',gy0+SHIFT,gy1+SHIFT)
(out/'layers').mkdir(parents=True,exist_ok=True)
for f in (old/'layers').glob('*.png'):shutil.copyfile(f,out/'layers'/f.name)
t.save(out/'layers/Title_6B.png')
c=Image.new('RGBA',(1440,1800))
for key in ('Paper','Title_6B','Portrait','Eyes','Ball','Dots','Print','Marks'):c.alpha_composite(Image.open(out/'layers'/(key+'.png')))
final=c.convert('RGB');before=Image.open(old/'Focus_06B.png').convert('RGB')
y,x=np.where(np.any(np.asarray(before)!=np.asarray(final),axis=-1))
print('difference:',len(x),x.min(),y.min(),x.max(),y.max())
assert x.min()>=92 and x.max()<330 and y.min()>=Y0-8 and y.max()<gy1+SHIFT+4
final.save(out/'Focus_06B.png')
final.resize((720,900),Image.Resampling.LANCZOS).save(out/'Preview.png')
ims=[Image.open(src/f'Final_6{k}/Focus_06B.png').convert('RGB') for k in 'BEF']
s=Image.new('RGB',(3*310+10,900+20+240),'#edf0f7')
for i,im in enumerate(ims):
 s.paste(im.crop((60,30,360,930)),(10+i*310,10))
 s.paste(im.resize((180,225),Image.Resampling.LANCZOS),(70+i*310,925))
s.save(out/'Title_comparison.png')
rects=''.join(f'M{a} {b}h{c-a}v{d-b}h{a-c}Z' for a,b,c,d in fill+over)+''.join(f'M{a} {b}v{d-b}h{c-a}v{b-d}Z' for a,b,c,d in holes)
svg=(old/'Title_06B.svg').read_text(encoding='utf8').replace('height="832"',f'height="{832+SHIFT}"').replace('238 832"',f'238 {832+SHIFT}"').replace('translate(107 690)',f'translate(107 {690+SHIFT})').splitlines()
svg=[l if 'glyph-重' not in l else f'<path id="glyph-重" transform="translate({X0} {Y0}) scale({W/100} {H/GH})" d="{rects}"/>' for l in svg]
(out/'Title_06B.svg').write_text('\n'.join(svg),encoding='utf8')
