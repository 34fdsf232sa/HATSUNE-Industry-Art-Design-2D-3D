from pathlib import Path
from html import escape
import json,re
root=Path.cwd()
other=Path('../Mechanical_12_Stella')
research=other/'Research'
titles=[
 ('03_Focus','对焦','Focus','近景 · 蓝白网点'),
 ('01_Route','维修通道','Pit Map','俯视 · 维修区导视概念'),
 ('02_Overdrive','进站','Pit Stop','低机位 · 像素与赛道'),
 ('04_LastShift','最后的调整','The Last Adjustment','暖逆光 · 工坊封面'),
 ('05_FieldKit','工帽研究','Field Helmet','穿戴、细节与产品视图')]
def paths(k):
    home=other if int(k[:2])>3 else Path('.')
    return home/'Posters'/k,home/'Poses'/k
content=[]
for k,title,name,kind in titles:
    poster,pose=paths(k)
    f=poster.as_posix()
    source=pose.as_posix()
    content.append(f"""<article id="{k}">
    <a href="{f}/Output/F0001.png"><img class="poster" src="{f}/Preview.png" alt="{title}"></a>
    <div><h2>{title}</h2><em>{name}</em><p>{kind}</p>
    <nav><a href="{f}/Output/F0001.png">高清图</a><a href="{f}/{k}.blend">2D Kits 工程</a><a href="{source}.blend">三维姿势</a><a href="{source}.png">人物透明底</a></nav></div></article>""")
refs=[
('https://pin.it/6ZW0Hp1yS','维修区地图'),('https://pin.it/3tMQShgE3','蓝色街景'),('https://pin.it/5OiZqkgWl','竞速海报'),
('https://pin.it/7lBCjGRZJ','像素字体'),('https://pin.it/35ApkUUou','斜排版式'),('https://pin.it/5sNkEq12Y','蓝白网点')]
pinlinks=''.join(f'<a href="{url}">{name}</a>' for url,name in refs)
stills=[
('A 款贴纸','https://store.studiowrong.com/products/sticker-pack-type-a-stellas-materialism'),
('B 款贴纸','https://store.studiowrong.com/products/sticker-pack-type-b-stellas-materialism'),
('Stella 近景立牌','https://store.studiowrong.com/products/stella-close-up-acrylic-stand-stellas-materialism'),
('Stella 全身立牌','https://store.studiowrong.com/products/stella-full-body-acrylic-stand-stellas-materialism'),
('QUINE 立牌','https://store.studiowrong.com/products/quine-stand-stellas-materialism'),
('Laid-back 画面','https://x.com/studiowrong/status/2002182939338215604'),
('亚克力钥匙扣','https://x.com/haneda2007/status/2123368456049615045'),
('QUINE 钱包','https://store.studiowrong.com/products/quine-vinyl-wallet-stellas-materialism')]
stilllinks=''.join(f'<a href="{p.as_posix()}">{label}</a>' for p,(label,url) in zip(sorted((research/'Stills').glob('*')),stills))
videos=json.loads((research/'Covers/cover_index.json').read_bytes())['downloaded_covers']
covers=[]
for v in sorted(videos,key=lambda v:v['publish_date']):
    p=research/'Covers'/v['local_thumbnail']
    covers.append(f"""<figure><a href="{p.as_posix()}"><img loading="lazy" src="{p.as_posix()}" alt="{escape(v['title'])}"></a><figcaption><a href="{v['url']}">{escape(v['title'].split(' - ')[0])} ↗</a><small>{v['publish_date']}</small></figcaption></figure>""")
    assert p.exists()
intro="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>初音重工 · 立绘与海报</title>
<style>
@font-face{font-family:Serif;src:url('source/fonts/InstrumentSerifItalic.ttf')}
*{box-sizing:border-box}body{margin:0 auto;padding:0 4vw 54px;max-width:1490px;font:16px/1.55 system-ui,"Microsoft YaHei",sans-serif;color:#182135;background:#f4f3ef}header{display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap;padding:24px 0;border-bottom:2px solid}h1,h2,h3,p{margin:0}h1{font-size:22px;letter-spacing:1px}h2{font-size:28px}em{font:normal 42px/1.15 Serif,serif}a{color:inherit;text-decoration-thickness:1px;text-underline-offset:4px}a:hover{color:#2348eb}nav{display:flex;flex-wrap:wrap;gap:10px 20px;font-size:14px}main{display:grid;grid-template-columns:1fr 1fr;gap:44px 32px;margin:32px 0}article{min-width:0}article:first-child{grid-column:1/-1;display:grid;grid-template-columns:1.65fr 1fr;gap:5%;align-items:center;background:#fffefa}article:first-child h2{color:#2548ed;font-size:42px}article:first-child em{font-size:88px}article:first-child nav{max-width:275px}article:first-child div{padding:0 15px 20px 0}article:first-child img{max-height:79vh}article div{padding-top:12px}article p{margin:6px 0 15px;color:#576179}.poster{display:block;object-fit:contain;width:100%;max-height:840px}article:nth-child(n+4)>a{display:block;background:#e9e6de;padding:20px 0}section{border-top:1px solid;padding:26px 0}section nav{margin:18px 0}summary{font-weight:700;cursor:pointer;margin-top:18px}figure{margin:0}figure img{width:100%;display:block}figcaption{font-size:14px;padding:7px 0}small{display:block;margin-top:6px}.covers{display:grid;grid-template-columns:repeat(3,1fr);gap:16px} @media(max-width:760px){main,article:first-child{display:block}article{margin-bottom:34px}article:first-child div{padding:16px}article:first-child h2{font-size:28px}article:first-child em{font-size:44px}.covers{grid-template-columns:1fr 1fr}}
</style><header><h1>初音重工　/　立绘与海报</h1><nav><a href="#03_Focus">对焦</a><a href="#01_Route">维修通道</a><a href="#02_Overdrive">进站</a><a href="#04_LastShift">最后的调整</a><a href="#05_FieldKit">工帽研究</a><a href="#research">参考资料</a></nav></header>"""
page=intro+'<main>'+''.join(content)+'</main>'+f"""
<section id="research"><h2>Stella’s Materialism¹² · 参考资料</h2>
<nav><a href="{research.as_posix()}/Covers/Contact.png">18 张封面总览</a>
<a href="{research.as_posix()}/X-原帖.md">X 原帖汇编</a>
<a href="{research.as_posix()}/Interviews.md">工作室访谈与制作笔记</a>
<a href="https://x.com/studiowrong/status/1981901208035139842">Hidden 制作拆解 ↗</a>
<a href="https://www.youtube.com/@StudioWrong">Studio Wrong ↗</a></nav>
<details><summary>视频封面和原片链接</summary><div class="covers">{''.join(covers)}</div></details>
<details><summary>静帧与周边图</summary><nav>{stilllinks}</nav></details>
<details><summary>Pinterest 参考</summary><nav>{pinlinks}</nav></details>
</section></html>"""
for link in re.findall(r'(?:href|src)="([^"]+)"',page):
    if not link.startswith(('http','#')):assert Path(link).is_file(),link
(root/'index.html').write_text(page,encoding='utf8')
print('Checked all gallery links. Posters:',len(content),'covers:',len(covers))
print('X links:',len(set(re.findall(r'status/(\d+)',(research/'X-原帖.md').read_text(encoding='utf8')))))
