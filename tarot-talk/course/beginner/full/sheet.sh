#!/bin/bash
# contact sheets: sheet.sh name first last [cols]
cd "$(dirname "$0")/../out"; rm -f s_*.png pg-*.png; pdftoppm -r ${5:-50} -f $2 -l $3 -png $1.pdf pg; montage pg-*.png -tile ${4:-5}x -geometry +6+6 -background '#666' s_%d.png 2>/dev/null; ls s_*; rm -f pg-*.png
