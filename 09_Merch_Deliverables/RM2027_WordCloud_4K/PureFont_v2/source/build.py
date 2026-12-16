"""Reflow both products from the archived entry list and the upright type study."""
from pathlib import Path
from functools import lru_cache
from io import BytesIO
import json, random, sys
import numpy as np
import pymupdf as fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as PDFFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm

SOURCE = Path(__file__).resolve().parent
OUT = SOURCE.parent
ROOT = OUT.parent
sys.path.insert(0, str(ROOT / 'font_lab_24/dji_official'))
from render_dji_pure_font_original_layout import build_upright_mask
from render_dji_official_previews import (DJI_BOLD, MASK_CN_FONT, DEFAULT_CN_SLOGAN,
    DEFAULT_EN_SLOGAN, CLOUD_PALETTE, dim, load_team_words, TEAMS_JSON)

records = json.loads(TEAMS_JSON.read_text(encoding='utf-8'))['teams']
words = load_team_words(TEAMS_JSON)
assert len(set(words)) == 840
featured = [r for r in records if r['team'] in ('初音重工', '天钺')]
focus = [r[k] for r in featured for k in ('school','team')]


def prepare_fonts():
    chars = ''.join(words) + DEFAULT_CN_SLOGAN + DEFAULT_EN_SLOGAN
    face = TTFont(MASK_CN_FONT)
    assert set(map(ord, chars)) <= set(face.getBestCmap())
    small = subset.Subsetter()
    small.populate(text=chars)
    small.subset(face)
    instantiateVariableFont(face, {'wght':700}, inplace=True)
    data = BytesIO()
    face.save(data)
    data.seek(0)
    pdfmetrics.registerFont(PDFFont('CN', data))
    pdfmetrics.registerFont(PDFFont('DJI',str(DJI_BOLD)))


@lru_cache(None)
def runs(word):
    parts = []
    for char in word:
        font = 'DJI' if char.isascii() else 'CN'
        if parts and parts[-1][0] == font:
            parts[-1][1] += char
        else:
            parts.append([font, char])
    return [(font,text,1.04 if font=='DJI' else 1) for font,text in parts]


@lru_cache(None)
def width(word):
    return sum(pdfmetrics.stringWidth(text,font,scale) for font,text,scale in runs(word))


def channels(height, margin, start, mask, band, base):
    rng = random.Random(2027)
    row = start
    slots = []
    while row < height-margin:
        central = band[0]-base < row < band[1]+base
        size = base * rng.choice((.86,.92,.94,.98) if central else (.94,1,1.06,1.14,1.19))
        if row+size > height-margin:
            break
        mid = round(row+size*.5)
        free = ~mask[mid].copy()
        free[:margin] = free[-margin:] = False
        for left,right in np.flatnonzero(np.diff(free.astype(int))).reshape(-1,2):
            if right-left > 1.05*size:
                slots.append((float(left+1),row,float(right-left-1),size))
        row += size*1.105
    return slots


def compose(slots):
    rng = random.Random(202712)
    pending = [w for w in words if w not in focus]
    rng.shuffle(pending)
    slots = list(slots)
    rng.shuffle(slots)
    slots.sort(key=lambda slot: slot[2]/slot[3])
    widest = max(slot[2] for slot in slots)
    # Keep both pairings on generous rows away from the edge of the product.
    full = sorted((slot for slot in slots if slot[2] == widest),key=lambda slot: slot[1])
    reserved = [full[3],full[-4]]
    slots = reserved + [slot for slot in slots if slot not in reserved]
    filler = sorted((w for w in words if w not in focus),key=width)
    # Reserve the widest rows for the longest entries and the two requested pairs.
    long_names = [w for w in pending if width(w)>11]
    pending = [w for w in pending if width(w)<=11]
    positions = []
    for index,(x,y,length,size) in enumerate(slots):
        line = []
        available = length / size
        if index < len(featured):
            pair = featured[index]
            line.extend((pair['school'],pair['team']))
            available -= sum(width(w)+.45 for w in line)
        if length==widest and long_names:
            for _ in range(min(2,len(long_names))):
                school = long_names.pop()
                line.append(school)
                available -= width(school)+.45
        if index >= 2 and available < 10:
            options = [w for w in pending if width(w)<=available+.12]
            if options:
                best = max(options, key=width)
                pending.remove(best)
                line.append(best)
                available -= width(best)+.45
        while pending:
            choice = next((i for i,w in enumerate(pending) if width(w)<=available),None)
            if choice is None:
                break
            word = pending.pop(choice)
            line.append(word)
            available -= width(word)+.45
        while available >= 1.0:
            candidates = [w for w in filler if width(w)<=available+.1]
            if not candidates:
                break
            added = rng.choice(candidates[-40:])
            line.append(added)
            available -= width(added)+.45
        if not line:
            continue
        if index < len(featured):
            pair = line[:2]
            line = line[2:]
            rng.shuffle(line)
            point = len(line)//2
            line[point:point] = pair
        else:
            rng.shuffle(line)
        total = sum(width(w) for w in line)
        size = min(size,length/total)
        gap = min(.83*size, (length-total*size)/max(1,len(line)-1))
        x += (length-total*size-gap*(len(line)-1))/2
        for word in line:
            if length < 340:
                ink = dim(rng.choice(CLOUD_PALETTE[1:]),rng.uniform(.88,1))
            else:
                ink = dim(rng.choice(CLOUD_PALETTE),rng.uniform(.65,1))
            if word in focus:
                ink = (44,186,255) if word in ('天钺','初音重工') else (242,246,250)
            positions.append((word,x,y,size,ink))
            x += width(word)*size + gap
    return positions


def plan(pad):
    h,margin,start,fs,cy,track = (1707,87,350,657,989,48) if pad else (2160,98,479,820,1277,26)
    mask,band,_ = build_upright_mask('機甲大師',MASK_CN_FONT,3840,h,fs,cy,track)
    # Use the largest fitting row scale. Place full words in the narrow openings first
    # by matching short names to small gaps when a longer name will not fit.
    for step in range(152,80,-1):
        slots = channels(h,margin,start,mask,band,step/4)
        if sum(length/size for x,y,length,size in slots) < sum(map(width,words))+.26*len(words):
            continue
        positions = compose(slots)
        if len({item[0] for item in positions})==len(words):
            print(h,'base',step/4,'slots',len(slots),'placed',len(positions),flush=True)
            break
    else:
        raise RuntimeError('Insufficient space for roster')
    coords = {}
    for word,x,y,size,color in positions:
        assert margin-1<=x and x+width(word)*size<=3840-margin+1 and y+size<=h-margin
        if word in coords and coords[word][3]*h >= size:
            continue
        coords[word] = [x/3840,y/h,width(word)*size/3840,size/h]
    assert set(coords)==set(words)
    cn,en = (93,35) if pad else (116,44)
    positions.extend([(DEFAULT_CN_SLOGAN,(3840-width(DEFAULT_CN_SLOGAN)*cn)/2,125 if pad else 169,cn,(244,244,244)),
                      (DEFAULT_EN_SLOGAN,(3840-width(DEFAULT_EN_SLOGAN)*en-4*(len(DEFAULT_EN_SLOGAN)-1))/2,253 if pad else 337,en,(188,192,198))])
    return h,positions,coords


def artwork(pad, h, positions, variant):
    wmm,hmm,b = (900,400,10) if pad else (160,90,3)
    pw,ph = (wmm+2*b)*mm,(hmm+2*b)*mm
    stream = BytesIO()
    canvas = Canvas(stream,pagesize=(pw,ph),pageCompression=1,
                    trimBox=(b*mm,b*mm,pw-b*mm,ph-b*mm),bleedBox=(0,0,pw,ph))
    canvas.setTitle('RM 2027  /  %s x %s mm  /  %s' % (wmm,hmm,variant))
    if variant=='Black':
        canvas.setFillColorRGB(0,0,0)
        canvas.rect(0,0,pw,ph,stroke=0,fill=1)
    canvas.translate(b*mm,b*mm)
    canvas.scale(wmm*mm/3840,hmm*mm/h)
    for word,x,y,size,ink in positions:
        if variant=='WhiteMask':
            ink = (0,0,0)
        canvas.setFillColorRGB(*(v/255 for v in ink))
        baseline = h-y-size*(.87 if word!=DEFAULT_EN_SLOGAN else .85)
        if word == DEFAULT_EN_SLOGAN:
            for char in word:
                canvas.setFont('DJI',size*1.04)
                canvas.drawString(x,baseline,char)
                x += width(char)*size+4
        else:
            for font,part,scale in runs(word):
                canvas.setFont(font,size*scale)
                canvas.drawString(x,baseline,part)
                x += pdfmetrics.stringWidth(part,font,size*scale)
    canvas.showPage()
    canvas.save()
    return stream.getvalue()


def output(pad):
    h,positions,coords = plan(pad)
    name = 'Pad' if pad else 'Brick'
    label = 'Pad_900x400' if pad else 'Brick_160x90'
    for variant in (['Black'] if pad else ['Black','Clear','WhiteMask']):
        pdf = artwork(pad,h,positions,variant)
        path = OUT/(label+'_'+variant+'.pdf')
        path.write_bytes(pdf)
        with fitz.open(path) as doc:
            page = doc[0]
            assert abs(page.trimbox.width/mm-(900 if pad else 160))<.01
            if variant=='Black':
                text = page.get_text().replace('\n','')
                assert all(w in text for w in words)
                crop = page.trimbox
                scale = 3840/crop.width
                # A trim-only page keeps preview pixel origins exact.
                page.set_cropbox(crop)
                pix=page.get_pixmap(matrix=fitz.Matrix(scale-.000001,h/crop.height-.000001))
                assert (pix.width,pix.height)==(3840,h),(pix.width,pix.height)
                pix.save(OUT/f'{name}_3840x{h}.png')
    return coords


def export_index(data):
    template=SOURCE/'locator.template.html'
    if template.exists():
        html=template.read_text(encoding='utf-8-sig').replace('__LAYOUT_JSON__',json.dumps(data,ensure_ascii=False))
        (OUT/'index.html').write_text(html,encoding='utf-8')

if __name__=='__main__':
    prepare_fonts()
    data={'teams':records,'pad':output(True),'brick':output(False)}
    (SOURCE/'layout.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    export_index(data)
