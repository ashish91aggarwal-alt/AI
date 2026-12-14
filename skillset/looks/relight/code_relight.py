"""Free, in-code scene relight (no AI credits). Rebuilds the light of a talking-head / person clip.

How it works, per frame:
  1. MediaPipe finds the person (hair / skin / clothes mask) and the face mesh (478 3D points).
  2. A rough 3D shape is built: face depth from the mesh, body as an "inflated" pillow from the mask,
     background as a wall plane behind the person.
  3. The original soft light is flattened out (approximate albedo).
  4. New virtual lights are added from the preset: a key light with direction, colour and hardness,
     a window "gobo" (bar shadows) that the person moves through, the person's cast shadow on the wall,
     ambient fill, rim light, volumetric beams and drifting dust.
  5. Film finish from the preset (bleach, saturation, contrast, grain).

  python3 -I code_relight.py <preset> in.mp4 out.mp4 [--fps 30] [--scale 2] [--frames N] [--still t.png]
Presets live in code_presets.json. Audio is copied untouched.
Models: MediaPipe selfie_multiclass + face_landmarker (.tflite/.task, downloaded from storage.googleapis.com to ~/.cache/tt-relight).
"""
import argparse, json, os, subprocess, sys, urllib.request
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from scipy.interpolate import griddata

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser('~/.cache/tt-relight')
MODELS = {
    'seg': 'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite',
    'face': 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task',
}

def model(name):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, os.path.basename(MODELS[name]))
    if not os.path.exists(p): urllib.request.urlretrieve(MODELS[name], p)
    return p

def s2l(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def l2s(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
def smooth(e0, e1, x): t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def norm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

class Relighter:
    def __init__(self, P, W, H, fps):
        self.P, self.W, self.H, self.fps = P, W, H, fps
        self.seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpt.BaseOptions(model_asset_path=model('seg')), running_mode=vision.RunningMode.VIDEO,
            output_confidence_masks=True, output_category_mask=False))
        self.face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=mpt.BaseOptions(model_asset_path=model('face')), running_mode=vision.RunningMode.VIDEO, num_faces=1))
        self.mask_ema = None; self.face_ema = None
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx / W, yy / H
        self.gobo = self.make_gobo()
        rng = np.random.default_rng(7)
        n = P.get('dust', {}).get('count', 0)
        self.dust = np.c_[rng.random(n), rng.random(n), rng.random(n) * 0.6 + 0.4, rng.random(n) * 6.28]

    # ---------- static light pattern (window patch + bars), in screen space ----------
    def make_gobo(self):
        g = self.P.get('gobo')
        if not g:
            self.patch = np.ones((self.H, self.W), np.float32); return self.patch
        x, y = self.xx, self.yy * self.H / self.W  # square units
        a = np.deg2rad(g.get('angle_deg', 20))
        u = x * np.cos(a) + y * np.sin(a)          # across the bars
        v = -x * np.sin(a) + y * np.cos(a)         # along the bars
        soft = g.get('edge', 0.004)
        # sun patch: band in u between u0..u1 and v0..v1 (the window's projected opening)
        patch = smooth(g['u0'] - soft * 3, g['u0'] + soft * 3, u) * (1 - smooth(g['u1'] - soft * 3, g['u1'] + soft * 3, u))
        patch *= smooth(g['v0'] - soft * 3, g['v0'] + soft * 3, v) * (1 - smooth(g['v1'] - soft * 3, g['v1'] + soft * 3, v))
        pv, bw = g.get('bar_period', 0.18), g.get('bar_width', 0.025)
        fu = np.mod(u - g['u0'], pv); bars = smooth(bw - soft, bw + soft, fu) * (1 - smooth(pv - soft, pv, fu))
        ph, bh = g.get('cross_period', 0.0), g.get('cross_width', 0.025)
        if ph:
            fv = np.mod(v - g['v0'], ph); bars *= smooth(bh - soft, bh + soft, fv)
        self.patch = patch.astype(np.float32)
        return (patch * bars).astype(np.float32)

    def person_and_depth(self, rgb, ts):
        H, W = self.H, self.W
        mi = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        cm = self.seg.segment_for_video(mi, ts).confidence_masks
        bg = cm[0].numpy_view().astype(np.float32)
        person = np.clip(1 - bg, 0, 1)
        person = cv2.resize(person, (W, H))
        a = self.P.get('temporal', 0.5)
        self.mask_ema = person if self.mask_ema is None else a * self.mask_ema + (1 - a) * person
        m = cv2.GaussianBlur(self.mask_ema, (0, 0), 1.2)
        # pillow height from the mask
        mb = (m > 0.5).astype(np.uint8)
        dist = cv2.distanceTransform(mb, cv2.DIST_L2, 5)
        h = np.sqrt(dist) * self.P.get('body_round', 2.2)
        h = cv2.GaussianBlur(h, (0, 0), 6)
        # face depth from the mesh
        fr = self.face.detect_for_video(mi, ts)
        face_mask = np.zeros((H, W), np.float32)
        if fr.face_landmarks:
            pts = np.array([[p.x * W, p.y * H, -p.z * W] for p in fr.face_landmarks[0]], np.float32)
            a2 = self.P.get('temporal_face', 0.3)
            self.face_ema = pts if self.face_ema is None or len(self.face_ema) != len(pts) else a2 * self.face_ema + (1 - a2) * pts
            pts = self.face_ema
            x0, y0 = np.maximum(pts[:, :2].min(0).astype(int) - 2, 0)
            x1, y1 = np.minimum(pts[:, :2].max(0).astype(int) + 3, [W, H])
            gy, gx = np.mgrid[y0:y1, x0:x1]
            z = griddata(pts[:, :2], pts[:, 2], (gx, gy), method='linear')
            ok = ~np.isnan(z)
            zz = np.where(ok, z, 0).astype(np.float32)
            zz = zz - zz[ok].min() if ok.any() else zz
            fm = ok.astype(np.float32)
            fm = cv2.GaussianBlur(cv2.erode(fm, np.ones((9, 9), np.uint8)), (0, 0), 5)  # feather so the jaw has no step
            face_mask[y0:y1, x0:x1] = fm
            hf = np.zeros((H, W), np.float32); hf[y0:y1, x0:x1] = zz * self.P.get('face_depth', 1.0)
            # face relief rides on the body shape and fades to zero well before the face edge (no cliff at the jaw)
            edge_val = np.percentile(zz[ok], 15) if ok.any() else 0
            hf[y0:y1, x0:x1] = np.clip(zz - edge_val, 0, None) * self.P.get('face_depth', 1.0)
            hf = cv2.GaussianBlur(hf, (0, 0), self.P.get('face_blur', 3.0))
            fall = cv2.GaussianBlur(face_mask, (0, 0), 10) ** 2
            h = h + hf * fall
        return m, h, face_mask

    def frame(self, bgr, i):
        P, H, W = self.P, self.H, self.W
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        ts = int(i * 1000 / self.fps)
        m, h, fmask = self.person_and_depth(rgb, ts)
        img = s2l(rgb.astype(np.float32) / 255)
        # flatten original soft lighting -> approximate albedo
        lum = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        illum = cv2.GaussianBlur(lum, (0, 0), P.get('flatten_sigma', 25)) + 0.02
        alb = img / illum[..., None] ** P.get('flatten', 0.6) * np.mean(illum) ** P.get('flatten', 0.6)
        # normals
        gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
        n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        wall_n = np.array([0, 0, 1], np.float32)
        nn = n * m[..., None] + wall_n * (1 - m[..., None])
        K = P['key']; L = norm(K['dir'])  # x right, y DOWN, z to camera
        wrap = K.get('wrap', 0.25)  # skin scatters light past the terminator
        ndl = np.clip(((nn @ L.astype(np.float32)) + wrap) / (1 + wrap), 0, 1)
        hard = K.get('hardness', 0.5)
        ndl = smooth(0.0, 0.35 * (1 - hard) + 0.05, ndl) * (0.4 + 0.6 * ndl)
        # cast shadow of the person on the wall
        off = np.array(K.get('cast_offset_px', [0, 0]), np.float32)
        Mt = np.float32([[1, 0, off[0]], [0, 1, off[1]]])
        cast = cv2.warpAffine(m, Mt, (W, H), borderValue=0)
        cast = cv2.GaussianBlur(cast, (0, 0), K.get('cast_soft', 2.0))
        shadow = 1 - np.clip(cast * (1 - m), 0, 1) * K.get('cast_strength', 0.9)
        gobo = self.gobo
        if P.get('gobo'):
            # the pattern wraps over the person's 3D shape: shift it by height along the light direction
            k = P['gobo'].get('parallax', 1.5)
            mapx = (self.xx * W + L[0] / max(L[2], 0.2) * h * k).astype(np.float32)
            mapy = (self.yy * H + L[1] / max(L[2], 0.2) * h * k).astype(np.float32)
            gp = cv2.remap(gobo, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            pp = cv2.remap(self.patch, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            # bars on the body are softened, and kept off the face so the talking face stays clean
            sb = P['gobo'].get('bars_on_person', 0.5) * (1 - cv2.GaussianBlur(fmask, (0, 0), 6) * P['gobo'].get('face_clear', 1.0))
            gp = gp * sb + pp * (1 - sb)
            gp = cv2.GaussianBlur(gp, (0, 0), P['gobo'].get('person_soft', 1.2))
            gobo = gobo * (1 - m) + gp * m
        key = np.array(K['color'], np.float32) * K['intensity']
        direct = (ndl * gobo * shadow)[..., None] * key
        amb = np.array(P['ambient']['color'], np.float32) * P['ambient']['intensity']
        # ambient occlusion-ish: person slightly darker at edges, wall darker away from light
        light = amb + direct
        # rim light along the person edge facing the light
        R = P.get('rim')
        if R:
            edge = np.clip(m - cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), R.get('width', 3)), 0, 1)
            side = np.clip(nn[..., :2] @ norm(R['dir'][:2]).astype(np.float32), 0, 1)
            light = light + (edge * side * R['intensity'])[..., None] * np.array(R['color'], np.float32)
        out = alb * light
        # beams (volumetric) and dust
        B = P.get('beams')
        if B:
            k = int(B.get('length_px', 120)); ang = np.deg2rad(B.get('angle_deg', 210))
            ker = np.zeros((k, k), np.float32)
            for t in range(k):
                cx = int(k / 2 + np.cos(ang) * (t - k / 2)); cy = int(k / 2 + np.sin(ang) * (t - k / 2))
                if 0 <= cx < k and 0 <= cy < k: ker[cy, cx] = 1
            ker /= ker.sum()
            vol = cv2.filter2D(self.gobo, -1, ker)
            out = out + vol[..., None] * np.array(B['color'], np.float32) * B['intensity']
            D = P.get('dust')
            if D:
                t = i / self.fps
                d = self.dust
                px = ((d[:, 0] + t * D.get('drift', 0.01) * np.sin(d[:, 3])) % 1) * W
                py = ((d[:, 1] + t * D.get('fall', 0.004) * d[:, 2]) % 1) * H
                dm = np.zeros((H, W), np.float32)
                ix, iy = px.astype(int), py.astype(int)
                np.add.at(dm, (iy, ix), d[:, 2])
                dm = cv2.GaussianBlur(dm, (0, 0), 0.7) * vol * 4 * (1 - 0.7 * m)
                out = out + dm[..., None] * D.get('intensity', 1.0)
        # film finish
        F = P.get('finish', {})
        out = out * F.get('exposure', 1.0)
        out = out / (1 + out * F.get('shoulder', 0.25))  # soft highlight roll-off (bleach still clips)
        s = l2s(out)
        lumS = s @ np.array([0.299, 0.587, 0.114], np.float32)
        s = lumS[..., None] + (s - lumS[..., None]) * F.get('saturation', 1.0)
        s = s * np.array(F.get('tint', [1, 1, 1]), np.float32)
        c = F.get('contrast', 1.0); s = 0.5 + (s - 0.5) * c
        if F.get('bleach', 0):
            b = F['bleach']; s = s * (1 - b) + (np.clip(lumS, 0, 1)[..., None] * 0.35 + s * 0.65) * b
        s = np.clip(s, 0, 1)
        if F.get('grain', 0):
            s = s + np.random.default_rng(i).normal(0, F['grain'], s.shape[:2])[..., None].astype(np.float32)
        return cv2.cvtColor((np.clip(s, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('preset'); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--scale', type=float, default=1)
    ap.add_argument('--frames', type=int, default=0); ap.add_argument('--stills', default='')
    a = ap.parse_args()
    P = json.load(open(os.path.join(HERE, 'code_presets.json')))[a.preset]
    cap = cv2.VideoCapture(a.inp)
    W, H = int(cap.get(3)), int(cap.get(4))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(src_fps / a.fps)); fps = src_fps / step
    R = Relighter(P, W, H, fps)
    stills = [float(t) for t in a.stills.split(',')] if a.stills else []
    if stills:
        outs = []
        for t in stills:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
            # warm the temporal state with a few frames
            R.mask_ema = None; R.face_ema = None
            res = R.frame(f, int(t * fps))
            outs.append(np.hstack([f, res]))
        cv2.imwrite(a.out, np.vstack(outs) if len(outs) < 3 else np.hstack(outs)); return
    tmp = a.out + '.video.mp4'
    oW, oH = int(W * a.scale) // 2 * 2, int(H * a.scale) // 2 * 2
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{oW}x{oH}', '-r', str(fps),
                            '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    i = k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if i % step == 0:
            r = R.frame(f, k)
            if a.scale != 1: r = cv2.resize(r, (oW, oH), interpolation=cv2.INTER_LANCZOS4)
            enc.stdin.write(r.tobytes()); k += 1
            if a.frames and k >= a.frames: break
            if k % 150 == 0: print('frames', k, flush=True)
        i += 1
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', a.inp, '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out], check=True)
    os.remove(tmp)

if __name__ == '__main__':
    main()
