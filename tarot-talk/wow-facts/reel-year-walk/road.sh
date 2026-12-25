cd /tmp/yr
/tmp/b13/bin/python road.py 720 1280 8 rk 0:129:4 24 2>&1 | grep -E "Error|done" &
/tmp/b13/bin/python road.py 720 1280 1 rp2 0:129:1 24 pos 2>&1 | grep -E "Error|done"
wait; echo ALLDONE
