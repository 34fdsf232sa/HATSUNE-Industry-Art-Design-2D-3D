import sys,json,os,re,urllib.request,concurrent.futures as cf
topics,src,outdir=sys.argv[1:4]
os.makedirs(outdir,exist_ok=True)
old=set(re.findall(r'/([0-9a-f]{32})\.(?:jpg|png)',open(src,encoding='utf-8').read()))
st=json.load(open(topics,encoding='utf-8'))
items=[]
seen=set()
for tid,v in st.items():
    for k in v['imgs']:
        h=k.split('/')[-1]
        if h in old or h in seen: continue
        seen.add(h); items.append((h,k,v['slug'],tid))
print(len(items),'candidates; skipped old',len(old))
def get(it):
    h,k,s,t=it
    p=os.path.join(outdir,h+'.jpg')
    if os.path.exists(p): return it,True
    for ext in ('jpg','png'):
        try:
            d=urllib.request.urlopen(urllib.request.Request(f'https://i.pinimg.com/736x/{k}.{ext}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
            open(p,'wb').write(d); return it,True
        except Exception: pass
    return it,False
with cf.ThreadPoolExecutor(6) as ex: res=list(ex.map(get,items))
ok=[r[0] for r in res if r[1]]
json.dump([{'h':h,'key':k,'slug':s,'tid':t} for h,k,s,t in ok],open(os.path.join(outdir,'_cands.json'),'w'))
print('downloaded',len(ok))
