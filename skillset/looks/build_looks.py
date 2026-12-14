"""Fit film-look presets from a reference reel that shows ONE static shot re-graded many times.

For each look frame vs the untouched base frame (same pixels):
  1. grade  = per-channel tone curves (paired pixels) + saturation match, baked to a 25^3 .cube LUT
  2. light  = what the LUT can't explain: a smooth per-channel gain map (where light/shadow
              moved), fitted as a low-order 2D polynomial so it works on any 9:16 frame.
Masks out the reference's overlays (title card, CINEMA text).
Usage: python3 -I build_looks.py <frames_dir> <looks.json> <out_dir>
"""
import json, sys, numpy as np
from PIL import Image, ImageFilter

W, H = 180, 320
def load(p, blur=2):
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, np.float64) / 255.0

def mask():
    m = np.ones((H, W), bool)
    m[: int(0.40 * H)] = False             # title card + film still + IG handle
    m[int(0.66 * H): int(0.80 * H)] = False  # CINEMA caption
    m[:int(0.55*H), int(0.40*W):int(0.62*W)] = False  # tiny thumbnail over head
    return m

def feats(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    one = np.ones_like(r)
    return np.stack([one, r, g, b, r*r, g*g, b*b, r*g, r*b, g*b], -1)

def xy_feats(h, w):
    y, x = np.mgrid[0:h, 0:w]
    x = x / (w - 1) * 2 - 1; y = y / (h - 1) * 2 - 1
    return np.stack([np.ones_like(x), x, y, x*x, y*y], -1)

NB = 32
def fit_curves(x, y):
    """per channel: monotone tone curve from paired pixels (median output per input level).
    (Tried quantile/histogram matching: closer numbers on the reference but it shifts hues on
    saturated footage, e.g. skin and red clothes, so it was dropped.)"""
    knots = np.linspace(0, 1, NB + 1); curves = []
    for ch in range(3):
        xi, yi = x[:, ch], y[:, ch]
        vals = np.full(NB + 1, np.nan)
        for k in range(NB + 1):
            sel = np.abs(xi - knots[k]) < 1.0 / NB
            if sel.sum() > 15: vals[k] = np.median(yi[sel])
        ok = ~np.isnan(vals); kk = knots[ok]; vv = vals[ok]
        n = min(3, len(vv) - 1)
        lo_s = np.clip((vv[n] - vv[0]) / max(1e-3, kk[n] - kk[0]), 0.3, 1.5)
        hi_s = np.clip((vv[-1] - vv[-1 - n]) / max(1e-3, kk[-1] - kk[-1 - n]), 0.3, 1.5)
        full = np.interp(knots, kk, vv)
        lo = knots < kk[0]; hi = knots > kk[-1]
        full[lo] = vv[0] - (kk[0] - knots[lo]) * lo_s
        full[hi] = vv[-1] + (knots[hi] - kk[-1]) * hi_s
        full = np.convolve(np.pad(full, 2, mode='edge'), np.ones(5) / 5, 'valid')
        curves.append(np.maximum.accumulate(np.clip(full, 0, 1)))
    return knots, np.array(curves)

def apply_curves(c, knots, curves):
    return np.stack([np.interp(c[..., i], knots, curves[i]) for i in range(3)], -1)

LW = np.array([0.2126, 0.7152, 0.0722])
def fit_matrix(c, y):
    """saturation matrix so the look's colour spread (chroma) matches the reference"""
    ch = lambda v: v - (v @ LW)[:, None]
    s = float(np.clip(ch(y).std() / max(1e-4, ch(c).std()), 0.7, 1.4))
    M3 = s * np.eye(3) + (1 - s) * np.outer(np.ones(3), LW).T
    return np.vstack([M3, np.zeros((1, 3))])

def model(c, knots, curves, M):
    cc = apply_curves(c, knots, curves)
    sh = cc.shape
    flat = cc.reshape(-1, 3)
    return np.clip(np.concatenate([flat, np.ones((len(flat), 1))], 1) @ M, 0, 1).reshape(sh)

def write_cube(path, coef, n=25, title='look'):
    g = np.linspace(0, 1, n)
    b, gg, r = np.meshgrid(g, g, g, indexing='ij')  # r fastest
    c = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = model(c, *coef)
    with open(path, 'w') as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {n}\n')
        for v in out: f.write(f'{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n')

def main(frames, spec, outdir):
    looks = json.load(open(spec))
    base = load(f"{frames}/{looks['base']}")
    m = mask()
    X = feats(base[m]); P = xy_feats(H, W)
    report = {}
    for L in looks['looks']:
        tgt = load(f"{frames}/{L['frame']}")
        Y = tgt[m]
        Xb = base[m]
        knots, curves = fit_curves(Xb, Y)
        M = fit_matrix(apply_curves(Xb, knots, curves), Y)
        coef = (knots, curves, M)
        graded = np.clip(model(base, *coef), 1e-3, 1)
        write_cube(f"{outdir}/{L['id']}.cube", coef, title=L['name'])
        # light map: per-channel gain tgt/graded, smooth, fitted by 2D poly on masked area
        gain = np.clip((tgt + 0.02) / (graded + 0.02), 0.25, 3.0)
        gm = np.zeros((H, W, 3))
        for ch in range(3):
            A = P[m]; t = np.log(gain[..., ch][m])
            k = np.linalg.solve(A.T @ A + 0.05 * len(t) * np.diag([0, 1, 1, 1, 1]), A.T @ t)
            gm[..., ch] = np.exp(P @ k)
        gm = np.clip(gm, 0.6, 1.5)
        Image.fromarray(np.uint8(np.clip(gm / 2.0, 0, 1) * 255)).resize((540, 960), Image.BICUBIC)\
            .filter(ImageFilter.GaussianBlur(20)).save(f"{outdir}/{L['id']}_light.png")
        pred = np.clip(graded * gm, 0, 1)
        e_grade = float(np.abs(graded - tgt)[m].mean() * 255)
        e_full = float(np.abs(pred - tgt)[m].mean() * 255)
        e_none = float(np.abs(base - tgt)[m].mean() * 255)
        report[L['id']] = dict(err_untouched=round(e_none, 1), err_lut=round(e_grade, 1), err_lut_plus_light=round(e_full, 1))
        print(L['id'], report[L['id']])
    json.dump(report, open(f"{outdir}/fit_report.json", 'w'), indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:4])
