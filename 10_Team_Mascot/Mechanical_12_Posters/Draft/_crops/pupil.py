import sys
import numpy as np
from PIL import Image
from scipy import ndimage
b=sys.argv[1]
ox,oy=300,640
seed={'L':(901,939),'R':(1140,821)}
for n in sys.argv[2:]:
    im=np.asarray(Image.open(b+r'\Draft\03_Gaze'+n+'.png').convert('RGB')).astype(int)
    m=np.abs(im-np.array([41,33,58])).sum(2)<30
    lab,k=ndimage.label(m)
    row=[n]
    for e,(sx,sy) in seed.items():
        best=None
        for i in range(1,k+1):
            ys,xs=np.nonzero(lab==i)
            if not 250<len(xs)<2500:continue
            cx,cy=xs.mean()+ox,ys.mean()+oy
            d=np.hypot(cx-sx,cy-sy)
            if d<70 and (best is None or d<best[0]):best=(round(float(d),1),len(xs),round(float(cx),1),round(float(cy),1))
        row.append((e,best))
    print(row)
