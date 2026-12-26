"""Steady frames from a few finished ones. Each finished picture is laid on its own true 3D shape (a fine net, one knot per pixel), and that shape is seen again from the camera of the wanted frame. No guessing of motion, no new light per frame.
frame(A, B, u, cam, ball, fov, foc) -> linear BGR picture; A, B = Key objects"""
import numpy as np, cv2, numba as nb, OpenEXR
def chans(fn): return {k: v.pixels for p in OpenEXR.File(fn, separate_channels=True).parts for k, v in p.channels.items()}
@nb.njit(parallel=True, cache=True)
def clean(C, Z):   # a pixel on an outline holds a mix of front and back; give it the colour of its own side, one or two pixels in
    H, W = Z.shape; E = np.zeros((H, W), nb.boolean); O = C.copy()
    for y in nb.prange(1, H - 1):
        for x in range(1, W - 1):
            lo = hi = Z[y, x]
            for a in (-1, 0, 1):
                for b in (-1, 0, 1): lo = min(lo, Z[y + a, x + b]); hi = max(hi, Z[y + a, x + b])
            E[y, x] = hi > lo * 1.05
    for y in nb.prange(2, H - 2):
        for x in range(2, W - 2):
            if not E[y, x]: continue
            s = 0.0; r = g = b = 0.0
            for a in range(-2, 3):
                for c in range(-2, 3):
                    if E[y + a, x + c] or abs(Z[y + a, x + c] / Z[y, x] - 1) > .025: continue
                    w = 1.0 / (a * a + c * c); s += w; r += w * C[y + a, x + c, 0]; g += w * C[y + a, x + c, 1]; b += w * C[y + a, x + c, 2]
            if s > .3: O[y, x, 0] = r / s; O[y, x, 1] = g / s; O[y, x, 2] = b / s
    return O
class Key:
    def __init__(s, col, pos, npz):
        c = chans(col); g = lambda e: next(v for k, v in c.items() if k == e or k.endswith('.' + e)); s.c = np.minimum(np.dstack([g('B'), g('G'), g('R')]).astype(np.float32), 40)
        c = chans(pos); g = lambda e: next(v for k, v in c.items() if k.endswith(e)); s.p = np.dstack([g('Position.X'), g('Position.Y'), g('Position.Z')]).astype(np.float32); s.o = (np.abs(next(v for k, v in c.items() if 'Object Index' in k or 'IndexOB' in k) - 7) < .5)
        z = np.load(npz); s.cam, s.ball, s.fov = z['cam'], z['ball'], float(z['fov']); h, w = s.p.shape[:2]; s.o &= np.linalg.norm(s.p - s.ball[:3, 3].astype('f'), axis=2) < 1.4
        sky = np.abs(s.p).sum(2) == 0; f = h / 2 / np.tan(s.fov / 2); y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.dstack([(x + .5 - w / 2) / f, -(y + .5 - h / 2) / f, -np.ones_like(x)]) @ s.cam[:3, :3].T.astype(np.float32); s.p = np.where(sky[..., None], s.cam[:3, 3].astype(np.float32) + 3e3 * d, s.p).astype(np.float32)
        q = (s.p - s.cam[:3, 3].astype('f')) @ s.cam[:3, :3].astype('f'); s.z = -q[..., 2]; s.c = clean(s.c, s.z)
@nb.njit(parallel=True, fastmath=True, cache=True)
def project(P, O, R, T, Rb, Tb, f, w, h, S):
    H, W = P.shape[:2]; Q = np.empty((H, W, 3), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            a, b, c = P[y, x]
            if O[y, x]: a, b, c = Rb[0, 0] * a + Rb[0, 1] * b + Rb[0, 2] * c + Tb[0], Rb[1, 0] * a + Rb[1, 1] * b + Rb[1, 2] * c + Tb[1], Rb[2, 0] * a + Rb[2, 1] * b + Rb[2, 2] * c + Tb[2]
            a -= T[0]; b -= T[1]; c -= T[2]; X = R[0, 0] * a + R[1, 0] * b + R[2, 0] * c; Y = R[0, 1] * a + R[1, 1] * b + R[2, 1] * c; Z = -(R[0, 2] * a + R[1, 2] * b + R[2, 2] * c)
            if Z < .05: Q[y, x, 2] = -1; continue
            Q[y, x, 0] = (X / Z * f + w / 2) * S - .5; Q[y, x, 1] = (-Y / Z * f + h / 2) * S - .5; Q[y, x, 2] = Z
    return Q
@nb.njit(parallel=True, cache=True)
def joined(Z, O):   # is the little square of four knots one surface? straight slopes yes, steps in depth no
    H, W = Z.shape; J = np.zeros((H, W), nb.boolean)
    for y in nb.prange(1, H - 2):
        for x in range(1, W - 2):
            z0 = Z[y, x]; a = 1 / z0; b = 1 / Z[y, x + 1]; c = 1 / Z[y + 1, x]; d = 1 / Z[y + 1, x + 1]; t = .012 * max(a, b, c, d) 
            sx = min(abs(a - 1 / Z[y, x - 1]), abs(1 / Z[y, x + 2] - b)); sy = min(abs(a - 1 / Z[y - 1, x]), abs(1 / Z[y + 2, x] - c))
            J[y, x] = O[y, x] == O[y + 1, x + 1] and O[y, x + 1] == O[y + 1, x] and abs(a - b) < t + 1.6 * sx and abs(c - d) < t + 1.6 * sx and abs(a - c) < t + 1.6 * sy and abs(b - d) < t + 1.6 * sy
    return J
@nb.njit(parallel=True, cache=True)
def raster(Q, C, J, Z0, G, W, H, nt):
    col = np.zeros((H, W, 3), np.float32); zb = np.full((H, W), 1e9, np.float32); h, w = J.shape
    for t in nb.prange(nt):   # each worker owns a band of the picture
        Y0 = H * t // nt; Y1 = H * (t + 1) // nt
        for y in range(h - 1):
            for x in range(w - 1):
                if not J[y, x]:   # a step in depth: each knot covers only its own small square, just behind real surfaces
                    for i0, j0 in ((y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)):
                        z = Q[i0, j0, 2]
                        if z < 0: continue
                        g = min(.62 * G * Z0[i0, j0] / z, 6.0); z *= 1.004; ax = Q[i0, j0, 0]; ay = Q[i0, j0, 1]
                        for py in range(max(Y0, int(np.ceil(ay - g))), min(Y1 - 1, int(np.floor(ay + g))) + 1):
                            for px in range(max(0, int(np.ceil(ax - g))), min(W - 1, int(np.floor(ax + g))) + 1):
                                if z < zb[py, px]:
                                    zb[py, px] = z
                                    for e in range(3): col[py, px, e] = C[i0, j0, e]
                    continue
                ya = min(Q[y, x, 1], Q[y, x + 1, 1], Q[y + 1, x, 1], Q[y + 1, x + 1, 1]); yb = max(Q[y, x, 1], Q[y, x + 1, 1], Q[y + 1, x, 1], Q[y + 1, x + 1, 1])
                if yb < Y0 or ya >= Y1 or yb - ya > 60: continue
                for k in range(2):
                    i0, j0 = (y, x) if k == 0 else (y + 1, x + 1); i1, j1 = y, x + 1; i2, j2 = y + 1, x
                    z0, z1, z2 = Q[i0, j0, 2], Q[i1, j1, 2], Q[i2, j2, 2]
                    if z0 < 0 or z1 < 0 or z2 < 0: continue
                    ax, ay, bx, by, cx, cy = Q[i0, j0, 0], Q[i0, j0, 1], Q[i1, j1, 0], Q[i1, j1, 1], Q[i2, j2, 0], Q[i2, j2, 1]; D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                    if D * (1 if k == 0 else -1) <= 1e-6: continue
                    for py in range(max(Y0, int(np.ceil(min(ay, by, cy)))), min(Y1 - 1, int(np.floor(max(ay, by, cy)))) + 1):
                        for px in range(max(0, int(np.ceil(min(ax, bx, cx)))), min(W - 1, int(np.floor(max(ax, bx, cx)))) + 1):
                            v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / D; q = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / D; r = 1 - v - q
                            if v < -1e-4 or q < -1e-4 or r < -1e-4: continue
                            z = 1 / (r / z0 + v / z1 + q / z2)
                            if z < zb[py, px]:
                                zb[py, px] = z
                                for e in range(3): col[py, px, e] = r * C[i0, j0, e] + v * C[i1, j1, e] + q * C[i2, j2, e]
    return col, zb
def seen(K, cam, ball, fov, S=2):
    h, w = K.z.shape
    if not hasattr(K, 'j'): K.j = joined(K.z, K.o)
    B = (ball @ np.linalg.inv(K.ball)); Q = project(K.p, K.o, cam[:3, :3].astype(np.float32), cam[:3, 3].astype(np.float32), B[:3, :3].astype(np.float32), B[:3, 3].astype(np.float32), np.float32(h / 2 / np.tan(fov / 2)), w, h, S); return raster(Q, K.c, K.j, K.z, np.float32(S), w * S, h * S, 8)
def level(ca, za, cb, zb, n=16):
    """how much brighter picture B is than A, place by place, from what both can see; sky and solid things apart. log ratio at 1/n size"""
    both = (np.abs(za - zb) < .03 * za) & (za < 1e8); out = []
    for sky in (0, 1):
        m = (both & ((za > 1e3) == bool(sky))).astype(np.float32); h, w = m.shape; q = lambda x: cv2.resize(x, (w // n, h // n), interpolation=cv2.INTER_AREA); M = q(m); A = q(np.minimum(ca, 4) * m[..., None]); B = q(np.minimum(cb, 4) * m[..., None]); g = np.zeros_like(A)
        for sg in (200, 40, 14, 5):   # wide first, nearer where enough is seen
            b = lambda x: cv2.GaussianBlur(x, (0, 0), sg, borderType=cv2.BORDER_REFLECT)
            k = b(M)[..., None]; r = np.log((b(B) + 1e-4 * k + 1e-7) / (b(A) + 1e-4 * k + 1e-7)); t = np.clip(k * 4, 0, 1); g = g * (1 - t) + r * t
        out.append(np.clip(g, -1.6, 1.6).astype(np.float32))
    return np.stack(out)
@nb.njit(parallel=True, cache=True)
def merge(ca, za, cb, zb, u, L):   # where only one picture sees a place, its light is brought to the moment by the level field, so no pale or dark copies of the gates appear
    H, W = za.shape; o = np.zeros((H, W, 3), np.float32); Z = np.empty((H, W), np.float32); _, lh, lw, _ = L.shape
    for y in nb.prange(H):
        fy = min(max((y + .5) * lh / H - .5, 0), lh - 1.001); y0 = int(fy); fy -= y0
        for x in range(W):
            a, b = za[y, x], zb[y, x]
            if a > 1e8 and b > 1e8: Z[y, x] = -1; continue
            wa = 1 - u if a < 1e8 else 0.0; wb = u if b < 1e8 else 0.0
            if a < b * .97: wb = 0.0; wa = 1.0
            elif b < a * .97: wa = 0.0; wb = 1.0
            s = wa + wb
            if s <= 0: wa, wb = (1.0, 0.0) if a < 1e8 else (0.0, 1.0); s = 1.0
            z = a if wa >= wb else b; Z[y, x] = z; p = 0.0
            if wa == 0: p = -(1 - u)
            elif wb == 0: p = u
            if p != 0:
                fx = min(max((x + .5) * lw / W - .5, 0), lw - 1.001); x0 = int(fx); fx -= x0; k = 1 if z > 1e3 else 0
            for e in range(3):
                v = (wa * ca[y, x, e] + wb * cb[y, x, e]) / s
                if p != 0: v *= np.exp(p * ((1 - fy) * ((1 - fx) * L[k, y0, x0, e] + fx * L[k, y0, x0 + 1, e]) + fy * ((1 - fx) * L[k, y0 + 1, x0, e] + fx * L[k, y0 + 1, x0 + 1, e])))
                o[y, x, e] = v
    return o, Z
@nb.njit(cache=True)
def fill_(C, Z):   # what no finished picture has seen takes the colour of the farther side of the gap, line by line
    H, W = Z.shape
    for y in range(H):
        x = 0
        while x < W:
            if Z[y, x] >= 0: x += 1; continue
            a = x
            while x < W and Z[y, x] < 0: x += 1
            l, r = a - 1, x
            if l < 0 and r >= W: continue
            if l < 0 or (r < W and Z[y, r] >= Z[y, l]): s = r
            else: s = l
            for k in range(a, x):
                Z[y, k] = Z[y, s]
                for e in range(3): C[y, k, e] = C[y, s, e]
    return C, Z
def fill(C, Z):   # smooth, from the farther side, so no streaks
    m = Z < 0
    if not m.any(): return C, Z
    C, Z = fill_(C, Z); k = cv2.dilate(m.astype(np.uint8), np.ones((3, 3))).astype(np.float32)[..., None]; b = cv2.blur(C, (5, 15)); return np.where(m[..., None], b, C).astype(np.float32), Z
def frame(A, B, u, cam, ball, fov, foc, dof=True, S=2):
    a = seen(A, cam, ball, fov, S)
    if B is None: c, z = a[0], np.where(a[1] > 1e8, -1, a[1]).astype(np.float32)
    else: b = seen(B, cam, ball, fov, S); c, z = merge(a[0], a[1], b[0], b[1], np.float32(u), level(a[0], a[1], b[0], b[1]))
    hole = float((z < 0).mean()); c, z = fill(c, z); h, w = A.z.shape; return (lens(c, z, fov, foc, w, h) if dof else cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA)), z, hole
def disc(r): n = int(np.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return k / k.sum()
def lens(c, z, fov, foc, w, h, stop=.875):
    """soft background and foreground, as from a wide-open cinema lens; worked out from depth, so it never shimmers"""
    f = .018 / np.tan(fov / 2); R = f / stop * f / (foc - f) / .036 * h / 2; coc = R * (z - foc) / np.maximum(z, .3); coc = np.clip(coc, -R * 3, R); L = [R * q for q in (1, .72, .48, .28, .12)]; edge = [R * 9, *[(a + b) / 2 for a, b in zip(L, L[1:])], .8]
    out = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w, 1), np.float32); c = np.minimum(c, 8); A = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA)   # outlines are averaged from 2x, so they stay smooth and do not crawl
    def put(m, r):
        nonlocal out
        m = m.astype(np.float32)
        if m.max() == 0: return
        cm = A(c * m[..., None]); a = A(m)
        if r > .7: k = disc(r); cm = cv2.filter2D(cm, -1, k, borderType=2); a = cv2.filter2D(a, -1, k, borderType=2)
        a = a[..., None]
        out = out * (1 - a) + cm; al[:] = al * (1 - a) + a
    for i, r in enumerate(L): put((coc <= edge[i]) & (coc > (edge[i + 1] if i < 4 else .8)), r)
    put(np.abs(coc) <= .8, 0)
    for r0, r1 in ((.8, R * .5), (R * .5, R * 1.1), (R * 1.1, R * 2), (R * 2, 1e9)): put((coc < -r0) & (coc >= -r1), min((r0 + r1) / 2, R * 2.5))
    return out / np.maximum(al, 1e-3)
