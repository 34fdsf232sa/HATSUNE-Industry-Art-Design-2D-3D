import numpy as np
from PIL import Image
from scipy import ndimage
from pathlib import Path
import json

base=Path(__file__).resolve().parents[1]
files=['Views/Target.png','A_Single.png','B_Multi.png']
def largest(mask):
    cc,total=ndimage.label(mask)
    sizes=np.bincount(cc.ravel())
    idx=1+sizes[1:].argmax()
    return cc==idx

def measure(file):
    rgb=np.asarray(Image.open(base/file).convert('RGB'),dtype=np.int16)
    h,w=rgb.shape[:2]
    scale=1100/w
    r,g,b=rgb.transpose(2,0,1)
    ink=largest(ndimage.binary_closing(g<196,iterations=1))
    shape=ndimage.binary_fill_holes(ink)
    # Sample all silhouettes on the target canvas using nearest pixel centres.
    ys=((np.arange(1320)+.5)*h/1320).astype(int)
    xs=((np.arange(1100)+.5)*w/1100).astype(int)
    shape=shape[np.ix_(ys,xs)]
    def bounds(test,rect):
        x,y,u,v=[round(n/scale) for n in rect]
        rows,cols=np.where(largest(test[y:v,x:u]))
        return np.array([x+(cols.min()+cols.max()+1)/2, y+(rows.min()+rows.max()+1)/2, np.ptp(cols)+1,np.ptp(rows)+1])*scale
    glass=(b>87)&(r<130)&(b-r>25)&(g>62)
    left=bounds(glass,(345,242,427,330))
    right=bounds(glass,(438,198,518,283))
    nut=bounds((b>112)&(g<206)&(r<220)&(b>g)&(g>90),(290,497,370,566))
    mouth=bounds((r-g>50)&(b<165),(584,536,638,589))
    # Bright orange antenna tip and the disconnected shoulder strap rivet.
    fin=bounds((r>190)&(g>109)&(g<211)&(b<133),(599,35,689,82))
    rivet=bounds((r>176)&(g>106)&(g<220)&(b<160),(642,893,682,935))
    return shape, np.array([left,right,nut,mouth,fin,rivet])
ref,points=measure(files[0])
results=[]
for file in files:
    mask,marks=measure(file)
    dist=np.linalg.norm((points-marks)[:,:2],axis=1)
    iou=np.sum(ref&mask)/np.sum(ref|mask)
    angle=np.degrees(np.arctan2(marks[0,1]-marks[1,1],marks[1,0]-marks[0,0]))
    results.append(dict(file=file,iou=round(100*iou,2),centres=marks.round(2).tolist(),error=dist.round(2).tolist(),mean=round(dist.mean(),2),angle=round(angle,2)))
    print(file,round(iou,5),dist.round(2),round(dist.mean(),2),round(angle,2))
    print(marks.round(1))
(base/'source/measurements.json').write_text(json.dumps(results,indent=2))
