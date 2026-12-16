import sys, json, os, shutil
from PIL import Image, ImageDraw, ImageFont
# args: selection.json cands.json topics.json canddir outdir
sel, cands, topics, canddir, outdir = sys.argv[1:6]
sel = json.load(open(sel, encoding='utf-8'))
cands = json.load(open(cands))
topics = json.load(open(topics, encoding='utf-8'))
os.makedirs(outdir, exist_ok=True)
order = {'A': 0, 'B': 1, 'C': 2}
sel.sort(key=lambda r: order[r[0]])  # stable: keeps listed order inside a group
rows = []
for n, (grp, ci, note) in enumerate(sel, 1):
    c = cands[int(ci) - 1]
    fn = f"pp_{n:02d}_{c['h'][:8]}.jpg"
    shutil.copy(os.path.join(canddir, c['h'] + '.jpg'), os.path.join(outdir, fn))
    url = f"https://www.pinterest.com/ideas/{c['slug']}/{c['tid']}/"
    im = Image.open(os.path.join(outdir, fn))
    rows.append((n, fn, url, c['slug'], grp, note, im.size, ci))
grpname = {'A': 'Japanese retro / mascot / label', 'B': 'Playful graphic: collage, type-on-figure, stickers', 'C': 'Layout topics (poster-layout-design / grid-layout-design), widened brief'}
with open(os.path.join(outdir, 'index.md'), 'w', encoding='utf-8') as f:
    f.write("# Layout_Playful: playful layout references\n\n")
    f.write("Source note: Pinterest search pages and the search API were not reachable (client-rendered / 403). Every image below was listed on a public Pinterest topic ('ideas') page, so the URL given is that topic page, NOT an individual pin permalink. The image itself is the 736px copy from i.pinimg.com.\n")
    f.write("The exact search requested for the widened brief (平面設計排版) could not be opened; group C tiles come from the nearest reachable topics instead.\n\n")
    g = None
    for n, fn, url, slug, grp, note, sz, ci in rows:
        if grp != g:
            g = grp; f.write(f"\n## Group {grp}: {grpname[grp]}\n\n")
        f.write(f"- **{n:02d}** `{fn}` ({sz[0]}x{sz[1]}) topic: {url}\n  - {note}\n")
# sheets
cols, W, per = 5, 2000, 20
tw = W // cols; th = int(tw * 1.3)
font = ImageFont.truetype('arialbd.ttf', 34)
for si in range(0, len(rows), per):
    chunk = rows[si:si + per]
    nr = (len(chunk) + cols - 1) // cols
    S = Image.new('RGB', (W, nr * th), 'white'); d = ImageDraw.Draw(S)
    for i, r in enumerate(chunk):
        im = Image.open(os.path.join(outdir, r[1])).convert('RGB')
        im.thumbnail((tw - 8, th - 8))
        x = (i % cols) * tw + 4; y = (i // cols) * th + 4
        S.paste(im, (x, y)); d.rectangle([x, y, x + 56, y + 40], fill='black'); d.text((x + 5, y + 2), str(r[0]), fill='yellow', font=font)
    p = os.path.join(outdir, f"sheet_{si // per + 1:02d}.png"); S.save(p); print(p, chunk[0][0], '-', chunk[-1][0])
print('total', len(rows))
for r in rows:
    if r[4] == 'C': print(r[0], r[3])
