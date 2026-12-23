import json,sys
d=sys.argv[1];C=json.load(open(d+"/charts.json"));K=json.load(open(d+"/karmic.json"));S=json.load(open(d+"/score.json"))
for k in (sys.argv[2:] or C):
    c=C[k];x=K[k];s={p["p"]:p for p in S[k]["planets"]}
    print("##",k,c["birth"],"| Lagna",c["lagna"]["sign"],c["lagna"]["deg"],"D9",c["D9"]["lagna"],c["D9_ok"],c["moon"],c["moon_phase"],"| MD",c.get("md"),[a[0]+" "+a[1] for a in c.get("ad",[])])
    for p in c["planets"]:
        n=p["name"];q=s.get(n,{})
        print(f'  {n:8}H{p["house"]:<3}{p["sign"]:12}{p["deg"]:<5} {(p["dignity"] or "-"):18}{"R " if p["retrograde"] else "  "}{"C " if p["combust"] else "  "} {x["nak"][n][0]} {x["nak"][n][1]} | D9 {c["D9"]["planets"][n]} | D60 {x["d60"][n]} | score {q.get("total")} {q.get("res")} +{q.get("plus")} -{q.get("minus")}')
    print("  karakas",x["karakas"],"KA",x["karakamsha"],"in",x["kin"],"12th",x["k12"],"| karma star",x["karmastar"],"adhana",x["adhana"],"| D60 lagna",x["d60"]["Lagna"],x["d60lagna_steps"])
    print("  mds",c["mds"])
