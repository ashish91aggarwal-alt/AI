#!/bin/sh
# Re-download the free SFX library into ./mk and ./mi (not stored in git: Mixkit licence forbids redistributing the files).
cd "$(dirname "$0")"; mkdir -p mk mi
python3 - <<'PY'
import json,re,subprocess
for u,(n,c) in json.load(open('mixkit_index.json')).items():
    fn='mk/%s__%s__%s.mp3'%(c,re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-'),u.split('/')[-2]); subprocess.run(['curl','-s','-m','30','-o',fn,u])
PY
for p in indian-serial-drama shock-serial dun-dun-duuuun-dramatic-sound-effect_SLzg3mU dramatic-dun loud-dramatic-stinger cash-register-cha-ching_6aNWTGV correct-cash-register 130057__tagigobaso__banknote-counter dhol dholki-1 dholak-2 apple-pay-taken; do curl -s -m 20 -o mi/$p.mp3 "https://www.myinstants.com/media/sounds/$p.mp3"; done
