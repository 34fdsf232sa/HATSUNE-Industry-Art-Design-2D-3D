import sys,json
try: d=json.load(sys.stdin)
except Exception as e: print("ERR",e); sys.exit()
for i in d.get('items',[]):
    print(i['full_name'],'|',(i.get('license') or {}).get('spdx_id'),'|',i['size'],'KB |',(i['description'] or '')[:80])
