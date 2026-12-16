# usage: python -I sheet.py <outPrefix> <cols> <tileW> <tileH> <startNumber> <file1> <file2> ...
# makes numbered contact sheets; tiles numbered consecutively from startNumber; rows per sheet chosen so sheet height ~<= 2000
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, cols, tw, th, start = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
files = sys.argv[6:]
if len(files)==1 and files[0].startswith('@'): files = [l.strip() for l in open(files[0][1:], encoding='utf8') if l.strip()]
rows = max(1, 2100 // (th + 6)); per = cols * rows
try: font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 22)
except Exception: font = ImageFont.load_default()
for s in range(0, len(files), per):
    chunk = files[s:s+per]; r = (len(chunk) + cols - 1) // cols
    W = cols * (tw + 6) + 6; H = r * (th + 6) + 6
    sh = Image.new('RGB', (W, H), (60, 60, 60)); d = ImageDraw.Draw(sh)
    for i, f in enumerate(chunk):
        try: im = Image.open(f).convert('RGB')
        except Exception: continue
        im.thumbnail((tw, th), Image.LANCZOS)
        x = 6 + (i % cols) * (tw + 6) + (tw - im.width) // 2; y = 6 + (i // cols) * (th + 6) + (th - im.height) // 2
        sh.paste(im, (x, y))
        n = str(start + s + i); bx = 6 + (i % cols) * (tw + 6); by = 6 + (i // cols) * (th + 6)
        d.rectangle([bx, by, bx + 12 * len(n) + 14, by + 28], fill=(230, 0, 40)); d.text((bx + 6, by + 2), n, fill='white', font=font)
    p = f'{out}_{s // per + 1:02d}.png'; sh.save(p); print(p, sh.size)
