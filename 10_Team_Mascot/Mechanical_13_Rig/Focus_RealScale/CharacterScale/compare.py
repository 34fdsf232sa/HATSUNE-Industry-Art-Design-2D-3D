from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
root=Path(__file__).resolve().parent
base=Image.new('RGB',(1328,785),'#edf0f6')
d=ImageDraw.Draw(base)
def font(sz):return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',sz)
for i,(path,label,sub) in enumerate([(root.parent/'DimpleOnly','调整前','食指 132 mm    /    球宽 177 px'),(root,'调整后','食指 84 mm    /    球宽 227 px')]):
 im=Image.open(path/'Focus.png').convert('RGBA')
 x=16+i*656
 box=(0,840,760,1600)
 crop=im.crop(box).resize((640,640),Image.Resampling.LANCZOS)
 d.rectangle((x,16,x+639,655),'#fffcf6')
 base.paste(crop,(x,16),crop)
 d.text((x,671),label,fill='#2346dd',font=font(27))
 d.text((x,716),sub,fill='#243553',font=font(22))
 if i:
  im.crop((10,900,710,1650)).save('Hand.png')
  im.thumbnail((640,800));im.save('Preview.png')
base.save('Before_After.png')
for n in ['06','06B']:
 a=np.asarray(Image.open(f'Posters/Focus_{n}.png').convert('RGB'),int)
 b=np.asarray(Image.open(f'Posters/Output/Focus_{n}/F0001.png').convert('RGB'),int)
 print(n, a.shape, abs(a-b).max())

