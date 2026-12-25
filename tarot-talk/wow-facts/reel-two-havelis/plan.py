# timing in one place: change ST when Sakshi's voice comes in. usage: plan.py pic.mp4 W H FPS
import json,subprocess,sys
ST=[.1,5.6,11.3,15.2,20.3,25.5]; END=32.2
D=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'g{i}.wav'])) for i in range(6)]
CAP=[["Shani ke 19 saal ke\n~mushkil waqt~ mein,","*3 saal 2 mahine sukh*\nke bhi hain"],
["Ise kehte hain\n*Shukra ka samay*"],
["Aur *Shukra ki mahadasha*","yaani *sukh ka waqt*"],
["Iske andar ~Shani ka diya~ hai,\nyaani ~mushkil~","Woh bhi ~3 saal 2 mahine~"],
["Yaani mushkil waqt mein\njitna *sukh* hai,","achhe waqt mein\nutni hi ~mushkil~"],
["Isliye ghabraiye mat","*Shukra ka samay*\nmushkil waqt ke andar","*pehle se tay hai*"]]
pic=sys.argv[1]; size=[int(sys.argv[2]),int(sys.argv[3])]
cap=[]
for s,d,c in zip(ST,D,CAP):
    n=[len(x.replace('*','').replace('~',''))+3 for x in c]; t=s
    for x,k in zip(c,n): e=t+d*k/sum(n); cap.append({"text":x,"t0":round(t,2),"t1":round(e-.02,2)}); t=e
    cap[-1]["t1"]=round(s+d+.25,2)
cap[0]["t0"]=0
for c in cap:   # over the carpets the caption goes to the top, so the woven name stays clean; under the lanterns it stays low
    c["y"]=round((270 if c["t0"]<2.5 or 11<c["t0"]<15 else 1590)*size[0]/1080)
k=size[0]/1080; fps=int(sys.argv[4])
json.dump({"size":size,"fps":fps,"zone":"organic","lufs":-14,"fonts":"fonts","crf":17,"max_static":60,
 "sources":{"pic":pic},"segments":[{"src":"pic","in":0,"out":END,"audio":"mute","note":"one unbroken code-made shot"}],
 "voice":[{"id":f"g{i}","file":f"g{i}.wav","t":ST[i]} for i in range(6)],
 "captions":cap,"caption_style":{"font":"Poppins","size":round(52*k),"accent":"#FFC94D","y":round(1480*k),"mode":"phrase","outline":max(1,round(3*k))},
 "music":{"file":"/tmp/job/music.wav","in":0,"t":0,"gain":-3,"duck":7,"fade_in":.6,"end":"fade","tail":3.0},
 "sfx":[{"file":"amb.wav","t":0,"gain":-16,"hit":0,"why":"lake water: faint in the halls, close when the camera is over it"}]},
 open('edl.json','w'),indent=1,ensure_ascii=False)
