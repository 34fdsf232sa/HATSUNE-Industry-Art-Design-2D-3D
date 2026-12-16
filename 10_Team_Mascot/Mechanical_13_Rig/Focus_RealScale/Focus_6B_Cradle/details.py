from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np
a=Image.open('Focus.png').convert('RGBA')
b=Image.open('Posters/Focus_06B.png').convert('RGB')
c=Image.open('Posters/Output/Focus_06B/F0001.png').convert('RGB')
print('max difference',np.abs(np.array(c,int)-np.array(b,int)).max())
out=Image.new('RGB',(1230,1050),'#e9edf6')
d=ImageDraw.Draw(out)
for x,im,txt in [(20,a,'彩色原稿'),(625,b,'6B  蓝白版')]:
 d.text((x,15),txt,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',23),fill='#2548ed')
 for y,box in [(60,(794,665,1379,1030)),(445,(50,942,635,1527))]:
  cropped=im.crop(box)
  d.rectangle((x,y,x+584,y+cropped.height-1),fill='#fffefa')
  out.paste(cropped,(x,y),cropped if im==a else None)
out.save('Details.png')
