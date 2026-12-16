import sys, re
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
pat = re.compile(r"(42\.\d\s?mm|42\s?mm|\b4[12]\.\d\b|Ø\s?42|golf|diameter of (the )?(17|42)|(17|42)\s?mm\s+(projectile|ball)|Projectile[s]?\s+Specification)", re.I)
for p in sys.argv[2:]:
    r = PdfReader(p)
    print("=====", p)
    hits = 0
    for i, pg in enumerate(r.pages):
        t = (pg.extract_text() or "").replace("\n", " ")
        for m in pat.finditer(t):
            a = max(0, m.start()-100); b = min(len(t), m.end()+250)
            print(f"-- p{i+1}:", t[a:b]); hits += 1
            break
    print("hits", hits)
