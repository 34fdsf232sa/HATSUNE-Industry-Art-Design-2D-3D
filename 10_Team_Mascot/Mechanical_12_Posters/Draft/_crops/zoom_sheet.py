import sys
from PIL import Image, ImageDraw, ImageChops, ImageFont
c=sys.argv[1]
a=Image.open(c+r'\layout_z115.png'); d=Image.open(c+r'\layout_z115d.png')
print('default vs explicit diff bbox', ImageChops.difference(a,d).getbbox())
items=[('layout_none.png','baseline  zoom 1.00 lift 0 (orig lift 110: not shown)'),('layout_z110.png','A  HH_ZOOM=1.10  HH_LIFT=0'),('layout_z115.png','B  HH_ZOOM=1.15  HH_LIFT=0  (recommended)'),('layout_z122.png','C  HH_ZOOM=1.22  HH_LIFT=0')]
W=720;H=900;P=40
sheet=Image.new('RGB',(W*4,H+P),(30,30,30))
dr=ImageDraw.Draw(sheet)
try: f=ImageFont.truetype('arial.ttf',22)
except: f=None
for i,(fn,l) in enumerate(items):
    sheet.paste(Image.open(c+'\\'+fn).convert('RGB'),(i*W,P))
    dr.text((i*W+10,8),l,fill=(255,255,255),font=f)
sheet.save(c+r'\zoom_sheet.png')
# eye crops at full res of the final poster
full=Image.new('RGBA',(1440,1800),(255,254,250,255))
for n in ('Ground','Screen','Type'):
    full.alpha_composite(Image.open(sys.argv[2]+r'\Art\03_Focus_Tilt_'+n+'.png').convert('RGBA'))
full.crop((760,560,1440,1100)).convert('RGB').save(c+r'\eyes_z115_crop.png')
