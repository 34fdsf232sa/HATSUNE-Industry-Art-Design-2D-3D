import sys,re,json,time,urllib.request,os
out=sys.argv[1]; maxpages=int(sys.argv[2]); seeds=sys.argv[3:]
KW=re.compile(r'poster|layout|graphic|sticker|packag|zine|collage|typograph|label|ticket|card|retro|y2k|mascot|brochure|magazine|flyer|cover|manual|blueprint|toy|box|merch|pixel|showa|comic|banner|branding|lettering|font|swiss|brutal|editorial|infographic|kit|stamp|badge|emblem|logo|vintage|japanese|chinese|ad-|advert|print|illustration-design|character-design|sheet|presentation|postcard|bento|grid')
BAD=re.compile(r'hair|wedding|nail|tattoo|outfit|room|kitchen|recipe|makeup|dress|hairstyle|home-decor|bedroom')
H={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US,en;q=0.9'}
state=json.load(open(out)) if os.path.exists(out) else {'pages':{},'queue':[]}
q=state['queue'] or []
for s in seeds:
    m=re.search(r'/ideas/([a-z0-9-]+)/(\d+)',s)
    if m and m.group(2) not in state['pages'] and m.group(2) not in [x[0] for x in q]: q.append([m.group(2),m.group(1)])
n=0
while q and n<maxpages:
    tid,slug=q.pop(0)
    if tid in state['pages']: continue
    try:
        req=urllib.request.Request(f'https://www.pinterest.com/ideas/{slug}/{tid}/',headers=H)
        c=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','replace')
    except Exception as e:
        print('ERR',slug,e); state['pages'][tid]={'slug':slug,'err':str(e),'imgs':[]}; continue
    imgs=[]
    for m in re.finditer(r'i\.pinimg\.com/736x/([0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{32})\.(jpg|png)',c):
        k=m.group(1)
        if k not in imgs: imgs.append(k)
    links={}
    for m in re.finditer(r'/ideas/([a-z0-9-]+)/(\d{9,})/',c): links[m.group(2)]=m.group(1)
    state['pages'][tid]={'slug':slug,'imgs':imgs}
    new=0
    for t,s in links.items():
        if t not in state['pages'] and t not in [x[0] for x in q] and KW.search(s) and not BAD.search(s):
            q.append([t,s]); new+=1
    print(f'{slug}/{tid}: imgs={len(imgs)} links={len(links)} queued+={new}',flush=True)
    n+=1; time.sleep(1.2)
    state['queue']=q; json.dump(state,open(out,'w'))
state['queue']=q; json.dump(state,open(out,'w'))
