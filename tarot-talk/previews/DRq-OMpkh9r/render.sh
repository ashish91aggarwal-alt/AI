set -e
python3 build.py
A=/home/claude/ai/tarot-talk/assets/audio
ffmpeg -y -loglevel error -f concat -i fr/list.txt -i $A/music/indian-calm-yaman-D-48s.mp3 -i $A/sfx-library/whoosh-long-low-01.wav -i $A/sfx-library/whoosh-med-mid-01.wav -filter_complex "[0:v]fps=30,format=yuv420p,setsar=1[v];[1:a]atrim=0:11.45,afade=t=in:d=0.8,afade=t=out:st=9.9:d=1.5,volume=0.8[m];[2:a]adelay=3300|3300,volume=0.7[w1];[3:a]adelay=3900|3900,volume=0.6[w2];[m][w1][w2]amix=inputs=3:normalize=0,atrim=0:11.45[a]" -map "[v]" -map "[a]" -t 11.45 -c:v libx264 -preset veryfast -crf 20 -c:a aac -movflags +faststart preview.mp4
python3 -c "
from PIL import Image
ims=[Image.open(f'fr/c{i}.png').resize((270,480)) for i in range(7)]
s=Image.new('RGB',(270*7,480));[s.paste(m,(i*270,0)) for i,m in enumerate(ims)];s.save('contact_preview.png')
Image.open('fr/c0.png').convert('RGB').save('poster.jpg',quality=88)"
ffprobe -v error -show_entries format=duration -of csv=p=0 preview.mp4
