import sys; sys.stdout.reconfigure(encoding="utf-8")
from fontTools.ttLib import TTFont, TTCollection

# usage: check_glyphs.py <fontpath> [ttc_index]
path = sys.argv[1]
idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
if path.lower().endswith(".ttc"):
    f = TTCollection(path).fonts[idx]
else:
    f = TTFont(path, fontNumber=0)
cmap = f.getBestCmap()
order = f.getGlyphOrder()
notdef = order[0]
name = f["name"].getDebugName(4)
print("font:", name, "| glyphs:", len(order))
ok = True
for ch in "初音重工":
    g = cmap.get(ord(ch))
    good = g is not None and g != ".notdef" and g != notdef
    # empty-outline check
    empty = None
    if good:
        gs = f.getGlyphSet()
        from fontTools.pens.boundsPen import BoundsPen
        bp = BoundsPen(gs)
        gs[g].draw(bp)
        empty = bp.bounds is None
        good = not empty
    print(f"  U+{ord(ch):04X} {ch} -> {g} {'OK' if good else 'MISSING'}")
    ok &= good
print("ALL4:", ok)

