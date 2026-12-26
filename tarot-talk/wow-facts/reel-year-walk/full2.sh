cd /tmp/yr; P=/tmp/b13/bin/python
for a in A@0:37:3 B@0:25:3 C@0:88:3 D@0:52:3 E@0:70:3 F@0:169:8; do $P reel.py 720 1280 12 rl $a; done
$P reel.py 720 1280 12 rl G@198:-1:-3; echo Q2DONE
