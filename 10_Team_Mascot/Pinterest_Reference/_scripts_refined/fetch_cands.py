# usage: python -I fetch_cands.py <ref_root> ; downloads candidate images (pinimg CDN only) into _raw_refined/cands
import sys, json, os, re, glob, subprocess
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1]
raw = os.path.join(root, '_raw_refined'); cd = os.path.join(raw, 'cands'); os.makedirs(cd, exist_ok=True)
seen_old = set()
for p in glob.glob(os.path.join(root, '**', '*'), recursive=True):
    if p.endswith(('.json', '.md')) and '_raw_refined' not in p:
        try: seen_old |= set(re.findall(r'[0-9a-f]{32}', open(p, encoding='utf8', errors='ignore').read()))
        except Exception: pass
cands = {}
for f in sorted(glob.glob(os.path.join(raw, 'batch*.json'))):
    for q, urls in json.load(open(f, encoding='utf8')).items():
        for u in urls:
            h = re.search(r'/([0-9a-f]{32})\.', u)
            if not h or not re.match(r'https://i\.pinimg\.com/', u): continue
            h = h.group(1)
            if h in seen_old or h in cands: continue
            cands[h] = (u, q)
print('unique new', len(cands), 'excluded-as-old', len(seen_old))
def dl(item):
    h, (u, q) = item; fp = os.path.join(cd, h + '.jpg')
    if os.path.exists(fp): return
    subprocess.run(['curl','-sL','-x','http://127.0.0.1:7890','-m','40','-o',fp,u], check=False)
    if os.path.exists(fp) and os.path.getsize(fp) < 2000:
        # fallback to 474x
        subprocess.run(['curl','-sL','-x','http://127.0.0.1:7890','-m','40','-o',fp,u.replace('/736x/','/474x/')], check=False)
with ThreadPoolExecutor(6) as ex: list(ex.map(dl, cands.items()))
json.dump({h:{'img':u,'q':q} for h,(u,q) in cands.items()}, open(os.path.join(raw,'cands.json'),'w',encoding='utf8'), ensure_ascii=False, indent=1)
print('downloaded', len(os.listdir(cd)))
