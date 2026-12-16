import sys
import numpy as np
from PIL import Image
from scipy import ndimage
old,new,out=sys.argv[1:4]
seed={'L':(901,939),'R':(1140,821)}
for tag,p in (('old',old),('new',new)):
    full=Image.open(p).convert('RGBA')
    im=np.asarray(full.convert('RGB')).astype(int)
    m=np.abs(im-np.array([41,33,58])).sum(2)<30
    lab,k=ndimage.label(m[600:1100,700:1340])
    row=[tag]
    for e,(sx,sy) in seed.items():
        c=[]
        for i,sl in enumerate(ndimage.find_objects(lab),1):
            ys,xs=np.nonzero(lab[sl]==i)
            if not 120<len(xs)<2500:continue
            cx,cy=xs.mean()+sl[1].start+700,ys.mean()+sl[0].start+600
            d=np.hypot(cx-sx,cy-sy)
            if d<60:c.append((round(float(d),1),len(xs),round(float(cx),1),round(float(cy),1)))
        row.append((e,sorted(c)[:3]))
    print(row)
    bg=Image.new('RGBA',full.size,(255,255,255,255));bg.alpha_composite(full)
    bg.crop((760,700,1340,1040)).convert('RGB').save(out+'\\eyes_'+tag+'.png')
