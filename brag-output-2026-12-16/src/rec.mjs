import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs'; import { execFileSync } from 'child_process';
const ONLY = process.argv[2] ? process.argv[2].split(',') : null;
const W = 1080, H = 1016;
const b = await chromium.launch({ proxy: { server: process.env.HTTPS_PROXY }, args: ['--enable-gpu-rasterization', '--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport: { width: W, height: H } });
await ctx.addInitScript(() => {
  addEventListener('DOMContentLoaded', () => {
    const c = document.createElement('div');
    c.id = '__cur';
    c.innerHTML = '<svg width="34" height="34" viewBox="0 0 24 24"><path d="M5 2.5v17l4.6-4.3 3 6.6 2.7-1.2-3-6.5H18.5z" fill="#fff" stroke="#000" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, { position: 'fixed', left: '0', top: '0', zIndex: 2147483647, pointerEvents: 'none', filter: 'drop-shadow(0 3px 6px #0009)', transform: 'translate(-100px,-100px)', transition: 'scale .12s' });
    document.documentElement.appendChild(c);
    addEventListener('mousemove', e => { c.style.transform = `translate(${e.clientX - 7}px,${e.clientY - 4}px)`; }, true);
    addEventListener('mousedown', () => c.style.scale = '.8', true); addEventListener('mouseup', () => c.style.scale = '1', true);
  });
});
const p = await ctx.newPage();
let mx = W * 0.6, my = H * 0.7;
const sleep = ms => p.waitForTimeout(ms);
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
async function glide(x, y, ms) {
  const x0 = mx, y0 = my, t0 = Date.now();
  while (true) { const t = Math.min(1, (Date.now() - t0) / ms); const e = ease(t); await p.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e); if (t >= 1) break; await sleep(14); }
  mx = x; my = y;
}
const scroll = (dy, ms) => p.evaluate(([dy, ms]) => new Promise(r => { const y0 = scrollY, t0 = performance.now(); const e = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const f = now => { const t = Math.min(1, (now - t0) / ms); scrollTo(0, y0 + dy * e(t)); t < 1 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); }), [dy, ms]);
async function topOf(text) { return p.evaluate(t => { const e = [...document.querySelectorAll('h1,h2,h3,p,span,div')].find(e => e.children.length < 3 && e.innerText && e.innerText.trim().startsWith(t)); return e ? e.getBoundingClientRect().top + scrollY : null; }, text); }
async function boxOf(sel, i = 0) { return p.evaluate(([s, i]) => { const e = document.querySelectorAll(s)[i]; if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; }, [sel, i]); }
async function open(hash, scrollToText, off = 120) {
  await p.goto('https://shanjaydesign.com/' + hash, { waitUntil: 'networkidle', timeout: 90000 }).catch(() => {});
  if (hash) await p.reload({ waitUntil: 'networkidle' }).catch(() => {});
  await sleep(800);
  // preload lazy content
  const Hh = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < Math.min(Hh, 9000); y += 700) { await p.evaluate(y => scrollTo(0, y), y); await sleep(120); }
  await p.evaluate(() => scrollTo(0, 0)); await sleep(300);
  if (scrollToText) { const t = await topOf(scrollToText); if (t != null) await p.evaluate(y => scrollTo(0, y), Math.max(0, t - off)); }
  await p.waitForLoadState('networkidle').catch(() => {});
  await sleep(700);
  await p.mouse.move(mx, my);
}
async function record(name, fn) {
  const cdp = await ctx.newCDPSession(p); const frames = [];
  cdp.on('Page.screencastFrame', async f => { frames.push([f.metadata.timestamp, f.data]); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1, maxWidth: W, maxHeight: H });
  const t0 = Date.now() / 1000; await fn(); const t1 = Date.now() / 1000;
  await cdp.send('Page.stopScreencast');
  const dir = `fr-${name}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
  let list = 'ffconcat version 1.0\n';
  frames.forEach(([ts, d], i) => { fs.writeFileSync(`${dir}/${i}.jpg`, Buffer.from(d, 'base64')); });
  for (let i = 0; i < frames.length; i++) { const dur = (i + 1 < frames.length ? frames[i + 1][0] : t1) - frames[i][0]; list += `file ${i}.jpg\nduration ${Math.max(0.001, dur).toFixed(4)}\n`; }
  list += `file ${frames.length - 1}.jpg\n`;
  fs.writeFileSync(`${dir}/list.txt`, list);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${dir}/list.txt`, '-vf', `fps=30,scale=${W}:${H}:flags=lanczos,format=yuv420p`, '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', `${name}.mp4`]);
  console.log(name, frames.length, 'frames', (t1 - t0).toFixed(2) + 's', 'fps~', (frames.length / (t1 - t0)).toFixed(1));
}
const beats = {
  home: async () => { await open(''); mx = 760; my = 820; await p.mouse.move(mx, my);
    await record('home', async () => { await sleep(500); await glide(830, 640, 900); await sleep(700);
      const ch = await boxOf('.chip', 0); await glide(ch.x, ch.y, 700); await sleep(600); await glide(ch.x + 230, ch.y, 500); await sleep(500); }); },
  grid: async () => { await open('', 'Design that', 300);
    await record('grid', async () => { await sleep(200); const t = await topOf('The work, at a glance'); const cur = await p.evaluate(() => scrollY);
      const sp = scroll(t - 110 - cur, 1500); await glide(540, 600, 1500); await sp; await sleep(150);
      for (const i of [0, 1, 2]) { const g = await boxOf('a.gc', i); await glide(g.x, g.y - 40, 520); await sleep(330); } }); },
  prxbrand: async () => { await open('#prx-vault', 'Friendlier', 40); mx = 900; my = 900; await p.mouse.move(mx, my);
    await record('prxbrand', async () => { const sp = scroll(150, 2600); await glide(300, 520, 1100); await sleep(300); await glide(560, 840, 900); await sp; await sleep(300); }); },
  oksbrand: async () => { await open('#oks', 'Pitched with no brief', 40); mx = 800; my = 900; await p.mouse.move(mx, my);
    await record('oksbrand', async () => { const sp = scroll(200, 2600); await glide(330, 400, 1100); await sleep(300); await glide(760, 520, 1000); await sp; await sleep(300); }); },
  prxui: async () => { await open('#prx-vault', 'The product had to match', 40); mx = 300; my = 900; await p.mouse.move(mx, my);
    await record('prxui', async () => { const sp = scroll(150, 2800); await glide(600, 600, 1200); await sleep(300); await glide(820, 700, 900); await sp; await sleep(200); }); },
  roki: async () => { await open('#roki-overtime', 'A campaign for every drop', 40); mx = 900; my = 300; await p.mouse.move(mx, my);
    await record('roki', async () => { const sp = scroll(520, 3000); await glide(420, 700, 1300); await sleep(300); await glide(700, 760, 1000); await sp; await sleep(200); }); },
  clsocial: async () => { await open('#clearline', 'Social assets', 20); mx = 300; my = 300; await p.mouse.move(mx, my);
    await record('clsocial', async () => { const sp = scroll(100, 2800); await glide(520, 560, 1200); await sleep(300); await glide(820, 650, 1000); await sp; await sleep(200); }); },
  motion: async () => { await open('#prx-vault', 'Design on request', 40); mx = 300; my = 400; await p.mouse.move(mx, my);
    await record('motion', async () => { const sp = scroll(220, 2400); await glide(700, 700, 1300); await sp; await sleep(900); }); },
  elle: async () => { await open('#elle'); mx = 700; my = 300; await p.mouse.move(mx, my);
    await record('elle', async () => { const sp = scroll(240, 3000); await glide(520, 620, 1400); await sleep(300); await glide(700, 700, 900); await sp; await sleep(200); }); },
  end: async () => { await open(''); mx = 300; my = 850; await p.mouse.move(mx, my);
    await record('end', async () => { await sleep(300); const ch = await boxOf('.chip', 1); await glide(ch.x, ch.y, 900); await sleep(1600); }); },
};
for (const [k, f] of Object.entries(beats)) if (!ONLY || ONLY.includes(k)) await f();
await b.close();
