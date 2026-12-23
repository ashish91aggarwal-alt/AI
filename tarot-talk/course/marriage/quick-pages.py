"""Puts the page numbers into the quick notes: pages of the full course, and pages of the topics in the notes themselves.
In the quick notes a page is written as "Chapter 5, page 31". Run this after the full course was built again:
  python3 quick-pages.py en "Marriage Astrology Course (English)"   (or hi and the Hinglish name)
The list of topics takes its numbers from the built quick notes, so build the notes, run this and build them again."""
import re,subprocess,sys
lang,name=sys.argv[1:3]
text=subprocess.run(["pdftotext","-layout",f"out/{name}.pdf","-"],capture_output=True,text=True).stdout.split("\f")
start={}
for i,p in enumerate(text,1):
    for n in re.findall(r"Chapter (\d+)\b[^\n]*\s%d\s*$"%i,p,re.M):start.setdefault(int(n),i)   # the line at the foot of a page
f=f"{lang}-quick/00.txt";s=open(f).read()
s=re.sub(r"(Chapter (\d+), page )(\d+|<\d+>)",lambda m:m[1]+str(start[int(m[2])]),s)
notes=f"out/{name.replace('Course','Quick Notes')}.pdf"
text=subprocess.run(["pdftotext","-layout",notes,"-"],capture_output=True,text=True).stdout.split("\f")
for title,n in re.findall(r"@sec (.*)\n%guide ch=(\d+)",s):
    page=next((i for i,p in enumerate(text,1) if re.search(r"^\s*[^\n]*Chapter %s, page"%n,"\n".join(p.split("\n")[:8]),re.M) and i>17),None)
    if page:s=s.replace(re.search(r"\| %s \| (?:\d+|<\d+>) \|"%re.escape(title),s)[0],f"| {title} | {page} |")
for title in re.findall(r"@sec (.*)\n%(?:remedyset|clientguide)",s):   # these two topics have no chapter line, so look for their heading
    page=next((i for i,p in enumerate(text,1) if title.lower() in "\n".join(p.split("\n")[:4]).lower() and i>17),None)
    if page:s=re.sub(r"\| %s \| \d+ \|"%re.escape(title),f"| {title} | {page} |",s)
open(f,"w").write(s);print(start)
