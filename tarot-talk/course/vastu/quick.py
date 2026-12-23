# Fills the page numbers into the quick notes: {{8}} is the page of chapter 8 in the full book, [[8]] is the page of that topic in the notes.
# usage: python3 quick.py en "1:8 2:12 3:16 ..."   (the list that make.js prints after "chapters start" for the full book)
#        python3 quick.py pages en             (after a build of the notes: finds the page of every topic; then run the first line and build again)
import glob,json,os,re,subprocess,sys
if sys.argv[1]=="pages":
    lang=sys.argv[2];src=open(f"{lang}-quick/00.src").read();topics=re.findall(r"@sec (.+)\n%(?:guide ch=|data (?:remedies|clients)_)(\d+)",src)
    pdf=max(glob.glob(f"out/vastu-quick-notes-{lang}*.pdf"),key=os.path.getmtime)
    P=[" ".join(p.split()).lower() for p in subprocess.run(["pdftotext",pdf,"-"],capture_output=True,text=True).stdout.split("\f")];n=19;at={}
    for title,ch in topics:n=next(i for i in range(n,len(P)) if P[i].startswith(title.lower()));at[ch]=n+1;n+=1
    json.dump(at,open(f"{lang}-quick/pages.json","w"));print(at);sys.exit()
lang,starts=sys.argv[1],dict(x.split(":") for x in sys.argv[2].split())
own=json.load(open(f"{lang}-quick/pages.json")) if os.path.exists(f"{lang}-quick/pages.json") else {}
s=open(f"{lang}-quick/00.src").read()
s=re.sub(r"\{\{(\d+)\}\}",lambda m:starts[m[1]],s)
open(f"{lang}-quick/00.txt","w").write(re.sub(r"\[\[(\d+)\]\]",lambda m:str(own.get(m[1],"0")),s))
