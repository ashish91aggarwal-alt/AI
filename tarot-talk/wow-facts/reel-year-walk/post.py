"""Bloom, one filmic curve, light grain. usage: post.py out.png a.exr ... (contact sheet) | imported by film.py"""
import cv2, numpy as np, sys, OpenEXR
def load(fn):
    c = OpenEXR.File(fn, separate_channels=True).channels(); f = lambda e: next(v.pixels for k, v in c.items() if k == e or k.endswith('.' + e))
    return np.dstack([f('B'), f('G'), f('R')]).astype(np.float32)
def finish(fn, idx=0, ex=1.0):
    im = load(fn); h, w = im.shape[:2]; k = w / 1080
    im = np.minimum(np.nan_to_num(im), 30); q = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); hot = np.maximum(q - .25, 0)
    b = sum(a * cv2.GaussianBlur(hot, (0, 0), s * k / 4 + .3) for a, s in ((.16, 7), (.09, 28), (.055, 110))); im = (im + cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)) * ex
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); im *= (1 - .5 * (((x - w / 2) / w) ** 2 + ((y - h / 2) / h) ** 2))[..., None]
    z = im * 1.25; z = z * (2.51 * z + .03) / (z * (2.43 * z + .59) + .14); z = np.clip(z, 0, 1) ** (1 / 2.2)
    g = np.random.default_rng(idx).normal(0, .0075, (h, w)).astype(np.float32); return (np.clip(z + g[..., None], 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    fs = [finish(f) for f in sys.argv[2:]]; cv2.imwrite(sys.argv[1], np.hstack(fs))
