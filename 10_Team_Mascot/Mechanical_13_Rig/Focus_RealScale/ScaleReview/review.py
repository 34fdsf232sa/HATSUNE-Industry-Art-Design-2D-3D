from PIL import Image, ImageFont,ImageDraw
import json
im=Image.new('RGB',(1520,1020),'#f3f5fa')
d=ImageDraw.Draw(im)
navy='#172743';blue='#2047db';slate='#516177';orange='#c94d02'
def label(x,y,w,t,col=navy,b=False):
 f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',w)
 d.text((x,y),t,font=f,fill=col,anchor='lt')
def panel(file,box,pos,size):
 a=Image.open(file+'.png')
 if box:a=a.crop(box)
 a=a.resize(size,Image.Resampling.LANCZOS)
 im.paste(a,pos,a)
label(45,34,38,'初音重工    /    人物比例复核',navy,True)
label(1168,48,20,'正交投影     ·     单位 mm',slate)
d.line((45,100,1475,100),fill='#a9b7d0',width=2)
label(45,125,23,'01    正面观察',blue,True)
panel('Front',None,(8,177),(660,754))
label(48,941,19,'半身模型，无法据此确认完整身高与头身比。',slate)
label(720,125,23,'02    捏球手势与手指骨骼',blue,True)
panel('Hand',(230,136,1010,726),(700,172),(663,502))
p=json.load(open('points.json'))
for f,c in [('Index',blue),('Middle','#00705f')]:
 pts=[(700+(x-230)*.85,172+(y-136)*.85) for x,y in p[f]]
 d.line(pts,fill='white',width=9)
 d.line(pts,fill=c,width=5)
 for x,y in pts:d.ellipse((x-7,y-7,x+7,y+7),fill=c,outline='white',width=2)
x=700+(760-230)*.85;y=172+(409-136)*.85
d.line((x+73,y,1340,y),fill=navy,width=2)
label(1346,y-10,20,'Ø 42.5',navy,True)
label(720,704,23,'03    从指根到指垫，三节按原长展开',blue,True)
for row,(name,lens,c) in enumerate([('食指',[47.54,41.60,42.99],blue),('中指',[41,27,21],'#00705f')]):
 y=764+row*65
 label(720,y+8,20,name,c,True)
 x=788
 for length in lens:
  w=length*4.17
  d.rectangle((x,y,x+w-3,y+39),fill=c)
  label(x+10,y+10,17,'%g'%round(length,1),'white',True)
  x+=w
 label(x+9,y+7,21,'%g'%round(sum(lens),1),c,True)
label(720,909,20,'模型食指比中指长约 48%。',navy,True)
label(720,945,18,'展开长度取自骨骼，和上方透视无关。',slate)
im.save('Review.png')
