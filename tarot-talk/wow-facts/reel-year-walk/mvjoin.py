"""Moving test: finish every 3rd frame, fill the rest by motion, grain last. usage: mvjoin.py out.mp4"""
import cv2, numpy as np, sys, subprocess, cpost, interp
from concurrent.futures import ThreadPoolExecutor
W, H, S = 720, 1280, 3; cv2.setNumThreads(1)
p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -movflags +faststart {sys.argv[1]}'.split(), stdin=subprocess.PIPE)
def shot(nm, ex):
    K = list(ThreadPoolExecutor(4).map(lambda i: cpost.finish(f'mv/{nm}-{i:03d}.exr', 0, ex, 0), range(0, 61, S)))
    for i in range(60):
        k, u = i // S, (i % S) / S
        if not u: im = K[k]; fl = interp.flows(K[k], K[k + 1])
        else: im = interp.between(K[k], K[k + 1], u, fl)
        yield im
n = 0
for nm, ex in (('s1', .5), ('g1', .9)):
    for im in shot(nm, ex):
        g = cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .55) * 1.8 * (.008 if nm == 's1' else .005) * 255
        p.stdin.write(np.clip(im.astype(np.float32) + g[..., None], 0, 255).astype(np.uint8).tobytes()); n += 1
p.stdin.close(); p.wait()
