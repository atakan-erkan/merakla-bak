// node render.js preview  → kareler (png)   |   node render.js → frames.mp4
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
(async () => {
  const dir = __dirname, data = JSON.parse(fs.readFileSync(path.join(dir, 'data.json')));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.join(dir, 'scene.html')); await p.evaluate(d => window.setup(d), data);
  if (process.argv[2] === 'preview') {
    const ts = process.argv.slice(3).map(Number);
    for (const t of ts) { await p.evaluate(t => render(t), t); await p.screenshot({ path: path.join(dir, `pv_${t}.png`) }); }
    await b.close(); return;
  }
  const fps = 30, n = Math.round(data.total * fps);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', path.join(dir, 'frames.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => render(t), i / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 100 === 0) console.log(i, '/', n);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('ok', n);
})();
