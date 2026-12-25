"""Film finish: deep toe, soft shoulder, warm light and cool shade, red glow round the lights, grain. usage: cpost.py out.png a.exr .."""
import sys, cv2, numpy as np; sys.path.insert(0,'/tmp/yr'); import post
def finish(fn, idx=0, ex=1.0, grain=.011):
    im = post.load(fn); h, w = im.shape[:2]; k = w / 1080; im = np.minimum(np.nan_to_num(im), 24) * ex
    q = cv2.resize(im, (w // 4, h // 4), interpolation=3); hot = np.maximum(q - .55, 0); B = lambda s: cv2.resize(cv2.GaussianBlur(hot, (0, 0), s * k / 4 + .3), (w, h))
    im = im + B(5) * .10 + B(26) * np.float32([.02, .05, .11]) + B(120) * np.float32([.015, .025, .035])
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); im *= (1 - .85 * (((x - w / 2) / w) ** 2 + ((y - h * .47) / h) ** 2))[..., None]
    l = im @ np.float32([.07, .71, .22]); z = l * 1.5; t = z ** 1.18 * 1.02; t = t * (2.51 * t + .03) / (t * (2.43 * t + .59) + .14); g = np.clip(t, 0, 1) ** (1 / 2.2)
    ratio = im / np.maximum(l, 1e-4)[..., None]; sat = (1.04 - .30 * np.clip((g - .75) / .25, 0, 1))[..., None]; ratio = 1 + (ratio - 1) * sat; c = np.clip(t[..., None] * ratio, 0, 1.6); c = np.where(c > .8, .8 + .2 * np.tanh((c - .8) / .2), c) ** (1 / 2.2)
    sh = np.clip(1 - g / .38, 0, 1)[..., None]; c = c + sh * np.float32([.016, .006, -.004]) * (1 - sh * .5)
    n = np.random.default_rng(idx).normal(0, 1, (h, w)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .55 * max(k, .6)) * 1.8; c = c + (n * grain * (1.25 - g))[..., None]
    return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__': cv2.imwrite(sys.argv[1], np.hstack([finish(f) for f in sys.argv[2:]]))
