// Soft chibi style test: Ram in Janaka's court, pranam, slow push-in. LOOK=A|B picks the character finish.
const R = require('./chibi_ram'), CT = require('./court');
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const seg = (t, a, b) => ease((t - a) / (b - a));
const DUR = 6.5, LOOK = process.env.LOOK || 'A';
// soften the court: warm brown thin lines instead of black ink
const noCrowd = svg => svg.replace(/<path d="M[^"]*" fill="#(7a3b2a|8a6a3a|5e4a6a|7d5230)"\/><circle[^>]*fill="#(7a3b2a|8a6a3a|5e4a6a|7d5230)"\/><path[^>]*fill="#(7a3b2a|8a6a3a|5e4a6a|7d5230)"\/>/g, '');
const softBg = svg => noCrowd(svg).replace(/stroke="#150c10" stroke-width="([\d.]+)"/g, (_, w) => `stroke="#9a6438" stroke-width="${(w * 0.55).toFixed(1)}"`);
function cam(t) { const k = seg(t, 0, DUR); return { z: 0.95 + 0.35 * k, cx: 540, cy: 1000 - 120 * k }; }
function layer(svg, c, p, filt = '') {
  const z = 1 + (c.z - 1) * p, cx = 540 + (c.cx - 540) * p, cy = 960 + (c.cy - 960) * p;
  return `<g transform="translate(540 960) scale(${z.toFixed(4)}) translate(${(-cx).toFixed(2)} ${(-cy).toFixed(2)})"${filt ? ` filter="url(#${filt})"` : ''}>${svg}</g>`;
}
function frame(t) {
  const c = cam(t);
  const blink = Math.max(0, 1 - Math.abs(t - 1.05) / 0.08);
  const closed = seg(t, 2.9, 3.2) * (1 - seg(t, 4.5, 4.7));
  const p = { breath: Math.sin(t * 2 * Math.PI / 3.6), sway: 0.6 * Math.sin(t * 2 * Math.PI / 5.2 + 1), pranam: seg(t, 1.5, 2.9), bow: seg(t, 2.8, 3.6) * (1 - seg(t, 4.6, 5.4)), eye: closed > 0.5 ? 0 : 1 - blink };
  const shadow = `<ellipse cx="540" cy="1484" rx="150" ry="24" fill="url(#shadow)"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${CT.defs}${R.defs}
<rect width="1080" height="1920" fill="#2a1408"/>
${layer(softBg(CT.back(t)), c, 0.7, 'dofF')}
${layer(softBg(CT.mid(t)), c, 0.85, 'dof')}
${layer(shadow + R.build(p, LOOK), c, 1.0)}
<g opacity=".45">${layer(CT.light(t), c, 0.95)}</g>
${layer(softBg(CT.front(t)), c, 1.3, 'dofF')}
<rect width="1080" height="1920" fill="url(#vig)" opacity=".7"/>
</svg>`;
}
module.exports = { frame, DUR };
