"""Circle-inlay reel renderer (reference: yellow-saree astrologer format).
Layouts per shot: full (Sakshi, blurred room, punch zoom) | circle (face in gold ring over a full-bleed inlay).
usage: python3 circle_reel.py plan.json out.mp4 [TEST=t1,t2 -> tiles.jpg]
All plan times are SOURCE seconds; 'keep' lists the source ranges kept (pauses/fillers dropped)."""
import json, sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import inlays

P = json.load(open(sys.argv[1])); OUT = sys.argv[2]; FPS = 30; Wd, Ht = 1080, 1920
FONT = P['fonts']; F = lambda n, s: ImageFont.truetype(os.path.join(FONT, n), s)
KEEP = P['keep']; SP = P.get('speed', 1.0); DUR = sum(b - a for a, b in KEEP)

def o2s(t):
    for a, b in KEEP:
        if t < b - a: return a + t
        t -= b - a
    return KEEP[-1][1] - 1e-3
def s2o(s):
    o = 0
    for a, b in KEEP:
        if s < b: return o + max(0, s - a)
        o += b - a
    return o

# ---------- source frames + alpha (sequential readers) ----------
class Src:
    def __init__(s, path, adir, t0): s.cap = cv2.VideoCapture(path); s.i = -1; s.f = None; s.adir = adir; s.t0 = t0
    def get(s, t):
        k = max(0, int(round((t - s.t0) * FPS)))
        while s.i < k:
            ok, f = s.cap.read()
            if not ok: break
            s.f = f; s.i += 1
        g = int(round(t * FPS))
        a = cv2.imread(f'{s.adir}/{g:05d}.png', 0)
        if a is None:
            for d in (1, -1, 2, -2, 3, -3):
                a = cv2.imread(f'{s.adir}/{g + d:05d}.png', 0)
                if a is not None: break
        if a.shape[:2] != s.f.shape[:2]: a = cv2.resize(a, (s.f.shape[1], s.f.shape[0]), interpolation=cv2.INTER_LINEAR)
        return s.f, a
SRC = [Src(x['video'], x['alpha'], x['t0']) for x in P['sources']]
def src_frame(t):
    for s, x in zip(SRC[::-1], P['sources'][::-1]):
        if t >= x['t0']: return s.get(t)

# studio grade: her source is phone-overexposed (46% of her pixels near white), so
# exposure down + highlight shoulder, soft key from one side with fall-off, warm rim on the matte edge.
_x = np.clip((np.arange(256) / 255.0 - 0.06) / 0.94, 0, 1)                 # dehaze: set black point
_x = 0.65 * _x + 0.35 * _x * _x * (3 - 2 * _x)                             # mid contrast S-curve
_k = 0.70; _sh = _k + 0.22 * (1 - np.exp(-(np.maximum(_x, _k) - _k) / 0.18)) / (1 - np.exp(-0.30 / 0.18))
SHOULDER = (np.where(_x > _k, _sh, _x) * 255).astype(np.uint8)               # whites roll off to ~235, never clip
_vy, _vx = np.mgrid[0:Ht, 0:Wd].astype(np.float32)
VIG = (1 - 0.45 * np.clip((((_vx - Wd / 2) / Wd) ** 2 + ((_vy - Ht * .4) / Ht) ** 2) * 2.2, 0, 1))[..., None]
KEY_SIDE = P.get('key_side', -1)          # -1 = light from left of frame, 1 = right
def compose(f, a):
    if P.get('grade') == 'none':                   # original look: only the room is blurred
        sm = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA)
        bg = cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (Wd, Ht)), alpha=P.get('bg_dim', .9))
        a3 = cv2.merge([a, a, a]).astype(np.uint16)
        return ((f.astype(np.uint16) * a3 + bg.astype(np.uint16) * (255 - a3)) // 255).astype(np.uint8), bg
    sm = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (Wd, Ht), interpolation=cv2.INTER_LINEAR)
    bg = cv2.convertScaleAbs(cv2.LUT(bg, SHOULDER), alpha=P.get('bg_dim', .62))
    her = cv2.LUT(f, SHOULDER).astype(np.float32)
    c = face if face is not None else np.array([Wd / 2, 700.0])
    xs = (np.arange(Wd, dtype=np.float32) - c[0]) / 420 * KEY_SIDE        # <0 on lamp side
    key = np.clip(1.0 - 0.16 * xs, 0.74, 1.12)[None, :]
    yy = (np.arange(Ht, dtype=np.float32)[:, None] - c[1]) / 520
    falloff = np.clip(1.06 - 0.20 * np.clip(yy, 0, 3), 0.72, 1.06)         # face brightest, body falls off
    her *= (key * falloff)[..., None]
    gray = her.mean(2, keepdims=True); her = gray + (her - gray) * 1.12     # colour back after haze
    her[..., 0] *= 0.94; her[..., 2] *= 1.04                               # warm key
    af = a.astype(np.float32) / 255
    sa = cv2.resize(af, (270, 480)); rim = np.clip(sa - cv2.GaussianBlur(sa, (0, 0), 3), 0, 1)
    rim = cv2.resize(rim, (Wd, Ht)) * np.clip(-xs[None, :] * 0.8 + 0.4, 0, 1) * 2.2
    her += rim[..., None] * np.array([60, 140, 230], np.float32)
    out = her * af[..., None] + bg.astype(np.float32) * (1 - af[..., None]) * VIG
    return np.clip(out, 0, 255).astype(np.uint8), bg

face = None
def track(a):
    """Face centre from the matte: head top + head x, smoothed."""
    global face
    rows = np.where((a > 128).sum(1) > 40)[0]
    if len(rows):
        top = rows[0]; band = a[top:top + 160] > 128
        xs = np.where(band.any(0))[0]; c = np.array([xs.mean(), top + 210.0])
        face = c if face is None else face * .82 + c * .18
    return face if face is not None else np.array([Wd / 2, 700.0])

_yn = None; _fb = None
def face_box(img):
    """Smoothed face centre (x, y) and size from YuNet on a half-size frame; None if no face yet."""
    global _yn, _fb
    if _yn is None:
        _yn = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_yunet.onnx'), '', (540, 960), 0.6)
    sm = cv2.resize(img, (540, 960), interpolation=cv2.INTER_AREA); _, d = _yn.detect(sm)
    if d is not None and len(d):
        b = max(d, key=lambda r: r[2] * r[3]); v = np.array([(b[0] + b[2] / 2) * 2, (b[1] + b[3] / 2) * 2, b[2] * 2, b[3] * 2])
        _fb = v if _fb is None else _fb * .85 + v * .15
    return _fb

def zoom(img, z, c, aim=None):
    aim = c if aim is None else aim
    tx = min(0, max(Wd - z * Wd, aim[0] - z * c[0])); ty = min(0, max(Ht - z * Ht, aim[1] - z * c[1]))
    M = np.float32([[z, 0, tx], [0, z, ty]])
    return cv2.warpAffine(img, M, (Wd, Ht), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- text ----------
def text_layer(items):
    """items: (text, font, xy_center, fill, stroke) -> RGBA numpy"""
    im = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for it in items:
        if callable(it): it(im, d); continue
        txt, fnt, (cx, cy), fill, sw = it
        d.text((cx, cy), txt, font=fnt, fill=fill, anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return np.array(im)
def over(img, rgba):
    a = rgba[..., 3:4].astype(np.uint16)
    if not a.any(): return img
    ys, xs = np.where(rgba[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = img[y0:y1, x0:x1].astype(np.uint16); fg = rgba[y0:y1, x0:x1, 2::-1].astype(np.uint16); aa = a[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = ((fg * aa + sub * (255 - aa)) // 255).astype(np.uint8); return img

fM, fS, fB, fH = F('Poppins-ExtraBold.ttf', 58), F('Poppins-SemiBold.ttf', 38), F('Poppins-Black.ttf', 128), F('Poppins-SemiBold.ttf', 48)
YEL, WHT = (255, 212, 0, 255), (255, 255, 255, 255)
TOPC = 0
CXC = 505                                          # caption centre: keeps text clear of Instagram's right-side buttons
def caption_items(s, y):
    ph = [p for p in P['phrases'] if p['w'][0][1] <= s]
    if not ph: return []
    p = ph[-1]; nxt = [q for q in P['phrases'] if q['w'][0][1] > p['w'][0][1]]
    if nxt and s >= nxt[0]['w'][0][1]: return []
    words = p['w']; cur = max(i for i, w in enumerate(words) if w[1] <= s)
    def draw(im, d):                       # word-by-word line, centred, wraps to 2 lines
        lines, line = [], []
        for i, (w, _) in enumerate(words):
            test = ' '.join(x for x, _ in line + [(w, 0)])
            if line and d.textlength(test, font=fM) > 800: lines.append(line); line = []
            line.append((w, i))
        lines.append(line)
        yy = y - (len(lines) - 1) * 40
        for ln in lines:
            tw = d.textlength(' '.join(w for w, _ in ln), font=fM); x = CXC - tw / 2
            for w, i in ln:
                d.text((x, yy), w, font=fM, fill=YEL if i == cur else WHT, anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0, 255))
                x += d.textlength(w + ' ', font=fM)
            yy += 80
        en = [p['en']]
        if d.textlength(p['en'], font=fS) > 820:           # long English line: two balanced lines
            ws_ = p['en'].split(); k_ = min(range(1, len(ws_)), key=lambda i: abs(d.textlength(' '.join(ws_[:i]), font=fS) - d.textlength(' '.join(ws_[i:]), font=fS)))
            en = [' '.join(ws_[:k_]), ' '.join(ws_[k_:])]
        for j_, e_ in enumerate(en):
            d.text((CXC, yy + 6 + 46 * j_), e_, font=fS, fill=(255, 255, 255, 235), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
        return
        d.text((CXC, yy + 6), p['en'], font=fS, fill=(255, 255, 255, 235), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
    return [draw]

def badge_items(s, sh=None):
    out = []
    for b in P['badges']:
        if not (b['t0'] <= s <= b['t1']): continue
        k = min(1, (s - b['t0']) * 6); ease = 1 - (1 - k) ** 3
        bw = int(max(F('Poppins-ExtraBold.ttf', 36).getlength(b['title']), F('Poppins-SemiBold.ttf', 26).getlength(b['sub'])) + 136)
        x0 = int(Wd - 60 - bw + (1 - ease) * (bw + 60)); y0 = 280
        if sh is not None and sh['mode'] == 'circle':
            cxc, cyc, Dc = sh.get('circ', [Wd // 2, 420, 560])
            bx = min(max(30, cxc - bw / 2), Wd - 30 - bw); x0 = int(bx + (1 - ease) * (Wd - bx + 40))
            y0 = int(cyc + Dc / 2 + 24) if cyc < 900 else int(cyc - Dc / 2 - 134)
        def draw(im, d, b=b, x0=x0, y0=y0, bw=bw):
            d.rounded_rectangle((x0 + 4, y0 + 6, x0 + bw + 4, y0 + 116), 24, fill=(0, 0, 0, 90))
            d.rounded_rectangle((x0, y0, x0 + bw, y0 + 110), 24, fill=(255, 255, 255, 245))
            col = tuple(b['color']) + (255,); d.rounded_rectangle((x0 + 18, y0 + 20, x0 + 88, y0 + 90), 16, fill=col)
            if b['icon'] == 'tick': d.line([(x0 + 34, y0 + 56), (x0 + 48, y0 + 72), (x0 + 74, y0 + 38)], fill=WHT, width=9, joint='curve')
            elif b['icon'] == 'warn':
                d.polygon([(x0 + 53, y0 + 30), (x0 + 80, y0 + 80), (x0 + 26, y0 + 80)], outline=WHT, width=6)
                d.text((x0 + 53, y0 + 62), '!', font=F('Poppins-Black.ttf', 34), fill=WHT, anchor='mm')
            elif b['icon'] == 'cross':
                d.line([(x0 + 36, y0 + 38), (x0 + 70, y0 + 72)], fill=WHT, width=9); d.line([(x0 + 70, y0 + 38), (x0 + 36, y0 + 72)], fill=WHT, width=9)
            else:                    # crescent
                d.ellipse((x0 + 32, y0 + 34, x0 + 74, y0 + 76), fill=WHT); d.ellipse((x0 + 44, y0 + 28, x0 + 84, y0 + 68), fill=col)
            d.text((x0 + 106, y0 + 40), b['title'], font=F('Poppins-ExtraBold.ttf', 36), fill=(20, 20, 30, 255), anchor='lm')
            d.text((x0 + 106, y0 + 80), b['sub'], font=F('Poppins-SemiBold.ttf', 26), fill=(110, 110, 120, 255), anchor='lm')
        out.append(draw)
    return out

def chip_items(s):
    out = []
    for c in P.get('chips', []):
        if not (c['t0'] <= s <= c['t1']): continue
        shown = [(x, t) for x, t in c['items'] if t <= s]
        def draw(im, d, c=c, shown=shown):
            num = c.get('style') == 'num'; f = F('Poppins-Black.ttf', 78 if num else 40)
            ws = [(110 if num else d.textlength(x, font=f) + 60) for x, _ in shown]
            gap = 26; tot = sum(ws) + gap * (len(ws) - 1); x = Wd / 2 - tot / 2; y = (TOPC + 90 + max(0, c.get('y', 330) - 300)) if TOPC else max(330, c.get('y', 330))
            for (txt, t), w in zip(shown, ws):
                k = min(1, (s - t) * 6); sc = 0.6 + 0.4 * (1 - (1 - k) ** 3); h = (110 if num else 84) * sc; ww = w * sc; cx = x + w / 2
                box = (cx - ww / 2, y - h / 2, cx + ww / 2, y + h / 2)
                d.rounded_rectangle((box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6), int(h / 2), fill=(0, 0, 0, 110))
                d.rounded_rectangle(box, int(h / 2), fill=(255, 205, 40, 255), outline=(255, 255, 255, 255), width=4)
                d.text((cx, y + 2), txt, font=F('Poppins-Black.ttf', int((78 if num else 40) * sc)), fill=(40, 20, 0, 255), anchor='mm')
                x += w + gap
        out.append(draw)
    return out

def cta_items(s):
    c = P.get('cta')
    if not c or s < c['t0']: return []
    k = min(1, (s - c['t0']) * 4); e = 1 - (1 - k) ** 3
    def draw(im, d):
        w, h = 900, 300; x0 = (Wd - w) / 2; y0 = c.get('y', 140) - (1 - e) * 120
        d.rounded_rectangle((x0 + 6, y0 + 10, x0 + w + 6, y0 + h + 10), 36, fill=(0, 0, 0, 120))
        d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 36, fill=(255, 250, 238, 250), outline=(214, 160, 40, 255), width=6)
        d.text((Wd / 2, y0 + 70), c['title'], font=F('Poppins-Black.ttf', 54), fill=(60, 30, 0, 255), anchor='mm')
        d.text((Wd / 2, y0 + 130), c['sub'], font=F('Poppins-SemiBold.ttf', 34), fill=(110, 90, 60, 255), anchor='mm')
        pulse = 1 + .04 * np.sin(s * 6); bw, bh = 520 * pulse, 86 * pulse
        d.rounded_rectangle((Wd / 2 - bw / 2, y0 + 220 - bh / 2, Wd / 2 + bw / 2, y0 + 220 + bh / 2), int(bh / 2), fill=(214, 160, 40, 255))
        d.text((Wd / 2, y0 + 222), c['button'], font=F('Poppins-Black.ttf', int(42 * pulse)), fill=(255, 255, 255, 255), anchor='mm')
    return [draw]

def dive_layer(s):
    for w in P.get('dive', []):
        if w['t0'] <= s <= w['t1']:
            k = min(1, (s - w['t0']) * 5); sc = 1.25 - .25 * (1 - (1 - k) ** 3)
            fnt = F('DMSerifDisplay-Italic.ttf', int(w['size'] * sc))
            im = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((Wd / 2, TOPC + 110 if TOPC else max(390, w['y'])), w['word'], font=fnt, fill=(255, 200, 40, int(255 * k)), anchor='mm', stroke_width=8 if P.get('dive_front') else 3, stroke_fill=(60, 20, 0, 255))
            return np.array(im)
    return None

class Clip:
    def __init__(s, path): s.cap = cv2.VideoCapture(path); s.fps = s.cap.get(cv2.CAP_PROP_FPS); s.i = -1; s.f = None
    def at(s, t):
        k = int(t * s.fps)
        if k < s.i: s.cap.set(cv2.CAP_PROP_POS_FRAMES, k); s.i = k - 1
        while s.i < k:
            ok, f = s.cap.read()
            if not ok: break
            s.f = f; s.i += 1
        return s.f
CLIPS = {}
def inlay(sh, lt):
    if 'clip' not in sh: return getattr(inlays, sh['inlay'] + '_frame')(lt)
    c = CLIPS.setdefault(sh['clip'], Clip(sh['clip'])); f = cv2.resize(c.at(sh.get('in', 0) + lt), (Wd, Ht))
    z = sh.get('cz', 1.0); dy = sh.get('cdy', 0); dx = sh.get('cdx', 0)
    M = np.float32([[z, 0, Wd / 2 * (1 - z) + dx], [0, z, Ht / 2 * (1 - z) + dy]])
    return cv2.warpAffine(f, M, (Wd, Ht), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

# ---------- fx: confetti, neon hearts, shake ----------
PAL = [(40, 200, 255), (180, 105, 255), (255, 220, 90), (255, 255, 255), (120, 240, 140)]
CONF = {}
def confetti(img, f, s):
    k = s - f['t0']
    if not (0 <= k <= f.get('dur', 2.6)): return
    if f['t0'] not in CONF:
        r = np.random.default_rng(int(f['t0'] * 100)); n = f.get('n', 170)
        CONF[f['t0']] = dict(x=r.uniform(-50, Wd + 50, n), y=r.uniform(-500, -20, n), vx=r.normal(0, 140, n), vy=r.uniform(250, 650, n),
                             a=r.uniform(0, 6.28, n), w=r.uniform(4, 10, n), c=r.integers(0, len(PAL), n), sz=r.uniform(10, 22, n))
    p = CONF[f['t0']]; x = p['x'] + p['vx'] * k; y = p['y'] + p['vy'] * k + 220 * k * k; ang = p['a'] + p['w'] * k
    fade = min(1, (f.get('dur', 2.6) - k) * 2)
    for i in range(len(x)):
        if -30 < y[i] < Ht + 30:
            L = p['sz'][i]; h = L * .45 * abs(np.cos(ang[i] * 1.7)) + 2
            ca, sa = np.cos(ang[i]), np.sin(ang[i])
            pts = np.array([[-L / 2, -h / 2], [L / 2, -h / 2], [L / 2, h / 2], [-L / 2, h / 2]]) @ np.array([[ca, sa], [-sa, ca]]) + [x[i], y[i]]
            col = tuple(int(c * fade) for c in PAL[p['c'][i]]) if fade < 1 else PAL[p['c'][i]]
            cv2.fillConvexPoly(img, pts.astype(np.int32), col, cv2.LINE_AA)

_HT = np.linspace(0, 2 * np.pi, 90)
HEART = np.stack([16 * np.sin(_HT) ** 3, -(13 * np.cos(_HT) - 5 * np.cos(2 * _HT) - 2 * np.cos(3 * _HT) - np.cos(4 * _HT))], 1) / 17
def hearts(img, f, s):
    k = s - f['t0']
    if not (0 <= k <= f['t1'] - f['t0']): return
    for j, (hx, hy, size) in enumerate(f['at']):
        kk = k - j * .25
        if kk < 0: continue
        a = min(1, kk * 3) * min(1, (f['t1'] - f['t0'] - k) * 3)
        sc = size * (1 + .08 * np.sin(kk * 7)) * (.6 + .4 * min(1, kk * 4))
        cx, cy = hx, hy - 30 * kk
        pts = (HEART * sc + [cx, cy]).astype(np.int32)
        x0, y0 = int(cx - sc * 1.6), int(cy - sc * 1.6); x1, y1 = int(cx + sc * 1.6), int(cy + sc * 1.6)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(Wd, x1), min(Ht, y1)
        if x1 <= x0 or y1 <= y0: continue
        lay = np.zeros((y1 - y0, x1 - x0, 3), np.uint8); q = pts - [x0, y0]
        cv2.polylines(lay, [q], True, (190, 60, 255), 22, cv2.LINE_AA); lay = cv2.GaussianBlur(lay, (0, 0), 10)
        cv2.polylines(lay, [q], True, (220, 130, 255), 8, cv2.LINE_AA); cv2.polylines(lay, [q], True, (245, 225, 255), 3, cv2.LINE_AA)
        for m in range(6):                                  # sparkles
            ph = m * 1.05 + kk * 2.2; rr = sc * (1.15 + .1 * np.sin(ph * 3))
            px, py = int(sc * 1.6 + rr * np.cos(ph)), int(sc * 1.6 + rr * np.sin(ph) * .9)
            tw = max(0, np.sin(kk * 9 + m * 2)) * 10 + 3
            if 0 < px < lay.shape[1] and 0 < py < lay.shape[0]:
                cv2.line(lay, (int(px - tw), py), (int(px + tw), py), (255, 255, 255), 2, cv2.LINE_AA); cv2.line(lay, (px, int(py - tw)), (px, int(py + tw)), (255, 255, 255), 2, cv2.LINE_AA)
        roi = img[y0:y1, x0:x1]; img[y0:y1, x0:x1] = cv2.addWeighted(roi, 1, lay, a, 0)

def shake(img, s):
    for f in P.get('fx', []):
        if f['type'] == 'shake' and f['t0'] <= s <= f['t0'] + f.get('dur', .45):
            k = s - f['t0']; amp = f.get('amp', 22) * np.exp(-k * 6)
            M = np.float32([[1.04, 0, -Wd * .02 + amp * np.sin(k * 61)], [0, 1.04, -Ht * .02 + amp * np.cos(k * 47)]])
            return cv2.warpAffine(img, M, (Wd, Ht), borderMode=cv2.BORDER_REFLECT)
    return img

CIRC = {}
def circle_mask(D):
    if D not in CIRC:
        m = np.zeros((D * 4, D * 4), np.uint8); cv2.circle(m, (D * 2, D * 2), D * 2 - 2, 255, -1)
        CIRC[D] = cv2.resize(m, (D, D), interpolation=cv2.INTER_AREA)
    return CIRC[D]

def frame(t):
    s = o2s(t); f, a = src_frame(s); c = track(a)
    sh = [x for x in P['shots'] if x['t0'] <= s < x['t1']][0]; lt = s - sh['t0']; ln = sh['t1'] - sh['t0']
    global TOPC
    TOPC = (sh['circ'][1] + sh['circ'][2] // 2) if sh['mode'] == 'circle' and sh.get('circ', [0, 999])[1] < 900 else 0
    comp, bg = compose(f, a)
    if sh['mode'] == 'full':
        z = sh['z0'] + (sh['z1'] - sh['z0']) * lt / ln
        z += .07 * max(0, 1 - lt * 8)                     # punch-in settle on every cut
        k = int(lt / SP / P.get('jump_every', 2.2))
        if k: z += .09 * (k % 2); z += .07 * max(0, 1 - (lt - k * P.get('jump_every', 2.2) * SP) * 8)
        dv = dive_layer(s)
        if dv is not None and not P.get('dive_front'):                                # word behind her head
            base = over(bg.copy(), dv); a3 = cv2.merge([a, a, a]).astype(np.uint16)
            a3f = a3.astype(np.float32) / 255; comp = (comp * a3f + base * (1 - a3f)).astype(np.uint8)
        img = zoom(comp, z, c, (Wd / 2, 760)); cap_y = P.get('cap_y_full', 1250)
        if dv is not None and P.get('dive_front'): img = over(img, dv)
    else:
        bgf = inlay(sh, lt)
        bgf = zoom(bgf, 1 + .04 * lt / ln, (Wd / 2, Ht / 2))
        cxc, cyc, D = sh.get('circ', [Wd // 2, P.get('circle_y', 420), 560]); R = int(560 * .5 / .62); k = min(1, lt * 7); Dk = int(D * (.82 + .18 * (1 - (1 - k) ** 3)))
        fb = face_box(comp)
        if fb is not None:                               # frame on her real face: face centre at ~45% height, face ~54% of circle
            R = int(.92 * fb[3]); x0, y0 = int(fb[0] - R), int(fb[1] + .1 * fb[3] - R)
        else:
            x0, y0 = int(c[0] - R), int(c[1] - R * .92)
        pad = cv2.copyMakeBorder(comp, 2 * R, 2 * R, 2 * R, 2 * R, cv2.BORDER_REPLICATE)
        crop = cv2.resize(pad[y0 + 2 * R:y0 + 4 * R, x0 + 2 * R:x0 + 4 * R], (Dk, Dk), interpolation=cv2.INTER_AREA)
        m = circle_mask(Dk); cx, cy = int(cxc), int(cyc)
        img = bgf.copy(); X0, Y0 = cx - Dk // 2, cy - Dk // 2
        cv2.circle(img, (cx, cy + 8), Dk // 2 + 14, (0, 0, 0), -1, cv2.LINE_AA); img = cv2.addWeighted(img, .55, bgf, .45, 0)
        reg = img[Y0:Y0 + Dk, X0:X0 + Dk]; m3 = cv2.merge([m, m, m]).astype(np.uint16)
        img[Y0:Y0 + Dk, X0:X0 + Dk] = ((crop.astype(np.uint16) * m3 + reg.astype(np.uint16) * (255 - m3)) // 255).astype(np.uint8)
        cv2.circle(img, (cx, cy), Dk // 2, (70, 185, 235), 9, cv2.LINE_AA); cv2.circle(img, (cx, cy), Dk // 2 + 5, (30, 110, 170), 2, cv2.LINE_AA)
        cap_y = P.get('cap_y_circle', 1345)
    img = shake(img, s)
    for f in P.get('fx', []):
        if f['type'] == 'hearts': hearts(img, f, s)
        elif f['type'] == 'confetti': confetti(img, f, s)
    items = caption_items(s, cap_y) + badge_items(s, sh) + chip_items(s) + cta_items(s)
    hk = P.get('hook')
    if hk and s <= hk['t1']:
        items += [(hk['l1'], fB, (Wd / 2, 340), YEL, 9), (hk['l2'], fH, (Wd / 2, 455), WHT, 5)]
    return over(img, text_layer(items))

if __name__ == '__main__':
    test = os.environ.get('TEST')
    if test:
        ts = [float(x) for x in test.split(',')]; tiles = []
        for tt in ts:
            face = None
            for s in SRC: s.cap.set(cv2.CAP_PROP_POS_FRAMES, 0); s.i = -1
            for w in np.arange(max(0, tt - .3), tt, 1 / FPS): track(src_frame(o2s(w))[1])
            fr = frame(tt)
            if os.environ.get('SAFE'):           # Instagram UI zones: top bar, bottom caption/name, right buttons
                ov_ = fr.copy()
                for r in ((0, 0, Wd, 250), (0, 1560, Wd, Ht), (930, 1000, Wd, 1560)): cv2.rectangle(ov_, r[:2], r[2:], (0, 0, 255), -1)
                fr = cv2.addWeighted(ov_, .35, fr, .65, 0)
            tiles.append(cv2.resize(fr, (360, 640)))
        cv2.imwrite('tiles.jpg', np.hstack(tiles)); sys.exit()
    n = int(DUR / SP * FPS)
    if os.environ.get('AUDIO_ONLY') and os.path.exists('video_only.mp4'): n = 0   # picture unchanged: remix sound only
    if n: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{Wd}x{Ht}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', 'video_only.mp4'], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(k / FPS * SP).tobytes())
        if k % 60 == 0: print(k, n, flush=True)
    if n: p.stdin.close(); p.wait()
    # ---------- sound: kept voice ranges + sfx, -14 LUFS ----------
    ins, flt = ['-i', P['audio']], []
    for i, (a, b) in enumerate(KEEP):
        flt.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.02:.3f}:d=0.02[v{i}]')
    flt.append(''.join(f'[v{i}]' for i in range(len(KEEP))) + f'concat=n={len(KEEP)}:v=0:a=1,atempo={SP},aformat=channel_layouts=stereo[voice]')
    mix = ['[voice]']
    vf = P.get('vfx', [])
    if vf:
        en = lambda typ: '+'.join(f'between(t,{s2o(a) / SP:.3f},{s2o(b) / SP:.3f})' for t_, a, b in [(v['type'], v['t0'], v['t1']) for v in vf] if t_ == typ) or '0'
        flt[-1] = flt[-1].replace('[voice]', '[vraw]')
        flt.append(f"[vraw]asplit=3[vd][ve][vr];[vd]volume=0:enable='{en('radio')}'[vdry];"
                   f"[vr]highpass=f=450,lowpass=f=3200,volume=1.6,volume=0:enable='not({en('radio')})'[vrad];"
                   f"[ve]volume=0:enable='not({en('echo')})',asplit=2[e1][e2];[e1]adelay=170|170,volume=0.38[d1];[e2]adelay=340|340,volume=0.2[d2];"
                   f"[vdry][vrad][d1][d2]amix=inputs=4:normalize=0[voice]")
    for j, cue in enumerate(P['sfx']):                  # [file, src_time, gain, pre]: pre = real seconds of sound before its anchor (riser peak, whoosh peak)
        name, st, g = cue[:3]; pre = cue[3] if len(cue) > 3 else 0
        ins += ['-i', name if '/' in name else os.path.join(P['sfx_dir'], name + '.wav')]; ms = max(0, int((s2o(st) / SP - pre) * 1000))
        flt.append(f'[{j + 1}:a]aformat=channel_layouts=stereo,volume={g},adelay={ms}|{ms},apad[s{j}]')
    ns = len(P['sfx'])
    if ns:
        flt.append(''.join(f'[s{j}]' for j in range(ns)) + f'amix=inputs={ns}:normalize=0,atrim=0:{DUR / SP + 0.1:.2f}[sbus]')
    m = P.get('music')
    if m:
        ins += ['-ss', str(m.get('in', 0)), '-i', m['file']]; j = ins.count('-i') - 1; D2 = DUR / SP; fo = D2 - 1.6
        flt.append(f'[{j}:a]aformat=channel_layouts=stereo,atrim=0:{D2 + 2:.2f},volume={m.get("gain", .2)},afade=t=in:d=0.8,afade=t=out:st={fo:.2f}:d=1.6,aecho=0.8:0.6:70|140:0.25|0.15[mus]')
        flt.append('[voice]asplit=3[voice2][vkey][vkey2];[mus][vkey]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mduck]')
        mix[0] = '[voice2]'; mix.append('[mduck]')
        if ns: flt.append('[sbus][vkey2]sidechaincompress=threshold=0.06:ratio=2.5:attack=10:release=200:makeup=1[sduck]'); mix.append('[sduck]')
    flt.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first[aout]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-i', 'video_only.mp4', '-filter_complex', ';'.join(flt),
                    '-map', '[aout]', '-ar', '48000', '-c:a', 'pcm_s24le', 'mix_raw.wav'], check=True)
    import re
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix_raw.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', meas)[-1]); g = -14.0 - I
    ln = f"volume={g:.2f}dB,alimiter=limit=0.708:attack=2:release=80:level=false,aresample=192000,alimiter=limit=0.794:attack=1:release=50:level=false,aresample=48000"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video_only.mp4', '-i', 'mix_raw.wav', '-af', ln, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', OUT], check=True)
    print('done', OUT)
