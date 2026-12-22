"""Apply a named look preset to any video or image with ffmpeg.

  python3 -I apply_look.py <look-id> in.mp4 out.mp4 [--strength 0.85] [--light 1.0] [--grain 0] [--set cinema]
  python3 -I apply_look.py --list

--strength  how much of the look vs the original (0..1)
--light     how much of the look's light shaping (lamp/window/backlight falloff) on top of the grade (0..1).
            Use 0 for footage framed very differently from a centred 9:16 person.
--grain     film grain amount (0..30, 0 = off)
Audio is copied untouched.
"""
import argparse, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('look', nargs='?'); ap.add_argument('inp', nargs='?'); ap.add_argument('out', nargs='?')
    ap.add_argument('--set', default='cinema'); ap.add_argument('--strength', type=float, default=0.85)
    ap.add_argument('--light', type=float, default=1.0); ap.add_argument('--grain', type=float, default=0)
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    d = os.path.join(HERE, a.set)
    spec = json.load(open(os.path.join(d, 'looks.json')))
    if a.list or not a.out:
        for L in spec['looks']: print(f"{L['id']:24s} {L['name']}  - {L.get('feel','')}")
        return
    ids = {L['id'] for L in spec['looks']}
    if a.look not in ids: sys.exit(f'unknown look {a.look}; use --list')
    cube = os.path.join(d, a.look + '.cube'); light = os.path.join(d, a.look + '_light.png')
    is_img = a.inp.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    # light map stores gain/2 (128 = no change). Pull it towards 128 by --light.
    L = max(0.0, min(1.0, a.light)); S = max(0.0, min(1.0, a.strength))
    fc = (
        f"[0:v]format=rgb24,split[o][g0];"
        f"[g0]lut3d=file='{cube}':interp=tetrahedral[g1];"
        f"[1:v]format=rgb24,lutrgb=r='128+(val-128)*{L}':g='128+(val-128)*{L}':b='128+(val-128)*{L}'[lm];"
        f"[lm][g1]scale2ref[lm2][g2];"
        f"[g2][lm2]blend=all_expr='min(255,A*B/128)'[g3];"
        f"[g3][o]blend=all_mode=normal:all_opacity={S}"
    )
    if a.grain > 0:
        fc += f",noise=alls={a.grain}:allf=t"
    fc += ",format=yuv420p[v]"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', a.inp, '-loop', '1', '-i', light, '-filter_complex', fc, '-map', '[v]']
    if is_img:
        cmd += ['-frames:v', '1', a.out]
    else:
        cmd += ['-map', '0:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-shortest', a.out]
    subprocess.run(cmd, check=True)

if __name__ == '__main__':
    main()
