"""Works out the practice people and the practice questions of Level 3 and writes practice/data.json for practice-drills.js.
Usage: python practice_gen.py   (needs pyswisseph; people come from practice/people.json; first run ../kit/charts.py practice)"""
import json,os
from datetime import datetime
H=os.path.dirname(os.path.abspath(__file__));NEW=json.load(open(H+"/practice/people.json"));NEW.pop("_today",None)
g={"MORE_PEOPLE":NEW,"__file__":H+"/facts_gen.py","__name__":"facts_gen"};exec(compile(open(H+"/facts_gen.py").read(),"facts_gen.py","exec"),g)
from question_votes import votes
ch,karakas,karakamsa,chara,kp,J,LK,SL,SIGNS,NINE,P=(g[k] for k in ("ch","karakas","karakamsa","chara","kp","J","LK","SIGN_LORD","SIGNS","NINE","P"))
sl=g["stronger_lord"];r4=lambda x:round(x,4);TODAY=g["TODAY"];O={"people":{},"questions":{},"numbers":{}}
def kpd(c):
    s=kp.significations(c);w={r["planet"]:r for r in c["planets"]}
    return {"cusps":[[r4(x["longitude"]),x["sign_lord"],x["star_lord"],x["sub_lord"]] for x in c["cusps"]],"planets":{p:[r4(w[p]["longitude"]),w[p]["house"],w[p]["star_lord"],w[p]["sub_lord"]] for p in NINE},"sig":{p:[s[p]["strong"],s[p]["weak"]] for p in NINE}}
for n in NEW:
    v,L,so,a=ch(n);k,nav,nl=karakamsa(n);fwd,_,o=chara(n);A=LK.analyse_teva(v,g["birth_dt"](n),datetime.fromisoformat(TODAY));F=g["F"][n]
    O["people"][n]={"birth":P[n],"asc":r4(v["lagna"]["longitude"]),"lon":{p:r4(L[p]) for p in NINE},"nav":nav,"navLagna":nl,"kar":[p for p,_ in karakas(n)],"kar8":[p for p,_ in karakas(n,True)],
      "arudha":[J.arudha((a+h)%12,so,L) for h in range(12)],"lords":[sl((a+h)%12,so,L) for h in range(12)],
      "chara":{"fwd":fwd,"rows":[[s,sl(s,so,L),y,t.year,e.year] for s,t,e,y,_ in o]},"nar":F["nar_start"],
      "kp":kpd(kp.kp_chart(g["birth"](n))),"kp_draw":F["kp_chart"],"teva":F["teva"],"asleep":A["sleeping_planets"],"sleepHouses":[x["house"] for x in A["sleeping_houses"]],"run":A["running_year"]}
# questions asked in Delhi: name -> time, house, wording is in the pages
QS={"ring":((2027,2,8,10,40),4),"transfer":((2027,1,18,17,30),10),"parcel":((2027,3,3,12,15),3),"plot":((2027,2,20,8,50),4),"exam2":((2027,1,27,19,5),5),"friend":((2027,3,15,15,45),2),"scooter":((2027,2,14,14,10),4),"course":((2027,4,6,11,25),9),"promotion":((2027,4,21,9,35),10),"loan2":((2027,5,11,16,20),6),"visit":((2027,5,24,18,40),7),"wish":((2027,6,9,7,30),11)}
for n,(w,h) in QS.items():
    v,L,so,a,c=g["tchart"](datetime(*w));V=votes(a,L,h,(L["Moon"]-L["Sun"])%360<180);O["questions"][n]={"when":w,"house":h,"asc":r4(v["lagna"]["longitude"]),"lon":{p:r4(L[p]) for p in NINE},"draw":c,"retro":[p["name"] for p in v["planets"] if p["retrograde"] and p["name"] in NINE[:7]],**{k:V[k] for k in ("v1","v2","v3","b1","b2","mal","l1","hl","how","third","meet","res")}}
# a number from 1 to 249 with the moment of the question
for n,(num,w,ev) in {"n1":(41,(2027,2,8,10,40),"job_career"),"n2":(133,(2027,2,8,10,40),"job_career"),"n3":(176,(2027,3,3,12,15),"property_home"),"n4":(207,(2027,3,3,12,15),"loan_get"),"n5":(14,(2027,4,6,11,25),"job_career"),"n6":(98,(2027,4,6,11,25),"loan_get")}.items():
    g["horary"](n,num,datetime(*w),28.6139,77.2090,ev);T=g["T"];F=g["F"]["hor_"+n];O["numbers"][n]={"num":num,"when":w,"draw":F["chart"],"cusps":[r[1:] for r in T["hcusp_"+n][1:]],"planets":{r[0]:r[1:] for r in T["hpl_"+n][1:]},"sig":{p:[F["sig"][p]["strong"],F["sig"][p]["weak"]] for p in NINE}}
st=g["st"];O["sub249"]=[[r4(l),*g["lords"](l)] for l in st]
R=g["ruling"];O["ruling"]={}
for n,w in {"r1":(2027,2,8,10,40),"r2":(2027,3,3,12,15),"r3":(2027,4,6,20,25)}.items(): R(n,datetime(*w),28.6139,77.2090);O["ruling"][n]={"when":w,"list":[r[1] for r in g["T"][n][1:]],"labels":[r[0] for r in g["T"][n][1:]]}
json.dump(O,open(H+"/practice/data.json","w"),default=str,separators=(",",":"));print(len(O["people"]),"people",len(O["questions"]),"questions")
if __name__=="__main__":
    for n,d in O["people"].items(): print(n,SIGNS[int(d["asc"]//30)],round(d["asc"]%30,1),"kar",[p[:3] for p in d["kar"]],"asleep",len(d["asleep"]),"nar",d["nar"])
    for n,q in O["questions"].items(): print(n,SIGNS[int(q["asc"]//30)],q["v1"],q["v2"],q["v3"],q["how"],q["l1"],q["hl"],q["res"],q["third"])
    for n,q in O["numbers"].items(): print(n,q["num"],[c[3] for c in q["cusps"]])
