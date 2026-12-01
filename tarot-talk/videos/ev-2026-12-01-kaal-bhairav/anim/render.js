// Frame renderer. node anim/render.js <scene module> <outdir> <seconds> [fps]
// env: T0 = start time, DRAFT=1 renders at half resolution (540x960) for fast review passes,
//      WORKERS = number of parallel browser pages (default 2, one per CPU core).
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const [mod, out, secs, fps = 24] = process.argv.slice(2);
const S = require(require('path').resolve(mod));
require('fs').mkdirSync(out, { recursive: true });
const draft = !!+process.env.DRAFT, W = draft ? 540 : 1080, H = draft ? 960 : 1920, T0 = +(process.env.T0 || 0), NW = +(process.env.WORKERS || 2);
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const N = Math.round(secs * fps);
  const work = async (w) => {
    const pg = await b.newPage(); await pg.setViewportSize({ width: W, height: H });
    for (let i = w; i < N; i += NW) {
      let svg = S.frame(T0 + i / fps);
      if (draft) svg = svg.replace('width="1080" height="1920"', 'width="540" height="960"');
      await pg.setContent(`<html><body style="margin:0;background:#000">${svg}</body></html>`);
      await pg.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 94 });
    }
  };
  await Promise.all(Array.from({ length: NW }, (_, w) => work(w)));
  await b.close(); console.log('frames', N);
})();
