#!/usr/bin/env node
/* Measure a rendered page in Chrome. No npm packages; needs Node 22+ and Chrome.

   node render_audit.mjs http://localhost:3000 [--out shots] [--json] [--strict] [--wait 800] [--text page.txt]
   node render_audit.mjs ./page.html

   --text saves the words a visitor sees, buttons marked, for offer_audit.py.

   Runs phone (375x812, touch) and desktop (1280x800), light and dark, in a
   throwaway profile. Checks what static lint cannot see. It never clicks or submits.
   Exit 0 = no errors, 1 = errors (or warnings with --strict), 2 = could not run.
   Set CHROME=/path/to/chrome if it is not found. */
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const argv = process.argv.slice(2);
const flag = n => argv.includes(n);
const opt = (n, d) => (argv.includes(n) ? argv[argv.indexOf(n) + 1] : d);
const target = argv.find((a, i) => !a.startsWith('--') && !['--out', '--wait', '--text'].includes(argv[i - 1]));
const die = m => { console.error('error: ' + m); process.exit(2); };
if (!target) die('give a URL or an HTML file');
if (typeof WebSocket === 'undefined') die('Node 22 or newer is required');
const url = /^(https?|file):/.test(target) ? target : existsSync(target) ? pathToFileURL(resolve(target)).href : die('not found: ' + target);
const chrome = [process.env.CHROME, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(p => p && existsSync(p));
if (!chrome) die('Chrome not found; set CHROME');

/* ---- runs inside the page ---- */
function audit(phone) {
  const out = [];
  const add = (severity, rule, el, detail) => out.push({ severity, rule, detail, el: el ? name(el) : '' });
  const name = el => {
    const t = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('name') || '').trim().replace(/\s+/g, ' ').slice(0, 32);
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (t ? ` "${t}"` : '');
  };
  const cs = el => getComputedStyle(el);
  const box = el => el.getBoundingClientRect();
  const shown = el => { const b = box(el), s = cs(el); return b.width > 1 && b.height > 1 && s.visibility !== 'hidden' && +s.opacity > 0.05 && !el.closest('[aria-hidden=true],[inert]'); };
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const mix = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
  const lum = c => { const [r, g, b] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const base = rgba(cs(document.documentElement).colorScheme.includes('dark') && matchMedia('(prefers-color-scheme: dark)').matches ? '#121212' : '#fff');
  const backdrop = el => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = cs(e);
      if (s.backgroundImage !== 'none') return null; // image or gradient: judge by eye
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] === 1) break;
    }
    return layers.reverse().reduce((b, c) => mix(c, b), base);
  };
  const all = [...document.body.querySelectorAll('*')].filter(shown);
  const texts = all.filter(el => [...el.childNodes].some(n => n.nodeType === 3 && n.data.trim()));

  const W = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > W + 1) {
    const wide = all.filter(e => box(e).right > W + 1 && !e.closest('[style*=overflow]')).sort((a, b) => box(b).right - box(a).right)[0];
    add('error', 'layout/overflow-x', wide, `page scrolls sideways by ${document.documentElement.scrollWidth - W}px`);
  }
  for (const el of texts) {
    if (el.closest(':disabled,[aria-disabled=true]')) continue;
    const s = cs(el), bg = backdrop(el);
    if (!bg) continue;
    const c = rgba(s.color), size = parseFloat(s.fontSize);
    for (let e = el; e; e = e.parentElement) c[3] *= +cs(e).opacity;
    const need = size >= 24 || (size >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5, r = ratio(mix(c, bg), bg);
    if (r < need - .01) add('error', 'a11y/contrast', el, `${r.toFixed(2)}:1, needs ${need}`);
  }
  const hit = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[role=switch],[role=checkbox]';
  const controls = all.filter(e => e.matches(hit));
  if (phone) for (const el of controls) {
    if (el.matches('a') && cs(el).display === 'inline' && el.parentElement.innerText.trim() !== el.innerText.trim()) continue; // link in a sentence
    let b = box(el), w = b.width, h = b.height;
    const lab = el.labels?.[0] ?? el.closest('label');
    if (lab && el.matches('[type=checkbox],[type=radio]')) { w = Math.max(w, box(lab).width); h = Math.max(h, box(lab).height); }
    for (const p of ['::before', '::after']) {
      const s = getComputedStyle(el, p);
      if (s.content !== 'none' && s.position === 'absolute') { w = Math.max(w, parseFloat(s.width) || 0); h = Math.max(h, parseFloat(s.height) || 0); }
    }
    const d = `${Math.round(w)}x${Math.round(h)}`;
    if (w < 24 || h < 24) add('error', 'a11y/tap-target', el, d + ', WCAG AA minimum is 24');
    else if (h < 43.5 || w < 43.5) add('warn', 'a11y/tap-target', el, d + ', aim for 44');
  }
  for (const el of controls.filter(e => e.matches('input,select,textarea') && !e.matches('[type=checkbox],[type=radio],[type=range],[type=submit],[type=button],[type=color],[type=file]'))) {
    if (phone && parseFloat(cs(el).fontSize) < 16) add('error', 'form/input-zoom', el, cs(el).fontSize);
    if (!el.labels?.length && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby')) add('warn', 'form/no-label', el, el.placeholder ? 'placeholder only' : '');
    const lab = el.labels?.[0];
    if (lab && !lab.contains(el) && box(lab).bottom <= box(el).top + 1) {
      const own = box(el).top - box(lab).bottom;
      const above = controls.map(e => box(e).bottom).filter(y => y <= box(lab).top + 1).sort((a, b) => b - a)[0];
      if (above !== undefined && box(lab).top - above < own * 1.5 && box(lab).top - above < 24) add('warn', 'space/label-floats', el, `label is ${Math.round(own)}px from its field, ${Math.round(box(lab).top - above)}px from the one above`);
    }
  }
  const sizes = [...new Set(texts.map(e => Math.round(parseFloat(cs(e).fontSize) * 10) / 10))].sort((a, b) => a - b);
  if (sizes.length > 6) add('warn', 'type/size-sprawl', null, `${sizes.length} sizes on one screen: ${sizes.join(' ')}`);
  const near = sizes.slice(1).map((b, i) => [sizes[i], b]).filter(([a, b]) => a >= 13 && b / a < 1.1);
  if (near.length) add('warn', 'type/near-miss', null, near.map(p => p.join('/')).join(' '));
  for (const el of texts.filter(e => e.matches('p,li,dd,blockquote') && e.innerText.length > 160)) {
    const s = cs(el); cx.font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
    const t = el.innerText.slice(0, 400), chars = Math.round(box(el).width / (cx.measureText(t).width / t.length));
    if (chars > 80) add('warn', 'type/line-length', el, `about ${chars} characters, aim for 45-75`);
    if (parseFloat(s.lineHeight) / parseFloat(s.fontSize) < 1.4) add('warn', 'type/leading', el, `line height ${(parseFloat(s.lineHeight) / parseFloat(s.fontSize)).toFixed(2)}, aim for 1.5`);
  }
  // Concentric corners: only when the child hugs the parent's corner.
  for (const el of all) {
    const p = el.parentElement; if (!p || p === document.body) continue;
    const a = box(p), b = box(el), R = parseFloat(cs(p).borderTopLeftRadius), r = parseFloat(cs(el).borderTopLeftRadius);
    const gx = b.left - a.left, gy = b.top - a.top;
    if (R >= 8 && r > 0 && R < a.height / 2 - 1 && r < b.height / 2 - 1 && gx > 0 && Math.abs(gx - gy) <= 1 && gx < R && Math.abs(r - (R - gx)) > 2)
      add('warn', 'shape/concentric', el, `radius ${r}, parent ${R} with ${Math.round(gx)}px inset wants ${Math.round(R - gx)}`);
  }
  // Same saturated fill on too many controls: nothing is primary any more.
  const fills = {};
  for (const el of controls) { const c = rgba(cs(el).backgroundColor); if (c[3] > .9 && Math.max(...c.slice(0, 3)) - Math.min(...c.slice(0, 3)) > 60) (fills[c.join()] ??= []).push(el); }
  for (const list of Object.values(fills)) if (list.length > 3) add('warn', 'color/accent-overuse', list[0], `${list.length} controls share the accent fill, keep it to 3`);
  const edges = {};
  for (const el of texts) if (box(el).top < innerHeight && cs(el).textAlign !== 'center') { const x = Math.round(box(el).left); edges[x] = (edges[x] || 0) + 1; }
  const xs = Object.keys(edges).map(Number).sort((a, b) => a - b), slip = xs.slice(1).map((x, i) => [xs[i], x]).filter(([a, b]) => b - a >= 2 && b - a <= 4); // 1px is usually a border
  if (slip.length) add('info', 'layout/near-miss-edge', null, 'left edges 2-4px apart: ' + slip.map(p => p.join('/')).join(' '));
  for (const im of document.images) if (im.complete && !im.naturalWidth) add('error', 'state/broken-image', im, im.src.slice(-50));
  return out;
}
function focusAudit() {
  const one = e => { const s = getComputedStyle(e); return [s.outlineStyle === 'none' ? 0 : s.outlineWidth + s.outlineColor, s.boxShadow, s.borderColor, s.backgroundColor, s.textDecorationLine].join('|'); };
  // The ring may sit on a wrapper (:has, :focus-within) or a sibling (custom radio).
  const look = e => [e, e.parentElement, e.parentElement?.parentElement, e.nextElementSibling].filter(x => x && x !== document.body).map(one).join('/');
  const bad = [];
  const els = [...document.querySelectorAll('a[href],button:not(:disabled),input:not([type=hidden]):not(:disabled),select,textarea,[tabindex="0"]')].filter(e => e.getClientRects().length).slice(0, 60);
  const st = document.createElement('style'); st.textContent = '*{transition:none!important}'; document.head.append(st);
  for (const e of els) { document.activeElement?.blur(); const a = look(e); e.focus({ preventScroll: true }); if (document.activeElement === e && look(e) === a) bad.push(e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' "' + (e.innerText || e.name || '').trim().slice(0, 30) + '"'); }
  document.activeElement?.blur(); st.remove();
  return bad;
}

/* ---- Chrome DevTools Protocol ---- */
const profile = mkdtempSync(join(tmpdir(), 'render-audit-'));
const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--no-first-run', '--hide-scrollbars', '--disable-extensions', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const finish = async code => { proc.kill(); await sleep(300); try { rmSync(profile, { recursive: true, force: true, maxRetries: 5 }); } catch {} process.exit(code); };
setTimeout(() => { console.error('error: timed out after 90s'); finish(2); }, 90000).unref();
try {
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 100 && !existsSync(portFile); i++) await sleep(100);
  await sleep(100);
  const port = readFileSync(portFile, 'utf8').split('\n')[0];
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
  let id = 0; const wait = new Map(); let onLoad = () => {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const [ok, no] = wait.get(m.id); wait.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); } else if (m.method === 'Page.loadEventFired') onLoad(); };
  const send = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })); });
  const run = async (fn, ...args) => {
    const r = await send('Runtime.evaluate', { expression: `(${fn})(${args.map(a => JSON.stringify(a)).join()})`, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? 'page script failed');
    return r.result.value;
  };
  await send('Page.enable'); await send('Runtime.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})` });
  const media = (scheme, motion) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: motion }] });
  const shots = opt('--out', null); if (shots) mkdirSync(shots, { recursive: true });
  const found = new Map(), metrics = {};
  const push = (view, f) => { const k = [f.rule, f.el, f.detail].join('|'); found.has(k) ? found.get(k).views.push(view) : found.set(k, { ...f, views: [view] }); };
  for (const [label, w, h, phone] of [['phone', 375, 812, true], ['desktop', 1280, 800, false]]) for (const scheme of ['light', 'dark']) {
    const view = `${label}-${scheme}`;
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: phone });
    await send('Emulation.setTouchEmulationEnabled', { enabled: phone });
    await media(scheme, 'no-preference');
    const loaded = new Promise(r => { onLoad = r; });
    const nav = await send('Page.navigate', { url });
    if (nav.errorText) throw new Error(`${nav.errorText} for ${url}`);
    await Promise.race([loaded, sleep(20000)]); await sleep(+opt('--wait', 800));
    for (const f of await run(audit, phone)) push(view, f);
    if (scheme === 'light') metrics[label] = await run(() => ({ textSizes: new Set([...document.body.querySelectorAll('*')].filter(e => e.getClientRects().length && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())).map(e => Math.round(parseFloat(getComputedStyle(e).fontSize) * 10) / 10)).size }));
    if (opt('--text', null) && phone && scheme === 'light') writeFileSync(opt('--text'), await run(() => document.body.innerText + '\n' + [...document.querySelectorAll('button,a[href],[role=button],input[type=submit]')].filter(e => e.getClientRects().length).map(e => 'button: ' + (e.innerText || e.value || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ')).join('\n')));
    const cls = await run(() => window.__cls);
    if (cls > .1) push(view, { severity: 'warn', rule: 'layout/shift', el: '', detail: `CLS ${cls.toFixed(2)}, keep under 0.1` });
    if (shots) writeFileSync(join(shots, view + '.png'), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
    if (scheme === 'light' && !phone) {
      await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 });
      await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 });
      for (const el of await run(focusAudit)) push(view, { severity: 'error', rule: 'a11y/focus-invisible', el, detail: 'no visible change on keyboard focus' });
      await media(scheme, 'reduce'); await sleep(100);
      const n = await run(() => document.getAnimations().filter(a => a.playState === 'running' && a.effect.getTiming().iterations === Infinity).length);
      if (n) push(view, { severity: 'warn', rule: 'a11y/reduced-motion', el: '', detail: `${n} looping animations ignore reduced motion` });
    }
  }
  ws.close();
  const rank = { error: 0, warn: 1, info: 2 };
  const list = [...found.values()].sort((a, b) => rank[a.severity] - rank[b.severity] || a.rule.localeCompare(b.rule));
  const n = s => list.filter(f => f.severity === s).length;
  if (flag('--json')) console.log(JSON.stringify({ url, metrics, findings: list }, null, 2));
  else {
    for (const f of list) console.log(`${f.severity.padEnd(5)} ${f.rule}: ${[f.el, f.detail].filter(Boolean).join(' - ')}  [${f.views.length === 4 ? 'all views' : f.views.join(', ')}]`);
    console.log(`\n${n('error')} errors, ${n('warn')} warnings, ${n('info')} info${shots ? `; screenshots in ${shots}` : ''}`);
  }
  await finish(n('error') || (flag('--strict') && n('warn')) ? 1 : 0);
} catch (e) { console.error('error: ' + e.message); await finish(2); }
