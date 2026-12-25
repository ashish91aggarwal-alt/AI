"""Takes the grain out of the baked light without softening shadow edges."""
import glob, cv2, numpy as np, OpenEXR, sys
sys.path.insert(0, '/tmp/hv'); from post import load
from concurrent.futures import ThreadPoolExecutor
def do(f):
    im = np.log(np.nan_to_num(load(f)) + .01).astype(np.float32); w = 9
    out = cv2.bilateralFilter(cv2.medianBlur(im, 3), w, .55, 2.6); out = np.exp(cv2.bilateralFilter(out, 7, .30, 2.0)) - .01
    OpenEXR.File({'type': OpenEXR.scanlineimage, 'compression': OpenEXR.ZIP_COMPRESSION}, {'RGB': np.ascontiguousarray(np.maximum(out, 0)[..., ::-1])}).write(f.replace('/bake/', '/baked/')); return f
import os; os.makedirs('/tmp/hv/baked', exist_ok=True)
cv2.setNumThreads(1); print(list(ThreadPoolExecutor(4).map(do, sorted(glob.glob('/tmp/hv/bake/*.exr')))))
