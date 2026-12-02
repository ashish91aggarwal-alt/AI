const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const [page, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +(process.env.DSF || 1) });
  p.on('console', m => console.log('console:', m.text())); p.on('pageerror', e => console.log('err:', e.message));
  const t0 = Date.now();
  await p.goto('file://' + require('path').resolve(page));
  await p.waitForFunction(() => window.done === true, null, { timeout: 300000 });
  await p.waitForTimeout(500);
  await p.screenshot({ path: out });
  console.log('ms', Date.now() - t0);
  await b.close();
})();
