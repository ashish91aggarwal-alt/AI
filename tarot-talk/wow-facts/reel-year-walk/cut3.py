"""Join the film-look reel: road rebuilt from depth, other shots filled by motion, finish, enlarge to 1080x1920, fine grain last. usage: cut3.py out.mp4 | cut3.py out.jpg 30,58,.. (frame numbers)"""
import sys, subprocess, math, os; sys.path.insert(0, '/tmp/yr')
from functools import lru_cache; from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, cpost, post, warp, interp; from reelpost import fin as rfin, ss; cv2.setNumThreads(1)
FPS = 24; fov = math.radians(66); W, H = 1080, 1920
SEG = [(0, 127, 'R', 4), (127, 163, 'A', 3), (163, 187, 'B', 3), (187, 274, 'C', 3), (274, 324, 'D', 3), (324, 391, 'E', 3), (391, 552, 'F', 8), (552, 749, 'G', 3)]; N = 749
_l = post.load; post.load = lambda f: _l(f) if isinstance(f, str) else f.copy()
@lru_cache(12)
def Rr(k):   # the strip of clean sky goes over the floating word, soft at its edges
    a = _l(f'rk3/{k:05d}.exr'); b = _l(f'rk3s/{k:05d}.exr'); y0 = round(1280 * .12); n = len(b); w = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 14, 0, 1)[:, None, None].astype('f'); a[y0:y0 + n] = b * w + a[y0:y0 + n] * (1 - w); return a
P = lru_cache(12)(lambda k: warp.load_pos(f'rp3/{k:05d}.exr')); M = lambda k: np.load(f'rp3/{k:05d}_cam.npy')
def hero(Pk, Mk): q = (Pk - Mk[:3, 3].astype('f')) @ Mk[:3, :3].astype('f'); return ((abs(q[..., 2] + 24) < 1.2) & (abs(q[..., 1] - 9.6) < 2.2)).astype('f')
def road(k):
    hk = cv2.dilate(hero(P(k), M(k)), np.ones((3, 3)))
    if k % 4 == 0: lin = Rr(k).copy()
    else:
        a = k // 4 * 4; b = a + 4; u = (k - a) / 4; lin, _ = warp.between(P(k), M(k), Rr(a), M(a), P(a), Rr(b), M(b), P(b), u, fov, warp.load_rough(f'rp3/{k:05d}.exr')); m = hk[..., None]; lin = np.where(m > 0, Rr(a) * (1 - u) + Rr(b) * u, lin).astype('f')
    return cpost.finish(lin, k, .9, 0)
real = lru_cache(24)(lambda nm, i: rfin('rl', nm, i) if nm != 'F' else cpost.finish(f'rl/F{i:03d}.exr', 0, .8, 0)); fl = lru_cache(12)(lambda nm, a, b: interp.flows(real(nm, a), real(nm, b)))
def frame(i):
    a0, _, nm, st = next(q for q in SEG if q[0] <= i < q[1]); n = i - a0
    if nm == 'R': im = road(n)
    elif os.path.exists(f"rl/{nm}{n:03d}.exr"): im = real(nm, n)
    else: a = n // st * st; im = real(nm, a) if a == n else interp.between(real(nm, a), real(nm, a + st), (n - a) / st, fl(nm, a, a + st))
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0)
    g = np.random.default_rng(i).integers(0, 1 << 30, 2); g = G[g[0] % 200:, g[1] % 200:][:H, :W]; return cv2.add(im, cv2.merge([g] * 3), dtype=cv2.CV_8U)
G = np.random.default_rng(1).normal(0, 1, (H + 200, W + 200)).astype(np.float32); G = np.round(cv2.GaussianBlur(G, (0, 0), .7) * 2.3 * 1.6).astype(np.int16)
if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2: cv2.imwrite(out, np.hstack([cv2.resize(frame(int(x)), (360, 640), interpolation=3) for x in sys.argv[2].split(',')])); sys.exit()
    p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(), stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, N, 24):
            for f in ex.map(frame, range(i, min(i + 24, N))): p.stdin.write(f[..., ::-1].tobytes())
    p.stdin.close(); p.wait()
