import sys
from PIL import Image, ImageDraw
b,out=sys.argv[1],sys.argv[2]
names=[('A','.145,.208 now'),('B','x .185'),('C','x .105'),('D','y .248'),('E','y .168')]
tiles=[]
for n,label in names:
    im=Image.open(b+r'\Draft\03_Gaze'+n+'.png').convert('RGBA')
    bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
    t=bg.crop((120,60,1040,460))
    ImageDraw.Draw(t).text((12,10),n+'  '+label,fill=(220,0,0,255),font_size=30)
    tiles.append(t)
w,h=tiles[0].size
sheet=Image.new('RGBA',(w*2,h*3),(255,255,255,255))
for i,t in enumerate(tiles):
    sheet.paste(t,((i%2)*w,(i//2)*h))
sheet.convert('RGB').save(out+r'\gaze_sheet.png')
print(sheet.size)
