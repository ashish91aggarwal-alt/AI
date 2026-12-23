"""Writes chl/00.txt, the mistake ledger, from ledger.json (frozen list of every correction of 22 Dec 2026).
New corrections: add a row to "typed" as [chapter, type, old, new, count], then: python3 ledger.py; node make.js 0-99 ledger chl"""
import json,os
d=json.load(open("ledger.json"));T=d["typed"]
A="**Apne aap pakdi jayegi.** ";R="**Padhkar jaanchi.** "
K=[
("naam","Ek cheez, do naam","Ek page par \"mitra\", agle par kuch aur. \"Saathi\" kabhi madadgaar tha, kabhi jeevansaathi.",A+"Har cheez ka ek pakka naam ek list mein hai. Purana naam likha to asli PDF nahi banta."),
("do","Do page par alag baat","Wahi table do jagah haath se likhi thi, isliye dono alag ho gayi.",A+"Karak, madadgaar, ghar, rashi aur sawaal ki tables ab ek hi list se har page par banti hain."),
("khud","Kitaab khud ka hawala de rahi thi","\"Course ki salah\", \"course ki tarkeeb\" jaisi lines.",A+"Yeh shabd ab mana hain. Sirf bahar ki kitaab ka naam bacha hai. Jo salah kisi kitaab se nahi, woh \"Tip\" dabbe mein hai."),
("pehle","Shabd pehle aaya, matlab baad mein","Aise shabd jinka matlab us page tak bataya hi nahi tha.",A+"Khaas shabdon ki list hai. Matlab se pehle shabd aaya to asli PDF nahi banta."),
("vaada","Likha kuch, samjhaya kuch","Heading ya vaada ek baat ka, neeche ki baat doosri.",R+"Har chapter ke \"baad aap\" aur headings ko andar ki baat se milaya."),
("gram","Ek aur kai ka farak (singular, plural)","\"Do rashi\", \"doosre naksha\" jaisi lines.","**Aadhi apne aap.** Aam galtiyan apne aap pakdi jati hain, baaki padhkar."),
("matlab","Ek shabd, do matlab","\"Ghar\" kabhi khaana, kabhi rashi, kabhi makaan.",R+"Rashi ke liye ab \"apni rashi\", makaan alag, khaana alag."),
("saaf","Line jo samajh nahi aati","Adhoori, ulti ya do baar likhi lines.",R+"Seedhi line likhi."),
("tareekh","Tareekh jo purani ho jayegi","\"Abhi\", \"aaj\" likha tha, tareekh nahi.",R+"Ab mahina aur saal likha hai."),
("rule","Rule kuch, udaharan kuch","Udaharan apne hi rule par nahi chal raha tha.",R+"Taakat ke number computer se dobara nikaale, udaharan unse milaye."),
("chart","Sawaal hai, chart nahi","\"Dev ka chart dekhiye\", par chart us page par nahi.",R+"Chart ab wahin chhapa hai."),
("jawab","Jawab adhoora ya door","Quiz ke jawab adhoore, ya sawaal aur jawab alag page par.",R+"Poora jawab, aur jahan ho saka usi page par."),
("pointer","Galat jagah bhejne wali line","\"Neeche dekhiye\", par neeche kuch nahi.",A+"\"Agle page\" jaisi line ab mana hai. Chapter ya page number apne aap bharta hai."),
("code","Kitaab ka code","\"D.72\", \"15.5\" jaise code, jinse kitaab pata nahi chalti.",A+"Bina kitaab ke naam wala code ab mana hai."),
("bol","Bolne ka andaaz","Kahin \"aap\", kahin \"tum\". Namoone sirf aadmi ki boli mein.","**Aadhi apne aap.** \"Tum\" wali kriya mana hai. \"Karta ya karti\" ki baat Chapter 19 mein likhi hai."),
("rang","Rang ka matlab badal jata tha","Hara ek chart mein trikon, doosre mein vyapaar.",A+"Har ghar ka rang tay hai: 1, 5, 9 hara; 4, 7, 10 neela; 6, 8, 12 laal; 2, 3, 11 peela."),
("tasveer","Tasveer mein galti","Galat number, ya naam ek doosre par chadhe hue.","**Aadhi apne aap.** Lagna 1 se 12 ke bahar ho to asli PDF nahi banta. Naam chadhne wali galti aankh se dekhi."),
("num","Number ya hisaab galat","Jod ya ginti ki galti.",R+"Dobara gina."),
("safety","Safety ki line","Khatre wale sawaal par galat jawab ka ishaara.",R+"14416 aur 112 kab, ab saaf likha hai."),
("dabba","Galat dabba","Salah \"Rule\" ke dabbe mein, ya ulta.",R+"Kitaab ki baat \"Rule\", salah \"Tip\"."),
("spell","Spelling","Ek hi shabd do tarah se likha.",A+"Spelling ki list hai. Galat likha to asli PDF nahi banta."),
("naya","Naya hissa","12 rashi, 12 ghar aur swami kyun, kisne likha.","Chapter 6 ke shuru mein joda."),
]
assert {t[1] for t in T}<={k[0] for k in K}
W=d["words"];words=sum(w[2] for w in W);cnt=lambda k:sum(t[4] for t in T if t[1]==k)
extra={"khud":d["self"],"rang":d["colours"],"dabba":sum(d["labels"].values())}
total=sum(t[4] for t in T)+words+sum(extra.values())
c=lambda s:s.replace("|","/").replace("[[","").replace("]]","").replace("::",":").strip()
o=["@sec Galtiyon ka ledger",f"Ek alag reviewer ne pehle galtiyon ki **19 kism** ka naksha banaya aur 229 galtiyan likhin. Phir har kism ko poori kitaab mein dhoondha. Is ledger mein **{total} sudhaar** hain, {len(K)} hisson mein.",
"!remember **Pehle** = purani line. **Ab** = nayi line. **Ch** = Chapter ka number. **QG** = Quick Guide. \"…\" ka matlab: lambi line ka sirf badla hua tukda.",
"## Kis kism ki kitni galtiyan","| No. | Kism | Kitni theek hui |"]
for i,k in enumerate(K,1):
    n=cnt(k[0])+extra.get(k[0],0)
    if k[0]=="spell":o.append(f"| {i} | Spelling, aur ek hi shabd har jagah | {n+words} |")
    else:o.append(f"| {i} | {k[1]} | {n} |")
o+=[f"| Kul | | {total} |","!caution Jahan \"Padhkar jaanchi\" likha hai, wahan computer nahi, padhne wala galti pakadta hai. Wahan nayi galti phir bhi chhoot sakti hai. Mile to isi ledger mein nayi line judegi."]
for i,k in enumerate(K,1):
    o+=["====" if i==1 else "===",f"## {i}. {k[1]}",f"**Galti kya thi:** {k[2]}",f"**Dobara na ho:** {k[3]}"]
    rows=[t for t in T if t[1]==k[0]]
    if k[0]=="khud":o.append(f"Neeche ki lines ke alawa \"course ki salah\", \"course ki tarkeeb\" jaise tukde **{d['self']} jagah** se hataye.")
    if k[0]=="rang":o.append(f"Neeche ki lines ke alawa **{d['colours']} jagah** chart ya uske shabdon ka rang badla.")
    if k[0]=="dabba":o.append(f"Iske alawa **{extra['dabba']} dabbon** mein \"Kab kamzor\" ki jagah sahi naam laga: Kab behtar, Dhyan rakhiye ya Note.")
    o.append("| Ch | Pehle | Ab |")
    for t in sorted(rows,key=lambda t:(t[0]=="QG",t[0])):o.append(f"| {t[0] if t[0]=='QG' else int(t[0])} | {c(t[2])}{f' ({t[4]} jagah)' if t[4]>1 else ''} | {c(t[3])} |")
o+=["====","## Shabdon ki list: poori kitaab mein",f"Yeh **{words} badlaav** har chapter mein ek saath hue. Number batata hai kitni jagah.","| Pehle | Ab | Kitni | Pehle | Ab | Kitni |"]
for i in range(0,len(W),2):
    r=[*W[i],*(W[i+1] if i+1<len(W) else ["","",""])];o.append("| "+" | ".join(c(str(x)) for x in r)+" |")
os.makedirs("chl",exist_ok=True);open("chl/00.txt","w").write("\n".join(o)+"\n");print(total,len(T))
