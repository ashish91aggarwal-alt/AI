"""Frames to silent film with the names in the scene. usage: film.py dir out.mp4 FPS n [t0,t1,.. -> stills]"""
import sys, subprocess, cv2, numpy as np; sys.path.insert(0, '/tmp/hv'); from post import finish; from labels import draw
from concurrent.futures import ThreadPoolExecutor
d, out, fps, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); cv2.setNumThreads(1)
one = lambda k: draw(finish(f'{d}/{k:05d}.exr', k), k / fps)
if len(sys.argv) > 5:
    with ThreadPoolExecutor(4) as ex: cv2.imwrite(out, np.hstack(list(ex.map(lambda t: one(int(float(t) * fps)), sys.argv[5].split(','))))); sys.exit()
h, w = one(0).shape[:2]
p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {fps:g} -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(), stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for i in range(0, n, 24):
        for f in ex.map(one, range(i, min(i + 24, n))): p.stdin.write(f[..., ::-1].tobytes())
p.stdin.close(); p.wait()
