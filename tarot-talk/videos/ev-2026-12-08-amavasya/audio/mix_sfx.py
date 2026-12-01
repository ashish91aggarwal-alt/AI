# Scratch sound bed from the Kaal Bhairav SFX library (zero credits). Sakshi's voice and a score go on top later.
import subprocess, sys
S='../ev-2026-12-01-kaal-bhairav/audio/sfx/'
cues=[  # file, start s, trim in, length, gain dB
 ('wind.mp3',0,0,20,-30),('wind.mp3',19.5,0,19,-30),
 ('boom.mp3',0.0,0,3,-12),('whoosh.mp3',1.25,0,1.5,-8),('bells.mp3',1.6,1.05,5,-20),
 ('whoosh.mp3',4.5,0,1.5,-12),('wind.mp3',4.6,3,9,-17),
 ('bells.mp3',7.0,1.05,1.2,-16),('bells.mp3',7.65,1.05,1.2,-17),('bells.mp3',8.3,1.05,1.2,-18),('bells.mp3',8.95,1.05,2.5,-15),
 ('wind.mp3',9.6,2,4,-18),('bells.mp3',14.8,1.05,1.4,-17),('bells.mp3',16.2,1.05,1.4,-17),('bells.mp3',17.6,1.05,2,-16),
 ('boom.mp3',19.6,0,2.5,-16),('whoosh.mp3',23.4,0,1.5,-12),('pyre.mp3',27.2,2,6,-26),('bells.mp3',28.3,1.05,2,-18),('bells.mp3',33.5,1.05,5,-18),('wind.mp3',33.5,5,5,-26),
]
inp=[];fl=[]
for i,(f,st,ti,ln,g) in enumerate(cues):
    inp+=['-i',S+f]
    fl.append(f'[{i}:a]atrim={ti}:{ti+ln},asetpts=PTS-STARTPTS,afade=t=out:st={max(0,ln-0.4)}:d=0.4,volume={g}dB,adelay={int(st*1000)}|{int(st*1000)},apad[a{i}]')
fl.append(''.join(f'[a{i}]' for i in range(len(cues)))+f'amix=inputs={len(cues)}:normalize=0,atrim=0:38.5,loudnorm=I=-18:TP=-2[out]')
subprocess.run(['ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',sys.argv[1]],check=True)
