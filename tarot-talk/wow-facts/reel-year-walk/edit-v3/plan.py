# timing in one place: change ST when Sakshi's voice comes in. usage: plan.py pic.mp4 W H FPS
import json,subprocess,sys
ST=[.15,5.5,11.35,16.5,18.8,23.2]; END=31.2
D=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'g{i}.wav'])) for i in range(6)]
CAP=[["*120 saal* mein insaan\nsab kuch dekh leta hai,","aur woh bhi *barabar*"],
["~Shani ki mahadasha~ mein","jitni *Shukra ki antardasha* hai,"],
["*Shukra ki mahadasha* mein","utni hi ~Shani ki antardasha~ hai"],
["Dono *3 saal 2 mahine*"],
["Yaani mushkil mein\njitna *sukh*,","sukh mein utni hi ~mushkil~"],
["Isliye ghabraiye mat","*Achha samay*,\nmushkil waqt ke andar","*pehle se tay hai*"]]
pic=sys.argv[1]; size=[int(sys.argv[2]),int(sys.argv[3])]; cap=[]
for s,d,c in zip(ST,D,CAP):
    n=[len(x.replace('*','').replace('~',''))+3 for x in c]; t=s
    for x,k in zip(c,n): e=t+d*k/sum(n); cap.append({"text":x,"t0":round(t,2),"t1":round(e-.02,2)}); t=e
    cap[-1]["t1"]=round(s+d+.25,2)
cap[0]["t0"]=0
cap.append({"text":"Apni mahadasha jaaniye\n*link in bio*","t0":28.95,"t1":END})   # quiet ending, nobody speaks over it
for c in cap:   # top of frame while a carpet name is on screen, low otherwise
    c["y"]=round((250 if 5.4<c["t0"]<7 or 11.3<c["t0"]<13 else 420 if c["t0"]<5 else 1400)*size[0]/1080)
k=size[0]/1080; fps=int(sys.argv[4])
json.dump({"size":size,"fps":fps,"zone":"organic","lufs":-14,"fonts":"fonts","crf":17,"max_static":60,
 "sources":{"pic":pic},"segments":[{"src":"pic","in":0,"out":END,"audio":"mute","note":"code-made film, cuts inside"}],
 "voice":[{"id":f"g{i}","file":f"g{i}.wav","t":ST[i]} for i in range(6)],
 "captions":cap,"caption_style":{"font":"Poppins","size":round(52*k),"accent":"#FFC94D","y":round(1480*k),"mode":"phrase","outline":max(1,round(3*k))},
 "music":{"file":"/tmp/job/music.wav","in":0,"t":0,"gain":-3,"duck":7,"fade_in":.6,"end":"fade","tail":3.6}},
 open('edl.json','w'),indent=1,ensure_ascii=False)
print(D,cap)
