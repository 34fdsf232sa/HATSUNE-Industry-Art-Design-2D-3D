import sys,re,json
c=open(sys.argv[1],encoding='utf-8',errors='replace').read()
ms=list(re.finditer(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',c,re.S))
for m in ms:
    t=m.group(1)
    if '"initialReduxState"' in t[:300]:
        j=json.loads(t)
        s=j['initialReduxState']
        print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in s.items() if v})
        for k in ('pins','topics','interests','boards'):
            if k in s and s[k]:
                it=list(s[k].items())[:1]
                print(k, json.dumps(it)[:1500])
