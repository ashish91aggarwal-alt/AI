# bash mix.sh silent.mp4 out.mp4 — riser+whoosh in, slowed CC0 lofi piano, tick each second 0.8–8.8 (countdown stand-in), heavy bell 8.5 with echo tail, fade 9.3→11
set -e;A=$(cd "$(dirname "$0")/../../assets/audio";pwd);S=$A/sfx-library
TK="";for k in 0 1 2 3 4 5 6 7 8;do TK="$TK$(( 800+k*1000 ))|";done
ffmpeg -y -loglevel error -i $1 -i $A/music/lofi-chill-piano_freesound-688675_CC0.mp3 -i $S/whoosh-long-low-01.wav -i $S/whoosh-long-mid-01.wav -f lavfi -t 0.6 -i "anoisesrc=c=pink:a=0.5:r=48000" -i $S/ding-bell-heavy-01.wav -f lavfi -t 9 -i "sine=f=1400:r=48000" -filter_complex "\
[1]aresample=48000,asetrate=48000*0.9,aresample=48000,lowpass=f=4000,aformat=channel_layouts=stereo,afade=t=in:d=0.1,adelay=600|600,volume=0.8[m];\
[2]aresample=48000,aformat=channel_layouts=stereo,atrim=0.4,asetpts=PTS-STARTPTS,volume=0.25[a];[3]aresample=48000,aformat=channel_layouts=stereo,atrim=0.5,asetpts=PTS-STARTPTS,volume=0.18[b];\
[4]aformat=channel_layouts=stereo,highpass=f=700,afade=t=in:d=0.55[r];\
[5]aresample=48000,aformat=channel_layouts=stereo,adelay=8500|8500,aecho=0.8:0.85:60|120:0.4|0.25,volume=0.9[c];\
[6]volume='if(lt(mod(t+0.2,1),0.04),0.25,0)':eval=frame,adelay=800,aformat=channel_layouts=stereo,atrim=0:9.6[k];\
[m][a][b][r][c][k]amix=inputs=6:normalize=0,apad,atrim=0:11,loudnorm=I=-16:TP=-1.5,aresample=48000,afade=t=out:st=9.3:d=1.7[o]" -map 0:v -map "[o]" -c:v copy -c:a aac -b:a 192k -t 11 -movflags +faststart $2
