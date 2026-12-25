"""Stone, earth and metal surfaces drawn once as repeating pictures: more detail than live noise, and quicker to render."""
import numpy as np, cv2
N = 2048; R = np.random.default_rng(11)
fy = np.fft.fftfreq(N)[:, None] * N; fx = np.fft.rfftfreq(N)[None] * N; FR = np.sqrt(fx * fx + fy * fy); FR[0, 0] = 1
def fbm(beta, lo=1, hi=900, seed=0):
    r = np.random.default_rng(seed); a = np.fft.rfft2(r.normal(size=(N, N))) * FR ** (-beta / 2) * (FR >= lo) * np.exp(-(FR / hi) ** 2); a = np.fft.irfft2(a, s=(N, N)); return ((a - a.mean()) / a.std()).astype(np.float32)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(a, s): p = int(s * 4) + 2; return cv2.GaussianBlur(np.pad(a, p, mode='wrap'), (0, 0), s)[p:-p, p:-p]
def warp(a, dx, dy): y, x = np.mgrid[0:N, 0:N].astype(np.float32); return cv2.remap(np.pad(a, ((0, 1), (0, 1)), mode='wrap'), (x + dx) % N, (y + dy) % N, cv2.INTER_LINEAR)
def voronoi(n, seed, warpk=0):
    r = np.random.default_rng(seed); g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + r.uniform(.12, .88, (n, n, 2))) * N / n; ids = np.arange(n * n).reshape(n, n); P = []; I = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): P.append((g + (a * N, b * N)).reshape(-1, 2)); I.append(ids.ravel())
    from scipy.spatial import cKDTree
    P, I = np.concatenate(P), np.concatenate(I); y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = x + warpk * fbm(3.2, 2, 200, seed + 1); y = y + warpk * fbm(3.2, 2, 200, seed + 2)
    d, i = cKDTree(P).query(np.stack([x, y], -1).reshape(-1, 2), k=2, workers=4); mid = (P[i[:, 0]] + P[i[:, 1]]) / 2; v = P[i[:, 1]] - P[i[:, 0]]; e = np.abs(((np.stack([x, y], -1).reshape(-1, 2) - mid) * v).sum(1)) / np.linalg.norm(v, axis=1); return e.reshape(N, N).astype(np.float32), I[i[:, 0]].reshape(N, N)
def save(n, col, h):
    cv2.imwrite(f'tx/{n}_c.png', (np.clip(col[..., ::-1], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); h = (h - h.min()) / (h.max() - h.min()); cv2.imwrite(f'tx/{n}_h.png', (h * 65535).astype(np.uint16)); print(n, float(col.mean()))
mix = lambda f, a, b: np.array(a, np.float32) * (1 - f[..., None]) + np.array(b, np.float32) * f[..., None]
a, b, c, d = fbm(2.6, 1, 900, 1), fbm(1.6, 8, 900, 2), fbm(3.2, 1, 60, 3), fbm(1.0, 60, 1000, 4)
# black granite blocks: courses of dressed stone, chipped edges, pitted face, old dust in the joints
y, x = np.mgrid[0:N, 0:N].astype(np.float32); dx, dy = 7 * fbm(3.0, 3, 120, 5), 7 * fbm(3.0, 3, 120, 6); X, Y = (x + dx) % N, (y + dy) % N; rows = 6; ch = N / rows; row = (Y // ch).astype(int); off = np.array([0, .5, .22, .7, .1, .6])[row] * N / 3; cw = N / 3; u = ((X + off) % N); col_ = (u // cw).astype(int)
e = np.minimum(np.minimum(u % cw, cw - u % cw), np.minimum(Y % ch, ch - Y % ch)) + 5 * fbm(2.2, 6, 300, 7); tone = np.random.default_rng(3).uniform(.72, 1.25, (rows, 4))[row, col_]; edge = sm(3, 15, e); pits = sm(1.5, 2.4, b)
chis = np.sin((u + Y * .6) * 2 * np.pi / 13 + 1.5 * c) * sm(-.4, .8, fbm(2.8, 2, 40, 8)); h = edge * 1.0 + .10 * a + .05 * b - .22 * pits + .035 * chis
cc = mix(sm(-1.6, 1.8, a + .5 * b), (.030, .030, .034), (.135, .130, .130)) * (tone * (.55 + .45 * edge) * (1 - .35 * pits))[..., None]; dust = sm(.3, 1.9, c + .4 * b) * .30 + (1 - edge) * .30; save('block', cc * (1 - dust[..., None]) + dust[..., None] * np.array((.20, .165, .125)), h)
# cracked hill rock and flagstones
for nm, n, s, w, lo, hi in (('flag', 7, 21, 9, (.060, .054, .050), (.26, .225, .19)), ('earth', 5, 33, 26, (.075, .062, .050), (.31, .255, .20))):
    e1, i1 = voronoi(n, s, w); e2, _ = voronoi(n * 4, s + 5, 9); g1 = sm(2, 20 if nm == 'flag' else 9, e1 + 3 * b); g2 = sm(0, 4, e2 + 1.5 * b + 6 * sm(-.5, .8, c)); t = np.random.default_rng(s).uniform(.75, 1.22, 400)[i1 % 400]; grit = sm(1.1, 2.2, d)
    h = g1 * (1.0 if nm == 'flag' else .5) + .30 * a * (.5 if nm == 'flag' else 1) + .10 * g2 + .07 * b + .10 * grit; col = mix(sm(-1.8, 1.8, a + .45 * b), lo, hi) * (t * (.35 + .65 * g1) * (.72 + .28 * g2) * (1 + .35 * grit))[..., None]; save(nm, col, h)
# raw boulder
ri = 1 - np.abs(fbm(2.3, 2, 400, 40)); e1, _ = voronoi(3, 44, 60); cr = sm(0, 7, e1 + 2 * b); h = .5 * a + .35 * ri + .10 * b + .10 * d * .5 + .9 * cr; save('rock', mix(sm(-1.7, 1.7, a + .5 * b), (.040, .038, .038), (.22, .20, .185)) * (.18 + .82 * cr)[..., None] * (.8 + .2 * np.clip(ri + .3, 0, 1))[..., None], h)
# hammered, worn gold: r = polish, g = dirt
save('metal', np.stack([sm(-1.5, 1.5, fbm(2.4, 3, 500, 50)), sm(.0, 1.8, fbm(2.8, 2, 300, 51)), sm(-1, 2, b)], -1), fbm(2.4, 12, 300, 52) + .2 * d)
save('marble', mix(sm(-1.6, 1.6, a + .4 * b), (.62, .42, .27), (.82, .62, .44)) * (1 - .25 * sm(1.3, 2.3, b))[..., None] * (.6 + .4 * edge)[..., None], edge + .12 * a + .06 * b)
save('turf', mix(sm(-1.5, 1.5, a + .6 * b), (.018, .048, .008), (.075, .125, .022)), b + .5 * a)
