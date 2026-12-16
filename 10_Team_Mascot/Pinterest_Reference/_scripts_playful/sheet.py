import sys,json,os
from PIL import Image,ImageDraw,ImageFont
lst,imgdir,outprefix,per=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
start=int(sys.argv[5]) if len(sys.argv)>5 else 1
names=json.load(open(lst))
cols=5;W=2000;tw=W//cols;th=int(tw*1.25)
try: f=ImageFont.truetype('arialbd.ttf',30)
except Exception: f=ImageFont.load_default()
for si in range(0,len(names),per):
    chunk=names[si:si+per]; rows=(len(chunk)+cols-1)//cols
    S=Image.new('RGB',(W,rows*th),'white'); d=ImageDraw.Draw(S)
    for i,n in enumerate(chunk):
        try: im=Image.open(os.path.join(imgdir,n)).convert('RGB')
        except Exception: continue
        im.thumbnail((tw-6,th-6)); x=(i%cols)*tw+3; y=(i//cols)*th+3
        S.paste(im,(x,y)); d.rectangle([x,y,x+64,y+36],fill='black'); d.text((x+4,y+2),str(start+si+i),fill='yellow',font=f)
    S.save(f'{outprefix}{si//per+1:02d}.png')
    print(f'{outprefix}{si//per+1:02d}.png',start+si,'-',start+si+len(chunk)-1)
