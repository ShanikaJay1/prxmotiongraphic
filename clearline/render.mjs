// Renders clearline/index.html by seeking the timeline frame by frame.
//   node clearline/render.mjs stills 0.6,2.2,3          -> out/still-*.png + out/sheet
//   node clearline/render.mjs seg <k> <n> <fps>         -> out/seg-k.mp4 (chunk k of n)
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { spawn, execSync } from 'node:child_process';
import { extname, join, resolve } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(execSync('npm root -g').toString().trim() + '/playwright')); }
const ROOT = resolve(new URL('.', import.meta.url).pathname);
const [mode, a, b, c] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.jpg': 'image/jpeg' };
const server = createServer(async (req, res) => {
  try { const p = join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname)); res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }).end(await readFile(p)); }
  catch { res.writeHead(404).end(); }
}).listen(0);
const browser = await chromium.launch({ args: ['--font-render-hinting=none', '--force-color-profile=srgb'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
page.on('pageerror', e => console.error('PAGE ERROR', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?export`, { waitUntil: 'networkidle' });
await page.waitForFunction(() => window.ready === true);
const { TOTAL } = await page.evaluate(() => FILM);
const stage = await page.$('#stage');
const shot = async (t, opts) => { await page.evaluate(t => seek(t).then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))), t); return stage.screenshot(opts); };
if (mode === 'stills') {
  for (const t of a.split(',').map(Number)) await shot(t, { path: join(ROOT, `out/still-${t.toFixed(2)}.png`) });
} else {
  const k = +a, n = +b, fps = +c || 60, frames = Math.round(TOTAL * fps);
  const f0 = Math.floor(frames * k / n), f1 = Math.floor(frames * (k + 1) / n);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', join(ROOT, `out/seg-${k}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = f0; f < f1; f++) {
    const buf = await shot(f / fps, { type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('seg', k, f1 - f0, 'frames');
}
await browser.close(); server.close();
