"""Names placed inside the scene: drawn flat, then put on a wall, in the sky or on a lantern with the same camera as the picture."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src = open('/tmp/hv/shot.py').read()
class V(tuple):
    def __new__(c, x): return tuple.__new__(c, x)
    def __sub__(s, o): return V(p - q for p, q in zip(s, o))
    def lerp(s, o, k): return V(p + (q - p) * k for p, q in zip(s, o))
    def normalized(s): n = math.sqrt(sum(p * p for p in s)); return V(p / n for p in s)
class P: x, y, z = 0.0, 41.2, 2.18
g = dict(math=math, pi=math.pi, Vector=V, HB=P)
exec(src[src.index('def sm(a, b, x)'):src.index('cd = bpy.data.cameras.new')].replace('HB = M4 @ Vector(HERO)', 'HB = HB'), g)
GOLD, BLUE, WHITE = (255, 205, 96), (150, 190, 255), (255, 250, 240)
def font(s, w=600): return ImageFont.truetype(f'/tmp/hv/fonts/poppins-latin-{w}-normal.ttf', s)
def card(l1, l2, c, s=96, gap=1.25, k2=.62):
    f1, f2 = font(s), font(int(s * k2), 500); w = int(max(f1.getlength(l1), f2.getlength(l2) if l2 else 0)) + 60; h = int(s * (1.45 + (gap * k2 * 1.35 if l2 else 0)))
    im = Image.new('RGBA', (w, h), (*c, 0)); d = ImageDraw.Draw(im); d.text((w / 2, 0), l1, font=f1, fill=(*c, 255), anchor='ma')
    if l2: d.text((w / 2, s * 1.32), l2, font=f2, fill=(*WHITE, 255), anchor='ma')
    a = np.asarray(im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return a
A = {'shani': card('SHANI KI MAHADASHA', '19 saal, mushkil waqt', BLUE), 'shukra': card('SHUKRA KI MAHADASHA', '20 saal, sukh ka waqt', GOLD),
     'g1': card('SHUKRA, yaani sukh', '3 saal 2 mahine', GOLD, k2=.85), 'b1': card('SHANI, yaani mushkil', '3 saal 2 mahine', BLUE, k2=.85), 'g2': card('SHUKRA KA DIYA', '3 saal 2 mahine', GOLD), 'b2': card('SHANI KA DIYA', '3 saal 2 mahine', BLUE)}
def cam(t, W, H):
    p, d, f = g['camera'](t); p, d = np.array(p), np.array(d); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); k = H / 2 / math.tan(math.radians(f) / 2)
    def pr(q): q = np.array(q) - p; z = q @ d; return (W / 2 + k * (q @ r) / z, H / 2 - k * (q @ u) / z, z)
    return pr
def put(im, a, quad, op):
    h, w = a.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(quad))
    sc = max(1.0, w / max(1, np.linalg.norm(np.subtract(quad[1], quad[0])))); a = cv2.GaussianBlur(a, (0, 0), .42 * sc) if sc > 1.3 else a
    b = cv2.warpPerspective(a, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR) * op
    sh = cv2.GaussianBlur(b[..., 3], (0, 0), im.shape[1] / 110); im *= (1 - .55 * np.clip(sh * 1.6, 0, 1))[..., None]
    halo = cv2.GaussianBlur(b, (0, 0), im.shape[1] / 90); return im * (1 - b[..., 3:]) + (b[..., :3] + .22 * halo[..., :3])[..., ::-1] * 255
def fade(t, a, b, k=.45): sm = g['sm']; return sm(a, a + k, t) * (1 - sm(b - k, b, t))
def plane(pr, y, cx, cz, w, a, back=False):
    h = w * a.shape[0] / a.shape[1]; return [pr((cx + sx * w / 2, y, cz + sz * h / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
def tag(pr, pos, a, H, m, lo, hi, side=1):   # lantern name, hung under the lantern (side 1) or over it (-1)
    x, y, z = pr(pos); w = min(max(m / z, lo), hi) * H; h = w * a.shape[0] / a.shape[1]; x = min(max(x, w / 2 + .03 * H), H * .5625 - w / 2 - .03 * H); y0 = y if side > 0 else y - h
    return [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h), (x - w / 2, y0 + h)]
def draw(im, t):
    H, W = im.shape[:2]; pr = cam(t, W, H); im = im.astype(np.float32)
    if t < 4.6: im = put(im, A['shani'], [q[:2] for q in plane(pr, -7.40, 0, 5.40, 3.7, A['shani'])], fade(t, -1, 3.3))
    if 2.6 < t < 6.6: im = put(im, A['g1'], tag(pr, (0, -7.2, 1.52), A['g1'], H, .8, .19, .30), fade(t, 2.8, 5.45))
    if 8.2 < t < 12: im = put(im, A['shukra'], [q[:2] for q in plane(pr, 34, 0, 21.4, 17.5, A['shukra'])], fade(t, 8.7, 11.1))
    if 13.0 < t < 18: im = put(im, A['b1'], tag(pr, (0, 41.2, 3.0), A['b1'], H, .8, .19, .27, -1), fade(t, 13.1, 14.9))
    if t > 18:
        o = fade(t, 18.5, 99); im = put(im, A['b2'], tag(pr, (0, 41.2, 2.96), A['b2'], H, .7, .10, .23, -1), o * (1 - .6 * g['sm'](24.0, 25.2, t)))
        im = put(im, A['g2'], tag(pr, (0, -7.2, 1.35), A['g2'], H, 0, .23, .25), o)
    return np.clip(im + .5, 0, 255).astype(np.uint8)
