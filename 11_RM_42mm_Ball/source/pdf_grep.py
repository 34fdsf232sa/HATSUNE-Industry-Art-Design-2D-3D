import sys
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
import re
for p in sys.argv[2:]:
    r = PdfReader(p)
    print("=====", p, len(r.pages), "pages; title:", (r.metadata or {}).get("/Title"))
    for i, pg in enumerate(r.pages):
        t = pg.extract_text() or ""
        if i < 1: print("FIRST:", t[:200].replace("\n"," "))
        for m in re.finditer(r"(42\s?mm|42 ?毫米|17\s?mm)", t):
            a = max(0, m.start()-150); b = min(len(t), m.end()+250)
            print(f"-- p{i+1}:", t[a:b].replace("\n", " "))
            break
