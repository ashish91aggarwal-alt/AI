import json,urllib.request,urllib.parse,time,sys
UA={"User-Agent":"TTReelBot/1.0 (ashish; contact via claude)"}
Q={"1_kedarnath":"Kedarnath Temple","2_trishul":"Trishul Shiva","3_damru":"Damaru drum","4_nandi":"Nandi bull statue","5_rudraksha":"Rudraksha seeds beads","6_aarti":"Ganga Aarti Dashashwamedh","7_moon":"Shiva crescent moon hair statue"}
def get(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except Exception as e: print("retry",e); time.sleep(20*(i+1))
    raise SystemExit("fail "+u)
cred=[]
import os
for k,q in Q.items():
    if os.path.exists(f"mahadev/src/{k}.jpg"): continue
    p=urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":"filetype:bitmap "+q,"gsrnamespace":6,"gsrlimit":15,"prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":1280,"format":"json"})
    d=json.loads(get("https://commons.wikimedia.org/w/api.php?"+p))
    pages=sorted(d["query"]["pages"].values(),key=lambda x:x["index"])
    for pg in pages:
        ii=pg["imageinfo"][0];m=ii.get("extmetadata",{})
        lic=m.get("LicenseShortName",{}).get("value","")
        if ii["height"]>=800 and any(s in lic for s in["CC","Public domain","PD"]):
            open(f"mahadev/src/{k}.jpg","wb").write(get(ii["thumburl"]))
            cred.append(f"{k}: {pg['title']} | {lic} | {m.get('Artist',{}).get('value','')[:80]} | {ii['descriptionurl']}")
            print(cred[-1]);break
    time.sleep(15)
open("mahadev/CREDITS.txt","a").write("\n".join(cred))
