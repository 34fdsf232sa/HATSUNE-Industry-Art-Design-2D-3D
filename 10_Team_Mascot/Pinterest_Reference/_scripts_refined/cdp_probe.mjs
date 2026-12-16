// usage: node cdp_probe.mjs <url> ; probes whether embedded JSON carries pin ids for rendered images
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const [url] = process.argv.slice(2);
const prof = mkdtempSync(join(tmpdir(), 'pinprof-'));
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new','--remote-debugging-port=9335',`--user-data-dir=${prof}`,'--proxy-server=http://127.0.0.1:7890','--window-size=1400,1800','--no-first-run','--disable-gpu','--lang=en-US','--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36','about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i=0;i<40;i++){try{targets=await (await fetch('http://127.0.0.1:9335/json')).json();break}catch{await sleep(500)}}
const ws = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
let id=0; const pend=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m);pend.delete(m.id)}};
const send=(method,params={})=>new Promise(r=>{const i=++id;pend.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true}); return r.result?.result?.value ?? JSON.stringify(r.result?.exceptionDetails?.exception?.description)};
await send('Page.enable'); await send('Page.navigate',{url}); await sleep(15000);
const fn = () => {
 const imgs=[...document.querySelectorAll('img')].map(i=>i.src).filter(u=>u.includes('pinimg')).map(u=>(u.match(/\/([0-9a-f]{32})\.jpg/)||[])[1]).filter(Boolean);
 const html=document.documentElement.outerHTML;
 const out={n:imgs.length,htmlLen:html.length,found:[]};
 for(const h of imgs.slice(0,2)){const k=html.indexOf(h);out.found.push(k<0?null:html.slice(Math.max(0,k-300),k+100));}
 out.pinIds=(html.match(/"id":"\d{15,20}"/g)||[]).length;
 return JSON.stringify(out);
};
const code = '(' + fn.toString() + ')()';
console.log(await ev(code));
ws.close(); chrome.kill(); await sleep(800); try{rmSync(prof,{recursive:true,force:true})}catch{}
process.exit(0);
