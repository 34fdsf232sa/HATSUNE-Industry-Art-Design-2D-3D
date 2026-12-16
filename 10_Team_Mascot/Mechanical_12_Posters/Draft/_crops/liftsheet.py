import sys
from PIL import Image, ImageDraw
o=sys.argv[1]
names=['none','lift60','lift110','lift160']
sheet=Image.new('RGB',(720*4,900),(255,255,255))
for i,n in enumerate(names):
    t=Image.open(o+'\\layout_'+n+'.png').convert('RGB')
    ImageDraw.Draw(t).text((300,10),n,fill=(220,0,0),font_size=34)
    sheet.paste(t,(720*i,0))
sheet.save(o+'\\lift_sheet.png')
