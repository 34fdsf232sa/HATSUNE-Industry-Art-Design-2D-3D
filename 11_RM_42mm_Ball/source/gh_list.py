import sys,json
d=json.load(sys.stdin)
for i in d.get('items',[]):
    print(i['full_name'],'|',(i.get('license') or {}).get('spdx_id'),'|',i['size'],'KB |',(i['description'] or '')[:90])
