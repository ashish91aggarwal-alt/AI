// node render.js film.js outdir [fps] [stills t1,t2,...]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const [mod, out, fpsA, stills] = process.argv.slice(2);
const S = require(path.resolve(mod)); const fps = +(fpsA || 24);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch(); const W = 2;
  const ts = stills ? stills.split(',').map(Number) : Array.from({ length: Math.round(S.DUR * fps) }, (_, i) => i / fps);
  const jobs = ts.map((t, i) => [t, i]);
  await Promise.all(Array.from({ length: W }, async () => {
    const pg = await b.newPage(); await pg.setViewportSize({ width: 1080, height: 1920 });
    while (jobs.length) { const [t, i] = jobs.shift();
      await pg.setContent(`<html><body style="margin:0;background:#000">${S.frame(t)}</body></html>`);
      await pg.screenshot({ path: stills ? `${out}/s_${t}.png` : `${out}/f${String(i).padStart(4, '0')}.jpg`, type: stills ? 'png' : 'jpeg', ...(stills ? {} : { quality: 92 }) }); }
  }));
  await b.close(); console.log('rendered', ts.length);
})();
