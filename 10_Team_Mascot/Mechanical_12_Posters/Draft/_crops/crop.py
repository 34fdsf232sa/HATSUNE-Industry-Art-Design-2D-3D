import sys
from PIL import Image
b,out=sys.argv[1],sys.argv[2]
pose=Image.open(b+r'\Poses\03_Focus_Tilt.png'); print('pose',pose.size,pose.mode)
pose.crop((700,640,1340,1080)).save(out+r'\eyes_pose.png')
fin=Image.open(b+r'\Posters\03_Focus_Tilt\Output\F0001.png'); print('final',fin.size,fin.mode)
fin.crop((700,640,1340,1080)).save(out+r'\eyes_final.png')
fin.crop((440,1000,1440,1800)).save(out+r'\corner_final.png')
