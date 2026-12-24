# all timing in one place: change ST (line starts) when Sakshi's voice comes in, then rebuild
import json,subprocess
ST=[.15,4.2,10.3,15.6,20.5,27.0,28.9,32.8,38.8]; END=46.5
D=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'g{i}.wav'])) for i in range(9)]
CAP=[["Aapki kundli mein\n*achha* zyada hai, ya ~bura?~"],
["Ashtakvarga har insaan ki","kundli mein poore","*672 nishaan* lagata hai"],
["Inmein se *337 achhe*","hote hain, aur ~335 bure~"],
["Ab har ~bure~ nishaan ko","ek *achhe* nishaan se","*kaatte jaiye*"],
["Sab kat jaayenge,","aur aakhir mein","bachenge *sirf do*"],
["*Dono achhe*"],
["Ambani hon ya aap,","har kundli mein","*yahi do* bachte hain"],
["Toh jab bhi lage ki kismat","mein sirf ~bura~ likha hai,","in *do diyon* ko","yaad kar lijiye"],
["Aapke *achhe nishaan*","kahan baithe hain,","yeh dekhne ke liye","*link bio mein* hai"]]
cap=[]
for s,d,c in zip(ST,D,CAP):
    n=[len(x.replace('*','').replace('~',''))+3 for x in c]; t=s
    for x,k in zip(c,n): e=t+d*k/sum(n); cap.append({"text":x,"t0":round(t,2),"t1":round(e-.02,2)}); t=e
    cap[-1]["t1"]=round(s+d+.25,2)
cap[0]["t0"]=0; cap[-1]["t1"]+=1
import sys
pic=sys.argv[1]; size=[int(sys.argv[2]),int(sys.argv[3])]; k=size[0]/1080; fps=int(sys.argv[4])
json.dump({"size":size,"fps":fps,"zone":"organic","lufs":-14,"fonts":"fonts","crf":17,"max_static":60,
 "sources":{"pic":pic},"segments":[{"src":"pic","in":0,"out":END,"audio":"mute","note":"one unbroken code-made shot"}],
 "voice":[{"id":f"g{i}","file":f"g{i}.wav","t":ST[i]} for i in range(9)],
 "captions":cap,"caption_style":{"font":"Poppins","size":round(60*k),"accent":"#FFC94D","y":round(1400*k),"mode":"phrase","outline":max(1,round(3*k))},
 "music":{"file":"music.wav","in":0,"t":0,"gain":-3,"duck":7,"fade_in":.6,"end":"fade","tail":3.0},
 "sfx":[{"file":"water.wav","t":0,"gain":-19,"hit":0,"why":"real lake water, the place we are in"},
        {"file":"/home/user/ai/tarot-talk/assets/audio/sfx-library/real/singing-bowl-hit.wav","t":25.75,"gain":-9,"hit":.02,"why":"the last pair is gone, only two are left"}]},
 open('edl.json','w'),indent=1,ensure_ascii=False)
