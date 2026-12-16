import sys
from PIL import Image
b,out=sys.argv[1],sys.argv[2]
bg=Image.new('RGBA',(1440,1800),(255,254,250,255))
for n in ('Ground','Screen','Type'):
    bg.alpha_composite(Image.open(b+r'\Art\03_Focus_Tilt_'+n+'.png').convert('RGBA'))
bg.crop((440,1000,1440,1800)).save(out+r'\corner_v2.png')
bg.resize((720,900)).save(out+r'\full_v2.png')
