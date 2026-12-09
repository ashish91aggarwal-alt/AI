import json,urllib.request,urllib.parse,time,sys
UA={"User-Agent":"TTReelBot/1.0 (ashish)"}
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
        except Exception as e: time.sleep(20*(i+1))
    raise SystemExit("fail")
key,q,must,bad=sys.argv[1],sys.argv[2],sys.argv[3].split(","),sys.argv[4].split(",")
p=urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":"filetype:bitmap "+q,"gsrnamespace":6,"gsrlimit":30,"prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":1280,"format":"json"})
d=json.loads(get("https://commons.wikimedia.org/w/api.php?"+p))
for pg in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda x:x["index"]):
    t=pg["title"].lower();ii=pg["imageinfo"][0];lic=ii.get("extmetadata",{}).get("LicenseShortName",{}).get("value","")
    if any(m in t for m in must) and not any(b and b in t for b in bad) and ii["height"]>=700 and ("CC" in lic or "Public" in lic or "PD" in lic):
        time.sleep(5);open(f"mahadev/src/{key}.jpg","wb").write(get(ii["thumburl"]))
        open("mahadev/CREDITS.txt","a").write(f"\n{key}: {pg['title']} | {lic} | {ii['descriptionurl']}");print(key,pg["title"],lic);break
else: print("none",key)
