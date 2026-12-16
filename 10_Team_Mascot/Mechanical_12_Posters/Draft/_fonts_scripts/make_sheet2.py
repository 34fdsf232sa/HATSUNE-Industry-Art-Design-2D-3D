import sys
from PIL import Image, ImageDraw, ImageFont
# usage: make_sheet2.py <out_prefix> <draftdir>   -> <out_prefix>a.png, <out_prefix>b.png
out = sys.argv[1]; base = sys.argv[2]
F = base + "/_fonts2/"
OFL = "OFL 1.1 (google/fonts repo)"
rows = [
 ("dotgothic16/DotGothic16-Regular.ttf", "DotGothic16", "pixel / dot-matrix", OFL),
 ("rampartone/RampartOne-Regular.ttf", "Rampart One", "outline + inline, signage", OFL),
 ("stick/Stick-Regular.ttf", "Stick", "stick-built, modular", OFL),
 ("trainone/TrainOne-Regular.ttf", "Train One", "speed-line, motion", OFL),
 ("reggaeone/ReggaeOne-Regular.ttf", "Reggae One", "chunky blocky Gothic", OFL),
 ("delagothicone/DelaGothicOne-Regular.ttf", "Dela Gothic One", "ultra-heavy poster Gothic", OFL),
 ("rocknrollone/RocknRollOne-Regular.ttf", "RocknRoll One", "rounded rock-pop", OFL),
 ("kaiseidecol_bold/KaiseiDecol-Bold.ttf", "Kaisei Decol Bold", "decorative retro display", OFL),
 ("hachimarupop/HachiMaruPop-Regular.ttf", "Hachi Maru Pop", "handwritten round pop", OFL),
 ("pottaone/PottaOne-Regular.ttf", "Potta One", "brush-cut pop (Showa feel)", OFL),
 ("zenantiquesoft/ZenAntiqueSoft-Regular.ttf", "Zen Antique Soft", "soft antique, old-print", OFL),
 ("zcool_kuaile/ZCOOLKuaiLe-Regular.ttf", "ZCOOL KuaiLe", "happy hand-drawn", OFL),
 ("zcool_qingke_huangyou/ZCOOLQingKeHuangYou-Regular.ttf", "ZCOOL QingKe HuangYou", "heavy Chinese poster", OFL),
]
W = 1980; RH = 250
lab = ImageFont.truetype("C:/Windows/Fonts/SourceHanSansJP-Bold.otf", 26)
BL = "#2548ed"
def sheet(sub, start, name):
    img = Image.new("RGB", (W, RH * len(sub)), "#fffefa"); d = ImageDraw.Draw(img)
    for i, (p, n, s, l) in enumerate(sub):
        y = i * RH
        d.line([(0, y), (W, y)], fill=BL, width=1)
        d.text((30, y + 30), str(start + i + 1), font=lab, fill="#222222")
        d.text((90, y + RH // 2), "初音重工", font=ImageFont.truetype(F + p, 200), fill=BL, anchor="lm")
        x = 1100
        d.text((x, y + 70), n, font=lab, fill="#222222")
        d.text((x, y + 110), s, font=lab, fill="#555555")
        d.text((x, y + 150), l, font=lab, fill="#555555")
    img.save(name); print(name, img.size)
sheet(rows[:7], 0, out + "a.png")
sheet(rows[7:], 7, out + "b.png")
