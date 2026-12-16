from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,shutil,sys
src=Path(__file__).resolve().parent
out=src/'Final_6B'
old=src/'Halftone'
layers=out/'layers'
if 'render' in sys.argv:
 a=np.asarray(Image.open(out/'Focus_06B.png').convert('RGB'),int)
 b=np.asarray(Image.open(out/'Output/Focus_06B/F0001.png').convert('RGB'),int)
 print('max channel delta',abs(a-b).max())
 assert abs(a-b).max()<=1
 sys.exit()
shutil.copyfile(src/'BrimFix/Portrait.png',layers/'Portrait.png')
canvas=Image.new('RGBA',(1440,1800))
for key in ('Paper','Title_6B','Portrait','Eyes','Ball','Dots','Print','Marks'):
 canvas.alpha_composite(Image.open(layers/(key+'.png')))
final=canvas.convert('RGB')
before=Image.open(old/'Focus_06B.png').convert('RGB')
y,x=np.where(np.any(np.asarray(before)!=np.asarray(final),axis=-1))
print('difference:',len(x),x.min(),y.min(),x.max(),y.max())
assert x.min()>=708 and x.max()<=920 and y.min()>=655 and y.max()<=775
final.save(out/'Focus_06B.png')
final.resize((720,900),Image.Resampling.LANCZOS).save(out/'Preview.png')
compare=Image.new('RGB',(1016,396),'#edf0f7')
d=ImageDraw.Draw(compare)
for i,im in enumerate([before,final]):
 left=12+i*502
 compare.paste(im.crop((635,598,945,807)).resize((490,330),Image.Resampling.NEAREST),(left,12))
 d.text((left,352),['修正前','修正后'][i],font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21),fill='#2548ed')
compare.save(out/'Brim_comparison.png')
