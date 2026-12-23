#!/bin/bash
# pick.sh name cols dpi page...  -> ../out/p.png, a readable strip of chosen pages
n=$1;c=$2;d=$3;shift 3;rm -f /tmp/pk_*;for p in "$@";do pdftoppm -r $d -f $p -l $p -png ../out/$n.pdf /tmp/pk_$(printf %04d $p);done
montage /tmp/pk_*.png -tile ${c}x -geometry +6+6 -background '#666' ../out/p.png
