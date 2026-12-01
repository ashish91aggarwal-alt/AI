// Two looks for Krishna (owner picks one). node cast/krishna_options.js -> cast/krishna_A.png, krishna_B.png, krishna_options.png
const fs = require('fs'), path = require('path');
const K = require('./krishna');

function stars(n, seed, y1 = 1300) {
  let o = '', r = seed;
  const R = () => (r = (r * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < n; i++) { const x = R() * 1080, y = R() * y1, s = 0.8 + R() * 2.2; o += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${s.toFixed(1)}" fill="#fff" opacity="${(0.35 + R() * 0.6).toFixed(2)}"/>`; }
  return o;
}

// Look A: pure black silhouette, gold rim from the moon behind, on a hilltop; silkscreen sky bands
function lookA() {
  const f = K.figure({ x: 520, y: 1440, s: 0.95 });
  const body = f.order.map(k => `<path d="${f.L[k]}"/>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0d2a"/><stop offset="0.55" stop-color="#1d2160"/><stop offset="1" stop-color="#3a2a6e"/></linearGradient>
    <radialGradient id="moonglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffe9b0" stop-opacity="0.55"/><stop offset="1" stop-color="#ffe9b0" stop-opacity="0"/></radialGradient>
    <filter id="rim" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
    <clipPath id="crescent"><circle cx="470" cy="700" r="300"/></clipPath>
  </defs>
  <rect width="1080" height="1920" fill="url(#sky)"/>
  ${[0, 1, 2, 3].map(i => `<rect y="${360 + i * 230}" width="1080" height="230" fill="#ffffff" opacity="${0.025 + i * 0.012}"/>`).join('')}
  ${stars(140, 7)}
  <circle cx="470" cy="700" r="560" fill="url(#moonglow)"/>
  ${[360, 420, 490].map((r, i) => `<circle cx="470" cy="700" r="${r}" fill="none" stroke="#ffd98a" stroke-width="3" opacity="${0.22 - i * 0.05}"/>`).join('')}
  <g clip-path="url(#crescent)"><circle cx="470" cy="700" r="300" fill="#fff1c9"/><circle cx="560" cy="660" r="292" fill="#1b1f58"/></g>
  <path d="M-40 1460 C 200 1380, 420 1400, 560 1420 S 900 1470, 1120 1440 L 1120 1920 L -40 1920 Z" fill="#0a0a1c"/>
  <path d="M-40 1600 C 260 1560, 700 1600, 1120 1560 L 1120 1920 L -40 1920 Z" fill="#05050f"/>
  <g fill="#ffcf6a" filter="url(#rim)" transform="translate(-7 -6)">${body}</g>
  <g fill="#ffcf6a" opacity="0.5" filter="url(#soft)" transform="translate(-10 -10)">${body}</g>
  <g fill="#06060f">${body}</g>
  <ellipse cx="${f.eye[0]}" cy="${f.eye[1]}" rx="${11 * f.s}" ry="${17 * f.s}" fill="none" stroke="#ffcf6a" stroke-width="2.5" opacity="0.9" transform="rotate(-10 ${f.eye[0]} ${f.eye[1]})"/>
  <text x="540" y="1760" font-family="Anton, Impact, sans-serif" font-size="64" fill="#ffd36e" text-anchor="middle" stroke="#000" stroke-width="3" paint-order="stroke">LOOK A · GOLD-RIM SILHOUETTE</text>
</svg>`;
}

// Look B: close, waist-up silhouette filling a full golden moon disc (poster / cover look), gold rim, drifting embers
function lookB() {
  const f = K.figure({ x: 470, y: 2700, s: 2.05 });
  const body = f.order.map(k => `<path d="${f.L[k]}"/>`).join('');
  const [mx, my] = f.T([40, -800]);
  let embers = '', r = 11; const R = () => (r = (r * 9301 + 49297) % 233280) / 233280;
  for (let i = 0; i < 40; i++) embers += `<circle cx="${(R() * 1080).toFixed(0)}" cy="${(300 + R() * 1400).toFixed(0)}" r="${(1.5 + R() * 3).toFixed(1)}" fill="#ffc25a" opacity="${(0.3 + R() * 0.6).toFixed(2)}"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <defs>
    <radialGradient id="bg" cx="0.5" cy="0.4" r="0.8"><stop offset="0" stop-color="#3b2a6e"/><stop offset="0.55" stop-color="#161648"/><stop offset="1" stop-color="#06061a"/></radialGradient>
    <radialGradient id="moon" cx="0.45" cy="0.4" r="0.6"><stop offset="0" stop-color="#fff7de"/><stop offset="0.7" stop-color="#ffe2a0"/><stop offset="1" stop-color="#f5bd5a"/></radialGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.6"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
    <filter id="rim" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>
  </defs>
  <rect width="1080" height="1920" fill="url(#bg)"/>
  ${stars(90, 5, 1900)}
  <circle cx="${mx}" cy="${my}" r="720" fill="url(#glow)"/>
  ${[470, 540, 620].map((rr, i) => `<circle cx="${mx}" cy="${my}" r="${rr}" fill="none" stroke="#ffd98a" stroke-width="3" opacity="${0.3 - i * 0.08}"/>`).join('')}
  <circle cx="${mx}" cy="${my}" r="410" fill="url(#moon)"/>
  <circle cx="${mx + 90}" cy="${my - 60}" r="46" fill="#e9c47c" opacity="0.35"/><circle cx="${mx - 140}" cy="${my + 120}" r="70" fill="#e9c47c" opacity="0.25"/>
  ${embers}
  <g fill="#ffcf6a" filter="url(#rim)" transform="translate(-8 -7)">${body}</g>
  <g fill="#ffcf6a" opacity="0.45" filter="url(#soft)" transform="translate(-12 -12)">${body}</g>
  <g fill="#06060f">${body}</g>
  <ellipse cx="${f.eye[0]}" cy="${f.eye[1]}" rx="${11 * f.s}" ry="${17 * f.s}" fill="none" stroke="#ffcf6a" stroke-width="3" opacity="0.9" transform="rotate(-10 ${f.eye[0]} ${f.eye[1]})"/>
  <text x="540" y="1440" font-family="Anton, Impact, sans-serif" font-size="60" fill="#ffd36e" text-anchor="middle" stroke="#000" stroke-width="4" paint-order="stroke">LOOK B · CLOSE, IN THE MOON</text>
</svg>`;
}

async function main() {
  const { chromium } = require('/opt/npm-tools/node_modules/playwright');
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const out = path.join(__dirname);
  for (const [n, s] of [['A', lookA()], ['B', lookB()]]) {
    fs.writeFileSync(path.join(out, `krishna_${n}.svg`), s);
    await p.setContent(`<html><body style="margin:0">${s}</body></html>`);
    await p.screenshot({ path: path.join(out, `krishna_${n}.png`) });
  }
  await b.close();
}
if (require.main === module) main();
module.exports = { lookA, lookB };
