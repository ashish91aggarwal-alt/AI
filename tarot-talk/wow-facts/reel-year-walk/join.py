"""Frames to silent film; missing frames are filled by motion inside their own shot. usage: join.py dir out.mp4 FPS n"""
import sys, os, subprocess, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post import finish
from interp import flows, between
d, out, fps, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); cv2.setNumThreads(1)
CUT = [0, 5.5, 8.15, 10.95, 16.2, 19.45, 22.85, 27.75]
have = lambda k: os.path.exists(f'{d}/{k:05d}.exr'); shot = lambda k: max(i for i, c in enumerate(CUT) if k / fps >= c - 1e-6)
@lru_cache(12)
def real(k): return finish(f'{d}/{k:05d}.exr', k, 1.3 if k < 263 else 1)   # a little more light on the dark climb
@lru_cache(4)
def fl(a, b): return flows(real(a), real(b))
def one(k):
    if shot(k) == 6:   # view from above: a slower drift, so both words stay inside the frame
        k0 = 549; x = k0 + (k - k0) * .35; a = k0 + int((x - k0) // 4) * 4; return between(real(a), real(a + 4), (x - a) / 4, fl(a, a + 4))
    if have(k): return real(k)
    a = next((i for i in range(k, k - 9, -1) if i >= 0 and have(i) and shot(i) == shot(k)), None); b = next((i for i in range(k, k + 9) if have(i) and shot(i) == shot(k)), None)
    if a is None or b is None: print('held', k); return real(a if b is None else b)
    return between(real(a), real(b), (k - a) / (b - a), fl(a, b))
h, w = real(0).shape[:2]
p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {fps:g} -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(), stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0, n, 24):
        for f in ex.map(one, range(i, min(i + 24, n))): p.stdin.write(f[..., ::-1].tobytes())
p.stdin.close(); p.wait()
