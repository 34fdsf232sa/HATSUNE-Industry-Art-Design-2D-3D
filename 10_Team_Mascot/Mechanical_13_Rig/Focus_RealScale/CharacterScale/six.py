from pathlib import Path
import fitz
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
out=root/'Posters'
layers=out/'layers'
doc=fitz.open(out/'Type/Title_06B.svg')
p=doc[0].get_pixmap(matrix=fitz.Matrix(4,4),alpha=True)
a=Image.frombytes('RGBA',(p.width,p.height),p.samples).getchannel('A').resize((238,832),Image.Resampling.LANCZOS)
title=Image.open(layers/'Title_6.png').convert('RGBA')
title.paste((0,0,0,0),(92,42,330,239))
title.paste((37,72,237,255),(92,42,330,239),a.crop((0,0,238,197)))
title.save(layers/'Title_6B.png')
art=Image.open(layers/'Paper.png').convert('RGBA')
for item in ['Title_6B','Portrait','Ball','Marks']:art.alpha_composite(Image.open(layers/(item+'.png')))
art.convert('RGB').save(out/'Focus_06B.png')
comp=Image.new('RGB',(1328,888),'#e8ebf3')
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21)
for i,(key,label) in enumerate([('06','06   /   新版粗黑'),('06B','06B   /   全直角')]):
 panel=Image.open(out/f'Focus_{key}.png').resize((640,800),Image.Resampling.LANCZOS)
 x=16+656*i
 comp.paste(panel,(x,16))
 ImageDraw.Draw(comp).text((x+2,834),label,font=font,fill='#2548ed')
comp.save(out/'Compare_06.png')
