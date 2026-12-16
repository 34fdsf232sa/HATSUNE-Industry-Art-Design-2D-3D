// usage: node cdp_debug.mjs <url> <outPng>
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const [url, out] = process.argv.slice(2);
const prof = mkdtempSync(join(tmpdir(), 'pinprof-'));
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new','--remote-debugging-port=9334',`--user-data-dir=${prof}`,'--proxy-server=http://127.0.0.1:7890','--window-size=1400,1800','--no-first-run','--disable-gpu','--lang=en-US','--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36','about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i=0;i<40;i++){try{targets=await (await fetch('http://127.0.0.1:9334/json')).json();break}catch{await sleep(500)}}
const ws = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
let id=0; const pend=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m);pend.delete(m.id)}};
const send=(method,params={})=>new Promise(r=>{const i=++id;pend.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async x=>(await send('Runtime.evaluate',{expression:x,returnByValue:true})).result?.result?.value;
await send('Page.enable'); await send('Page.navigate',{url}); await sleep(20000);
console.log(await ev(`JSON.stringify([...document.querySelectorAll('img')].map(i=>({src:i.src.slice(0,90),a:(i.closest('a')||{}).href,alt:(i.alt||'').slice(0,40)})).slice(0,8))`));
console.log(await ev(`JSON.stringify([...document.querySelectorAll('a')].map(a=>a.getAttribute('href')).slice(0,15))`));
await ev('window.scrollBy(0,3000)'); await sleep(3000);
console.log(await ev(`JSON.stringify({imgs:document.querySelectorAll('img[src*=pinimg]').length,y:scrollY,h:document.body.scrollHeight})`));
const s=await send('Page.captureScreenshot',{format:'png'});
writeFileSync(out, Buffer.from(s.result.data,'base64'));
ws.close(); chrome.kill(); await sleep(800); try{rmSync(prof,{recursive:true,force:true})}catch{}
process.exit(0);
