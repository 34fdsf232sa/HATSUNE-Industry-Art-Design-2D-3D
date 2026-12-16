import sys,re,json,time,urllib.request
out=sys.argv[1]; pairs=sys.argv[2:]
H={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US,en;q=0.9'}
try: st=json.load(open(out))
except Exception: st={}
for p in pairs:
    tid,slug=p.split(':')
    if tid in st and st[tid]['imgs']: continue
    for a in range(3):
        try:
            c=urllib.request.urlopen(urllib.request.Request(f'https://www.pinterest.com/ideas/{slug}/{tid}/',headers=H),timeout=30).read().decode('utf-8','replace'); break
        except Exception as e:
            c=None; time.sleep(2)
    if c is None: print('FAIL',slug); continue
    imgs=[]
    for m in re.finditer(r'i\.pinimg\.com/736x/([0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{32})\.(jpg|png)',c):
        if m.group(1) not in imgs: imgs.append(m.group(1))
    links={m.group(2):m.group(1) for m in re.finditer(r'/ideas/([a-z0-9-]+)/(\d{9,})/',c)}
    st[tid]={'slug':slug,'imgs':imgs,'links':links}
    print(slug,len(imgs),flush=True)
    json.dump(st,open(out,'w')); time.sleep(0.8)
