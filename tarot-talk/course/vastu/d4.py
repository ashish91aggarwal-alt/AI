"""D4 (Chaturthamsha) and house 4 facts for the made-up people of charts/charts.json -> d4.json.
D4 rule (Brihat Parashara Hora Shastra, chapter on the sixteen divisions): four parts of 7 degrees 30 minutes; the parts belong to
the sign itself, then the 4th, 7th and 10th sign from it.   Usage: python3 d4.py"""
import json,os
H=os.path.dirname(os.path.abspath(__file__));B=H+"/charts/"
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
L="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
def d4(sign,deg):return (S.index(sign)+3*min(3,int(deg/7.5)))%12
def work():
    C=json.load(open(B+"charts.json"));Z=json.load(open(B+"score.json"));out={}
    for n,c in C.items():
        la=d4(c["lagna"]["sign"],c["lagna"]["deg"]);h=lambda s:(s-la)%12+1
        pl={p["name"]:dict(sign=S[d4(p["sign"],p["deg"])],house=h(d4(p["sign"],p["deg"]))) for p in c["planets"]}
        b=Z[n]["houses"][3];four=(la+3)%12
        out[n]=dict(rising=S[la],part=int(c["lagna"]["deg"]/7.5)+1,deg=c["lagna"]["deg"],planets=pl,house4=dict(sign=S[four],lord=L[four],lordHouse=pl[L[four]]["house"],sits=[k for k,v in pl.items() if v["house"]==4]),lordOfBirth4=dict(planet=b["lord"],house=pl[b["lord"]]["house"],sign=pl[b["lord"]]["sign"]))
    json.dump(out,open(H+"/d4.json","w"),indent=0)
    return C,Z,out
if __name__=="__main__":
    C,Z,out=work()
    sc=lambda n,p:next((x["total"],x["res"]) for x in Z[n]["planets"] if x["p"]==p)
    for n,o in out.items():
        b=Z[n]["houses"][3];lo=b["lord"];c=C[n]
        print(n,"| birth H4",S[b["sign"]],"lord",lo,"in",b["lordHouse"],sc(n,lo),"sits",b["sits"],"sees",b["sees"],"Mars",sc(n,"Mars"),"H11 lord",Z[n]["houses"][10]["lord"],sc(n,Z[n]["houses"][10]["lord"]),"| D4 rising",o["rising"],"part",o["part"],o["deg"],"H4",o["house4"],"L4 in D4",o["lordOfBirth4"])
