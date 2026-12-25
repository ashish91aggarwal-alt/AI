# render.sh W H SPP FPS OUT [crf]  : picture only, no sound
W=$1;H=$2;S=$3;R=$4;O=$5;END=${6:-47.5}
./lamps $W $H $S 0 $END $(python3 -c "print(1/$R)") tl.txt 2>${O%.mp4}.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${W}x$H -r $R -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 15 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 $O
