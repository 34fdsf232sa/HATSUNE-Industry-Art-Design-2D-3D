import json,sys,re
s=json.load(open(sys.argv[1])); pat=re.compile(sys.argv[2])
for x in s['queue']:
    if pat.search(x[1]): print(x[0],x[1])
