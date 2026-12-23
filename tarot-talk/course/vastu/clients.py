"""The five clients of the chapter "Five complete consultations". Joins them with the people of ../basic, works out their charts, and writes
charts/people.json, charts/charts.json, charts/score.json and charts/session.json (sunrise, dasha sums, D4 and the sky on the day of the session).
Run d4.py afterwards.   Usage: python clients.py   (needs pyswisseph in a venv, like ../kit/charts.py)"""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/../kit")
import charts,score,swisseph as swe
from chart import BirthData,vedic_chart
from d4 import d4
S=score.S;swe.set_sid_mode(swe.SIDM_LAHIRI)
NEW={"shalini":([1991,7,18,13,20,27.4924,77.6737,"Mathura"],"2027-01-10"),"vikram":([1997,9,23,13,40,30.901,75.8573,"Ludhiana"],"2027-01-11"),
 "joseph":([1989,11,6,21,20,9.9312,76.2673,"Kochi"],"2027-01-12"),"manoj":([1980,4,14,8,50,26.9124,75.7873,"Jaipur"],"2027-01-13"),"leela":([1967,2,9,17,20,12.2958,76.6394,"Mysuru"],"2027-01-14")}
SKY=dict(Sun=0,Mars=4,Jupiter=5,Saturn=6,Rahu=swe.MEAN_NODE)
def at(jd,p):
    x,_=swe.calc_ut(jd,p,swe.FLG_SIDEREAL|swe.FLG_SPEED|swe.FLG_MOSEPH);return x[0],x[3]
def noon(day):return swe.julday(*map(int,day.split("-")),12-5.5)
def changes(start,end):   # the days on which Jupiter, Saturn and Rahu enter a new sign
    out=[];jd=noon(start);sign=lambda t,p:int(at(t,SKY[p])[0]//30)
    while jd<noon(end):
        for p in("Jupiter","Saturn","Rahu"):
            if sign(jd,p)!=sign(jd+1,p):
                a,b=jd,jd+1
                for _ in range(20):
                    c=(a+b)/2
                    if sign(c,p)==sign(jd,p):a=c
                    else:b=c
                out.append(["%d-%02d-%02d"%swe.revjul(b+5.5/24)[:3],p,S[sign(b,p)]])
        jd+=1
    return out
if __name__=="__main__":
    B=json.load(open(H+"/../basic/people.json"));C=json.load(open(H+"/../basic/charts.json"));X={}
    for n,(t,day) in NEW.items():
        charts.TODAY=day;B[n]=t;C[n]=charts.build(t);y,m,d,hh,mm,la,lo,pl=t;v=vedic_chart(BirthData(y,m,d,hh,mm,5.5,la,lo,place=pl))
        q=swe.revjul(swe.rise_trans(swe.julday(y,m,d,-5.5),0,swe.CALC_RISE,(lo,la,0),0,0,swe.FLG_MOSEPH)[1][0]+5.5/24)[3];mo=next(p for p in v["planets"] if p["name"]=="Moon")["longitude"]
        L=S.index(C[n]["lagna"]["sign"]);M=int(mo//30)
        X[n]=dict(day=day,born=[y,m,d,hh,mm,pl],sunrise=round(q*60),gone=mo%(40/3)/(40/3),nak=int(mo//(40/3)),
          inner=[[a["lord"],s["lord"],str(s["start"])[:10],str(s["end"])[:10]] for a in v["vimshottari"]["mahadashas"] for s in a["sub"] if str(s["end"])[:10]>day and str(s["start"])[:10]<"2031-06-01"],
          sky={p:dict(sign=S[int(at(noon(day),i)[0]//30)],back=at(noon(day),i)[1]<0 and p!="Rahu") for p,i in SKY.items()},rising=L,moon=M,changes=changes(day,"2028-08-01"))
    os.makedirs(H+"/charts",exist_ok=True)
    for f,o in(("people",B),("charts",C),("score",{n:score.chart(c) for n,c in C.items()}),("session",X)):json.dump(o,open(f"{H}/charts/{f}.json","w"),indent=0)
    print(len(C),"charts",X["shalini"]["changes"])
