
const fs=require('fs');
const job=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const sharp=require(job.sharp);
(async()=>{
  const res=[], crops=[];
  for(const it of job.items){
    const {data,info}=await sharp(Buffer.from(it.svg)).ensureAlpha().raw().toBuffer({resolveWithObject:true});
    const W=info.width,H=info.height;
    const cm=new Uint8Array(W), rm=new Uint8Array(H);
    for(let y=0;y<H;y++)for(let x=0;x<W;x++){
      const a=data[(y*W+x)*4+3];
      if(a>cm[x])cm[x]=a;
      if(a>rm[y])rm[y]=a;
    }
    let c0=0,c1=W-1,r0=0,r1=H-1;
    while(c0<W&&cm[c0]===0)c0++;
    if(c0>=W){res.push({empty:true,ink:null});crops.push(null);continue;}
    while(cm[c1]===0)c1--;
    while(rm[r0]===0)r0++;
    while(rm[r1]===0)r1--;
    const w=c1-c0+1,h=r1-r0+1;
    // ink box with sub-pixel edges: a boundary pixel of coverage a is a of a pixel wide
    const ink=[c0+1-cm[c0]/255, r0+1-rm[r0]/255, c1+cm[c1]/255, r1+rm[r1]/255];
    res.push({empty:false,left:c0,top:r0,width:w,height:h,ink});
    if(it.keep){
      const buf=Buffer.alloc(w*h*4);
      for(let y=0;y<h;y++)data.copy(buf,y*w*4,((r0+y)*W+c0)*4,((r0+y)*W+c1+1)*4);
      crops.push(buf);
    }else crops.push(null);
  }
  const atl=[];
  for(const a of job.atlases){
    let L=1e9,T=1e9,R=-1e9,B=-1e9;
    for(const id of a.ids){
      const r=res[id]; if(r.empty)continue; const it=job.items[id];
      L=Math.min(L,it.ox+r.left);T=Math.min(T,it.oy+r.top);
      R=Math.max(R,it.ox+r.left+r.width);B=Math.max(B,it.oy+r.top+r.height);
    }
    if(R<L){L=0;T=0;R=1;B=1;}
    L-=a.pad;T-=a.pad;R+=a.pad;B+=a.pad;
    const cw=R-L,ch=B-T,n=a.ids.length;
    const cols=Math.max(1,Math.min(n,Math.floor(job.atlasMax/cw))),rows=Math.ceil(n/cols);
    if(cols*cw>job.atlasMax||rows*ch>job.atlasMax)
      throw new Error('atlas too large: '+n+' strings of '+cw+'x'+ch+' px do not fit '+job.atlasMax+' px');
    const AW=cols*cw,AH=rows*ch,buf=Buffer.alloc(AW*AH*4);
    a.ids.forEach((id,k)=>{
      const r=res[id]; if(r.empty)return; const it=job.items[id];
      const dx=(k%cols)*cw+(it.ox+r.left-L), dy=Math.floor(k/cols)*ch+(it.oy+r.top-T);
      for(let y=0;y<r.height;y++)crops[id].copy(buf,((dy+y)*AW+dx)*4,y*r.width*4,(y+1)*r.width*4);
    });
    await sharp(buf,{raw:{width:AW,height:AH,channels:4}}).png({compressionLevel:6}).toFile(a.out);
    atl.push({left:L,top:T,cw,ch,cols,rows,n});
  }
  fs.writeFileSync(job.result,JSON.stringify({items:res,atlases:atl}));
})().catch(e=>{console.error(e);process.exit(1);});
