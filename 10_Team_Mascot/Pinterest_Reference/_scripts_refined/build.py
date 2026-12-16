# usage: python -I build.py <ref_root>   copies chosen images into Layout_Refined, writes index.md
import sys, os, json, shutil
root = sys.argv[1]; raw = os.path.join(root, '_raw_refined'); out = os.path.join(root, 'Layout_Refined')
man = json.load(open(os.path.join(root, '_scripts_refined', 'manifest.json'), encoding='utf8'))
c1 = json.load(open(os.path.join(raw, 'cands.json'), encoding='utf8')); c3 = json.load(open(os.path.join(raw, 'cands3.json'), encoding='utf8'))
o1 = [os.path.basename(l.strip())[:-4] for l in open(os.path.join(raw, 'cand_order.txt'))]
od = [os.path.basename(l.strip())[:-4] for l in open(os.path.join(raw, 'd_order.txt'), encoding='utf8') if l.strip()]
from urllib.parse import quote
rows = ['# Layout_Refined: Pinterest references (refined angle)', '',
 'Pin URLs: Pinterest does not expose pin links to anonymous visitors (grid cards have no /pin/ anchors and search is login-gated for interaction). Each row therefore gives the Pinterest search that surfaced the image plus the pinimg.com image URL; open the search URL and match by image to find the pin. No account was used.', '',
 'Tiles 1-38: original brief (character + graphic design). Tiles 39-63: from the designer-added search; "SEARCH-DIRECT" = in the first results of 平面設計排版 itself, "related query" = from a similar query I added to keep going past the 25 results Pinterest gives an anonymous visitor.', '',
 '| # | file | search / source | image URL | layout idea |', '|---|---|---|---|---|']
os.makedirs(out, exist_ok=True)
for n, (kind, idx, note) in enumerate(man, 1):
    if kind == 'A': h = o1[idx-1]; info = c1[h]; src = os.path.join(raw, 'cands', h + '.jpg')
    else:
        h = od[idx-1]; src = None
        for d in ('cands', 'cands3'):
            p = os.path.join(raw, d, h + '.jpg')
            if os.path.exists(p): src = p
        info = c1.get(h) or c3[h]
    fn = f'{n:02d}.jpg'; shutil.copyfile(src, os.path.join(out, fn))
    q = info['q']; tag = ''
    if kind == 'D': tag = ' (SEARCH-DIRECT)' if h in c1 else ' (related query)'
    rows.append(f"| {n} | {fn} | https://www.pinterest.com/search/pins/?q={quote(q)}{tag} | {info['img']} | {note} |")
open(os.path.join(out, 'index.md'), 'w', encoding='utf8').write('\n'.join(rows) + '\n')
open(os.path.join(raw, 'final_order.txt'), 'w').write('\n'.join(os.path.join(out, f'{i:02d}.jpg') for i in range(1, len(man)+1)))
print(len(man))
