from pathlib import Path
import sys,os,random,json,hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np
from check_fonts import ROOT,OUT,SOURCE,TEXT
from render import catalog
sys.path.insert(0,str(SOURCE/'repo'))
import gen_final as shot
import gen_late as G

SOURCE_HAN=SOURCE/'fonts/SourceHanSansTC-Heavy.otf'
REFERENCE=OUT/'reference'
records=json.loads((ROOT/'teams_2027.json').read_text(encoding='utf8'))['teams']
colors=[G.BLUE,G.WHITE,G.TEAMB,G.GREY,G.GREEN]


def names(teams):
    return [t['team'] for t in teams if t['team']]+[t['school'] for t in teams]


def mask_for(path,size,cy):
    mask=shot.mask_text(TEXT,str(path),size,cy=cy)
    return np.asarray(Image.fromarray(mask.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(5)))>127


def slogan(draw,scale=1,pad=False):
    cn,en=shot.SLOGANS[-1]
    for text,face,px,y,color in [(cn,shot.CJK,58,80,G.WHITE),(en,G.MONO_B,22,168,G.dim(G.GREY,.7))]:
        ratio=.8 if pad else 1
        font=ImageFont.truetype(str(face),round(px*ratio*scale))
        draw.text(((1920*scale-font.getlength(text))/2,round(y*ratio*scale)),text,font=font,fill=color)


@lru_cache(None)
def repo_rows():
    return shot.rows_of(names(shot.TEAMS),250,1080,[12,13,14],55,colors)


def first(mask):
    canvas=Image.new('RGB',(1920,1080))
    draw=ImageDraw.Draw(canvas)
    rows,fonts=repo_rows()
    shot.pack_rows(draw,rows,fonts,mask,7,shot.SHORT)
    slogan(draw)
    return canvas


def compare_later():
    canvas=Image.new('RGB',(1920,1080))
    draw=ImageDraw.Draw(canvas)
    words=names(shot.TEAMS)
    mask=mask_for(SOURCE_HAN,458,650)
    ys=np.where(mask.any(1))[0]
    rows,fonts=shot.band_rows(words,[w for w in words if len(w)<=4],250,1080,[12,13,14,12,11],[9,10,10,11],(int(ys.min()),int(ys.max())),55,colors)
    shot.stream_rows(draw,rows,fonts,120,shot.integ(mask))
    cn,en=shot.SLOGANS[-1]
    font=ImageFont.truetype('C:/Windows/Fonts/AlimamaShuHeiTi-Bold.ttf',66)
    draw.text((960-font.getlength(cn)/2,62),cn,font=font,fill=G.WHITE)
    caps=shot.wide_caps(en,20,G.dim(G.GREY,.75),stretch=1.18,shear=0)
    canvas.paste(caps,(960-caps.width//2,166),caps)
    canvas.save(REFERENCE/'142f_0120.png')


def save(image,style,idx):
    image.save(OUT/style/(idx+'.png'),compress_level=3)
    image.thumbnail((1200,675),Image.Resampling.LANCZOS)
    image.save(OUT/'preview'/style/(idx+'.webp'),method=3,quality=96)


def basic(entry):
    path=SOURCE/entry['file']
    mask=mask_for(path,490,650)
    canvas=first(mask)
    idx=entry['id']
    reference=mask_for(SOURCE_HAN,490,650)
    score=(reference&mask).sum()/(reference|mask).sum()
    digest=hashlib.sha256(canvas.tobytes()).hexdigest()
    save(canvas,'github',idx)
    print('GitHub',idx,entry['name'],round(score,3),flush=True)
    return dict(entry,shape_match=round(float(score),4),digest=digest)


if __name__=='__main__':
    if os.environ.get('PYTHONHASHSEED')!='0':
        raise SystemExit('Set PYTHONHASHSEED=0 to reproduce the ordering of the short-name set.')
    for folder in ['github','preview/github','reference','rm2027','preview/rm2027','deskmat','preview/deskmat']:
        (OUT/folder).mkdir(exist_ok=True,parents=True)
    compare_later()
    first(mask_for('C:/Windows/Fonts/msjhbd.ttc',490,650)).save(REFERENCE/'76f_JhengHei.png')
    with ProcessPoolExecutor(max_workers=5) as pool:
        result=list(pool.map(basic,catalog()))
    assert len({entry['digest'] for entry in result})==31
    (SOURCE/'github.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
