"""Redraw the right-angle 重 of the title so it no longer reads as 童.
Usage: python retitle.py            -> trial sheet in _tests/zhong_trials.png
       python retitle.py A          -> write Final_6C with variant A"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,sys,shutil
src=Path(__file__).resolve().parent
old=src/'Final_6B'
blue=(37,72,237)
X0,Y0,W,H,GH=107,471,208,185,94
# glyph units: 100 wide, 94 high. (x0,y0,x1,y1); holes are cut from the box before the stem is drawn.
def glyph(top,box=(10,27,90,65),hole=(26,74),short=(16,84)):
 bx0,by0,bx1,by1=box
 return dict(fill=[box],holes=[(hole[0],by0+8,hole[1],by0+15),(hole[0],by1-15,hole[1],by1-8)],
  over=top+[(0,14,100,24),(39,min(t[1] for t in top),61,88),(short[0],68,short[1],78),(0,81,100,94)])
variants={
 'A':glyph([(46,0,82,7),(18,5,58,12)]),                      # stepped left-falling stroke
 'B':glyph([(52,0,80,6),(34,3,62,9),(16,6,44,12)]),          # three-step stroke
 'C':glyph([(20,0,74,10)],box=(12,28,88,65),short=(18,82)),  # plain short bar, off-centre
}
variants['D']=dict(fill=[(10,30,90,66)],holes=[(26,38,74,45),(26,51,74,58)],   # three-level stroke, one step taller
 over=[(56,0,86,6),(36,5,68,11),(16,10,48,16),(0,18,100,27),(39,5,61,88),(16,69,84,78),(0,82,100,94)])
def draw(v,S=8):
 im=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(im)
 def r(b,c):d.rectangle((b[0]*W*S/100,b[1]*H*S/GH,b[2]*W*S/100-1,b[3]*H*S/GH-1),fill=c)
 for b in v['fill']:r(b,255)
 for b in v['holes']:r(b,0)
 for b in v['over']:r(b,255)
 return im.resize((W,H),Image.Resampling.LANCZOS)
def title(v):
 t=Image.open(old/'layers/Title_6B.png').convert('RGBA')
 a=np.asarray(t.getchannel('A'))
 ys,xs=np.where(a[440:680]>0);print('old glyph bbox',xs.min(),ys.min()+440,xs.max(),ys.max()+440)
 t.paste((0,0,0,0),(X0-8,Y0-8,X0+W+8,Y0+H+8))
 t.paste(blue+(255,),(X0,Y0,X0+W,Y0+H),draw(v))
 return t
def compose(t):
 c=Image.new('RGBA',(1440,1800))
 for key in ('Paper','Title_6B','Portrait','Eyes','Ball','Dots','Print','Marks'):
  c.alpha_composite(t if key=='Title_6B' else Image.open(old/'layers'/(key+'.png')))
 return c.convert('RGB')
if len(sys.argv)<2:
 ims=[Image.open(old/'Focus_06B.png').convert('RGB')]+[compose(title(v)) for v in variants.values()]
 sheet=Image.new('RGB',(4*300+20,900+230),'#edf0f7')
 for i,im in enumerate(ims):
  sheet.paste(im.crop((60,30,360,900)),(10+i*300,10))
  sheet.paste(im.resize((180,225),Image.Resampling.LANCZOS),(70+i*300,895))
 sheet.save(src/'_tests/zhong_trials.png')
else:
 k=sys.argv[1];v=variants[k]
 out=src/('Final_6D' if k=='D' else 'Final_6C');(out/'layers').mkdir(parents=True,exist_ok=True)
 for f in (old/'layers').glob('*.png'):shutil.copyfile(f,out/'layers'/f.name)
 t=title(v);t.save(out/'layers/Title_6B.png')
 final=compose(t);before=Image.open(old/'Focus_06B.png').convert('RGB')
 y,x=np.where(np.any(np.asarray(before)!=np.asarray(final),axis=-1))
 print('difference:',len(x),x.min(),y.min(),x.max(),y.max())
 assert x.min()>=X0-8 and x.max()<X0+W+8 and y.min()>=Y0-8 and y.max()<Y0+H+8
 final.save(out/'Focus_06B.png')
 final.resize((720,900),Image.Resampling.LANCZOS).save(out/'Preview.png')
 cmp=Image.new('RGB',(2*300+30,870+20),'#edf0f7')
 for i,im in enumerate((before,final)):cmp.paste(im.crop((60,30,360,900)),(10+i*310,10))
 cmp.save(out/'Title_comparison.png')
 rects=''.join(f'M{a} {b}h{c-a}v{d-b}h{a-c}Z' for a,b,c,d in v['fill']+v['over'])+''.join(f'M{a} {b}v{d-b}h{c-a}v{b-d}Z' for a,b,c,d in v['holes'])
 svg=(old/'Title_06B.svg').read_text(encoding='utf8').splitlines()
 svg=[l if 'glyph-重' not in l else f'<path id="glyph-重" transform="translate({X0} {Y0}) scale({W/100} {H/GH})" d="{rects}"/>' for l in svg]
 (out/'Title_06B.svg').write_text('\n'.join(svg),encoding='utf8')
