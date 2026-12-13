# Code-drawn 2D "karma never forgets" bird & ants preview v2 (12 s, 1080x1920, 30 fps). PIL + ffmpeg only.
# Font: Kalam Bold (OFL, google/fonts) for the marker look.
import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 12.0
FK = os.path.join(OUT, "Kalam.ttf")
F = lambda s: ImageFont.truetype(FK, s)
BLK = (25, 22, 20)

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def hill_y(x): return 1330 - 0.18 * (x - 540) + 18 * math.sin(x / 140)  # sloped hill, lower on the left... rises to right? keep gentle

def scene1_bg(d):
    d.rectangle([0, 0, W, H], fill=(244, 243, 238))
    pts = [(x, 1380 + 0.12 * x + 15 * math.sin(x / 160)) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, H), (0, H)], fill=(160, 180, 130))
    d.line(pts, fill=BLK, width=5)
def ground(x): return 1380 + 0.12 * x + 15 * math.sin(x / 160)

def ant(d, x, y, s=1.0, ph=0.0, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    r = 9 * s
    for j in (-1, 0, 1):
        sw = math.sin(ph + j) * 5 * s
        d.line([P(j * r * 1.1, 0), P(j * r * 1.1 - 6 * s + sw, 13 * s)], fill=BLK, width=max(2, int(2 * s)))
        d.line([P(j * r * 1.1, 0), P(j * r * 1.1 + 6 * s - sw, -13 * s)], fill=BLK, width=max(2, int(2 * s)))
    for k, dx in enumerate((-2.1, 0, 2.1)):
        rr = r * (1.1 if k != 1 else 0.75); c = P(dx * r, 0)
        d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=BLK)

def bird(d, dip, swallow):
    # big brown bird low-left, facing right; dip 0..1 head down; swallow bulge 0..1
    cx, cy, S = 380, 1180, 2.4
    Q = lambda x, y: (cx + x * S, cy + y * S)
    E = lambda x0, y0, x1, y1, **k: d.ellipse([*Q(x0, y0), *Q(x1, y1)], **k)
    for lx in (-20, 25):
        d.line([Q(lx, 40), Q(lx + 5, 85)], fill=(90, 70, 50), width=10)
    d.polygon([Q(-60, -10), Q(-150, -40), Q(-140, 15)], fill=(110, 80, 55), outline=BLK)
    E(-75, -50, 70, 50, fill=(160, 118, 82), outline=BLK, width=6)
    E(-50, -5, 45, 45, fill=(205, 175, 135))
    E(-55, -40, 35, 15, fill=(130, 95, 65), outline=BLK, width=4)
    hx, hy = 75 + dip * 35, -45 + dip * 75
    neck = 12 + swallow * 10
    d.line([Q(45, -20), Q(hx, hy)], fill=(160, 118, 82), width=int(neck * S * 2))
    E(hx - 32, hy - 30, hx + 32, hy + 30, fill=(160, 118, 82), outline=BLK, width=6)
    E(hx + 5, hy - 15, hx + 19, hy - 1, fill=BLK)
    tip = Q(hx + 72, hy + 12 + dip * 12)
    d.polygon([Q(hx + 26, hy - 8), tip, Q(hx + 26, hy + 14)], fill=(60, 50, 40), outline=BLK)
    return tip

SKEL_BONES = []
def skeleton(d, col, w):
    cx, cy, S = 540, 1080, 1.9
    Q = lambda x, y: (cx + x * S, cy + y * S)
    pts = []
    d.line([Q(-220, 10), Q(120, 0)], fill=col, width=w + 4); pts += [(-220 + i * 34, 10 - i) for i in range(11)]
    for i in range(6):
        x = -130 + i * 40
        d.arc([*Q(x - 30, -45), *Q(x + 30, 55)], 190, 350, fill=col, width=w); pts.append((x, -40))
    d.line([Q(-60, -5), Q(-170, -90), Q(-260, -60)], fill=col, width=w, joint="curve"); pts += [(-170, -90), (-260, -60)]
    d.ellipse([*Q(115, -45), *Q(195, 35)], outline=col, width=w); pts.append((155, -40))
    d.ellipse([*Q(150, -20), *Q(178, 8)], fill=col)
    d.polygon([Q(192, -12), Q(275, 8), Q(190, 18)], outline=col, width=max(2, w // 2))
    for lx in (-40, 20):
        d.line([Q(lx, 10), Q(lx + 25, 60), Q(lx + 50, 62)], fill=col, width=w); pts += [(lx + 25, 60)]
    return [Q(*p) for p in pts], Q

def type_on(img, lines, y, size, t0, t, per=1.0, a=1.0):
    d = ImageDraw.Draw(img); f = F(size)
    for i, ln in enumerate(lines):
        k = ease((t - t0 - i * per) / per) if per else 1
        n = int(round(len(ln) * k))
        w = d.textlength(ln, font=f)
        if n: d.text(((W - w) / 2, y), ln[:n], font=f, fill=BLK)
        y += int(size * 1.15)

skel_cache = {}
def skel_layer():
    if "l" not in skel_cache:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); skeleton(ImageDraw.Draw(g), (240, 110, 50, 255), 34)
        g = g.filter(ImageFilter.GaussianBlur(28))
        g.putalpha(g.getchannel("A").point(lambda v: int(v * 0.55)))
        l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
        pts, _ = skeleton(ld, BLK, 16)
        skeleton(ld, (255, 255, 255, 255), 8)
        skel_cache["l"] = (g, l, pts)
    return skel_cache["l"]

def frame(t):
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(img)
    if t < 3.0:
        scene1_bg(d)
        cyc = (t % 1.5) / 1.5  # dip 0-0.4, up 0.4-0.7, swallow 0.7-1
        dip = ease(cyc / 0.35) if cyc < 0.4 else 1 - ease((cyc - 0.4) / 0.3)
        sw = math.sin(math.pi * max(0, (cyc - 0.7) / 0.3)) if cyc > 0.7 else 0
        tip = bird(d, dip, sw)
        if 0.3 < cyc < 0.75:
            ant(d, tip[0] - 10, tip[1], 1.0, t * 30, 0.6)
        for i in range(5):
            x = 1060 - ((t * 110 + i * 85) % 420)
            ant(d, x, ground(x) - 10, 1.0, t * 20 + i, math.atan(0.12))
        type_on(img, ["Jab chidiya zinda thi,", "cheentiyan khaati thi…"], 330, 78, 0.1, t, 1.0)
    elif t < 10.0:
        tt = t - 3.0
        g, l, pts = skel_layer(); img.alpha_composite(g); img.alpha_composite(l); d = ImageDraw.Draw(img)
        n = int(6 + 14 * ease(tt / 3))
        for i in range(n):
            a = pts[i % len(pts)]; b = pts[(i + 1) % len(pts)]
            u = (tt * 0.25 + i * 0.37) % 1
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            ant(d, x, y - 6, 0.75, tt * 18 + i, math.atan2(b[1] - a[1], b[0] - a[0]))
        if t < 6.6:
            type_on(img, ["Jab mari,", "cheentiyon ne use khaaya."], 330, 78, 3.1, t, 1.0)
        else:
            k = ease((t - 6.6) / 0.35); s = int(130 * (1.12 - 0.12 * k))
            f = F(s); y = 300
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for ln in ["KARMA", "KABHI NAHI", "BHOOLTA"]:
                w = ld.textlength(ln, font=f); ld.text(((W - w) / 2, y), ln, font=f, fill=BLK + (int(255 * k),)); y += int(s * 1.05)
            img.alpha_composite(lay)
    else:
        tt = t - 10.0
        d.rectangle([0, 0, W, H], fill=(25, 15, 40))
        for i in range(40):
            x = (i * 271) % W; y = (i * 613) % H; r = 2 + (i % 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 215, 120))
        f = F(74); y = 560
        for ln, c in [("Karma aaj theek karein,", (255, 255, 255)), ("kal na bhugtein.", (255, 255, 255))]:
            w = d.textlength(ln, font=f); d.text(((W - w) / 2, y), ln, font=f, fill=c); y += 90
        f2 = F(64)
        w = d.textlength("Consultation:", font=f2); d.text(((W - w) / 2, 940), "Consultation:", font=f2, fill=(255, 210, 60))
        d.rounded_rectangle([150, 1050, 930, 1200], 75, fill=(37, 211, 102))
        w = d.textlength("WhatsApp 70429 07118", font=f2); d.text(((W - w) / 2, 1080), "WhatsApp 70429 07118", font=f2, fill="white")
        f3 = F(48); w = d.textlength("Tarot Talk By Sakshi", font=f3); d.text(((W - w) / 2, 1500), "Tarot Talk By Sakshi", font=f3, fill=(220, 200, 255))
    return img.convert("RGB")

def main():
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(DUR),
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                          os.path.join(OUT, "preview.mp4")], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "8", "-i", os.path.join(OUT, "preview.mp4"), "-frames:v", "1", os.path.join(OUT, "poster.jpg")])

if __name__ == "__main__":
    main()
