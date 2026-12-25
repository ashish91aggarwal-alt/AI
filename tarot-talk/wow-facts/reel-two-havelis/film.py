"""Frames to silent film. usage: film.py dir out.mp4 FPS n"""
import sys, subprocess, cv2; sys.path.insert(0, '/tmp/hv'); from post import finish
from concurrent.futures import ThreadPoolExecutor
d, out, fps, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); h, w = finish(f'{d}/00000.exr').shape[:2]
p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {fps} -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(), stdin=subprocess.PIPE)
cv2.setNumThreads(1)
with ThreadPoolExecutor(4) as ex:
    for i in range(0, n, 24):
        for f in ex.map(lambda k: finish(f'{d}/{k:05d}.exr', k), range(i, min(i + 24, n))): p.stdin.write(f[..., ::-1].tobytes())
p.stdin.close(); p.wait()
