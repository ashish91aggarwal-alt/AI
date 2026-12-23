"""Makes the text of the quick notes from the full book, so that a table can never differ between them.
Usage: node ../kit/make.js en > /tmp/full-en.log; python3 quick.py en /tmp/full-en.log; node ../kit/make.js quick-en      (the same with hi)
In quick-src.txt every page is written once with English and Hinglish lines (E: and H:). Other lines:
<< 05 | One planet starts the line     copies the line, or the whole table, whose English text starts like this, from file 05 of this language
%topic 12                              new section with the title of Chapter 12. The lines below it come first, and then %guide prints its conditions, combinations, results, mistakes and points
{c12}                                  page of the full book where Chapter 12 begins"""
import re,sys,os
B=os.path.dirname(os.path.abspath(__file__));lang,log=sys.argv[1:3]
start=dict(re.findall(r"(\d+):(\d+)",re.search(r"chapters start (.*)",open(log).read())[1]))
F={}
def book(l,f):
    if (l,f) not in F:F[l,f]=open(f"{B}/{l}/{f}.txt").read().split("\n")
    return F[l,f]
title=dict(re.findall(r"^@ch (\d+) \| (.+?) \| ","\n".join(open(f"{B}/{lang}/{f}").read() for f in sorted(os.listdir(B+"/"+lang)) if f.endswith(".txt")),re.M))
out=[];topic=""
def close():
    global topic
    if topic:out.append("%guide ch="+topic)
    topic=""
for ln in open(B+"/quick-src.txt").read().split("\n"):
    if ln=="====":close();out.append(ln)
    elif ln[:3] in("E: ","H: "):
        if (ln[0]=="E")==(lang=="en"):out.append(ln[3:])
    elif ln.startswith("%topic "):close();topic=ln[7:].strip();out.extend(["====",f"@sec {topic}. {title[topic]}"])
    elif ln.startswith("<< "):
        f,anc=ln[3:5],ln[6:];en=book("en",f);ix=[i for i,x in enumerate(en) if x.startswith(anc)]
        assert len(ix)==1,(ln,ix)
        i=j=ix[0]
        while en[i].startswith("| ") and en[j+1].startswith("| "):j+=1
        out+=book(lang,f)[i:j+1]
    else:out.append(ln)
close()
t="\n".join(out)
t=re.sub(r"\{c(\d+)\}",lambda m:start[m[1]],t)
t=re.sub(r" ?(on|in|from)? ?\{p\d+\}","",t)
t=re.sub(r"\[\[([^|\]]+)\|[^\]]*\]\]",r"\1",t)
open(f"{B}/quick-{lang}/00.txt","w").write(t)
