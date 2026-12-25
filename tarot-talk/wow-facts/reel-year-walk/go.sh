P=$1; cd /tmp/yr; mkdir -p f
r(){ /tmp/b13/bin/python film.py 720 1280 8 f "$1" 24 2>&1 | grep -E "Error|line|done"; }
if [ $P = 0 ]; then for s in 0:549:16 552:832:32 4:549:16 2:549:8 1:549:4 ; do r $s; done
else for s in 8:549:16 568:832:32 12:549:16 560:832:16 6:549:8 556:832:8 3:549:4; do r $s; done; fi
echo ALLDONE
