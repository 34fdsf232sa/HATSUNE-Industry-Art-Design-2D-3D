import sys,re,json,time,urllib.request,os
out=sys.argv[1]; maxpages=int(sys.argv[2]); seeds=sys.argv[3:]
GOOD=re.compile(r'poster|graphic-design|graphic-art|layout|sticker|packag|zine|collage|typograph|label|ticket|y2k|retro|mascot|merch|pixel|showa|comic|lettering|editorial|branding|banner|flyer|cover|toy|vintage|japanese-poster|japanese-graphic|japanese-design|illustration-design|print|brochure|magazine|postcard|stamp|badge|manual|blueprint|trading-card|kit|brutal|swiss|fun|playful|quirky|funny|cute-graphic|design-inspo|ad-design|advert')
BAD=re.compile(r'hair|wedding|nail|tattoo|outfit|room|kitchen|recipe|makeup|dress|dnd|oc-|reference|template|sheet|model|pose|animation|vtuber|genshin|business-card|logo|resume|invitation|3d|diy|craft|wall|food|menu|interior|web|app|ui')
H={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US,en;q=0.9'}
state=json.load(open(out))
q=[x for x in state['queue'] if GOOD.search(x[1]) and not BAD.search(x[1])]
have={x[0] for x in q}
for s in seeds:
    m=re.search(r'/ideas/([a-z0-9-]+)/(\d+)',s)
    if m and m.group(2) not in state['pages'] and m.group(2) not in have: q.insert(0,[m.group(2),m.group(1)])
n=0
while q and n<maxpages:
    tid,slug=q.pop(0)
    if tid in state['pages']: continue
    try:
        req=urllib.request.Request(f'https://www.pinterest.com/ideas/{slug}/{tid}/',headers=H)
        c=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','replace')
    except Exception as e:
        print('ERR',slug,e,flush=True); state['pages'][tid]={'slug':slug,'err':str(e),'imgs':[]}; continue
    imgs=[]
    for m in re.finditer(r'i\.pinimg\.com/736x/([0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{32})\.(jpg|png)',c):
        if m.group(1) not in imgs: imgs.append(m.group(1))
    links={}
    for m in re.finditer(r'/ideas/([a-z0-9-]+)/(\d{9,})/',c): links[m.group(2)]=m.group(1)
    state['pages'][tid]={'slug':slug,'imgs':imgs}
    new=[]
    have={x[0] for x in q}
    for t,s in links.items():
        if t not in state['pages'] and t not in have and GOOD.search(s) and not BAD.search(s):
            q.append([t,s]); new.append(s)
    print(f'{slug}/{tid}: imgs={len(imgs)} +{new}',flush=True)
    n+=1; time.sleep(1.0)
    state['queue']=q; json.dump(state,open(out,'w'))
state['queue']=q; json.dump(state,open(out,'w'))
print('DONE',len(state['pages']),len(q))
