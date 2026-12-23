// Style test shot (6.5 s): Ram stands in Janaka's court and offers pranam; slow push-in, 2.5D parallax, morning light.
const R = require('./ram'), CT = require('./court');
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const seg = (t, a, b) => ease((t - a) / (b - a));
const DUR = 6.5;
function cam(t) { const k = seg(t, 0, DUR); return { z: 0.9 + 0.42 * k, cx: 540, cy: 1060 - 230 * k }; }
function layer(svg, c, p, filt = '') {
  const z = 1 + (c.z - 1) * p, cx = 540 + (c.cx - 540) * p, cy = 960 + (c.cy - 960) * p;
  return `<g transform="translate(540 960) scale(${z.toFixed(4)}) translate(${(-cx).toFixed(2)} ${(-cy).toFixed(2)})"${filt ? ` filter="url(#${filt})"` : ''}>${svg}</g>`;
}
function frame(t) {
  const c = cam(t);
  const blink = Math.max(0, 1 - Math.abs(t - 1.05) / 0.08);
  const eyeDown = seg(t, 2.9, 3.4) * (1 - seg(t, 4.5, 4.8));
  const eye = eyeDown > 0.95 ? 0 : Math.min(1 - blink, 1 - 0.8 * eyeDown);
  const p = { breath: Math.sin(t * 2 * Math.PI / 3.6), sway: 0.6 * Math.sin(t * 2 * Math.PI / 5.2 + 1), pranam: seg(t, 1.5, 3.2), bow: seg(t, 2.8, 3.7) * (1 - seg(t, 4.6, 5.5)), eye };
  const shadow = `<ellipse cx="545" cy="1716" rx="160" ry="30" fill="url(#shadow)"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${CT.defs}
<rect width="1080" height="1920" fill="#2a1408"/>
${layer(CT.back(t), c, 0.7, 'dof')}
${layer(CT.mid(t), c, 0.85)}
${layer(shadow + R.build(p), c, 1.0)}
${layer(CT.light(t), c, 0.95)}
${layer(CT.front(t), c, 1.3, 'dofF')}
<rect width="1080" height="1920" fill="url(#vig)"/>
<rect width="1080" height="1920" filter="url(#grain)" opacity=".6"/>
</svg>`;
}
module.exports = { frame, DUR };
