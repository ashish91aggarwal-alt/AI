P=$1; cd /tmp/yr; mkdir -p f
r(){ /tmp/b13/bin/python film.py 720 1280 8 f "$1" 24 2>&1 | grep -E "Error|line|done"; }
if [ $P = 0 ]; then for s in 549:666:8 0:549:16 4:549:16 2:549:8 265:549:4 666:740:4 740:831:4 742:831:4 ; do r $s; done
else for s in 553:666:8 8:549:16 12:549:16 6:549:8 267:549:4 668:740:4 741:831:4 743:831:4; do r $s; done; fi
echo ALLDONE
