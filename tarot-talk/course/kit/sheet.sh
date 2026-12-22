#!/bin/bash
# Look at pages. sheet.sh book.pdf out.png columns dpi page [page ...]   or   sheet.sh book.pdf out.png columns dpi 1-35
f=$1;o=$2;c=$3;d=$4;shift 4;t=$(mktemp -d)
for p in "$@";do pdftoppm -r $d -f ${p%-*} -l ${p#*-} -png "$f" $t/$(printf %05d ${p%-*});done
montage $t/*.png -tile ${c}x -geometry +6+6 -background '#666' "$o";rm -r $t
