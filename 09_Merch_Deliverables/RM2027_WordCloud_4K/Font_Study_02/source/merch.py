"""Typeset the 76-frame RM ending at 2x, then adapt the same mask for 2027 merchandise."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import hashlib,json,os,random
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from github_study import SOURCE,OUT,shot,G,mask_for,records,names,colors,repo_rows,save,slogan


@lru_cache(None)
def cloud_font(size):
    return ImageFont.truetype(shot.CJK,size)


class DoubleSize:
    def __init__(self,canvas):
        self.draw=ImageDraw.Draw(canvas)
    def text(self,xy,word,font,fill):
        self.draw.text((2*xy[0],2*xy[1]),word,font=cloud_font(font.size*2),fill=fill)


def archive(entry):
    mask=mask_for(SOURCE/entry['file'],490,650)
    canvas=Image.new('RGB',(3840,2160))
    rows,fonts=repo_rows()
    shot.pack_rows(DoubleSize(canvas),rows,fonts,mask,7,shot.SHORT)
    slogan(ImageDraw.Draw(canvas),2)
    canvas.save(OUT/'github_4K'/(entry['id']+'.png'),compress_level=2)


@lru_cache(None)
def metrics(size,word):
    return cloud_font(size).getlength(word)


def lines(mask,pad,adjust):
    height=1707 if pad else 2160
    border=87 if pad else 97
    y=393 if pad else 500
    rng=random.Random(55)
    slots=[]
    while y<height-border:
        size=rng.choice([24,26,28])-adjust
        if y+size+7>height-border:break
        start=(y+1)//2
        end=(y+size+2)//2
        for left,right in shot.free_runs(mask,start,end,pad=1):
            x0=max(border,left*2)
            x1=min(3840-border,right*2)
            if x1-x0>=size:
                slots.append((x0,x1,y,size))
        y+=size+1
    return slots


def layout(mask,pad):
    roster=names(records)
    assert len(set(roster))==840
    priority=['江苏联合职业技术学院','初音重工','东南大学成贤学院','天钺']
    for adjust in range(0,9):
        slots=lines(mask,pad,adjust)
        capacity=sum((right-left)/size for left,right,y,size in slots)
        if capacity<4660:continue
        rng=random.Random(7)
        todo=[w for w in roster if w not in priority]
        rng.shuffle(todo)
        todo.sort(key=lambda w:len(w)>10,reverse=True)
        short=sorted([w for w in todo if len(w)<=5],key=len)
        rng.shuffle(slots)
        slots.sort(key=lambda item:item[1]-item[0],reverse=True)
        packed=[]
        for i,(left,right,y,size) in enumerate(slots):
            x=left+rng.randrange(0,8)
            row=[]
            if i<2:
                for w in priority[2*i:2*i+2]:
                    row.append(w)
                    x+=metrics(size,w)+9
            while x<right-10:
                space=right-x
                if todo:
                    index=next((k for k,w in enumerate(todo) if metrics(size,w)+1<=space),None)
                else:index=None
                if index is not None:
                    w=todo.pop(index)
                else:
                    pool=[w for w in short if metrics(size,w)+1<=space]
                    if not pool:break
                    w=rng.choice(pool)
                row.append(w)
                x+=metrics(size,w)+rng.randrange(7,13)
            if not row:continue
            if i<2:
                pair=row[:2]
                row=row[2:]
                rng.shuffle(row)
                row[len(row)//2:len(row)//2]=pair
            else:rng.shuffle(row)
            width=sum(metrics(size,w) for w in row)
            space=min(12,(right-left-width)/max(1,len(row)-1))
            x=left+(right-left-width-space*(len(row)-1))/2
            for w in row:
                ink=G.dim(rng.choice(colors),rng.uniform(.42,.85))
                packed.append((w,x,y,size,ink))
                x+=metrics(size,w)+space
        if not todo:
            assert {p[0] for p in packed}==set(roster)
            return packed,adjust
    raise ValueError('Roster not fully placed')


def merchandise(entry,pad):
    height=1707 if pad else 2160
    mask=mask_for(SOURCE/entry['file'],372 if pad else 432,515 if pad else 650)
    placed,adjust=layout(mask,pad)
    canvas=Image.new('RGB',(3840,height))
    draw=ImageDraw.Draw(canvas)
    slogan(draw,2,pad)
    border=85 if pad else 95
    for word,x,y,size,color in placed:
        box=draw.textbbox((x,y),word,font=cloud_font(size))
        assert box[0]>=border-2 and box[2]<=3840-border+2 and box[3]<=height-border+2,(word,box)
        draw.text((x,y),word,font=cloud_font(size),fill=color)
    kind='deskmat' if pad else 'rm2027'
    save(canvas,kind,entry['id'])
    return dict(coverage=len(set(p[0] for p in placed)),count=len(placed),size_adjustment=adjust)


def generate(entry):
    archive(entry)
    entry['rm2027']=merchandise(entry,False)
    entry['deskmat']=merchandise(entry,True)
    print(entry['id'],entry['rm2027']['size_adjustment'],entry['deskmat']['size_adjustment'],flush=True)
    return entry

if __name__=='__main__':
    assert os.environ.get('PYTHONHASHSEED')=='0'
    (OUT/'github_4K').mkdir(exist_ok=True)
    choices=json.loads((SOURCE/'github.json').read_text(encoding='utf8'))
    with ProcessPoolExecutor(max_workers=5) as pool:
        result=list(pool.map(generate,choices))
    (SOURCE/'catalog.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
