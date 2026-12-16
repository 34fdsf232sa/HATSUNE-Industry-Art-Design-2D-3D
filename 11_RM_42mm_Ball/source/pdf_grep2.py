import sys, re
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
for p in sys.argv[2:]:
    r = PdfReader(p)
    print("=====", p, len(r.pages), "pages")
    n = 0
    for i, pg in enumerate(r.pages):
        t = (pg.extract_text() or "").replace("\n", " ")
        for m in re.finditer(r"(42\s?mm[^.]{0,80}(diameter|mass|weight|white|tolerance)|(diameter|mass|weight|white)[^.]{0,120}42\s?mm|projectile[^.]{0,60}(\d+\.?\d*\s?g\b))", t, re.I):
            a = max(0, m.start()-120); b = min(len(t), m.end()+220)
            print(f"-- p{i+1}:", t[a:b])
            n += 1
            if n > 12: break
        if n > 12: break
