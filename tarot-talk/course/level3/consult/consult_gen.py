"""Works out the tables of the six clients of Chapter 42 and writes consult/facts.json for facts.js.
Usage: python consult/consult_gen.py   (needs pyswisseph). The charts of the people: ../kit/charts.py ../level3/consult, then ../kit/score.py ../level3/consult"""
import json,os,sys
from datetime import datetime,timedelta
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);sys.path.insert(0,R)
OLD=json.load(open(R+"/../basic/people.json"));NEW={k:v for k,v in json.load(open(H+"/people.json")).items() if k not in OLD and k!="_today"}
g={"MORE_PEOPLE":NEW,"__file__":R+"/facts_gen.py","__name__":"facts_gen"};exec(compile(open(R+"/facts_gen.py").read(),"facts_gen.py","exec"),g)
from question_votes import votes
import swisseph as swe
T,F,S=(g[k] for k in ("T","F","SIGNS"));O={}
def words(x): return g["J_"](x)
CUSPS={"nikhil":{10:"work",7:"a business partner",6:"a post and competition"},"shalini":{7:"marriage",4:"a home of her own"},"farid":{10:"the shop",6:"a new loan",12:"paying back"},"ritu":{7:"marriage",11:"the wish"},"thomas":{12:"living abroad",10:"work"}}
def cusps(q,rows,sig): return [["Cusp","The question","Sub lord","Strong houses","Weaker houses"]]+[[str(c),w,rows[c][4],words(sig[rows[c][4]]["strong"]),words(sig[rows[c][4]]["weak"])] for c,w in q.items()]
for n in NEW:
    f=F[n];kp=g["kp"]
    O["ck_"+n]=[["Planet","Karaka","Navamsha sign","House from the karakamsa"]]+[[p,g["KAR"][i],*f["nav"][p].split(" k")] for i,p in enumerate(f["kar"])]
    if n in CUSPS: O["cc_"+n]=cusps(CUSPS[n],{int(r[0]):r for r in T["cusp_"+n][1:]},kp.significations(kp.kp_chart(g["birth"](n))))
    O["cn_"+n]=T["nadi_"+n]
    O["cl_"+n]=[["Planet","House","Awake or asleep","House for the year"]]+[[r[0],r[1],r[4],y[4]] for r,y in zip(T["lk_"+n][1:],T["lk1_"+n][1:])]
# Usha: the question chart, the number she says, and her Moon at different hours of the day
W=datetime(2026,12,23,11,20);v,L,so,a,t=g["tchart"](W);V=votes(a,L,10,(L["Moon"]-L["Sun"])%360<180)
g["horary"]("usha",147,W,28.6139,77.2090,"job_career");h=F["hor_usha"]
Q=dict(question={"draw":t,"votes":{k:V[k] for k in ("v1","v2","v3","b1","b2","l1","hl","res")}},number=h["chart"]);print(Q)
O["cc_usha"]=cusps({10:"work",7:"a business",2:"money",11:"the wish"},{int(r[0]):r for r in T["hcusp_usha"][1:]},h["sig"])
ls="Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury".split();yr=dict(zip(ls,(7,20,6,10,7,18,16,19,17)));START=datetime(2026,12,22)
hours=[]
for hh in (6,12,18):
    y,m,d=NEW["usha"][:3];swe.set_sid_mode(swe.SIDM_LAHIRI);l=swe.calc_ut(swe.julday(y,m,d,hh-5.5),swe.MOON,swe.FLG_MOSEPH|swe.FLG_SIDEREAL)[0][0];i=int(l/(40/3));t=datetime(y,m,d,hh)-timedelta(days=(l/(40/3)%1)*yr[ls[i%9]]*365.25)
    while (e:=t+timedelta(days=yr[ls[i%9]]*365.25))<START: t=e;i+=1
    hours.append([f"{hh%12 or 12} {'AM' if hh<12 else 'PM'}",S[int(l//30)],g["dms"](l),ls[i%9],g["nice"](e)])
O["hours_usha"]=[["Birth time","Moon sign","Degree in the sign","Mahadasha now","It ends on"]]+hours
json.dump(O,open(H+"/facts.json","w"),default=str,separators=(",",":"),sort_keys=True);print(len(O),"tables")
