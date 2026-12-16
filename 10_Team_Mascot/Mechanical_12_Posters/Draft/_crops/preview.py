import sys
from PIL import Image
b=sys.argv[1]
im=Image.open(b+r'\Posters\03_Focus_Tilt\Output\F0001.png').convert('RGBA')
print(im.size)
bg=Image.new('RGBA',im.size,(255,254,250,255));bg.alpha_composite(im)
bg.convert('RGB').resize((720,900),Image.LANCZOS).save(b+r'\Posters\03_Focus_Tilt\Preview.png')
