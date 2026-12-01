// Frame renderer for this reel. node anim/render.js <outdir> [fps] ; env T0, T1 (time range), DRAFT=1, WORKERS
// or stills: node anim/render.js --stills out/s 0.5 3 8 ...
// Pages load a file:// base page once, so the Krishna PNGs stay cached between frames.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const path = require('path'), fs = require('fs');
const S = require('./film');
const base = 'file://' + path.resolve(__dirname, 'base.html');
fs.writeFileSync(path.resolve(__dirname, 'base.html'), '<html><body style="margin:0;background:#000"><div id="r"></div></body></html>');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--allow-file-access-from-files'] });
  const draft = !!+process.env.DRAFT, Wd = draft ? 540 : 1080, Hd = draft ? 960 : 1920;
  const page = async () => { const p = await b.newPage(); await p.setViewportSize({ width: Wd, height: Hd }); await p.goto(base); return p; };
  const put = async (p, t) => { let svg = S.frame(t); if (draft) svg = svg.replace('width="1080" height="1920"', 'width="540" height="960"');
    await p.evaluate(h => { document.getElementById('r').innerHTML = h; return Promise.all([...document.images].map(i => i.decode ? i.decode().catch(() => 0) : 0)); }, svg);
    await p.evaluate(() => Promise.all([...document.querySelectorAll('image')].map(() => 0))); };
  if (process.argv[2] === '--stills') {
    const [, , , out, ...ts] = process.argv; const p = await page();
    for (const t of ts) { await put(p, +t); await p.waitForTimeout(60); await p.screenshot({ path: `${out}_${t}.jpg`, type: 'jpeg', quality: 90 }); }
    await b.close(); console.log('stills ok'); return;
  }
  const out = process.argv[2], fps = +(process.argv[3] || 24); fs.mkdirSync(out, { recursive: true });
  const T0 = +(process.env.T0 || 0), T1 = +(process.env.T1 || S.DUR), NW = +(process.env.WORKERS || 2);
  const i0 = Math.round(T0 * fps), i1 = Math.round(T1 * fps);
  await Promise.all(Array.from({ length: NW }, async (_, w) => { const p = await page(); await put(p, T0); await p.waitForTimeout(300);
    for (let i = i0 + w; i < i1; i += NW) { await put(p, i / fps); await p.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 93 }); } }));
  await b.close(); console.log('frames', i1 - i0);
})();
