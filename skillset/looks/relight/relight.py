"""Print the relight prompt for a template (image or video), so any session or the owner can paste it.

  python3 -I relight.py --list
  python3 -I relight.py pi-golden-sunset            # image (still / first frame) prompt
  python3 -I relight.py wick-neon --video           # video-to-video prompt
  python3 -I relight.py martian-dust --extra "she holds tarot cards"   # add scene notes to keep
"""
import argparse, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('id', nargs='?'); ap.add_argument('--video', action='store_true')
ap.add_argument('--list', action='store_true'); ap.add_argument('--extra', default='')
a = ap.parse_args()
T = {t['id']: t for t in json.load(open(os.path.join(HERE, 'templates.json')))['templates']}
if a.list or not a.id:
    for t in T.values(): print(f"{t['id']:22s} {t['inspired_by']:28s} {t['mood']}")
else:
    t = T[a.id]; p = t['video_prompt' if a.video else 'relight_prompt']
    if a.extra: p = p.replace('Change ONLY', f'Also keep: {a.extra}. Change ONLY', 1)
    print(p)
