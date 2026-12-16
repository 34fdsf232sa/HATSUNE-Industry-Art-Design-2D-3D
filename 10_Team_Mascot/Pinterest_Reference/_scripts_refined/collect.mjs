// usage: node collect.mjs <outJson> <query...>   (isolated headless Chrome, temp profile, local proxy; anonymous, read-only)
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const [out, ...queries] = process.argv.slice(2);
const port = 9340 + Math.floor(Math.random()*50);
const prof = mkdtempSync(join(tmpdir(), 'pinprof-'));
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,'--proxy-server=http://127.0.0.1:7890','--window-size=1400,1800','--no-first-run','--disable-gpu','--lang=en-US','--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36','about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i=0;i<40;i++){try{targets=await (await fetch(`http://127.0.0.1:${port}/json`)).json();break}catch{await sleep(500)}}
const ws = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
let id=0; const pend=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m);pend.delete(m.id)}};
const send=(method,params={})=>new Promise(r=>{const i=++id;pend.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true}); return r.result?.result?.value};
const fn = () => JSON.stringify([...document.querySelectorAll('img')].map(i=>i.src).filter(u=>/i\.pinimg\.com\/\d+x\//.test(u)).map(u=>u.replace(/\/\d+x\//,'/736x/')));
await send('Page.enable');
const res = {};
for (const q of queries) {
  await send('Page.navigate',{url:'https://www.pinterest.com/search/pins/?q='+encodeURIComponent(q)});
  await sleep(14000);
  let imgs = JSON.parse(await ev('('+fn.toString()+')()')||'[]');
  if (imgs.length < 5) { await sleep(8000); imgs = JSON.parse(await ev('('+fn.toString()+')()')||'[]'); }
  res[q] = imgs; console.error(q,'->',imgs.length);
}
writeFileSync(out, JSON.stringify(res,null,1));
ws.close(); chrome.kill(); await sleep(800); try{rmSync(prof,{recursive:true,force:true})}catch{}
process.exit(0);
