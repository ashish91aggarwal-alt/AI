cd /tmp/yr
c(){ while [ ! -e stk/$1$3.exr ]; do sleep 3; done; sleep 2; nice -n 5 /tmp/v2/bin/python sclip.py $1 0 $2 0 st$1.mp4; echo "CLIP $1"; }
c E 67 067; c B 24 024; c G 197 198; c F 161 161; c R 127 127; echo CLIPSDONE
