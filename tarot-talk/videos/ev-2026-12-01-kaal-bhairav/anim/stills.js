const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const [mod, out, ...ts] = process.argv.slice(2);
const S = require(require('path').resolve(mod));
(async () => { const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] }); const pg = await b.newPage(); await pg.setViewportSize({ width: 1080, height: 1920 });
  for (const t of ts) { await pg.setContent(`<html><body style="margin:0;background:#000">${S.frame(+t)}</body></html>`); await pg.screenshot({ path: `${out}_${t}.png` }); }
  await b.close(); console.log('ok'); })();
