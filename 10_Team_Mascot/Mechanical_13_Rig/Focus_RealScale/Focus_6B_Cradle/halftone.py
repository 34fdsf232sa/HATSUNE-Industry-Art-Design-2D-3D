from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, binary_fill_holes, distance_transform_edt, grey_opening
from scipy.spatial.transform import Rotation
import json,shutil
src=Path(__file__).resolve().parent
out=src/'Halftone'
layers=out/'layers'
layers.mkdir(exist_ok=True,parents=True)
info=json.loads((src/'projection.json').read_text())
cx,cy=map(round,info['center'])
diam=round(info['diameter'])
pos=(cx-diam//2,cy-diam//2)
blue=np.array([37,72,237]);paper=np.array([255,254,250])
pitch=9.6
def screen(x,y):
 # Sample sphere lighting once per cell so each printed dot stays circular.
 step=2*pitch/diam
 u=(x+y)/np.sqrt(2)/step
 v=(y-x)/np.sqrt(2)/step
 i,j=np.rint(u),np.rint(v)
 a=(i-j)*step/np.sqrt(2);b=(i+j)*step/np.sqrt(2)
 z=np.sqrt(np.clip(1-a*a-b*b,0,1))
 light=np.clip(-.48*a-.60*b+.64*z,-1,1)
 weight=np.clip((1-light)/1.53,0,1)
 radius=.055+.423*weight**.86
 return (np.hypot(u-i,v-j)<=radius)&(np.hypot(a,b)<.962)
def blend(t):
 return np.uint8(np.where(t[...,None],blue,paper))
R=Rotation.from_euler('xyz',[5,0,-16],degrees=True).as_matrix()
tex=np.asarray(Image.open(src.parent/'DimpleOnly/Studio/ball_print_texture.png').convert('L'))
N=diam*6
y,x=(np.mgrid[:N,:N]+.5)*2/N-1
r=np.hypot(x,y)
u,w,z=(np.stack([x,-np.sqrt(np.maximum(0,1-r*r)),-y],axis=-1)@R).transpose(2,0,1)
k=np.arccos(np.clip(-w,-1,1))/np.maximum(1e-6,np.hypot(u,z))/2.4
glyph=map_coordinates(tex,np.array([.5-z*k,.5+u*k])*len(tex)-.5,order=1,mode='nearest')<135
clearance=distance_transform_edt(~binary_fill_holes(glyph))/6
dots=screen(x,y)&(clearance>3.1)
shape=(r<=1)
mask=np.asarray(Image.open(src/'Mask.png').convert('RGB').crop((*pos,pos[0]+diam,pos[1]+diam)),float)
cut=grey_opening(np.clip((np.minimum(mask[:,:,0],mask[:,:,2])-mask[:,:,1]-18)/209,0,1),size=5)
def layer(name,rgb,alpha,clip=True):
 im=Image.fromarray(np.dstack([rgb,255*alpha.astype(np.uint8)])).resize((diam,diam),Image.Resampling.LANCZOS)
 if clip:im.putalpha(Image.fromarray((np.asarray(im.getchannel('A'))*cut).astype('uint8')))
 full=Image.new('RGBA',(1440,1800));full.alpha_composite(im,pos);full.save(layers/(name+'.png'))
layer('Ball',blend(r>.95),shape)
layer('Dots',blend(np.ones_like(shape)),dots&(r<.956))
layer('Print',blend(np.ones_like(shape)),glyph&shape)
for key in ('Paper','Portrait','Title_6B','Eyes','Marks'):
 shutil.copyfile(src/'Posters/layers'/(key+'.png'),layers/(key+'.png'))
canvas=Image.new('RGBA',(1440,1800))
for key in ('Paper','Title_6B','Portrait','Eyes','Ball','Dots','Print','Marks'):
 canvas.alpha_composite(Image.open(layers/(key+'.png')))
final=canvas.convert('RGB')
final.save(out/'Focus_06B.png')
final.resize((720,900),Image.Resampling.LANCZOS).save(out/'Preview.png')
final.crop((210,982,728,1480)).resize((777,747),Image.Resampling.LANCZOS).save(out/'Grip.png')
# The same screen in the existing model's arc-length UV coordinates.
n=len(tex)
print_ink=tex<135
free=distance_transform_edt(~binary_fill_holes(print_ink))>3.1*n/(diam*1.2)
dotgrid=np.zeros_like(print_ink)
for y0 in range(0,n,200):
 a,b=(np.mgrid[y0:min(n,y0+200),:n]+.5)/n*2.4-1.2
 angle=np.hypot(a,b)
 sinc=np.sinc(angle/np.pi)
 xx,depth,zz=(np.stack((b*sinc,-np.cos(angle),-a*sinc),axis=-1)@R.T).transpose(2,0,1)
 dotgrid[y0:y0+len(a)]=screen(xx,-zz)&(depth<0)&(angle<1.172)
ink=np.where(print_ink,6,np.where(free&dotgrid,44,235)).astype('uint8')
Image.fromarray(ink).convert('RGB').save(out/'Halftone_print.png')

