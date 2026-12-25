"""Draws the two Mughal hall carpets, knot by knot colours, with the mahadasha name woven in. Writes carpet0.png (Shani) and carpet1.png (Shukra)."""
import math, numpy as np, cv2, cairocffi as cairo, sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
PPM = 560; WID, LEN = 3.5, 16.2; W, H = int(WID * PPM), int(LEN * PPM); pi = math.pi
import glob
for f, o in (('yatra-one-latin-400', 'yatra'), ('cinzel-latin-900', 'cinzel')):
    t = TTFont(glob.glob(f'/tmp/hv/f2/*/package/files/{f}-normal.woff')[0]); t.flavor = None; t.save(f'/tmp/hv/fonts/{o}.ttf')
def hx(s): return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
PAL = {0: dict(field='1b2a55', field2='263a70', border='6b2436', guard='d9cfb4', line='0d1430', petal='e9e2cd', petal2='9fb8dc', core='c98a3c', leaf='6f8f94', stem='b8c3c9', med='101a3c', ink='f6f0df', gold='d2a45a'),
       1: dict(field='7d1420', field2='931c28', border='16324a', guard='e6cf9a', line='3a0710', petal='f6e7c6', petal2='e88f6a', core='f0b43c', leaf='6f8a4a', stem='d9b768', med='4e0a16', ink='ffe9b0', gold='e8b552')}
class Pen:
    def __init__(s, w, h, p): s.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); s.c = cairo.Context(s.s); s.p = {k: hx(v) for k, v in p.items()}; s.w, s.h = w, h
    def fill(s, col, line=None, lw=2):
        s.c.set_source_rgb(*s.p[col])
        if line: s.c.fill_preserve(); s.c.set_source_rgb(*s.p[line]); s.c.set_line_width(lw); s.c.stroke()
        else: s.c.fill()
    def petal(s, x, y, a, l, w, col, line='line', notch=0):
        c = s.c; c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(l * .3, -w, l * .85, -w, l, -notch * w * .3 if notch else 0)
        if notch: c.line_to(l * .88, 0); c.line_to(l, notch * w * .3)
        c.curve_to(l * .85, w, l * .3, w, 0, 0); c.restore(); s.fill(col, line)
    def flower(s, x, y, r, n=8, a0=0, c1='petal', c2='petal2'):
        for i in range(n): s.petal(x, y, a0 + 2 * pi * i / n, r, r * .34 * 8 / n, c1, notch=1)
        for i in range(n): s.petal(x, y, a0 + 2 * pi * (i + .5) / n, r * .62, r * .17 * 8 / n, c2)
        s.c.arc(x, y, r * .24, 0, 2 * pi); s.fill('core', 'line'); s.c.arc(x, y, r * .10, 0, 2 * pi); s.fill('line')
    def leaf(s, x, y, a, l, col='leaf'):   # saw-edged curled leaf
        c = s.c; c.save(); c.translate(x, y); c.rotate(a); k = l; c.move_to(0, 0)
        for i in range(5): u = (i + 1) / 5; c.line_to(k * (u - .10), -k * .20 * math.sin(pi * min(u, .97)) - k * .05); c.line_to(k * (u - .06), -k * .15 * math.sin(pi * min(u, .97)))
        c.line_to(k * 1.05, k * .04); c.curve_to(k * .7, k * .16, k * .3, k * .14, 0, 0); c.restore(); s.fill(col, 'line', 1.6)
        c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(k * .3, -k * .02, k * .6, -k * .02, k * .9, 0); c.restore(); c.set_source_rgb(*s.p['stem']); c.set_line_width(1.6); c.stroke()
    def palmette(s, x, y, a, r):
        c = s.c; c.save(); c.translate(x, y); c.rotate(a)
        for rr, col in ((1.0, 'petal'), (.74, 'petal2'), (.46, 'core')):
            for i in range(9):
                t = (i - 4) / 4 * 1.95; s_ = r * rr * (1 - .22 * abs(i - 4) / 4); s.petal(0, 0, t - pi / 2, s_, r * rr * .16, col)
        c.arc(0, 0, r * .15, 0, 2 * pi); s.fill('line'); c.arc(0, 0, r * .08, 0, 2 * pi); s.fill('petal')
        s.petal(0, r * .05, pi / 2 - .6, r * .55, r * .13, 'leaf'); s.petal(0, r * .05, pi / 2 + .6, r * .55, r * .13, 'leaf'); c.restore()
    def curve(s, pts, col='stem', w=5):
        c = s.c; c.move_to(*pts[0])
        for i in range(1, len(pts) - 2, 3): c.curve_to(*pts[i], *pts[i + 1], *pts[i + 2])
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*s.p['line']); c.set_line_width(w + 3); c.stroke_preserve(); c.set_source_rgb(*s.p[col]); c.set_line_width(w); c.stroke()
    def plant(s, x, y, h, kind=0):   # the Mughal flowering plant, seen from the side
        for d in (-1, 1):
            s.curve([(x, y), (x + d * h * .05, y - h * .3), (x + d * h * .30, y - h * .36), (x + d * h * .27, y - h * .60)], w=4)
            s.curve([(x, y), (x + d * h * .03, y - h * .12), (x + d * h * .22, y - h * .10), (x + d * h * .33, y - h * .26)], w=3)
        s.curve([(x, y), (x + h * .03, y - h * .3), (x - h * .03, y - h * .5), (x, y - h * .8)], w=4)
        for d in (-1, 1):
            s.leaf(x, y, -pi / 2 + d * 1.15, h * .34); s.leaf(x + d * h * .02, y - h * .18, -pi / 2 + d * .75, h * .30); s.leaf(x, y - h * .42, -pi / 2 + d * .9, h * .22)
            s.flower(x + d * h * .27, y - h * .62, h * .125, 6 if kind else 8, c1='petal2' if kind else 'petal', c2='core' if kind else 'petal2'); s.flower(x + d * h * .34, y - h * .28, h * .085, 5, c1='petal2', c2='petal')
            s.petal(x + d * h * .13, y - h * .74, -pi / 2 + d * .5, h * .12, h * .035, 'petal2')
        (s.palmette(x, y - h * .84, 0, h * .19) if kind else s.flower(x, y - h * .84, h * .17, 10))
    def np(s): return np.ndarray((s.h, s.w, 4), np.uint8, s.s.get_data())[..., :3].copy()
def lattice(P, w, h, cw, ch):   # pointed ogee lattice, a plant in each cell
    c = P.c
    for j in range(-1, int(h / ch) * 2 + 3):
        for i in range(-1, int(w / cw) + 2):
            x = (i + .5 * (j & 1)) * cw + w / 2 - round(w / cw / 2) * cw; y = j * ch / 2
            for lw, col in ((16, 'line'), (12, 'gold'), (3, 'line')):
                for d in (-1, 1):
                    c.move_to(x, y - ch / 2); c.curve_to(x + d * cw * .12, y - ch * .30, x + d * cw * .5, y - ch * .26, x + d * cw * .5, y); c.curve_to(x + d * cw * .5, y + ch * .26, x + d * cw * .12, y + ch * .30, x, y + ch / 2)
                c.set_line_width(lw); c.set_source_rgb(*P.p[col]); c.stroke()
    for j in range(-1, int(h / ch) * 2 + 3):
        for i in range(-1, int(w / cw) + 2):
            x = (i + .5 * (j & 1)) * cw + w / 2 - round(w / cw / 2) * cw; y = j * ch / 2
            P.plant(x, y + ch * .30, ch * .60, j & 1); P.flower(x, y - ch / 2, cw * .075, 8, c1='gold', c2='petal'); P.flower(x + cw / 2, y, cw * .055, 6, c1='petal2')
def border(P, w, h, col):       # main border: vine wave with palmettes, along x; tile length = 2*h
    c = P.c; c.rectangle(0, 0, w, h); P.fill(col); n = max(1, round(w / (2.1 * h))); L = w / n
    for i in range(-1, n + 1):
        x = i * L; m = h / 2; a = h * .30
        P.curve([(x, m), (x + L * .18, m - a * 1.5), (x + L * .32, m - a * 1.5), (x + L * .5, m), (x + L * .68, m + a * 1.5), (x + L * .82, m + a * 1.5), (x + L, m)], w=5)
        for d, q in ((1, .25), (-1, .75)):
            for k in (-1, 1): P.leaf(x + L * q + k * L * .06, m - d * a * 1.0, (0 if k > 0 else pi) + d * k * .75, h * .30)
            P.palmette(x + L * q, m + d * h * .10, 0 if d > 0 else pi, h * .30)
        for q in (0, .5): P.flower(x + L * q, m, h * .15, 8, c1='petal2', c2='petal')
        for q, d in ((.12, 1), (.38, 1), (.62, -1), (.88, -1)): P.flower(x + L * q, m + d * h * .32, h * .085, 6, c1='gold', c2='petal')
def guard(P, w, h, col='guard'):
    c = P.c; c.rectangle(0, 0, w, h); P.fill(col, 'line', 6); n = round(w / (h * 1.5))
    for i in range(n):
        x = (i + .5) * w / n; P.flower(x, h / 2, h * .33, 6, c1='border', c2='gold'); P.leaf(x + w / n * .30, h * .5, -.9 if i & 1 else .9, h * .34)
def ring(im, y0, x0, w, h, t, art):   # frame a rectangle with a strip, mitred at the corners
    top = art(w); left = cv2.rotate(art(h), cv2.ROTATE_90_COUNTERCLOCKWISE); bot = top[::-1]; right = left[:, ::-1]
    yy, xx = np.mgrid[0:t, 0:w]; mk = (xx >= yy) & (w - 1 - xx >= yy); v = im[y0:y0 + h, x0:x0 + w]
    v[:, :t] = left; v[:, -t:] = right; v[:t][mk] = top[mk]; v[-t:][mk[::-1]] = bot[mk[::-1]]
def lobed(c, x, y, w, h, k):    # Mughal cartouche outline
    pts = []
    for i in range(720):
        a = 2 * pi * i / 720; q = 5.0; r = (abs(math.cos(a)) ** q + abs(math.sin(a)) ** q) ** (-1 / q); r *= 1 - k * abs(math.sin(a * 12)) ** .6 * .55 + k * (max(0, math.cos(2 * a)) ** 24 + max(0, -math.cos(2 * a)) ** 24) * 1.0
        pts.append((x + w / 2 * r * math.cos(a), y + h / 2 * r * math.sin(a)))
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
def text(im, s, cx, cy, w, h, P, font):
    f = ImageFont.truetype(f'/tmp/hv/fonts/{font}.ttf', 400); b = f.getbbox(s); m = Image.new('L', (b[2] - b[0] + 80, b[3] - b[1] + 80)); ImageDraw.Draw(m).text((40 - b[0], 40 - b[1]), s, font=f, fill=255)
    m = cv2.resize(np.asarray(m), (int(w), int(h)), interpolation=cv2.INTER_AREA); m = cv2.copyMakeBorder(m, 30, 30, 30, 30, cv2.BORDER_CONSTANT); hh, ww = m.shape
    y, x = int(cy - hh / 2), int(cx - ww / 2); v = im[y:y + hh, x:x + ww]; col = lambda k: np.array(P.p[k][::-1]) * 255
    for mm, k in ((cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), 'line'), (cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))), 'gold'), (m, 'ink')):
        a = (mm / 255.)[..., None]; v[:] = v * (1 - a) + col(k) * a
def carpet(k, name, sub, yc):
    """yc: centre of the name from the near end, in metres"""
    pal = PAL[k]; b1, g1, g2, e = int(.36 * PPM), int(.085 * PPM), int(.07 * PPM), int(.03 * PPM); base = Pen(W, H, pal); c = base.c
    c.rectangle(0, 0, W, H); base.fill('line'); off = e + g1 + b1 + g2; fw, fh = W - 2 * off, H - 2 * off
    F = Pen(fw, fh, pal); F.c.rectangle(0, 0, fw, fh); F.fill('field'); lattice(F, fw, fh, fw / 3, fw / 3 * 1.45); im = base.np(); im[off:off + fh, off:off + fw] = F.np()
    def art(fn, t, *a):
        def g(n): p = Pen(n, t, pal); fn(p, n, t, *a); return p.np()
        return g
    ring(im, e, e, W - 2 * e, H - 2 * e, g1, art(guard, g1)); o = e + g1; ring(im, o, o, W - 2 * o, H - 2 * o, b1, art(border, b1, 'border')); o += b1; ring(im, o, o, W - 2 * o, H - 2 * o, g2, art(guard, g2))
    if not name: return yarn(im, k, 'plain')
    # the name, in a cartouche
    ch, cw = int(4.5 * PPM), fw - 20; cy, cx = H - int(yc * PPM), W // 2; M = Pen(fw, ch + 40, pal); lay = cairo.ImageSurface(cairo.FORMAT_ARGB32, fw, ch + 40); cc = cairo.Context(lay); M.c = cc
    mx, my = fw / 2, ch / 2 + 20
    for g, col in ((0, 'line'), (12, 'gold'), (34, 'line'), (42, 'border'), (96, 'gold'), (108, 'line'), (114, 'med')): lobed(cc, mx, my, cw - g, ch - g, .055); M.fill(col)
    for i in range(64):
        a = 2 * pi * (i + .5) / 64; q = 5.; r = (abs(math.cos(a)) ** q + abs(math.sin(a)) ** q) ** (-1 / q); M.flower(mx + (cw - 72) / 2 * r * math.cos(a) * .985, my + (ch - 72) / 2 * r * math.sin(a) * .985, 17, 6, c1='petal', c2='gold')
    # arabesque scrolls on the ground of the cartouche
    lobed(cc, mx, my, cw - 130, ch - 130, .055); cc.clip()
    for sy in (-1, 1):
        for sx in (-1, 1):
            for r0, ox, oy in ((250, .17, .36), (190, .36, .25), (190, .36, .06)):
                X, Y = mx + sx * cw * ox, my + sy * ch * oy; pts = [(X + sx * r0 * (1 - u / 40) * math.cos(u * .28), Y + sy * r0 * (1 - u / 40) * math.sin(u * .28)) for u in range(37)]
                cc.move_to(*pts[0]); [cc.line_to(*p) for p in pts]; cc.set_source_rgb(*[.55 * v + .45 * m for v, m in zip(M.p['leaf'], M.p['med'])]); cc.set_line_width(5); cc.stroke()
                for u in range(2, 36, 5): M.leaf(*pts[u], u * .28 * sx * sy + (1.2 if u % 2 else -1.2), 46)
                M.flower(X, Y, 40, 8, c1='petal2', c2='gold')
    M.palmette(mx, 20 + ch * .085, 0, 120); M.palmette(mx, 20 + ch * .915, pi, 120)
    a = np.ndarray((ch + 40, fw, 4), np.uint8, lay.get_data()).astype(np.float32); y0 = cy - ch // 2 - 20; v = im[y0:y0 + ch + 40, off:off + fw]; v[:] = v * (1 - a[..., 3:] / 255) + a[..., :3]
    text(im, name[0], cx, cy - ch * .20, fw * .60, ch * .225, base, 'cinzel'); text(im, name[1], cx, cy + ch * .085, fw * .84, ch * .225, base, 'cinzel'); text(im, sub, cx, cy + ch * .305, fw * .34, ch * .10, base, 'cinzel')
    yarn(im, k, '')
def yarn(im, k, tag):
    # yarn: colour drifts from row to row, every knot a little different, edges not quite straight
    r = np.random.default_rng(k); n = lambda h, w, s: cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), s)
    dx = cv2.resize(n(H // 8, W // 8, 6), (W, H)) * 26; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); im = cv2.remap(im, xx + dx, yy + dx[::-1] * .7, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    row = np.repeat(np.interp(np.arange(H), np.arange(0, H + 60, 60), r.normal(0, .045, len(np.arange(0, H + 60, 60)))), W).reshape(H, W); kn = cv2.resize(r.normal(0, .085, (H // 3, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    rib = .05 * np.sin(yy * 2 * pi / 6); wear = cv2.resize(n(H // 16, W // 16, 14), (W, H)) * 1.6; im *= (1 + row + kn + rib + np.clip(wear, -.12, .10))[..., None].astype(np.float32)
    cv2.imwrite(f'/tmp/hv/carpet{k}{tag}.png', np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
# near end (bottom of the picture) = where the viewer walks in
if __name__ == '__main__':
    carpet(0, ('SHANI KI', 'MAHADASHA'), '19 SAAL', 5.0); carpet(1, ('SHUKRA KI', 'MAHADASHA'), '20 SAAL', 3.1); carpet(1, None, None, 0)
