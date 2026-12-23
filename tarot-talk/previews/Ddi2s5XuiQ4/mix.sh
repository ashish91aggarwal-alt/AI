# bash mix.sh silent.mp4 out.mp4 — riser(pink noise)+whoosh start, slowed CC0 lofi piano with echo (melancholic) + low drone, chime 0.5, click 3.8, dun-dun 5.0 with duck, fade 11→13
set -e;A=$(cd "$(dirname "$0")/../../assets/audio";pwd);S=$A/sfx-library
ffmpeg -y -loglevel error -i $1 -i $A/music/lofi-chill-piano_freesound-688675_CC0.mp3 -i $S/whoosh-long-low-01.wav -i $S/whoosh-long-mid-01.wav -f lavfi -t 0.5 -i "anoisesrc=c=pink:a=0.6:r=48000" -i $S/ding-text-message-chime-01.wav -i $S/click-soft-01.wav -i $S/fun-dun-dun-duuun-01.wav -f lavfi -t 13 -i "sine=f=55:r=48000" -filter_complex "\
[1]aresample=48000,asetrate=48000*0.89,aresample=48000,lowpass=f=3500,aecho=0.8:0.8:90|160:0.35|0.25,aformat=channel_layouts=stereo,afade=t=in:d=0.06,adelay=500|500,volume='if(between(t,5,6.2),0.5,1)':eval=frame[m];\
[8]aformat=channel_layouts=stereo,volume=0.06,afade=t=in:d=1[dr];\
[2]aresample=48000,aformat=channel_layouts=stereo,atrim=0.4,asetpts=PTS-STARTPTS,volume=0.25[a];[3]aresample=48000,aformat=channel_layouts=stereo,atrim=0.5,asetpts=PTS-STARTPTS,volume=0.18[b];\
[4]aformat=channel_layouts=stereo,highpass=f=700,afade=t=in:d=0.45[r];\
[5]aresample=48000,aformat=channel_layouts=stereo,adelay=500|500,volume=0.8[c];[6]aresample=48000,aformat=channel_layouts=stereo,adelay=3800|3800,volume=0.7[k];[7]aresample=48000,aformat=channel_layouts=stereo,adelay=5000|5000,volume=1.3[s];\
[m][dr][a][b][r][c][k][s]amix=inputs=8:normalize=0,apad,atrim=0:13,loudnorm=I=-16:TP=-1.5,aresample=48000,afade=t=out:st=11:d=2[o]" -map 0:v -map "[o]" -c:v copy -c:a aac -b:a 192k -t 13 -movflags +faststart $2
