from pathlib import Path
import json,sys
import numpy as np
from PIL import ImageFont,Image,ImageDraw
from fontTools.ttLib import TTFont

SOURCE=Path(__file__).resolve().parent
OUT=SOURCE.parent
ROOT=OUT.parent
sys.path.insert(0,str(ROOT))
TEXT='機甲大師'


def glyphs(item):
    path=SOURCE/item['file']
    face=TTFont(path,fontNumber=0,lazy=True)
    cmap=face.getBestCmap()
    assert len({cmap[ord(c)] for c in TEXT})==4
    face.close()
    font=ImageFont.truetype(str(path),260)
    if item.get('variation'):
        font.set_variation_by_name(item['variation'])
    fields=[]
    for c in TEXT:
        draw_area=Image.new('L',(530,530))
        ImageDraw.Draw(draw_area).text((80,65),c,font=font,fill=255)
        bbox=draw_area.getbbox()
        assert bbox
        field=draw_area.crop(bbox).resize((128,128),Image.Resampling.LANCZOS)
        fields.append(np.asarray(field)>127)
    return np.hstack(fields)


def inspect():
    old=json.loads((ROOT/'font_lab_24/fonts_24_manifest.json').read_text(encoding='utf8'))
    names=[entry['name_en'] for entry in old]
    shapes=[glyphs(dict(file=entry['font_path'],variation=entry['variation'])) for entry in old]
    index=json.loads((SOURCE/'available.json').read_text(encoding='utf8'))
    for name,filename in [('DengXian','Dengb.ttf'),('MiSans','MiSans-Regular.otf'),('Microsoft YaHei','msyhbd.ttc'),('Microsoft JhengHei','msjhbd.ttc'),('Meiryo','meiryob.ttc'),('Malgun Gothic','malgunbd.ttf'),('Yu Gothic','YuGothB.ttc'),('Yu Mincho','yumindb.ttf'),('SimHei','simhei.ttf'),('FangSong','simfang.ttf'),('SimSun','simsun.ttc'),('MS Gothic','msgothic.ttc'),('MS Mincho','msmincho.ttc'),('Nanum Gothic','NanumGothic-Bold.ttf')]:
        index.append(dict(name=name,file='C:/Windows/Fonts/'+filename,source='Windows local font'))
    valid=[]
    for entry in index:
        field=glyphs(entry)
        values=[np.count_nonzero(field & other)/np.count_nonzero(field | other) for other in shapes]
        near=int(np.argmax(values))
        print('%-26s %.3f   %.3f  %s'%(entry['name'],field.mean(),values[near],names[near]))
        if values[near] < .86:
            valid.append(entry)
            shapes.append(field)
            names.append(entry['name'])
    print('Pass',len(valid))
    (SOURCE/'usable.json').write_text(json.dumps(valid,indent=2),encoding='utf8')

if __name__=='__main__':inspect()
