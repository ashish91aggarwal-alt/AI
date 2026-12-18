"""Auto-framing gate for circle shots: detect faces in each stock clip (YuNet), then pick the circle position
and the clip scale/shift so no face falls under the circle, the badge or the caption band.
usage: autoframe.py plan.json  (writes circ/cz/cdx/cdy into each clip shot, prints a report)"""
import sys, json, cv2, numpy as np
P = json.load(open(sys.argv[1])); W, H = 1080, 1920
det = cv2.FaceDetectorYN.create('face_yunet.onnx', '', (540, 960), 0.6)
CAP = (60, 1380, 1020, 1640)                       # caption band
def heads(path, t0, dur):
    c = cv2.VideoCapture(path); fps = c.get(5); out = []
    for t in np.linspace(t0, t0 + dur, 7):
        c.set(1, int(t * fps)); ok, f = c.read()
        if not ok: continue
        f = cv2.resize(f, (540, 960)); r = det.detect(f)[1]
        for x, y, w, h in ([] if r is None else r[:, :4] * 2):
            out.append((x - .3 * w, y - .55 * h, x + 1.3 * w, y + 1.35 * h))   # head incl. hair + chin
    return out
def ov(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
for sh in P['shots']:
    if sh['mode'] != 'circle' or 'clip' not in sh: continue
    hb = heads(sh['clip'], sh.get('in', 0), sh['t1'] - sh['t0'])
    has_badge = any(sh['t0'] <= b['t0'] < sh['t1'] for b in P['badges'])
    best = None
    for z in (1.0, 1.12, 1.25, 1.4, 1.55):
        rng = (z - 1) * W / 2; rngy = (z - 1) * H / 2
        for dx in np.linspace(-rng, rng, 7):
            for dy in np.linspace(-rngy, rngy, 9):
                tx, ty = W / 2 * (1 - z) + dx, H / 2 * (1 - z) + dy
                T = [(x0 * z + tx, y0 * z + ty, x1 * z + tx, y1 * z + ty) for x0, y0, x1, y1 in hb]
                for cxp, cyp in ((540, 330), (290, 330), (790, 330), (290, 1050), (790, 1050), (540, 1050)):
                    D = 500; C = (cxp - D / 2 - 40, cyp - D / 2 - 40, cxp + D / 2 + 40, cyp + D / 2 + 40)
                    bx0 = min(max(30, cxp - 250), W - 530); Bd = (bx0, cyp + D / 2 + 20, bx0 + 500, cyp + D / 2 + 150) if cyp < 900 else (bx0, cyp - D / 2 - 150, bx0 + 500, cyp - D / 2 - 20)
                    cost = (z - 1) * 300 + (abs(dx) + abs(dy)) * .02 + (0 if cxp == 540 else 40) + (0 if cyp < 900 else 120)
                    for b in T:
                        area = (b[2] - b[0]) * (b[3] - b[1]) + 1
                        cost += 1000 * ov(b, C) / area + (600 * ov(b, Bd) / area if has_badge else 0) + 150 * ov(b, CAP) / area
                        vis = ov(b, (0, 0, W, H)) / area; cost += 300 * (1 - vis)
                    if best is None or cost < best[0]: best = (cost, z, dx, dy, cxp, cyp)
    if hb:
        c, z, dx, dy, cxp, cyp = best; sh.update(cz=round(z, 2), cdx=round(float(dx)), cdy=round(float(dy)), circ=[cxp, cyp, 500])
        print(f"{sh['clip'].split('/')[-1]:22s} faces={len(hb):2d} -> circle ({cxp},{cyp}) zoom {z} shift ({dx:.0f},{dy:.0f}) residual cost {c:.0f}")
    else:
        sh['circ'] = [540, 330, 500]; print(f"{sh['clip'].split('/')[-1]:22s} no faces -> centre circle")
json.dump(P, open(sys.argv[1], 'w'), indent=0)
