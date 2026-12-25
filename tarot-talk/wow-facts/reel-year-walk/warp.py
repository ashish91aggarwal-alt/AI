"""Frames between two finished ones, rebuilt from exact depth. A 1-sample render gives each pixel's place in the world; that place is looked up in the finished frame before and after.
between(pos, M, keyA, MA, posA, keyB, MB, posB, u, fov) ; pictures are linear float BGR, positions HxWx3, M = 4x4 camera"""
import cv2, numpy as np, OpenEXR
def load_pos(fn):
    c = {k: v for p in OpenEXR.File(fn, separate_channels=True).parts for k, v in p.channels.items()}; g = lambda e: next(v.pixels for k, v in c.items() if k.endswith('Position.' + e)); return np.dstack([g('X'), g('Y'), g('Z')]).astype(np.float32)
def rays(M, h, w, fov):
    f = h / 2 / np.tan(fov / 2); y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.dstack([(x + .5 - w / 2) / f, -(y + .5 - h / 2) / f, -np.ones_like(x)]); return d @ M[:3, :3].T.astype(np.float32)
def look(P, M, h, w, fov):
    f = h / 2 / np.tan(fov / 2); q = (P - M[:3, 3].astype(np.float32)) @ M[:3, :3].astype(np.float32); z = np.maximum(-q[..., 2], 1e-3); return (q[..., 0] / z * f + w / 2 - .5).astype(np.float32), (-q[..., 1] / z * f + h / 2 - .5).astype(np.float32), z
def fill_sky(P, M, fov): sky = np.abs(P).sum(2) == 0; Q = P.copy(); Q[sky] = (M[:3, 3] + 1e5 * rays(M, *P.shape[:2], fov)[sky]); return Q.astype(np.float32)
def one(P, key, MK, PK, fov, gap=2.0):   # gap: metres to something nearer that would spoil the pixel
    h, w = key.shape[:2]; X, Y, z = look(P, MK, h, w, fov); c = cv2.remap(key, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    zk = look(PK, MK, h, w, fov)[2]; lo = cv2.erode(zk, np.ones((3, 3), np.uint8)); hi = cv2.dilate(zk, np.ones((3, 3), np.uint8))
    a = cv2.remap(lo, X, Y, 0, borderValue=-1); b = cv2.remap(hi, X, Y, 0, borderValue=-1); ok = (z > a * .985) & (z < b * 1.015) & (X > 0) & (X < w - 1) & (Y > 0) & (Y < h - 1); near = cv2.remap(cv2.erode(zk, np.ones((7, 7), np.uint8)), X, Y, 0, borderValue=-1); clean = z - near < gap   # a pixel beside something nearer carries its colour: use it only if nothing better exists
    return np.maximum(c, 0), ok * np.where(clean, 1, .1).astype(np.float32)
def load_rough(fn): c = {k: v for p in OpenEXR.File(fn, separate_channels=True).parts for k, v in p.channels.items()}; return np.dstack([next(v.pixels for k, v in c.items() if k.endswith('Combined.' + e)) for e in 'BGR']).astype(np.float32)
def between(P, M, A, MA, PA, B, MB, PB, u, fov, rough):
    """rough = the same 1-sample render's colour; it is used only where neither finished frame has a trustworthy pixel"""
    P = fill_sky(P, M, fov); a, oa = one(P, A, MA, fill_sky(PA, MA, fov), fov); b, ob = one(P, B, MB, fill_sky(PB, MB, fov), fov)
    wa, wb = oa * (1 - u) + 1e-4 * (1 - u), ob * u + 1e-4 * u; s = wa + wb; r = (a * wa[..., None] + b * wb[..., None]) / s[..., None]; bad = s < .001
    lim = cv2.blur(rough, (9, 9)) * 1.6; q = np.minimum(rough, lim); q = np.dstack([cv2.medianBlur(q[..., i], 3) for i in range(3)])   # calm the speckle of a 1-sample picture
    k = np.ones((5, 5), np.uint8); held = np.clip(r, cv2.erode(q, k) * .8, cv2.dilate(q, k) * 1.15); r = np.where((s < .2)[..., None], held, r)   # doubtful pixels may not leave the colours around them, so no ghost outlines
    return np.where(bad[..., None], q, r).astype(np.float32), bad.astype(np.float32)
