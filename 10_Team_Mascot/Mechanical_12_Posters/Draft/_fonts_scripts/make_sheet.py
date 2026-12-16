import sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; base = sys.argv[2]
F = base + "/_fonts/"
rows = [
 ("C:/Windows/Fonts/SourceHanSansJP-Bold.otf", "REFERENCE: Source Han Sans JP Bold (current)", "gothic - no archaic feel", "licence: OFL (installed)"),
 (F+"cns_shuowen_seal/ebas927.ttf", "CNS11643 Shuowen Jiezi (small seal)", "xiao zhuan, 6,721 glyphs", "OFL-1.1 / Taiwan Open Data (site lists both; font page: personal+system dev)"),
 (F+"chongxi_seal/x/chongxi_seal.otf", "Chongxi Seal (small seal)", "xiao zhuan, Academia Sinica", "CC BY-ND 3.0 TW: commercial OK, credit, no modification"),
 (F+"aoyagi_reisho_shimo/x/aoyagireisyosimo_ttf_2_01.ttf", "Aoyagi Reisho Shimo (clerical)", "reisho brush, calligrapher Aoyagi Kozan", "free incl. commercial (readme); free redistribution only"),
 (F+"linhai_lishu/linhai_lishu.ttf", "Linhai Lishu (clerical)", "lishu, clean modern", "UNCLEAR: mirror says free-commercial; no primary page"),
 (F+"alimama_daolit/alimama_daoli.ttf", "Alimama DaoLiTi (knife clerical)", "angular blade strokes, stele-like", "free commercial per mirror; official page not verified"),
 (F+"keshilu_yan/keshilu_yan.ttf", "Keshilu Yan (Tang regular kai)", "stele-copy kai (Yan Zhenqing), not Wei", "GPL v2 (font copyright note)"),
]
W=1980; RH=290
lab = ImageFont.truetype("C:/Windows/Fonts/SourceHanSansJP-Bold.otf", 24)
img = Image.new("RGB",(W,RH*len(rows)),"#fffefa"); d=ImageDraw.Draw(img)
BL="#2548ed"
for i,(p,n,s,l) in enumerate(rows):
    y=i*RH
    d.line([(0,y),(W,y)],fill=BL,width=1)
    f=ImageFont.truetype(p,220)
    d.text((40,y+RH//2),"初音重工",font=f,fill=BL,anchor="lm")
    x=1010
    d.text((x,y+95),n,font=lab,fill="#222222")
    d.text((x,y+135),s,font=lab,fill="#555555")
    d.text((x,y+175),l,font=lab,fill="#555555")
img.save(out)
print(img.size)
