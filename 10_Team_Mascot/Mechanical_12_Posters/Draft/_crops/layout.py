import sys
from PIL import Image
b,out,tag=sys.argv[1:4]
bg=Image.new('RGBA',(1440,1800),(255,254,250,255))
for n in ('Ground','Screen','Type'):
    bg.alpha_composite(Image.open(b+r'\Art\03_Focus_Tilt_'+n+'.png').convert('RGBA'))
bg.convert('RGB').resize((720,900),Image.LANCZOS).save(out+'\\layout_'+tag+'.png')
