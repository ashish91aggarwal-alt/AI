// Renders the 9 "2027 Love Meter" slides (Cosmic Purple theme, matches the 2027 Struggle cards).
// node render_love.js <outdir>   (scores come from love_scores.json, made by love_scores.py)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const out = process.argv[2] || 'out'; fs.mkdirSync(out, { recursive: true });
const S = JSON.parse(fs.readFileSync(path.join(__dirname, 'love_scores.json')));
const F = f => 'file://' + path.join(__dirname, 'fonts', f);
const BORN = { 1: '1, 10, 19, 28', 2: '2, 11, 20, 29', 3: '3, 12, 21, 30', 4: '4, 13, 22, 31', 5: '5, 14, 23', 6: '6, 15, 24', 7: '7, 16, 25', 8: '8, 17, 26', 9: '9, 18, 27' };
const COL = { 'Very High': ['#c8e6a9', '#173f10'], 'High': ['#ddefc7', '#1f4a17'], 'Medium': ['#fbe6a8', '#4a3505'], 'Low': ['#f7c9c9', '#7c1515'], 'Very Low': ['#f0a8a8', '#6a0b0b'] };
const ticks = Array.from({ length: 48 }, (_, i) => `<div class="tk" style="transform:rotate(${i * 7.5}deg)"></div>`).join('');
const dots = Array.from({ length: 24 }, (_, i) => `<div class="dt" style="transform:rotate(${i * 15}deg)"></div>`).join('');
const html = m => `<!DOCTYPE html><html><head><style>
@font-face{font-family:P;font-weight:600;src:url(${F('poppins-latin-600-normal.woff2')})}
@font-face{font-family:P;font-weight:700;src:url(${F('poppins-latin-700-normal.woff2')})}
@font-face{font-family:P;font-weight:800;src:url(${F('poppins-latin-800-normal.woff2')})}
@font-face{font-family:C;font-weight:700;src:url(${F('cinzel-latin-700-normal.woff2')})}
*{margin:0;box-sizing:border-box}body{width:1600px;height:2000px;font-family:P;background:radial-gradient(ellipse at 40% 12%,#583698 0%,#3a2170 45%,#26134a 100%);position:relative;overflow:hidden}
.f1{position:absolute;inset:22px;border:9px solid #e2b65c}.f2{position:absolute;inset:56px;border:2px solid #9f86d6}
.cn{position:absolute;width:56px;height:56px;border-radius:50%;background:#e2b65c;display:flex;align-items:center;justify-content:center}.cn:after{content:'';width:26px;height:26px;border-radius:50%;background:#2d1757}.cn i{position:absolute;width:10px;height:10px;border-radius:50%;background:#fff;z-index:2}
.title{position:absolute;top:70px;left:300px;font-family:C;font-weight:700;font-size:150px;color:#ffe0a0;letter-spacing:2px;line-height:1}
.born{position:absolute;top:232px;left:368px;width:552px;height:82px;border-radius:41px;background:#fbf7ff;border:4px solid #e2b65c;font-weight:700;font-size:44px;display:flex;align-items:center;justify-content:center;color:#120a22}
.coin{position:absolute;top:68px;left:1046px;width:254px;height:254px;border-radius:50%;background:#e2b65c;border:3px solid #8e6a22}
.tk{position:absolute;left:125px;top:6px;width:2px;height:16px;background:#8e6a22;transform-origin:1px 121px}
.inn{position:absolute;inset:30px;border-radius:50%;background:#2a1650;border:7px solid #b79cf2;display:flex;align-items:center;justify-content:center;font-family:C;font-weight:700;font-size:128px;color:#ffe0a0}
.dt{position:absolute;left:90px;top:10px;width:9px;height:9px;border-radius:50%;background:#fff;transform-origin:4.5px 84px}
table{position:absolute;top:344px;left:94px;width:1412px;border-collapse:separate;border-spacing:0;border:7px solid #e2b65c;border-radius:22px;overflow:hidden}
th{background:#4a2a8a;color:#ffe0a0;font-weight:800;height:200px;border-bottom:3px solid #b79cf2}th.a{width:476px;font-size:66px;line-height:1.1;border-right:3px solid #b79cf2}th.b{font-size:78px}
td{height:141px;line-height:1;padding:0;text-align:center;border-top:3px solid #b79cf2}tr:nth-child(1) td{border-top:none}
td.a{background:#fffdf6;font-weight:800;font-size:100px;color:#17110c;border-right:3px solid #b79cf2;letter-spacing:2px}td.b{font-weight:700;font-size:76px}
.foot{position:absolute;bottom:100px;width:100%;text-align:center;font-weight:700;font-size:44px;color:#ffe0a0}
</style></head><body><div class="f1"></div><div class="f2"></div>
${[[0, 0], [1, 0], [0, 1], [1, 1]].map(([x, y]) => `<div class="cn" style="${x ? 'right' : 'left'}:2px;${y ? 'bottom' : 'top'}:2px"><i></i></div>`).join('')}
<div class="title">MULANK</div><div class="born">Born on ${BORN[m]}</div>
<div class="coin">${ticks}<div class="inn">${dots.replace(/class="dt"/g, 'class="dt"')}<span style="position:relative;top:4px">${m}</span></div></div>
<table><tr><th class="a">Mulank +<br>Bhagyank</th><th class="b">2027 Love Meter</th></tr>
${Object.entries(S[m]).map(([b, [s, band]]) => `<tr><td class="a">${m} + ${b}</td><td class="b" style="background:${COL[band][0]};color:${COL[band][1]}">${band} · ${s}/10</td></tr>`).join('')}
</table><div class="foot">Prepare early @ ₹499/-&nbsp; · &nbsp;WhatsApp +91 70429 07118</div></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 2000 }, deviceScaleFactor: 1.35 });
  for (let m = 1; m <= 9; m++) {
    const f = path.join(__dirname, `_tmp_${m}.html`); fs.writeFileSync(f, html(m));
    await p.goto('file://' + f); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(out, `love_meter_mulank_${m}.png`) }); fs.unlinkSync(f);
  }
  await b.close();
})();
