"""Matte only the kept source ranges. usage: matte_ranges.py video.mov t0_of_video outdir 's0-s1,s2-s3' [model]
Alpha saved as outdir/<global source frame index>.png (30 fps)."""
import sys, os, cv2, torch, numpy as np
sys.path.insert(0, '/home/claude/rvm'); from model import MattingNetwork
torch.set_num_threads(2)
vid, t0, out, rng = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]; kind = sys.argv[5] if len(sys.argv) > 5 else 'mobilenetv3'
m = MattingNetwork(kind).eval(); m.load_state_dict(torch.load(f'/home/claude/rvm_{kind}.pth', map_location='cpu'))
cap = cv2.VideoCapture(vid); os.makedirs(out, exist_ok=True)
for r in rng.split(','):
    a, b = map(float, r.split('-')); f0, f1 = int(round(a * 30)), int(round(b * 30)) + 2
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, f0 - int(round(t0 * 30)))); rec = [None] * 4
    with torch.no_grad():
        for g in range(f0, f1):
            ok, fr = cap.read()
            if not ok: break
            if os.path.exists(f'{out}/{g:05d}.png'): continue
            x = torch.from_numpy(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float() / 255
            fgr, pha, *rec = m(x, *rec, downsample_ratio=0.6)
            cv2.imwrite(f'{out}/{g:05d}.png', (pha[0, 0].numpy() * 255).astype(np.uint8))
    print('done', r, flush=True)
