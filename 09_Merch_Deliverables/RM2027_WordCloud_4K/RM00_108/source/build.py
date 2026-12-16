from pathlib import Path
from io import BytesIO
import json, random, sys
import pymupdf as fitz
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from PIL import ImageFont

SOURCE = Path(__file__).resolve().parent
OUT = SOURCE.parent
ROOT = OUT.parent
sys.path.insert(0,str(ROOT/'Font_Study_02/source'))
from github_study import G,shot,SOURCE_HAN,records,names,colors
from functools import lru_cache
from scipy.ndimage import gaussian_filter
import numpy as np

@lru_cache(None)
def metrics(size,word):
    return pdfmetrics.stringWidth(word,'RM',size)

words=names(records)
focus=['江苏联合职业技术学院','初音重工','东南大学成贤学院','天钺']
cn,en=shot.SLOGANS[-1]


def prepare_fonts():
    pdfmetrics.registerFont(TTFont('RM',shot.CJK))
    pdfmetrics.registerFont(TTFont('Mono',str(G.MONO_B)))


def soft_mask(pad):
    size,center=(374,515) if pad else (432,653)
    raw=shot.mask_text('機甲大師',str(SOURCE_HAN),size,cy=center)
    # Keep the expanded glyphs close to the earlier stroke widths.
    mask=gaussian_filter(raw.astype(np.float32),sigma=size*.017)>.735
    # Match the inner quadrants of 甲 around its stem. Use rounded corners
    # and leave space for whole short names on both sides of the vertical.
    x0=960-size
    glyph=mask[:,x0:960]
    ys,xs=np.nonzero(glyph)
    mid=(xs.min()+xs.max())/2
    top=ys.min()
    Y,X=np.ogrid[:glyph.shape[0],:glyph.shape[1]]
    def rounded_box(cx,cy,half_width,half_height,radius):
        dx=np.maximum(abs(X-cx)-half_width+radius,0)
        dy=np.maximum(abs(Y-cy)-half_height+radius,0)
        return dx*dx+dy*dy<=radius*radius
    frame=rounded_box(mid,top+.310*size,.392*size,.310*size,.029*size)
    stem=rounded_box(mid,top+.44*size,.062*size,.44*size,.013*size)
    for side in (-1,1):
        for level in (.185,.435):
            # Give the last row of the lower windows room at the deskmat scale.
            half_height=.076 if pad and level>.3 else .070
            window=rounded_box(mid+side*.169*size,top+level*size,.107*size,half_height*size,.024*size)
            frame &= ~window
    glyph[:]=frame | stem
    return mask


def flow(mask,height,border,start,adjust):
    rng=random.Random(55)
    slots=[]
    y=start
    while y<height-border:
        inside=mask[round((y+13)/2)].any()
        choices=[24,26,28,30,32] if inside else [28,30,32,34,36,40]
        size=rng.choice(choices)-adjust
        if y+size+3>height-border:
            break
        # Probe the centre of each row, so small counters survive the word-sized spacing.
        middle=round((y+size*.5)/2)
        runs=shot.free_runs(mask,middle,middle+1,pad=0)
        for index,(left,right) in enumerate(runs):
            reach=rng.randint(2,7) if inside else 0
            x0=max(border,left*2-reach)
            x1=min(3840-border,right*2+reach)
            if index:
                x0=max(x0,runs[index-1][1]+left+3)
            if index+1<len(runs):
                x1=min(x1,right+runs[index+1][0]-3)
            if x1-x0>=size:
                slots.append((x0,x1,y,size))
        y+=size+2
    return slots


def fit(slots):
    rng=random.Random(7)
    remaining=[w for w in words if w not in focus]
    rng.shuffle(remaining)
    long_names=[w for w in remaining if len(w)>10]
    remaining=[w for w in remaining if len(w)<=10]
    short=[w for w in remaining if len(w)<=5]
    extra=[w for w in remaining if len(w)<=9]
    wide=max(b-a for a,b,y,s in slots)
    full=[s for s in slots if s[1]-s[0]==wide]
    feature=[full[-4],full[3]]
    rng.shuffle(slots)
    slots=feature+sorted([s for s in slots if s not in feature],key=lambda s:(s[1]-s[0])/s[3])
    packed=[]
    recent=[]
    for i,(left,right,y,size) in enumerate(slots):
        row=focus[2*i:2*i+2] if i<2 else []
        if right-left==wide:
            row.extend(long_names[:5])
            del long_names[:5]
        available=right-left-sum(metrics(size,w)+9 for w in row)
        while available>=size*.9:
            if available<7*size:
                candidates=[w for w in remaining if metrics(size,w)<=available]
                word=max(candidates,key=lambda w:metrics(size,w),default=None)
            else:
                word=next((w for w in remaining if metrics(size,w)<=available),None)
            if word:
                remaining.remove(word)
            else:
                pool=extra if available>size*6 else short
                candidates=[w for w in pool if metrics(size,w)<=available and w not in recent and w not in row]
                if not candidates:
                    break
                word=rng.choice(candidates)
                recent=(recent+[word])[-9:]
            row.append(word)
            available-=metrics(size,word)+rng.randrange(7,13)
        if not row:
            continue
        if i<2:
            pair=row[:2]
            row=row[2:]
            rng.shuffle(row)
            row[len(row)//2:len(row)//2]=pair
        else:
            rng.shuffle(row)
        width=sum(metrics(size,w) for w in row)
        if len(row)==1 and right-left<180:
            # Fit short whole names into counters without distorting the type.
            x=left+(right-left-width)*rng.uniform(.24,.76)
        else:
            x=None
        gap=min(12,(right-left-width)/max(1,len(row)-1))
        if x is None:
            x=left+(right-left-width-gap*(len(row)-1))/2
        for word in row:
            if right-left<330:
                ink=G.dim(rng.choice(colors[1:]),rng.uniform(.56,.86))
            else:
                ink=G.dim(rng.choice(colors),rng.uniform(.47,.86))
            if word in focus:
                ink=G.TEAMB if word in focus[1::2] else G.GREY
            packed.append((word,x,y,size,ink))
            x+=metrics(size,word)+gap
    return packed


def plan(pad):
    height,border=(1707,87) if pad else (2160,97)
    ratio=height/1080
    start=round(250*ratio)
    mask=soft_mask(pad)
    for adjust in range(10):
        slots=flow(mask,height,border,start,adjust)
        positions=fit(slots)
        if {v[0] for v in positions}==set(words):
            break
    else:
        raise ValueError('Incomplete roster')
    rows={}
    for word,x,y,size,ink in positions:
        rows.setdefault(y,[]).append((x,x+metrics(size,word)))
    for row in rows.values():
        row.sort()
        assert all(b[0]-a[1]>=3 for a,b in zip(row,row[1:]))
    coords={}
    for word,x,y,size,ink in positions:
        w=pdfmetrics.stringWidth(word,'RM',size)
        assert x>=border-1 and x+w<=3840-border+1 and y+size<=height-border,(word,x,w,y,size)
        if word not in coords or coords[word][3]*height<size:
            coords[word]=[x/3840,y/height,w/3840,size/height]
    for text,face,pt,top,ink in [(cn,'RM',58,80,G.WHITE),(en,'Mono',22,168,G.dim(G.GREY,.7))]:
        size=round(pt*ratio)
        font=ImageFont.truetype(str(G.MONO_B if face=='Mono' else shot.CJK),size)
        baseline=round(top*ratio)+font.getmetrics()[0]
        x=(3840-pdfmetrics.stringWidth(text,face,size))/2
        positions.append((text,x,baseline-.88*size,size,ink))
    print('size',height,'unique',len(coords),'items',len(positions)-2,'adjust',adjust,flush=True)
    return height,positions,coords


def artwork(pad,h,positions,variant):
    width,height,b=(900,400,10) if pad else (160,90,3)
    pw,ph=(width+2*b)*mm,(height+2*b)*mm
    data=BytesIO()
    pdf=Canvas(data,pagesize=(pw,ph),pageCompression=1,trimBox=(b*mm,b*mm,pw-b*mm,ph-b*mm),bleedBox=(0,0,pw,ph))
    pdf.setTitle(f'RM 2027 / 00 / {width} x {height} mm / {variant}')
    if variant=='Black':
        pdf.setFillColorRGB(0,0,0)
        pdf.rect(0,0,pw,ph,stroke=0,fill=1)
    pdf.translate(b*mm,b*mm)
    pdf.scale(width*mm/3840,height*mm/h)
    for word,x,y,size,ink in positions:
        if variant=='WhiteMask':
            ink=(0,0,0)
        pdf.setFillColorRGB(*(c/255 for c in ink))
        pdf.setFont('Mono' if word==en else 'RM',size)
        pdf.drawString(x,h-y-size*.88,word)
    pdf.showPage()
    pdf.save()
    return data.getvalue()


def export(pad):
    h,items,coords=plan(pad)
    label='Pad_900x400' if pad else 'Brick_160x90'
    name='Pad' if pad else 'Brick'
    for variant in (['Black'] if pad else ['Black','Clear','WhiteMask']):
        path=OUT/f'{label}_{variant}.pdf'
        path.write_bytes(artwork(pad,h,items,variant))
        with fitz.open(path) as doc:
            page=doc[0]
            assert abs(page.trimbox.width/mm-(900 if pad else 160))<.01
            assert abs(page.trimbox.height/mm-(400 if pad else 90))<.01
            text=page.get_text().replace('\n','')
            assert all(w in text for w in words)
            if variant=='WhiteMask':
                continue
            page.set_cropbox(page.trimbox)
            matrix=fitz.Matrix(3840/page.rect.width-.000001,h/page.rect.height-.000001)
            img=page.get_pixmap(matrix=matrix,alpha=variant=='Clear')
            assert (img.width,img.height)==(3840,h)
            img.save(OUT/f'{name}_3840x{h}.png' if variant=='Black' else OUT/'Blender_Mockups/UV_color.png')
    return coords

if __name__=='__main__':
    prepare_fonts()
    data={'teams':records,'pad':export(True),'brick':export(False)}
    payload=json.dumps(data,ensure_ascii=False)
    (SOURCE/'layout.json').write_text(payload,encoding='utf8')
    template=(SOURCE/'locator.template.html').read_text(encoding='utf-8-sig')
    (OUT/'index.html').write_text(template.replace('__LAYOUT_JSON__',payload),encoding='utf8')


