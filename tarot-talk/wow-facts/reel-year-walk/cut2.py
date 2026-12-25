"""New cut in his script order. Frames come from the road (rebuilt from depth) and from the finished year-walk frames. usage: cut2.py out.mp4"""
import sys, subprocess, math; sys.argv = ['join.py', 'f', 'x', '24', '0', *sys.argv[1:]]
sys.path.insert(0, '/tmp/yr'); from functools import lru_cache; from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, post, warp, interp; cv2.setNumThreads(1); FPS = 24; fov = math.radians(66); STEP = 4
import os; CUT = [0, 5.5, 8.15, 10.95, 16.2, 19.45, 22.85, 27.75]; shot = lambda k: max(i for i, c in enumerate(CUT) if k / 24 >= c - 1e-6); have = lambda k: os.path.exists(f'f/{k:05d}.exr')
real = lru_cache(16)(lambda k: post.finish(f'f/{k:05d}.exr', k, 1.3 if k < 263 else 1)); fl = lru_cache(6)(lambda a, b: interp.flows(real(a), real(b)))
def old(x):
    k = int(round(x)); s = shot(k)
    if s != 6 and have(k): return real(k)
    if s == 6: a = 549 + int((x - 549) // 4) * 4; b = a + 4
    else: a = next(i for i in range(k, 0, -1) if have(i) and shot(i) == s); b = next((i for i in range(k, k + 9) if have(i) and shot(i) == s), a); x = k
    return real(a) if a == b else interp.between(real(a), real(b), (x - a) / (b - a), fl(a, b))
R = lru_cache(12)(lambda k: post.load(f'rk/{k:05d}.exr')); P = lru_cache(12)(lambda k: warp.load_pos(f'rp2/{k:05d}.exr')); M = lambda k: np.load(f'rp2/{k:05d}_cam.npy')
def hero(Pk, Mk):   # the words that travel with the camera
    q = (Pk - Mk[:3, 3].astype('f')) @ Mk[:3, :3].astype('f'); return (abs(q[..., 2] + 24) < 1.2) & (abs(q[..., 1] - 9.6) < 2.2)
def road(k):
    ld = post.load
    if k % STEP == 0: lin = R(k)
    else:
        a = k // STEP * STEP; b = a + STEP; u = (k - a) / STEP; lin, _ = warp.between(P(k), M(k), R(a), M(a), P(a), R(b), M(b), P(b), u, fov, warp.load_rough(f'rp2/{k:05d}.exr'))
        m = cv2.dilate(hero(P(k), M(k)).astype('f'), np.ones((3, 3)))[..., None]; lin = np.where(m > 0, R(a) * (1 - u) + R(b) * u, lin).astype('f')
    h = lin.shape[0]; g = 1 - .52 * np.clip((.42 - np.arange(h) / h) / .22, 0, 1)[:, None]; w = cv2.GaussianBlur(cv2.dilate(hero(P(k), M(k)).astype('f'), np.ones((3, 3))), (0, 0), 1.2); lin = (lin * (g + (1 - g) * w)[..., None]).astype('f')   # deeper sky, so the golden words stand out
    return fin(lin, k)
from threading import Lock
def fin(lin, k): return post.finish(lin, k, 1.12)
_l = post.load; post.load = lambda f: _l(f) if isinstance(f, str) else f.copy()
SEG = [(0, 5.3, 'road', 0), (5.3, 6.8, 'old', 18), (6.8, 7.8, 'old', 150), (7.8, 11.4, 'old', 268), (11.4, 13.5, 'old', 391), (13.5, 16.3, 'old', 478), (16.3, 23.0, 'air', 549), (23.0, 31.2, 'old', 667)]
END = 31.2
def frame(i):
    t = i / FPS; s = next(q for q in SEG if q[0] - 1e-6 <= t < q[1] - 1e-6); n = i - round(s[0] * FPS)
    return road(n) if s[2] == 'road' else old(s[3] + n * (.27 if s[2] == 'air' else 1))
if __name__ == '__main__':
    out = sys.argv[5]; N = round(END * FPS)
    if len(sys.argv) > 6: cv2.imwrite(out, np.hstack([frame(int(x)) for x in sys.argv[6].split(',')])); sys.exit()
    p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 24 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(), stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, N, 24):
            for f in ex.map(frame, range(i, min(i + 24, N))): p.stdin.write(f[..., ::-1].tobytes())
    p.stdin.close(); p.wait()
