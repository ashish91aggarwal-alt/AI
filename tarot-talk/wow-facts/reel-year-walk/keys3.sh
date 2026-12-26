cd /tmp/yr; P=/tmp/b13/bin/python
while ! grep -q KEYSDONE keys2.log; do sleep 2; done
one(){ $P $1 1080 1920 1 stc $3 cam; $P $1 1080 1920 1 stp1 $2 pos; $P $1 1080 1920 10 stk $2 key; }
one steady.py E@0,10,17,24,31,38,45,67 E@0:67:1
one steady.py B@0,24 B@0:24:1
one steady.py G@0,14,28,42,56,70,84,98,112,126,140,155,170,185,198 G@0:197:1
one steady.py F@0,80,161 F@0:161:1
one steadyroad.py R@0,12,24,36,48,60,72,84,96,108,127 R@0:127:1
echo KEYSDONE
