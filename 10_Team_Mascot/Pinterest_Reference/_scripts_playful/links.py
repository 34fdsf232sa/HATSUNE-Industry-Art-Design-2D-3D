import sys,re,glob
seen={}
for f in sys.argv[1:]:
    c=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'/ideas/([a-z0-9-]+)/(\d{9,})/',c):
        seen[m.group(2)]=m.group(1)
for k,v in sorted(seen.items(),key=lambda x:x[1]): print(k,v)
print(len(seen))
