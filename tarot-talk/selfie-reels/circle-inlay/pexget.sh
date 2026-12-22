#!/bin/bash
# usage: pexget.sh ID name  -> downloads portrait 1080x1920 file (tries fps/res variants)
id=$1; n=$2
for r in hd_1080_1920 uhd_2160_3840 hd_720_1280; do for f in 24 25 30 50 60 23.98 29.97; do u="https://videos.pexels.com/video-files/$id/$id-${r}_${f}fps.mp4"
 if [ "$(curl -s -o /dev/null -I -m 6 -w '%{http_code}' "$u")" = 200 ]; then curl -s -o "$n.mp4" "$u"; echo "$n <- $u"; exit 0; fi; done; done; echo "$n FAIL $id"
