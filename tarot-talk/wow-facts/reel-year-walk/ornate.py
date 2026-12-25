"""Carved temple ornament as geometry: flame scrolls, lotus rings, beads, garlands. Every function returns (vertices, faces)."""
import math, numpy as np
from hworld import arch
pi = math.pi
class M:
    def __init__(s): s.V, s.F, s.n = [], [], 0
    def add(s, V, F, m=None):
        V = np.asarray(V, float)
        if m is not None: V = V @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
        s.V.append(V); s.F += [tuple(i + s.n for i in f) for f in F]; s.n += len(V); return s
    def out(s): return np.concatenate(s.V), s.F
def strip(p, ang, L, w, bend, h, n=20, base=0.0, tip=.75):
    """one carved leaf: a ridged ribbon that follows a bending line in the x-z plane, standing out towards -y"""
    P, T = [np.array(p, float)], [ang]; s = np.linspace(0, 1, n + 1)
    for i in range(n): a = ang + bend(s[i + 1]); P.append(P[-1] + L / n * (1 - .45 * s[i]) * np.array((math.cos(a), math.sin(a)))); T.append(a)
    q = np.array((-1, -.72, -.42, -.18, 0, .18, .42, .72, 1.0)); prof = np.array((0, .62, .80, .58, 1.0, .58, .80, .62, 0)); V = []
    for i in range(n + 1):
        ww = w * (math.sin(pi * min(1, .12 + s[i] * .88)) ** .8 * (1 - .35 * s[i])) + .002; nx, nz = -math.sin(T[i]), math.cos(T[i])
        for a, b in zip(q, prof): V.append((P[i][0] + nx * ww * a, -(base + h * b * (ww / w) ** .7), P[i][1] + nz * ww * a))
    k = len(q); return V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], P, T
def flame(m, p, a, L, side, h=.085):
    """one tongue of the prabhavali: an S-shaped flame with curls rolling off both sides"""
    S = lambda s: side * (1.0 * math.sin(pi * 1.15 * s) - .35 * s); V, F, P, T = strip(p, a, L, L * .085, S, h, 26); m.add(V, F)
    for f, d, l, t in ((.06, -1, .66, 5.6), (.16, 1, .60, 5.8), (.36, -1, .50, 5.6), (.48, 1, .42, 5.4), (.66, -1, .28, 5.0)):
        i = int(f * 26); d *= side; V, F, *_ = strip(P[i], T[i] + d * .42, L * l, L * .044, lambda s, d=d, t=t: d * t * s ** 1.5, h * .8, 20, .008); m.add(V, F)
        V, F = ball(6, 4); c = _[0][-1]; m.add(V, F, mat((c[0], -.05, c[1]), L * .040))
def mat(t, s=1.0, r=None):
    a = np.eye(4); a[:3, :3] = (np.eye(3) if r is None else np.asarray(r)) * s; a[:3, 3] = t; return a
def rz(a): c, s = math.cos(a), math.sin(a); return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
def ball(nu=8, nv=5):
    V = [(math.sin(pi * j / nv) * math.cos(2 * pi * i / nu), math.sin(pi * j / nv) * math.sin(2 * pi * i / nu), math.cos(pi * j / nv)) for j in range(nv + 1) for i in range(nu)]
    return V, [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv) for i in range(nu)]
def lathe(prof, seg=40, flute=0, nf=16):
    V = [(r * (1 - fl * flute * (.5 + .5 * math.cos(2 * pi * i / seg * nf))) * math.cos(2 * pi * i / seg), r * (1 - fl * flute * (.5 + .5 * math.cos(2 * pi * i / seg * nf))) * math.sin(2 * pi * i / seg), z) for r, z, *f in prof for fl in [f[0] if f else 0] for i in range(seg)]
    return V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
def beads(m, r, z, n, s):
    V, F = ball(7, 4)
    for i in range(n): a = 2 * pi * i / n; m.add(V, F, mat((r * math.cos(a), r * math.sin(a), z), s))
def lotus(m, r, z, n, hgt, up=1, lean=.35):
    """ring of lotus petals round a pillar"""
    for i in range(n):
        a = 2 * pi * i / n; V = []; K, J = 7, 6
        for j in range(J + 1):
            t = j / J; wd = 2 * pi * r / n * .52 * math.sin(pi * (.22 + .78 * t) ** 1.0) ** .7 * (1 if t < .98 else .1); out = r + lean * hgt * t ** 2
            for k in range(K): q = k / (K - 1) * 2 - 1; V.append((out + .030 * (1 - q * q) * (1 - .3 * t) + .010 * math.cos(q * pi * 2) * (1 - t), q * wd, z + up * hgt * t))
        m.add(V, [(j * K + k, j * K + k + 1, (j + 1) * K + k + 1, (j + 1) * K + k) for j in range(J) for k in range(K - 1)], mat((0, 0, 0), 1, rz(a)))
def sweep(m, pts, r, seg=12, scales=0):
    pts = [np.array(p, float) for p in pts]; V = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); nrm = np.array((-d[2], 0, d[0]))
        for k in range(seg): a = 2 * pi * k / seg; rr = r * (1 + scales * (((i + (k % 2)) % 2) - .5)); V.append(p + rr * (nrm * math.cos(a) + np.array((0, 1, 0)) * math.sin(a)))
    m.add(V, [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(pts) - 1) for k in range(seg)])
def along(pts, n):
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])], 1)
HC, PX = 2.75, 1.98
def gate_gold(broken=0, seed=0):
    r = np.random.default_rng(seed); one = M(); W, RI = 3.45, 1.45
    body = along(arch(W + .80, RI + .42, 9, 0), 241)
    for off, rad, sc in ((0, .070, .16),): sweep(one, [(x, -.13, HC + z) for x, z in body], rad, 14, sc)
    for d_, rad in ((-.115, .020), (.10, .024)):
        q = along(arch(W + .80 + 2 * d_, RI + .42 + d_, 9, 0), 121); sweep(one, [(x, -.20, HC + z) for x, z in q], rad, 8)
    q = along(arch(W + .06, RI + .03, 9, 0), 95); V, F = ball(7, 4)
    for x, z in q: one.add(V, F, mat((x, -.215, HC + z), .021))
    # running scroll on the stone band
    q = along(arch(W + .36, RI + .19, 9, 0), 41)
    for i in range(1, 40):
        d = q[min(i + 1, 40)] - q[i - 1]; a = math.atan2(d[1], d[0]); s = 1 if i % 2 else -1; V, F, *_ = strip(q[i] + (0, HC), a + s * .75, .33, .024, lambda t, s=s: -s * 5.6 * t ** 1.7, .035, 16, .205); one.add(V, F)
    # flames, bigger towards the top
    n = 23; fl = along(arch(W + .98, RI + .50, 9, 0), n) + (0, HC)
    for lay, (k0, k1, off) in enumerate(((1.0, 1.0, 0), (.60, .60, .03))):
        for i in range(n if lay == 0 else n - 1):
            if broken and r.random() < broken: continue
            p = fl[i] if lay == 0 else (fl[i] + fl[i + 1]) / 2; u = (i + .5 * lay) / (n - 1) * 2 - 1; a = pi / 2 - u * 1.28 if abs(u) > .02 else pi / 2; L = (.62 + .62 * (1 - abs(u)) ** 1.2) * k0; side = 1 if u < 0 else -1; b = one.n; flame(one, p, a - side * .12, L * r.uniform(.94, 1.06), side); 
            if off: one.V[-1] = one.V[-1]
    V, F = one.out(); V[:, 1] += -.02; back = V * np.array((1, -1, 1)); g = M(); g.add(V, F); g.add(back, [f[::-1] for f in F])
    for s in (-1, 1):   # pillars
        c = M()
        for z, rad in ((.62, .245), (1.02, .212), (1.12, .212), (1.86, .200), (1.96, .200), (2.34, .215)): c.add(*lathe([(rad - .012, z - .030), (rad + .022, z - .022), (rad + .032, z), (rad + .022, z + .022), (rad - .012, z + .030)], 40))
        for z, rad in ((1.07, .222), (1.91, .210)): beads(c, rad, z, 30, .019)
        lotus(c, .255, .44, 14, .17); lotus(c, .255, .43, 14, .11, -1); lotus(c, .205, 2.38, 14, .22, 1, .55); beads(c, .335, 2.62, 32, .020)
        for k in range(8):   # upright scroll panels on the shaft
            a = 2 * pi * (k + .5) / 8; t = M()
            for d in (-1, 1):
                V, F, *_ = strip((0, 1.20), pi / 2 + d * .35, .30, .018, lambda x, d=d: d * 4.8 * x ** 1.5 - d * .4, .022, 14); t.add(V, F); V, F, *_ = strip((0, 1.50), pi / 2 + d * .35, .30, .018, lambda x, d=d: d * 4.8 * x ** 1.5 - d * .4, .022, 14); t.add(V, F)
            V, F = t.out(); V[:, 1] -= .196; c.add(V, F, mat((0, 0, 0), 1, rz(a)))
        V, F = c.out(); g.add(V, F, mat((s * PX, 0, 0)))
    for f in (-1, 1):   # lotus medal for the year number
        t = M(); lotus(t, .275, 0, 18, .16, 1, .9); t.add(*lathe([(.30, 0), (.30, .045), (.275, .055), (.262, .045), (.262, .03)], 48)); beads(t, .30, .05, 40, .014); V, F = t.out(); V = np.stack([V[:, 0], -V[:, 2] * .55, V[:, 1]], 1)
        if f > 0: V = V * np.array((1, -1, 1)); F = [x[::-1] for x in F]
        g.add(V, F, mat((0, -.235 if f < 0 else .235, HC + 1.45 + .20)))
    return g.out()
def pillar_stone():
    return [(.0, 2.75), (.36, 2.75), (.36, 2.68), (.31, 2.64), (.30, 2.60), (.205, 2.40), (.20, 2.34), (.19, 2.2, 1), (.19, 1.20, 1), (.20, 1.12), (.205, .62), (.25, .58), (.27, .46), (.24, .36), (.33, .32), (.33, .28)]
def garland(seed=0):
    """marigold strings from the pillars to the top of the arch, with hanging ends"""
    r = np.random.default_rng(seed); P = []
    def cat(a, b, sag, n):
        for t in np.linspace(0, 1, n): P.append((a[0] + (b[0] - a[0]) * t, -.30 + r.normal(0, .006), a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t)))
    for s in (-1, 1):
        cat((s * 1.72, HC + .02), (s * .92, HC + 1.02), .34, 26); cat((s * .92, HC + 1.02), (0, HC + 1.33), .30, 24)
        for x, z, L in ((1.72, HC, .95), (.92, HC + 1.0, .62)): cat((s * x, z), (s * x, z - L), 0, int(L / .055))
    return P
