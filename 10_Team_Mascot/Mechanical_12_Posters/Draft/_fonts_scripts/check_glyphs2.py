import sys; sys.stdout.reconfigure(encoding="utf-8")
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen

# usage: check_glyphs2.py <fontpath> [<fontpath> ...]  (one summary line per font)
for path in sys.argv[1:]:
    try:
        f = TTFont(path, fontNumber=0)
        cmap = f.getBestCmap()
        notdef = f.getGlyphOrder()[0]
        gs = f.getGlyphSet()
        res = []
        for ch in "初音重工":
            g = cmap.get(ord(ch))
            ok = g is not None and g != notdef and g != ".notdef"
            if ok:
                bp = BoundsPen(gs); gs[g].draw(bp); ok = bp.bounds is not None
            res.append(ok)
        print(f"{'ALL4' if all(res) else 'GAPS'} {res} {f['name'].getDebugName(4)} | {path}")
    except Exception as e:
        print(f"ERROR {type(e).__name__}: {str(e)[:80]} | {path}")
