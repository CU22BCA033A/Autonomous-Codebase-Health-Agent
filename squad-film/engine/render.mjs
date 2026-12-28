// Renders build/plan.json frame by frame in headless Chromium. Every frame is a pure function of time.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { once } from 'node:events'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = (() => { try { return require('playwright'); } catch { return require('/opt/node22/lib/node_modules/playwright'); } })();
const root = path.resolve(import.meta.dirname, '..'), [mode, W, workers = 4] = process.argv.slice(2), w = +W, h = w * 9 / 16;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await once(srv, 'listening');
const plan = JSON.parse(fs.readFileSync(path.join(root, 'build/plan.json')));
async function open() {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); p.on('pageerror', e => { console.error(e); if (mode !== 'stills') process.exit(1); }); p.on('console', m => m.type() === 'error' && console.error(m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/engine/film.html?w=${w}`); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  return { b, shot: async t => Buffer.from(await p.evaluate(t => window.frame(t), t), 'base64') };
}
if (mode === 'stills') {
  const dir = path.join(root, 'out/stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const jobs = [], t0 = Date.now(), only = process.env.ONLY && new RegExp(process.env.ONLY); let bad = 0;   // ONLY="forest|fort" checks part of the film
  plan.scenes.forEach((s, i) => { for (const k of s.cut ? [s.cut * .4, s.cut * .8, s.cut + 1.5] : s.dur <= 1 ? [.6] : s.type === 'seq' ? [s.dur * .2, s.dur * .55] : s.type === 'shot' ? [s.person || s.scan ? s.dur * .72 : s.dur * .5, ...(s.scan ? [s.dur * .35] : [])] : s.type === 'skyline' || s.type === 'train' || s.type === 'blast' ? [s.dur * .3, s.dur * .85] : s.type === 'stadium' ? [1.2, s.dur - 1] : [s.dur * .65]) jobs.push([`${String(jobs.length).padStart(2, '0')}_${s.set ?? s.name ?? s.type}${s.light ? '_' + s.light : ''}.jpg`, s.start + k]); });
  if (process.env.AT) { jobs.length = 0; process.env.AT.split(',').forEach((x, i) => { jobs.push([`at${i}_${x}.jpg`, +x]); }); }   // AT="12.5,40" checks exact moments
  const todo = jobs.filter(j => !only || only.test(j[0])); let next = 0;
  await Promise.all(Array.from({ length: Math.min(+workers, 4) }, async () => { const { b, shot } = await open(); for (let j; (j = todo[next++]);) try { fs.writeFileSync(path.join(dir, j[0]), await shot(j[1])); } catch (e) { bad++; console.error('FAILED', j[0], String(e).slice(0, 160)); } await b.close(); }));
  console.log(`${todo.length - bad} stills, ${bad} failed, ${((Date.now() - t0) / 1000).toFixed(0)}s`); if (bad) process.exitCode = 1;
} else {
  const N = Math.round(plan.duration * plan.fps), t0 = Date.now(), size = 48, parts = Math.ceil(N / size), dir = path.join(root, 'build/parts_' + mode);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); let next = 0, done = 0;
  await Promise.all(Array.from({ length: +workers }, async () => {
    const { b, shot } = await open();
    for (let c; (c = next++) < parts;) {
      const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', plan.fps, '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'fast', '-crf', mode === 'final' ? '20' : '25', '-maxrate', mode === 'final' ? '16M' : '4M', '-bufsize', mode === 'final' ? '32M' : '8M', '-pix_fmt', 'yuv420p', path.join(dir, `${String(c).padStart(4, '0')}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let f = c * size; f < Math.min(N, (c + 1) * size); f++) { if (!ff.stdin.write(await shot(f / plan.fps))) await once(ff.stdin, 'drain'); done++; }
      ff.stdin.end(); const [code] = await once(ff, 'close'); if (code) throw new Error('ffmpeg failed');
      console.log(`${done}/${N} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await b.close();
  }));
  fs.writeFileSync(path.join(dir, 'list.txt'), Array.from({ length: parts }, (_, i) => `file '${String(i).padStart(4, '0')}.mp4'`).join('\n'));
  const cc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-i', path.join(dir, 'list.txt'), '-c', 'copy', path.join(root, `build/${mode}.mp4`)], { stdio: 'inherit' });
  const [code] = await once(cc, 'close'); if (code) process.exit(1);
}
srv.close();
