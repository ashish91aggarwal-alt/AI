cd /tmp/yr; while ! grep -q Q1DONE full1.log; do sleep 3; done
for a in F@0:169:8 E@69:-1:-3; do /tmp/b13/bin/python reel.py 720 1280 12 rl $a; done; echo Q3DONE
