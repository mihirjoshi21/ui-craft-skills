// Drives examples/demo.html in Chrome with real input events. Usage: node tests/motion_test.mjs <url> [screenshot.png]
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const chrome = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const dir = mkdtempSync(join(tmpdir(), 'motion-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + dir, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
let failed = 0;
try {
  const pf = join(dir, 'DevToolsActivePort'); while (!existsSync(pf)) await sleep(100); await sleep(100);
  const page = (await (await fetch(`http://127.0.0.1:${readFileSync(pf, 'utf8').split('\n')[0]}/json`)).json()).find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
  let id = 0; const w = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); w.get(m.id)?.(m.result ?? m.error); };
  const send = (method, params = {}) => new Promise(r => { w.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  const js = async s => (await send('Runtime.evaluate', { expression: s, returnByValue: true, awaitPromise: true })).result?.value;
  const check = (n, ok, got) => { if (!ok) failed++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${ok ? '' : ' got ' + JSON.stringify(got)}`); };
  const mid = sel => js(`(()=>{const e=document.querySelector('${sel}');e.scrollIntoView({block:'center'});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()`);
  const mouse = (type, [x, y]) => send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: type === 'mouseReleased' ? 0 : 1, clickCount: 1 });
  const touch = (type, x, y) => send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: process.argv[2] }); await sleep(1200);
  let p = await mid('main .press'); await mouse('mousePressed', p); await sleep(200);
  let v = await js(`getComputedStyle(document.querySelector('.press')).transform`); check('press sinks to 95%', v.startsWith('matrix(0.95'), v); await mouse('mouseReleased', p);
  p = await mid('#add'); await mouse('mousePressed', p); await mouse('mouseReleased', p); await sleep(1100);
  v = await js(`[amount.getAttribute('aria-label'),[...amount.children].map(c=>{const r=c.firstChild;const t=r.textContent.split('\\n');return r.style.transform?t[1]:t[0]}).join('')]`);
  check('number rolls to the new value', v?.[0] === '1,391' && v[1] === '1,391', v);
  p = await mid('#list li'); await mouse('mousePressed', p); await sleep(50); v = await js(`document.querySelector('.lifted')?.style.transform`); check('dragged row lifts 5%', v?.includes('scale(1.05)'), v);
  for (let i = 1; i <= 14; i++) { await mouse('mouseMoved', [p[0], p[1] + i * 5]); await sleep(16); }
  await mouse('mouseReleased', [p[0], p[1] + 70]); await sleep(300);
  v = await js(`[...list.children].map(l=>l.textContent)`); check('drag moves the row down one', v[1] === 'Send the invoice', v);
  await js(`list.children[1].focus()`); await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'ArrowUp', code: 'ArrowUp', modifiers: 1, windowsVirtualKeyCode: 38 }); await sleep(300);
  v = await js(`[...list.children].map(l=>l.textContent)`); check('Alt+Up moves it back', v[0] === 'Send the invoice', v);
  await send('Emulation.setTouchEmulationEnabled', { enabled: true });
  p = await mid('#feed'); await touch('touchStart', p[0], p[1]); await touch('touchMove', p[0], p[1] + 60); await touch('touchMove', p[0], p[1] + 100);
  v = await js(`feed.style.transform`); check('list follows at 35%', v === 'translateY(35px)', v);
  await touch('touchEnd'); await sleep(1300); v = await js(`stamp.textContent`); check('short pull does not refresh', v === 'Not refreshed yet', v);
  await touch('touchStart', p[0], p[1]); await touch('touchMove', p[0], p[1] + 60); await touch('touchMove', p[0], p[1] + 200); await touch('touchEnd'); await sleep(1400);
  v = await js(`stamp.textContent+feed.style.transform`); check('long pull refreshes and settles', v === 'Refreshed just now', v);
  await js(`pay.click()`); v = await js(`document.querySelector('.tick path').getAnimations()[0]?.effect.getComputedTiming().endTime`); check('tick finishes at 470 ms', v === 470, v);
  await js(`document.querySelector('summary').click()`); v = await js(`document.querySelector('details p').getAnimations()[0]?.effect.getComputedTiming().duration`); check('card expands in 350 ms', v === 350, v);
  await sleep(700);
  if (process.argv[3]) { await js('scrollTo(0,0)'); await sleep(200); writeFileSync(process.argv[3], Buffer.from((await send('Page.captureScreenshot', { captureBeyondViewport: true, clip: { x: 0, y: 0, width: 390, height: 1300, scale: 1 } })).data, 'base64')); }
} finally { proc.kill(); await sleep(300); rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(failed ? 1 : 0);
