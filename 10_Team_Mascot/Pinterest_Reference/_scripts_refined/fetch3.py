# usage: python -I fetch3.py <ref_root>  -> downloads batch3 images not already in cands/old refs into _raw_refined/cands3; writes d_order.txt (designer-search set) and cands3.json
import sys, json, os, re, glob, subprocess
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1]; raw = os.path.join(root, '_raw_refined'); cd = os.path.join(raw, 'cands3'); os.makedirs(cd, exist_ok=True)
old = set(json.load(open(os.path.join(raw, 'cands.json'), encoding='utf8')))
for p in glob.glob(os.path.join(root, '**', '*.json'), recursive=True):
    if '_raw_refined' in p: continue
    old |= set(re.findall(r'[0-9a-f]{32}', open(p, encoding='utf8', errors='ignore').read()))
c1 = json.load(open(os.path.join(raw, 'cands.json'), encoding='utf8'))
order1 = [os.path.basename(l.strip())[:-4] for l in open(os.path.join(raw, 'cand_order.txt'))]
new = {}
for q, urls in json.load(open(os.path.join(raw, 'batch3.json'), encoding='utf8')).items():
    for u in urls:
        m = re.search(r'/([0-9a-f]{32})\.', u)
        if m and m.group(1) not in old and m.group(1) not in new: new[m.group(1)] = (u, q)
def dl(it):
    h, (u, q) = it; fp = os.path.join(cd, h + '.jpg')
    if not os.path.exists(fp): subprocess.run(['curl', '-sL', '-x', 'http://127.0.0.1:7890', '-m', '40', '-o', fp, u])
    if os.path.getsize(fp) < 2000: subprocess.run(['curl', '-sL', '-x', 'http://127.0.0.1:7890', '-m', '40', '-o', fp, u.replace('/736x/', '/474x/')])
with ThreadPoolExecutor(6) as ex: list(ex.map(dl, new.items()))
json.dump({h: {'img': u, 'q': q} for h, (u, q) in new.items()}, open(os.path.join(raw, 'cands3.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
d1 = [h for h in order1 if c1[h]['q'] == '\u5e73\u9762\u8a2d\u8a08\u6392\u7248']
lines = [os.path.join(raw, 'cands', h + '.jpg') for h in d1] + [os.path.join(cd, h + '.jpg') for h in new]
open(os.path.join(raw, 'd_order.txt'), 'w').write('\n'.join(lines))
print('batch3 new', len(new), 'designer-set total', len(lines))
