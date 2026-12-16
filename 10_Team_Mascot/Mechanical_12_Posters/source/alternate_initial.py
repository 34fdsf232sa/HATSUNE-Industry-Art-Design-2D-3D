from pathlib import Path
from PIL import Image
import fitz,re
out=Path('../Posters/03_Focus_Ball_v2')
src=(out/'Type/Title_06.svg').read_text('utf8')
paths=[]
def r(x,y,w,h):paths.append(f'M{x} {y}h{w}v{h}h{-w}Z')
r(13,0,18,13);r(1,13,40,16)
r(23,28,18,10);r(15,37,18,10);r(7,46,18,10);r(1,55,18,12)
r(14,46,17,54);r(36,42,9,10);r(30,52,10,11);r(36,63,9,10)
r(45,3,54,18);r(80,20,19,79);r(68,81,15,18)
r(53,20,18,45);r(48,65,18,17);r(37,82,20,18)
svg=re.sub(r' d="[^"]+"',' d="'+''.join(paths)+'"',src,count=1)
(out/'Type/Title_06B.svg').write_text(svg,'utf8')
pics=Image.new('RGB',(500,220),'white')
for i,txt in enumerate([src,svg]):
 doc=fitz.open(stream=txt.encode(),filetype='svg')
 px=doc[0].get_pixmap()
 pics.paste(Image.frombytes('RGB',(px.width,px.height),px.samples).crop((0,0,238,215)),(i*250,0))
pics.save(out/'Type/Initial_06_AB.png')
