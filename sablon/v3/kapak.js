const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const dir = process.argv[2], data = JSON.parse(fs.readFileSync(path.join(dir, 'data.json')));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(dir, 'scene.html')); await p.evaluate(d => window.setup(d), data);
  await p.evaluate(() => {
    const t = 2.0; const S = D.scenes[0];
    background(t, {x: 0, y: 0});
    g.save(); g.translate(0, -60); ART[S.art](t, t, S); g.restore();
    const lines = [['AĞAÇ MI', '#64d991'], ['YILDIZ MI?', '#ffe27a']];
    lines.forEach(([s, c], i) => { g.save(); g.font = '900 150px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.lineWidth = 18; g.lineJoin = 'round'; g.strokeStyle = 'rgba(8,6,20,.95)'; g.strokeText(s, 540, 560 + i * 170);
      g.shadowColor = c; g.shadowBlur = 40; g.fillStyle = c; g.fillText(s, 540, 560 + i * 170); g.restore(); });
    pill('Hangisi daha çok?', 540, 920, 64, AMBER, '#14111f', 1, 1);
  });
  await p.screenshot({ path: path.join(dir, 'kapak.png') }); await b.close();
})();
