import json
from check_fonts import SOURCE

GROUPS=[
    ('接近初稿', ['Microsoft YaHei','IBM Plex Sans JP','M PLUS 1 Code','Meiryo','Malgun Gothic','Nanum Gothic']),
    ('方正黑体', ['BIZ UDGothic','Microsoft JhengHei','Yu Gothic','DengXian','MiSans','SimHei']),
    ('柔和与圆角', ['Huninn','Kiwi Maru','Chocolate Classical Sans','Sawarabi Gothic','Kosugi','Shippori Antique']),
    ('明朝与宋体', ['BIZ UDPMincho','Yu Mincho','Sawarabi Mincho','Hina Mincho','SimSun','MS Mincho']),
    ('手写与实验', ['Klee One','FangSong','Yomogi','Hachi Maru Pop','Rampart One','MS Gothic'])
]
ALIASES={'Microsoft YaHei':'微软雅黑','Microsoft JhengHei':'微软正黑体','DengXian':'等线','SimHei':'黑体','SimSun':'宋体','FangSong':'仿宋','Huninn':'粉圆','Yu Mincho':'游明朝','Yu Gothic':'游黑体','Chocolate Classical Sans':'巧克力经典黑'}


def catalog():
    available={row['name']:row for row in json.loads((SOURCE/'usable.json').read_text(encoding='utf8'))}
    result=[dict(id='00',name='Source Han Sans TC Heavy',alias='思源黑体 繁体 Heavy',file='fonts/SourceHanSansTC-Heavy.otf',group='仓库原版',source='https://github.com/adobe-fonts/source-han-sans')]
    for group,names in GROUPS:
        for name in names:
            n=len(result)
            result.append(dict(available[name],id=f'{n:02d}',alias=ALIASES.get(name,''),group=group))
    return result


def knockout(entry, pad):
    height=1707 if pad else 2160
    size,cy,tracking=(673,1007,49) if pad else (820,1305,26)
    ref,band=original.build_mask(TEXT,FONTS['mask'],3840,height,size,cy,tracking)
    if entry['id']=='00':
        return ref,band,ref
    path=SOURCE/entry['file']
    stroke=round(entry['stroke']*size/820)
    f=ImageFont.truetype(str(path),size)
    l,t,r,b=f.getbbox(TEXT,stroke_width=stroke)
    scale=min((4*size)/(r-l),(band[1]-band[0]+1)/(b-t),1.135)
    font=ImageFont.truetype(str(path),round(size*scale))
    l,t,r,b=font.getbbox(TEXT,stroke_width=stroke)
    advance=sum(font.getlength(ch) for ch in TEXT)
    gap=max(tracking,(4*size+3*tracking-advance)/3)
    x=(3840-advance-3*gap)/2
    y=cy-(b+t)/2
    mask=Image.new('L',(3840,height))
    draw=ImageDraw.Draw(mask)
    for ch in TEXT:
        draw.text((x,y),ch,font=font,fill=255,stroke_width=stroke,stroke_fill=255)
        x+=font.getlength(ch)+gap
    box=mask.getbbox()
    assert box[0]>100 and box[2]<3740 and box[1]>500 and box[3]<height-130, (entry['name'],box)
    return np.asarray(mask)>127,band,ref


