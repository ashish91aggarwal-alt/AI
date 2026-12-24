# full-size picture in safe chunks of 5 s (120 frames)
F=1116; i=0; while [ $((i*120)) -lt $F ]; do a=$((i*120)); n=$((F-a<120?F-a:120)); o=full_$(printf %02d $i).mp4
[ -s $o.ok ] || { ./lamps 1080 1920 6 $(python3 -c "print($a/24,($a+$n)/24,1/24)") tl.txt 2>>full.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 13 -preset fast -colorspace bt709 -color_primaries bt709 -color_trc bt709 $o && echo ok > $o.ok; }; i=$((i+1)); done
for x in full_*.mp4; do echo "file $x"; done > l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy picture.mp4 && echo done > full.done
