# Post for the p5.brush plates: light bloom from the warm lights, S-curve contrast, saturation, vignette, 1080x1920 with sharpening.
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(np.float32) / 255
# bloom: only warm, bright pixels glow
lum = a @ [.3, .59, .11]; warm = np.clip((a[..., 0] - a[..., 2]) * 2, 0, 1)
mask = (np.clip((lum - .55) / .35, 0, 1) * warm)[..., None] * a
gl = Image.fromarray((mask * 255).astype(np.uint8))
s = im.width / 1080
b1 = np.asarray(gl.filter(ImageFilter.GaussianBlur(14 * s))).astype(np.float32) / 255
b2 = np.asarray(gl.filter(ImageFilter.GaussianBlur(60 * s))).astype(np.float32) / 255
a = 1 - (1 - a) * (1 - b1 * .9) * (1 - b2 * .7)
# contrast S-curve around mid-grey, deeper blacks
a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * .55 + a * .45; a = np.clip((a - .03) / .97, 0, 1)
# saturation
g = (a @ [.3, .59, .11])[..., None]; a = np.clip(g + (a - g) * 1.25, 0, 1)
# vignette
h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)); a *= (1 - .35 * np.clip(r - .55, 0, 1))[..., None]
out = Image.fromarray((a * 255).astype(np.uint8)).resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
out.save(dst, quality=95)
