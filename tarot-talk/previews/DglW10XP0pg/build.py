import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 12.0
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = '/home/claude/ai/tarot-talk/previews/Df05_I6g36_/fonts/Caveat.ttf'
rnd = random.Random(7)

def bez(pts, n=120):
    # Catmull-Rom through pts
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = map(np.array, P[i-1:i+3])
        for t in np.linspace(0, 1, n // len(pts) + 2, endpoint=False):
            out.append(0.5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t**3))
    out.append(np.array(pts[-1]))
    return [tuple(p) for p in out]

def strands(d, pts, k, spread, width):
    for s in range(k):
        off = [(x + rnd.uniform(-spread, spread) + s*spread*0.6 - k*spread*0.3,
                y + rnd.uniform(-spread, spread)) for x, y in pts]
        d.line(bez(off, 200), fill=235, width=width, joint='curve')

# ---------- static line art (cached) ----------
art = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(art)
# face profile facing right
face = [(560, 560), (640, 600), (700, 700), (720, 800), (712, 860), (760, 930), (735, 955),
        (745, 990), (730, 1015), (742, 1045), (712, 1070), (700, 1120), (640, 1160), (560, 1180)]
strands(d, face, 2, 2.5, 3)
# neck
strands(d, [(600, 1170), (610, 1300), (640, 1440)], 2, 2, 2)
# back of head + long hair strands
for i in range(26):
    o = i * 5
    hair = [(560, 560), (440 - o*0.3, 600 + o*0.2), (330 - o*0.6, 760), (300 - o*0.5, 950 + o),
            (330 - o*0.2, 1150 + o), (290 + o*0.4, 1350 + o*1.2), (340 + o*0.5, 1550 + o),
            (300 + o*0.7, 1720 + o*0.4)]
    hair = [(x + 14*math.sin(y/90 + i*0.7), y) for x, y in hair]
    strands(d, hair, 1, 2, 1 + (i % 3 == 0))
for i in range(5):
    o = i * 16
    strands(d, [(560, 560), (600 - o, 620), (520 - o, 760 + o*0.5), (480 - o*0.5, 900 + o)], 1, 2, 2)
# closed eye + lashes
eye_c = (655, 840)
d.arc([605, 815, 690, 860], 15, 165, fill=235, width=3)
for a in (40, 70, 100, 130):
    r = math.radians(a)
    x0, y0 = 647 + 42*math.cos(r), 838 + 22*math.sin(r)
    d.line([(x0, y0), (x0 + 6*math.cos(r), y0 + 12)], fill=235, width=2)
# brow
d.arc([600, 770, 700, 820], 200, 320, fill=200, width=2)
art_rgb = Image.merge('RGB', (art, art, art))
glow = art_rgb.filter(ImageFilter.GaussianBlur(6))
base = Image.blend(Image.new('RGB', (W, H)), glow, 0.5)
base = Image.fromarray(np.maximum(np.asarray(base), np.asarray(art_rgb)))

FIRE = (560, 905)         # base of fire (inside head, temple)
EYE_DROP = (640, 870)     # tear origin
POT = (650, 1000)         # where figure stands to catch tears
font = ImageFont.truetype(FONT, 66)

def flame_level(t):
    lv = 1.0
    for tp, new in ((4.0, 0.62), (6.6, 0.3), (9.0, 0.0)):
        if t >= tp:
            lv = new
        elif t > tp - 0.5:
            prev = lv
            lv = prev + (new - prev) * (t - (tp - 0.5)) / 0.5 * 0 + prev * 0
            lv = prev
    return lv

# trips: catch at POT, walk to fire, pour, walk back
TRIPS = [(1.2, 3.0), (3.8, 5.6), (6.4, 8.2)]   # (start walk, end return)

def figure_pos(t):
    for s, e in TRIPS:
        if s <= t < e:
            u = (t - s) / (e - s)
            if u < 0.35:   x = POT[0] + (FIRE[0] + 70 - POT[0]) * (u / 0.35); state = 'walk'
            elif u < 0.6:  x = FIRE[0] + 70; state = 'pour'
            else:          x = FIRE[0] + 70 + (POT[0] - FIRE[0] - 70) * ((u - 0.6) / 0.4); state = 'back'
            return x, state, u
    if t >= 8.2:
        return FIRE[0] + 95, 'sit', 0
    return POT[0], 'catch', 0

def flame_at(t):
    # shrink after each pour
    lv = 1.0
    for (s, e), new in zip(TRIPS, (0.62, 0.3, 0.0)):
        pour_mid = s + (e - s) * 0.47
        if t > pour_mid:
            lv = new if t > pour_mid + 0.4 else lv + (new - lv) * (t - pour_mid) / 0.4
    return lv

def draw_frame(fi):
    t = fi / FPS
    img = base.copy()
    fx = Image.new('RGB', (W, H))
    g = ImageDraw.Draw(fx)
    lv = flame_at(t)
    # logs
    g.line([(FIRE[0]-34, FIRE[1]+6), (FIRE[0]+34, FIRE[1]-6)], fill=(150, 100, 60), width=6)
    g.line([(FIRE[0]-34, FIRE[1]-6), (FIRE[0]+34, FIRE[1]+6)], fill=(130, 85, 50), width=6)
    if lv > 0.02:
        for layer, (col, sc) in enumerate((((255, 120, 20), 1.0), ((255, 180, 40), 0.7), ((255, 240, 170), 0.38))):
            pts = []
            hgt = 95 * lv * sc
            wid = 34 * (0.6 + 0.4*lv) * sc
            for k in range(24):
                a = k / 23 * math.pi
                fl = 1 + 0.18*math.sin(t*11 + k*1.7 + layer) + 0.1*math.sin(t*17 + k)
                y = FIRE[1] - math.sin(a)**0.6 * 0 - (hgt*fl if 9 < k < 14 else hgt*fl*(1-abs(k-11.5)/11.5)**1.6)
                x = FIRE[0] - wid*math.cos(a)
                pts.append((x + 6*math.sin(t*7+k), y))
            g.polygon(pts, fill=col)
        # embers glow
    else:
        for k in range(3):
            g.ellipse([FIRE[0]-20+k*15, FIRE[1]-4, FIRE[0]-12+k*15, FIRE[1]+4], fill=(200, 70, 20) if t < 10 else (90, 40, 20))
    # smoke: always faint, strong after each pour and at the end
    smoke_amt = 0.25 + 0.75*max([max(0, 1 - abs(t - (s+(e-s)*0.5)) / 1.2) for s, e in TRIPS] + [min(1, max(0, (t-8.4)/0.8)) * max(0, 1-(t-11)/1.5)])
    for k in range(5):
        ph = (t*0.35 + k/5) % 1
        y = FIRE[1] - 60 - ph*230
        x = FIRE[0] + 18*math.sin(ph*9 + k) + ph*20
        a = int(150 * smoke_amt * (1 - ph))
        g.ellipse([x-10-ph*22, y-10-ph*16, x+10+ph*22, y+10+ph*16], fill=(a//3, a//3, a//3))
    # tears from eye
    for k in range(20):
        t0 = 0.3 + k*0.55
        dt = t - t0
        if 0 <= dt < 0.5 and t0 < 8.0:
            y = EYE_DROP[1] + (POT[1] - 40 - EYE_DROP[1]) * (dt/0.5)**2
            g.ellipse([EYE_DROP[0]-5, y-8, EYE_DROP[0]+5, y+6], fill=(150, 205, 255))
    # tiny figure with bucket
    x, st, u = figure_pos(t)
    fy = POT[1] + 40
    walk = st in ('walk', 'back')
    sw = math.sin(t*14)*10 if walk else 0
    col = (255, 245, 220)
    face_dir = -1 if st in ('walk', 'pour', 'sit') else 1
    if st == 'sit':
        g.ellipse([x-9, fy-58, x+9, fy-40], outline=col, width=3)
        g.line([(x, fy-40), (x, fy-14)], fill=col, width=3)
        g.line([(x, fy-14), (x-16, fy-12), (x-18, fy)], fill=col, width=3)
        g.line([(x, fy-14), (x+14, fy-10), (x+12, fy)], fill=col, width=3)
        g.line([(x, fy-32), (x-14, fy-22)], fill=col, width=3)
        g.rectangle([x+16, fy-14, x+30, fy], outline=col, width=2)
    else:
        g.ellipse([x-9, fy-70, x+9, fy-52], outline=col, width=3)
        g.line([(x, fy-52), (x, fy-24)], fill=col, width=3)
        g.line([(x, fy-24), (x-8+sw, fy)], fill=col, width=3)
        g.line([(x, fy-24), (x+8-sw, fy)], fill=col, width=3)
        bx = x + 22*face_dir
        if st == 'pour':
            tilt = min(1, (u-0.35)/0.1)
            g.line([(x, fy-44), (bx, fy-62)], fill=col, width=3)
            g.polygon([(bx-10, fy-70), (bx+10, fy-74+tilt*4), (bx+6, fy-54), (bx-8, fy-52)], outline=col)
            if 0.38 < u < 0.58:
                for k in range(6):
                    p = ((t*3 + k/6) % 1)
                    wx = bx - 10 + (FIRE[0]+8 - bx + 10)*p
                    wy = fy-70 - 20*math.sin(p*math.pi) + (FIRE[1]-40 - fy + 70)*p
                    g.ellipse([wx-5, wy-5, wx+5, wy+5], fill=(150, 205, 255))
        else:
            g.line([(x, fy-44), (bx, fy-34)], fill=col, width=3)
            g.polygon([(bx-9, fy-36), (bx+9, fy-36), (bx+6, fy-18), (bx-6, fy-18)], outline=col)
            g.line([(bx-9, fy-36), (bx, fy-48), (bx+9, fy-36)], fill=col, width=2)
    glowfx = fx.filter(ImageFilter.GaussianBlur(10))
    arr = np.asarray(img).astype(np.int32) + (np.asarray(glowfx).astype(np.int32)*6)//10
    arr = np.maximum(arr, np.asarray(fx))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    Z = 1.32
    img = img.resize((int(W*Z), int(H*Z)), Image.LANCZOS)
    cx, cy = int(560*Z), int(980*Z)
    img = img.crop((cx-W//2, cy-H//2, cx+W//2, cy+H//2))
    # caption
    if t >= 9.0:
        a = min(1, (t-9.0)/0.3)
        dd = ImageDraw.Draw(img)
        txt = 'Kuch aansu aag bujhane ke liye hote hain.'
        tw = dd.textlength(txt, font=font)
        c = int(220*a)
        band = Image.new('L', (W, H), 0); ImageDraw.Draw(band).rectangle([0, 1610, W, 1740], fill=int(200*a))
        band = band.filter(ImageFilter.GaussianBlur(30))
        img = Image.composite(Image.new('RGB', (W, H)), img, band); dd = ImageDraw.Draw(img)
        dd.text(((W-tw)/2, 1640), txt, font=font, fill=(c, c, c))
    # grain
    n = np.random.default_rng(fi).integers(-4, 5, (H, W, 1))
    arr = np.clip(np.asarray(img).astype(np.int16) + n, 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(f'{OUT}/f{fi:04d}.png', compress_level=1)

lo, hi = int(sys.argv[2]), int(sys.argv[3])
for fi in range(lo, hi):
    draw_frame(fi)
