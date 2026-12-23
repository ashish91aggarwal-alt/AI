"""Puts the page numbers of the full course into the quick notes.
In the quick notes a page is written as "Chapter 5, page 31". Run this after the full course was built again:
  python3 quick-pages.py en "Children and Parenting Astrology Course (English)"   (or hi and the Hinglish name)"""
import glob,re,subprocess,sys
lang,name=sys.argv[1:3]
text=subprocess.run(["pdftotext","-layout",f"out/{name}.pdf","-"],capture_output=True,text=True).stdout.split("\f")
start={}
for i,p in enumerate(text,1):
    for n in re.findall(r"Chapter (\d+)\b[^\n]*\s%d\s*$"%i,p,re.M):start.setdefault(int(n),i)   # the line at the foot of a page
for f in glob.glob(f"{lang}-quick/0*.txt"):
    s=open(f).read();s=re.sub(r"(Chapter (\d+), page )(\d+|<\d+>)",lambda m:m[1]+str(start[int(m[2])]),s);open(f,"w").write(s)
print(start)
