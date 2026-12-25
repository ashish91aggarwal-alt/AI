"""Fill frames between two rendered ones by motion. between(a,b,u) on uint8 pictures"""
import cv2, numpy as np
D = lambda: cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flows(a, b):
    g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)]; return D().calc(g[0], g[1], None), D().calc(g[1], g[0], None)
def between(a, b, u, fl):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); f, r = fl
    wa = cv2.remap(a, x - u * f[..., 0], y - u * f[..., 1], 1, borderMode=2); wb = cv2.remap(b, x - (1 - u) * r[..., 0], y - (1 - u) * r[..., 1], 1, borderMode=2); return cv2.addWeighted(wa, 1 - u, wb, u, 0)
