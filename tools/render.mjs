#!/usr/bin/env node
// Deterministic frame renderer: HTML/Three.js scene -> MP4 via headless Chrome + ffmpeg.
// Usage: node tools/render.mjs <script.timed.json> <out.mp4> [fps] [audio.mp3] [width]
import puppeteer from 'puppeteer-core';
import http from 'http'; import fs from 'fs'; import path from 'path';
import { spawn } from 'child_process';
const [scriptPath, outPath, fpsArg, audioPath, widthArg] = process.argv.slice(2);
const FPS = +(fpsArg || 24), W = +(widthArg || 1080), H = Math.round(W * 16 / 9);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const script = JSON.parse(fs.readFileSync(scriptPath, 'utf8'));
const mime = {'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const server = http.createServer((req,res)=>{
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, {'Content-Type': mime[path.extname(p)] || 'application/octet-stream'});
  fs.createReadStream(p).pipe(res);
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const port = server.address().port;
const candidates = [process.env.CHROME,
  path.resolve(root,'.browsers/chrome-headless-shell'),
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  '/usr/bin/chromium','/usr/bin/chromium-browser','/usr/bin/google-chrome',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].filter(Boolean);
const chrome = candidates.find(c=>fs.existsSync(c));
if (!chrome) { console.error('Chrome/Edge not found. Set CHROME env var to chrome.exe path.'); process.exit(1); }
const browser = await puppeteer.launch({executablePath: chrome, headless: 'shell',
  args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']});
const page = await browser.newPage();
await page.setViewport({width:W,height:H});
page.on('pageerror', e=>console.error('PAGE ERROR', e.message));
await page.goto(`http://127.0.0.1:${port}/scenes/scene.html?w=${W}`, {waitUntil:'load'});
await page.waitForFunction('window.ready===true');
await page.evaluate(s=>window.loadScript(s), script);
const frames = Math.round(script.duration * FPS);
const ff = spawn('ffmpeg',['-y','-f','image2pipe','-framerate',String(FPS),'-i','-',
  ...(audioPath?['-i',audioPath]:[]),
  '-vf',`scale=1080:1920:flags=lanczos`,'-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','veryfast',
  ...(audioPath?['-c:a','aac','-b:a','160k','-shortest']:[]), outPath], {stdio:['pipe','inherit','inherit']});
const t0 = Date.now();
for (let f=0; f<frames; f++){
  const data = await page.evaluate(t=>{ window.renderFrame(t);
    return document.getElementById('cv').toDataURL('image/jpeg',0.88).split(',')[1]; }, f/FPS);
  if (!ff.stdin.write(Buffer.from(data,'base64'))) await new Promise(r=>ff.stdin.once('drain',r));
  if (f%48===0) console.log(`frame ${f}/${frames} ${((Date.now()-t0)/1000).toFixed(0)}s`);
}
ff.stdin.end();
await new Promise(r=>ff.on('close',r));
await browser.close(); server.close();
console.log('done', outPath, frames, 'frames');
