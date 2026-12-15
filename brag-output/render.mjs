import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { extname, join, resolve } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = resolve(new URL('.', import.meta.url).pathname);
const args = process.argv.slice(2);
const si = args.indexOf('--stills');
const stills = si >= 0 ? args[si+1].split(',').map(Number) : null;
const out = (si === 0 ? null : args[0]) || join(ROOT,'brag-silent.mp4');
const TYPES={'.html':'text/html','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const server=createServer(async(req,res)=>{try{const p=join(ROOT,decodeURIComponent(new URL(req.url,'http://x').pathname));const b=await readFile(p.endsWith('/')?join(p,'index.html'):p);res.writeHead(200,{'content-type':TYPES[extname(p)]||'application/octet-stream'}).end(b)}catch{res.writeHead(404).end()}}).listen(0);
const browser=await chromium.launch();
const page=await browser.newPage({viewport:{width:1080,height:1080},deviceScaleFactor:1});
await page.goto(`http://127.0.0.1:${server.address().port}/index.html`,{waitUntil:'networkidle'});
await page.evaluate(()=>document.fonts.ready);
const {FPS,TOTAL}=await page.evaluate(()=>window.BRAG);
const stage=await page.$('#stage');
if(stills){for(const t of stills){await page.evaluate(t=>seek(t),t);await stage.screenshot({path:join(ROOT,`still-${t}.png`)});}}
else{
 const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',String(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
 const n=Math.round(TOTAL*FPS);
 for(let f=0;f<n;f++){await page.evaluate(t=>seek(t),f/FPS);const b=await stage.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r));}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('wrote',out,TOTAL);
}
await browser.close();server.close();
