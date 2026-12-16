// usage: node cdp_search.mjs <outJson> <query1> [query2...]
// Launches an isolated headless Chrome (temp profile, port 9333, via local proxy), searches Pinterest anonymously, collects pin links + image URLs.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const [out, ...queries] = process.argv.slice(2);
const prof = mkdtempSync(join(tmpdir(), 'pinprof-'));
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', [
  '--headless=new', '--remote-debugging-port=9333', `--user-data-dir=${prof}`,
  '--proxy-server=http://127.0.0.1:7890', '--window-size=1400,2400', '--no-first-run', '--disable-gpu',
  '--lang=en-US', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets;
for (let i = 0; i < 40; i++) { try { targets = await (await fetch('http://127.0.0.1:9333/json')).json(); break; } catch { await sleep(500); } }
const page = targets.find(t => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pend = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.result?.value;
await send('Page.enable');
const res = {};
for (const q of queries) {
  await send('Page.navigate', { url: 'https://www.pinterest.com/search/pins/?q=' + encodeURIComponent(q) });
  await sleep(6000);
  const seen = new Map(); let status = '';
  for (let s = 0; s < 7; s++) {
    const items = await ev(`JSON.stringify([...document.querySelectorAll('a[href*="/pin/"]')].map(a=>{const im=a.querySelector('img');return im?{pin:a.href.split('?')[0],img:im.src,alt:im.alt||''}:null}).filter(Boolean))`);
    for (const it of JSON.parse(items || '[]')) seen.set(it.pin, it);
    status = await ev(`document.title + ' | login:' + !!document.querySelector('[data-test-id="login-modal-default"],[data-test-id="giftWrap"]')`);
    await ev('window.scrollBy(0, 1800)'); await sleep(1800);
  }
  res[q] = { status, items: [...seen.values()] };
  console.error(q, '->', seen.size, status);
}
writeFileSync(out, JSON.stringify(res, null, 1));
ws.close(); chrome.kill();
await sleep(1000); try { rmSync(prof, { recursive: true, force: true }); } catch {}
process.exit(0);
