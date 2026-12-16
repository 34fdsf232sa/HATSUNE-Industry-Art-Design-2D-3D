import json
from pathlib import Path
source=Path('source')
rows=json.loads((source/'catalog.json').read_text(encoding='utf8'))
items=[{k:r.get(k) for k in ('name','id','alias','group')} for r in rows]
Path('index.html').write_text((source/'gallery.html').read_text(encoding='utf-8-sig').replace('__FONTS__',json.dumps(items,ensure_ascii=False)),encoding='utf8')
