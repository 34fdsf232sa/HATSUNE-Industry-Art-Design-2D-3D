import sys
from PIL import Image
b,out=sys.argv[1],sys.argv[2]
bg=Image.new('RGBA',(1440,1800),(255,254,250,255))
for n in ('Ground','Screen','Type'):
    bg.alpha_composite(Image.open(b+r'\Art\03_Focus_Tilt_'+n+'.png').convert('RGBA'))
bg.crop((700,640,1340,1080)).save(out+r'\eyes_v2.png')
