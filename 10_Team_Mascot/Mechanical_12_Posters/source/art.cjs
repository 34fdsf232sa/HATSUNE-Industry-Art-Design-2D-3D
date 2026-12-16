const fs=require('fs'),path=require('path')
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const root=path.resolve(__dirname,'..')
const alt=path.resolve(root,'../Mechanical_12_Stella')
const names=['01_Route','02_Overdrive','03_Focus','04_LastShift','05_FieldKit']
const fontPaths={
  black:'ArchivoBlack',speed:'BarlowCondensed-BlackItalic',cond:'BarlowCondensed-SemiBold',
  serif:'InstrumentSerif',ital:'InstrumentSerifItalic',script:'Caveat',mono:'SpaceMono',pix:'Silkscreen'
}
for(const [id,f] of Object.entries(fontPaths))GlobalFonts.registerFromPath(path.join(__dirname,'fonts',f+'.ttf'),'hh'+id)
GlobalFonts.registerFromPath('C:/Windows/Fonts/SourceHanSansJP-Bold.otf','hhhan')
GlobalFonts.registerFromPath('C:/Windows/Fonts/arial.ttf','hhplain')
const tilt=process.argv.includes('--tilt')
const tau=Math.PI*2
let ctx,w,h,base,key
function page(width,height){
  w=width;h=height
  ctx=createCanvas(w,h).getContext('2d')
  ctx.imageSmoothingQuality='high'
}
function save(label){
  fs.writeFileSync(path.join(base,'Art',key+'_'+label+'.png'),ctx.canvas.toBuffer('image/png'))
}
function rect(x,y,width,height,fill,r=0){
  ctx.fillStyle=fill;ctx.beginPath()
  if(r)ctx.roundRect(x,y,width,height,r);else ctx.rect(x,y,width,height)
  ctx.fill()
}
function poly(pts,fill,stroke,l=1,closed=true){
  ctx.beginPath()
  pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
  if(closed)ctx.closePath()
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=l;ctx.stroke()}
}
function line(pts,color,l=1){poly(pts,null,color,l,false)}
function arc(x,y,r,color,l=1,start=0,end=tau){
  ctx.beginPath();ctx.arc(x,y,r,start,end)
  if(l){ctx.lineWidth=l;ctx.strokeStyle=color;ctx.stroke()}
  else{ctx.fillStyle=color;ctx.fill()}
}
function txt(s,x,y,height,color,font='mono',width=0,anchor='left'){
  ctx.save();ctx.font=height+'px hh'+font
  const m=ctx.measureText(s)
  ctx.translate(x,y)
  ctx.scale(width?width/m.width:1,1)
  ctx.fillStyle=color;ctx.textAlign=anchor
  ctx.fillText(s,0,0)
  ctx.restore()
}
function turn(x,y,angle,draw){ctx.save();ctx.translate(x,y);ctx.rotate(angle*Math.PI/180);draw();ctx.restore()}
function star(x,y,r,color,n=4,ratio=.21){
  poly(Array.from({length:n*2},(_,i)=>[x+r*(i%2?ratio:1)*Math.cos(i*Math.PI/n),y+r*(i%2?ratio:1)*Math.sin(i*Math.PI/n)]),color)
}
function rotor(x,y,r,color){
  for(let i=0;i<3;i++)turn(x,y,120*i,()=>{
    ctx.beginPath();ctx.moveTo(0,-r*.09)
    ctx.bezierCurveTo(-r*.26,-r*.45,-r*.16,-r*.99,r*.11,-r)
    ctx.bezierCurveTo(r*.30,-r*.79,r*.23,-r*.30,0,-r*.09)
    ctx.fillStyle=color;ctx.fill()
  })
  arc(x,y,r*.116,color,0)
}
function bolt(x,y,r,stroke,hex){
  poly(Array.from({length:6},(_,i)=>[x+r*Math.cos(tau*i/6),y+r*Math.sin(tau*i/6)]),hex,stroke,2)
  arc(x,y,r*.44,stroke,2)
}
function route(){
  const ink='#172427',silver='#e4e5df',cream='#faf9f3',mint='#008878',yellow='#ffe037'
  page(1440,1800)
  rect(0,0,w,h,cream)
  const lots=[
    [[-15,304],[410,304],[410,536],[140,807],[-15,807]],
    [[436,305],[792,305],[790,625],[589,817],[165,817],[437,549]],
    [[809,305],[w+2,305],[w+2,631],[809,626]],
    [[-20,837],[584,837],[584,1056],[415,1226],[166,1226],[-10,1030]],
    [[612,839],[798,655],[1199,655],[1234,703],[1234,1113],[878,1468],[612,1468]],
    [[0,1070],[142,1244],[144,1581],[0,1630]],
    [[162,1250],[435,1250],[586,1094],[586,1481],[162,1570]],
    [[628,1493],[887,1493],[1256,1128],[1256,680],[1444,680],[1444,1344],[1111,1684],[638,1684]]
  ]
  lots.forEach((lot,i)=>poly(lot,[1,3,6].includes(i)?ink:silver))
  poly([[0,1655],[599,1518],[599,1711],[1140,1711],[1442,1399],[1442,1802],[0,1802]],'#98d4cf')
  for(let y=318;y<1700;y+=15)for(let x=4;x<1440;x+=15)if(ctx.getImageData(x,y,1,1).data[0]===228)arc(x,y,1.3,'#99a7a0',0)
  arc(773,940,573,ink,2)
  arc(773,940,540,'#607571',1.5,4,6.19)
  for(let i=0;i<90;i++){
    let a=i*tau/90
    if(a<2.62||a>5.0)continue
    line([[773+573*Math.cos(a),940+573*Math.sin(a)],[773+(i%5?583:596)*Math.cos(a),940+(i%5?583:596)*Math.sin(a)]],ink,2)
  }
  rect(74,373,260,98,yellow,12)
  txt('SERVICE',94,444,70,ink,'cond',207)
  txt('入  口',77,521,30,ink,'han',94)
  ctx.setLineDash([11,9])
  line([[0,821],[145,821],[420,546],[420,300],[420,546],[145,821],[598,821],[798,638],[1270,638],[1270,1142],[879,1505],[593,1505],[160,1590],[0,1640]],mint,5)
  ctx.setLineDash([])
  for(let [x,y] of [[146,821],[420,546],[598,821],[1270,638],[1270,1142],[160,1590]]){
    arc(x,y,10,mint,0);arc(x,y,5,cream,0)
  }
  line([[339,423],[381,423],[394,460],[394,594]],ink,2.4)
  for(let i=0;i<3;i++)arc(394,685,65+16*i,mint,i===2?1.4:3.2)
  txt('A',67,972,90,yellow,'black')
  txt('PARTS',67,1026,41,cream,'cond')
  txt('零件庫',68,1063,25,cream,'han')
  txt('B',290,1352,80,yellow,'black')
  txt('ASSEMBLY',290,1404,38,cream,'cond')
  txt('裝配區',292,1442,24,cream,'han')
  for(let x=1102;x<1440;x+=64)line([[x,1610],[x+150,1458]],cream,17)
  txt('PIT MAP',50,235,268,ink,'speed',792)
  line([[51,267],[1390,267]],ink,5)
  rotor(1336,112,58,ink)
  txt('初音重工',1366,210,34,ink,'han',193,'right')
  txt('ROBOMASTER   /   PADDOCK GUIDE',1368,244,20,ink,'mono',380,'right')
  turn(1375,766,90,()=>txt('WORKSHOP ACCESS',0,0,47,ink,'cond',350))
  save('Ground')
  page(w,h)
  rect(56,1635,530,113,yellow)
  txt('維修通道',80,1712,61,ink,'han',274)
  line([[407,1692],[533,1692]],ink,11)
  line([[495,1657],[533,1692],[495,1727]],ink,10)
  txt('HATSUNE HEAVY INDUSTRIES',1375,1740,22,ink,'mono',399,'right')
  save('Type')
}
function race(){
  page(1440,1800)
  const ink='#12122e',acid='#eeff29',blue='#123ae6',white='#fffcef'
  const bg=ctx.createLinearGradient(0,0,0,1800)
  bg.addColorStop(0,'#1b56ff');bg.addColorStop(.53,'#082cce');bg.addColorStop(1,'#100d4b')
  rect(0,0,w,h,bg)
  for(let i=0;i<20;i++){
    const x=30+91*i
    let y=1185-66*Math.sin(i*2.3)-i*20
    rect(x,y,85,1312-y,'#6e94ff')
    for(let j=0;j<7;j++)rect(x,y+15+j*21,80,4,'#2f4eca')
    rect(x+20,y-33,4,35,'#7793ef')
  }
  poly([[0,1260],[1440,935],[1440,1800],[0,1800]],ink)
  for(let i=-5;i<19;i++)line([[227,1204],[i*156,1800]],'#466deb',1.5)
  for(let i=1;i<14;i++)line([[0,1246+i*i*5],[1440,920+i*i*5]],'#466deb',1.7)
  turn(-45,1211,-13,()=>{
    rect(0,0,1800,21,acid)
    for(let i=0;i<44;i++)for(let j=0;j<2;j++)if((i+j)%2===0)rect(i*32,29+j*32,32,32,white)
    line([[0,-29],[1700,-29]],'#ed3432',16)
    for(let i=0;i<24;i++)line([[i*89,-30],[i*89,-167],[(i+1)*89,-33]],white,3)
    line([[0,-170],[1700,-170]],'#fd4631',10)
  })
  turn(54,119,-7,()=>{
    txt('PIT',-2,232,300,acid,'speed',380)
    txt('STOP',-3,444,282,white,'speed',531)
    rect(3,466,372,52,ink)
    txt('走  行  準  備',17,507,35,acid,'han',337)
  })
  turn(1247,88,90,()=>txt('R O B O M A S T E R',0,0,32,white,'pix',538))
  for(let i=0;i<9;i++)line([[1420-i*17,30],[1420-i*17,140-i*7]],white,7)
  for(let i=0;i<8;i++)star(81+i*27,785-i*27,i===3?28:12,acid)
  save('Ground')
  page(w,h)
  turn(-20,1615,-9,()=>{
    rect(-20,0,1630,155,acid)
    for(let i=0;i<6;i++)poly([[i*49+13,0],[i*49+41,0],[i*49-19,155],[i*49-47,155]],ink)
    txt('初 音 重 工',322,119,110,ink,'han',619)
    rotor(1047,80,66,ink)
    txt('PIT CREW',1149,105,78,ink,'speed',264)
  })
  turn(44,1364,-9,()=>{
    rect(-10,-75,354,156,ink);txt('READY',0,0,80,white,'pix',323)
    txt('TO ROLL',0,67,78,white,'pix',331)
  })
  txt('HATSUNE HEAVY INDUSTRIES',1391,1758,29,white,'mono',458,'right')
  rotor(94,69,36,white)
  txt('RM',149,89,47,white,'black')
  save('Type')
}
async function focus(){
  const lift=tilt?Number(process.env.HH_LIFT||0):0
  const zoom=tilt?Number(process.env.HH_ZOOM||1.10):1
  const mx=x=>720+zoom*(x-720),my=y=>900+zoom*(y-900)-lift
  page(1440,1800)
  const blue='#2548ed',white='#fffefa'
  rect(0,0,w,h,white)
  rect(0,0,54,h,blue)
  for(let i=0;i<30;i++)for(let j=0;j<7;j++)arc(90+18*j,15+i*18,Math.max(1,5.4-i*.13),blue,0)
  save('Ground')
  page(w,h)
  const img=await loadImage(path.join(base,'Poses',key+'.png'))
  ctx.drawImage(img,0,0)
  let [lx,ly,rx,ry]=tilt?[910,935,1156,813]:[850,946,1115,815]
  lx=mx(lx);rx=mx(rx);ly=my(ly);ry=my(ry)
  const buf=ctx.getImageData(0,0,w,h),d=buf.data
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=(y*w+x)*4
    if(!d[i+3])continue
    const r=d[i],g=d[i+1],b=d[i+2],gray=(r*.262+g*.65+b*.088)/255
    let a
    const eyes=((x-lx)/(76*zoom))**2+((y-ly)/(56*zoom))**2<1||((x-rx)/(87*zoom))**2+((y-ry)/(73*zoom))**2<1
    if(eyes){
      const green=g>b+5&&g>r-6
      a=gray<.42?1:0

      if(gray<.27)a=1
      const insideIris=(((x-lx-6*zoom)+.38*(y-ly+zoom))/(42*zoom))**2+((y-ly+zoom)/(48*zoom))**2<1 || (((x-rx-2*zoom)+.38*(y-ry+3*zoom))/(47*zoom))**2+((y-ry+3*zoom)/(51*zoom))**2<1
      const iris=insideIris&&r<146&&b>r+5&&b>g+3&&gray>.286
      if(iris)a=Math.hypot(((x+y)*.7071%7)-3.5,(((y-x)*.7071+3500)%7)-3.5)<2.12?1:0
      if(green)a=(Math.hypot(((x+y)*.7071%7)-3.5,(((y-x)*.7071+3500)%7)-3.5)<1.67)?1:0
    }else{
      const cx=((x+y)*.7071%11)-5.5
      const cy=(((y-x)*.7071+2200)%11)-5.5
      const tone=Math.min(1,Math.max(0,(.825-gray)*1.86))
      a=gray<.405?1:gray>.817?0:Math.min(1,Math.max(0,Math.sqrt(tone)*6.55-Math.hypot(cx,cy)+.4))
      if(x>mx(714)&&y>my(682)&&y<my(1230)&&r>b+13&&r>150)a=gray<.62?1:0
    }
    d[i]=255-218*a;d[i+1]=254-182*a;d[i+2]=250-13*a
  }
  ctx.putImageData(buf,0,0)
  const pupils=tilt?[[mx(897),my(939)],[mx(1135),my(821)]]:[[838,948],[1098,823]]
  for(const [x,y] of pupils){
    ctx.save();ctx.translate(x,y);ctx.rotate(-.49)
    ctx.fillStyle=blue;ctx.beginPath();ctx.ellipse(0,0,12*zoom,23*zoom,0,0,tau);ctx.fill()
    arc(-5*zoom,-10*zoom,4*zoom,white,0);ctx.restore()
  }
  save('Screen')
  page(w,h)
  // A custom slanted five-letter lockup with a reticle in its counter.
  // HH_CORNER: 'full' keeps title and information block, 'title' keeps only the lockup, 'none' leaves the corner empty.
  const corner=process.env.HH_CORNER||'none'
  if(corner!=='none')poly([[0,1756],[1440,1036],[1440,1800],[0,1800]],white)
  if(corner!=='none')turn(0,1756,-26.565,()=>{
    rect(0,-12,1670,13,blue)
    rect(0,0,1670,10,white)
    rect(0,14,1670,3,blue)
    ctx.save()
    ctx.translate(524,50)
    ctx.scale(.84,.84)
    ctx.transform(1,0,-.175,1,0,0)
    const glyph=(points)=>poly(points,blue)
    glyph([[0,0],[184,0],[184,49],[63,49],[63,88],[165,88],[165,137],[63,137],[63,221],[0,221]])
    arc(305,110,113,blue,0);arc(305,110,56,white,0)
    for(let j=0;j<4;j++)turn(305,110,90*j,()=>rect(-3,-63,6,31,blue))
    arc(305,110,10,blue,0)
    arc(540,110,83,blue,63,.34,tau-.34)
    rect(590,83,84,53,white)
    glyph([[664,0],[729,0],[729,156],[743,170],[790,170],[805,155],[805,0],[870,0],[870,175],[824,221],[707,221],[664,178]])
    glyph([[938,0],[1081,0],[1081,49],[965,49],[953,60],[953,76],[969,86],[1032,86],[1080,121],[1080,177],[1035,221],[885,221],[885,171],[1006,171],[1016,161],[1016,145],[1003,135],[936,135],[891,101],[891,43]])
    ctx.restore()
  })
  turn(26,89,90,()=>txt('HATSUNE HEAVY INDUSTRIES',0,0,23,white,'mono',524))
  const [cx,cy]=tilt?JSON.parse(fs.readFileSync(path.join(base,'Poses',key+'.json'),'utf8')).center:[461,985]
  for(const a of [0,1,2,3])turn(cx,cy,90*a,()=>{
    const inset=tilt?69:56
    line([[-95,-inset],[-95,-95],[-inset,-95]],blue,4)
  })
  if(corner==='full')turn(0,1756,-26.565,()=>{
    // One information block hung from a single rule; its right edge continues the slant of the S.
    rect(758,264,636,3,blue)
    txt('OPTICAL  INSPECTION',758,300,26,blue,'mono',276)
    for(let i=0;i<15;i++)rect(758+i*18,315,i%3===0?10:3,26,blue)
    txt('光学検査',758,376,24,blue,'han',112)
    txt('PLATE 03',1034,374,20,blue,'mono',0,'right')
    txt('初音重工',1074,352,77,blue,'han',302)
    txt('HATSUNE HEAVY INDUSTRIES',1074,383,18,blue,'mono',298)
  })
  // Corner seal: the rotor inside the same reticle as the counter of the O.
  if(corner==='full')turn(1326,1688,-26.565,()=>{
    arc(0,0,74,blue,3)
    for(let j=0;j<4;j++)turn(0,0,90*j,()=>rect(-1.5,-92,3,30,blue))
    rotor(0,0,50,blue)  })
  save('Type')
}
async function lastShift(){
  page(1170,2080)
  const room=await loadImage(path.join(base,'Art','Observatory.png'))
  ctx.drawImage(room,0,0,w,h)
  save('Ground')
  page(w,h)
  ctx.drawImage(room,0,0,w,h)
  ctx.globalCompositeOperation='destination-in'
  const mask=ctx.createLinearGradient(0,1616,0,1656)
  mask.addColorStop(0,'rgba(0,0,0,0)');mask.addColorStop(.68,'rgba(0,0,0,0)');mask.addColorStop(.73,'#000');mask.addColorStop(1,'#000')
  rect(0,0,w,h,mask)
  ctx.globalCompositeOperation='source-over'
  let shadow=ctx.createRadialGradient(585,1645,10,585,1645,564)
  shadow.addColorStop(0,'rgba(21,13,9,.82)');shadow.addColorStop(1,'rgba(9,5,3,0)')
  ctx.save()
  ctx.translate(0,1643);ctx.scale(1,.19);ctx.translate(0,-1643)
  rect(10,1643,1150,570,shadow)
  ctx.restore()
  save('Bench')
  page(w,h)
  const paper='#f8e8c8'
  turn(113,176,-5.5,()=>{
    txt('The Last',58,97,184,paper,'script',604)
    txt('Adjustment',135,233,187,paper,'script',742)
    ctx.beginPath();ctx.moveTo(264,267);ctx.quadraticCurveTo(580,245,872,259)
    ctx.lineWidth=3.5;ctx.strokeStyle=paper;ctx.stroke()
    star(767,50,40,paper)
    star(826,10,16,paper)
  })
  txt('最  後  の  調  整',585,478,28,paper,'han',283,'center')
  txt('初音重工',585,1925,39,paper,'han',187,'center')
  line([[442,1911],[353,1911]],paper,1.4)
  line([[725,1911],[815,1911]],paper,1.4)
  txt('HATSUNE HEAVY INDUSTRIES',585,1978,21,paper,'mono',374,'center')
  save('Type')
}
async function fieldKit(){
  const cream='#f6f1e6',black='#171619'
  page(1170,2080)
  rect(0,0,w,h,cream)
  const sky=ctx.createLinearGradient(0,47,0,948)
  sky.addColorStop(0,'#214687');sky.addColorStop(.52,'#80abe0');sky.addColorStop(.63,'#edd5b5');sky.addColorStop(.634,'#c79f79');sky.addColorStop(1,'#e6c9a9')
  rect(576,47,548,935,sky)
  poly([[576,625],[576,593],[653,601],[762,582],[785,589],[1004,604],[1124,578],[1124,654]],'#b18a72')
  rect(46,720,509,764,'#33313b')
  rect(576,1005,548,479,'#668bbe')
  let drop=ctx.createRadialGradient(352,1940,0,352,1940,330)
  drop.addColorStop(0,'#7f644a99');drop.addColorStop(1,'#7f644a00')
  ctx.save();ctx.translate(0,1940);ctx.scale(1,.16);ctx.translate(0,-1940);rect(0,1500,720,850,drop);ctx.restore()
  save('Ground')
  page(w,h)
  txt('FIELD',40,259,280,black,'serif',481)
  txt('HELMET',40,479,266,black,'serif',491)
  line([[48,537],[527,537]],black,2)
  txt('工 帽   /   装 備 研 究',51,604,36,black,'han',371)
  txt('HATSUNE HEAVY INDUSTRIES',50,664,24,black,'mono',390)
  
  
  
  txt('Hatsune',673,1754,103,black,'ital',342)
  txt('Heavy Industries',650,1857,99,black,'ital',465)
  line([[658,1901],[1115,1901]],black,1.3)
  txt('PRODUCT STUDY   /   RM',658,1955,24,black,'mono',380)
  rotor(1098,1946,22,black)
  save('Type')
}
const spec={
 '01_Route':[['Ground'],['@01_Route'],['Type']],
 '02_Overdrive':[['Ground'],['@02_Overdrive'],['Type']],
 '03_Focus':[['Ground'],['Screen'],['Type']],
 '04_LastShift':[['Ground'],['@04_LastShift',146,469,894,1589],['Bench'],['Type']],
 '05_FieldKit':[['Ground'],['@05_FieldKit',586.25,47,527.5,935],['@07_Macro',46,720,509,764,'cover'],['@08_Eyes',576,1005,548,479,'cover'],['@06_Product',20,1506,641,448,'contain'],['Type']]
}
async function run(n){
  if(tilt && n!==3 && n!==4)throw new Error('Tilt is available for posters 3 and 4')
  const original=names[n-1]
  key=tilt?original+'_Tilt':original
  base=n<=3?root:alt
  await [route,race,focus,lastShift,fieldKit][n-1]()
  const layers=spec[original].map(([source,x=0,y=0,width=w,height=h,fit='fill'])=>{
    const name=source==='@'+original?'@'+key:source
    return {
    file:name.startsWith('@')?'Poses/'+name.slice(1)+'.png':'Art/'+key+'_'+name+'.png',
    rect:[x,y,width,height],fit,name:name.replace('@','')
    }
  })
  const sheet={key,w,h,layers}
  fs.writeFileSync(path.join(base,'Art',key+'.json'),JSON.stringify(sheet,null,2))
  page(w,h)
  for(const l of layers){
    const image=await loadImage(path.join(base,l.file))
    const [x,y,a,b]=l.rect
    if(l.fit==='fill'){ctx.drawImage(image,...l.rect);continue}
    const factor=(l.fit==='cover'?Math.max:Math.min)(a/image.width,b/image.height)
    ctx.save()
    ctx.beginPath();ctx.rect(x,y,a,b);ctx.clip()
    ctx.drawImage(image,x+(a-factor*image.width)/2,y+(b-factor*image.height)/2,image.width*factor,image.height*factor)
    ctx.restore()
  }
  const small=createCanvas(Math.round(720*w/h),720)
  small.getContext('2d').drawImage(ctx.canvas,0,0,small.width,720)
  fs.writeFileSync(path.join(root,'Draft',key+'_preview.png'),small.toBuffer('image/png'))
}
run(Number(process.argv[2])).catch(err=>{console.error(err);process.exitCode=1})

