from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from io import BytesIO
import json,re,requests
from fontTools.ttLib import TTFont

HERE=Path(__file__).resolve().parent
TEXT='機甲大師'
choices='''M PLUS 1:900
M PLUS 2:900
M PLUS 1p:900
M PLUS 1 Code:700
M PLUS 1c:900
Kosugi:400
Kosugi Maru:400
Sawarabi Gothic:400
Sawarabi Mincho:400
Zen Kaku Gothic Antique:900
Zen Maru Gothic:900
Klee One:600
Hina Mincho:400
Shippori Antique:400
Shippori Antique B1:400
Kaisei HarunoUmi:700
Kaisei Opti:700
Kiwi Maru:500
Hachi Maru Pop:400
Rampart One:400
RocknRoll One:400
Mochiy Pop P One:400
Kaisei Tokumin:800
Zen Antique:400
Zen Antique Soft:400
Yuji Syuku:400
Yuji Mai:400
Zen Old Mincho:900
Tsukimi Rounded:700
WDXL Lubrifont TC:400
WDXL Lubrifont JP N:400
Chiron GoRound TC:900
Chiron Hei HK:900
Chiron Sung HK:900
Iansui:400
Chocolate Classical Sans:400
Huninn:400
LXGW WenKai Mono TC:700
Chenla:400
Zhi Mang Xing:400
ZCOOL KuaiLe:400
Liu Jian Mao Cao:400
Liu Jian Mao Cao:400
Long Cang:400
Ma Shan Zheng:400
ZCOOL XiaoWei:400
Noto Sans TC:900
Noto Sans HK:900
Noto Serif TC:900
Noto Serif HK:900
Gowun Batang:700
Gowun Dodum:400
Nanum Myeongjo:800
Nanum Gothic Coding:700
Black Han Sans:400
Song Myung:400
Gugi:400
Do Hyeon:400
Diphylleia:400
IBM Plex Sans JP:700
IBM Plex Sans KR:700
BIZ UDPMincho:700
BIZ UDGothic:700
BIZ UDMincho:700
Murecho:900
New Amsterdam:400
LINE Seed JP:800
LINE Seed TW:800
LINE Seed Sans TH:800
Yomogi:400
Yuji Hentaigana Akari:400
KouzanBrushFont:400
Yusei Magic:400
Genseki Gothic TW:900
Kurewa Gothic:900
Noto Traditional Nushu:400'''

def fetch(desc):
    name,weight=desc.split(':')
    filename=re.sub('[^A-Za-z0-9]','',name)+'-'+weight+'.ttf'
    path=HERE/'fonts'/filename
    try:
        r=requests.get('https://fonts.googleapis.com/css2',params={'family':name+':wght@'+weight,'text':TEXT},timeout=12)
        if not r.ok:return
        url=re.search(r'url\(([^)]+)\)',r.text)[1]
        data=requests.get(url,timeout=15);data.raise_for_status()
        font=TTFont(BytesIO(data.content)); cmap=font.getBestCmap()
        if not all(ord(ch) in cmap for ch in TEXT):return
        font.flavor=None
        font.save(path)
        return dict(name=name,weight=int(weight),file='fonts/'+filename,source=r.url)
    except Exception as exc:
        print(name,str(exc)[:65],flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(9) as pool:
        results=[x for x in pool.map(fetch,dict.fromkeys(choices.splitlines())) if x]
    (HERE/'available.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    print(len(results),[x['name'] for x in results])
