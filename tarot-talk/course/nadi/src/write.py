#!/usr/bin/env python3
"""Writes the chapters of a language folder from the short source text in src/text.
   python3 src/write.py [01 02 ...]
Short forms: sources  ^ B31,207  R78  P6  J24  S8.12  D1.1953  MP  CT, joined with +
Inside braces: Su Mo Ma Me Ju Ve Sa Ra Ke; {Ma g Sa} same direction, {Ma n Sa} next sign, {Ma o Sa} opposite, {Ma b Sa} sign behind."""
import re,sys,pathlib
R=pathlib.Path(__file__).parent;PN=dict(Su="Sun",Mo="Moon",Ma="Mars",Me="Mercury",Ju="Jupiter",Ve="Venus",Sa="Saturn",Ra="Rahu",Ke="Ketu")
AND=lambda a:a[0] if len(a)<2 else ", ".join(a[:-1])+" and "+a[-1]
def nums(s,one,many):
    if one=="verse":a=[x.replace("-"," to ") for x in s.split(",")];return (many if len(a)>1 or "-" in s else one)+" "+AND(a)
    a=s.split(",");a=[y for x in a for y in ([str(k) for k in range(int(x.split("-")[0]),int(x.split("-")[1])+1)] if "-" in x else [x])];return (many if len(a)>1 else one)+" "+AND(a)
def src(x):
    x=x.strip();m=re.fullmatch(r"([BRPJ])([\d,\-]+)",x)
    if m:
        k,n=m.groups()
        if k=="B":return "Bhrigu Nandi Nadi, "+nums(n,"chart","charts")
        return {"R":"S. Ravi, Secrets of Nadi Astrology, ","P":"Pavan Sharma, Prachin Nadi Jyotish, ","J":"J. N. Bhasin, Commentary on Sapta Rishi Nadi, "}[k]+nums(n,"page","pages")
    m=re.fullmatch(r"S(\d)\.([\d,\-]+)",x)
    if m:return f"Saptarishis Astrology, volume {m[1]}, "+nums(m[2],"page","pages")
    m=re.fullmatch(r"D([123])\.([\d,\-]+)",x)
    if m:return f"Deva Keralam, {['','first','second','third'][int(m[1])]} book, "+nums(m[2],"verse","verses")
    return {"MP":"Modern practice","CT":"Common tradition","BI":"Bhrigu Nandi Nadi, Introduction"}.get(x,x)
def cite(m):
    s=m[1]
    return " ^ "+"; ".join(src(x) for x in s.split("+")) if re.fullmatch(r"(MP|CT|BI|[BRPJSD]\d[\d.,\-]*)(\+(MP|CT|BI|[BRPJSD]\d[\d.,\-]*))*",s) else m[0]
def code(m):
    s=m[1]
    if not re.search(r"\b(Su|Mo|Ma|Me|Ju|Ve|Sa|Ra|Ke)(\b|\d)",s):return m[0]
    s=re.sub(r"\b(Su|Mo|Ma|Me|Ju|Ve|Sa|Ra|Ke)(?=\b|\d)",lambda k:PN[k[1]],s)
    s=re.sub(r"(\w+) ([gnob]) (\w+)",lambda k:f"{k[1]}@{k[3]}"+dict(g="1,5,9",n="2",o="7",b="12")[k[2]],s)
    return "{"+s+"}"
def go(t):
    out=[]
    for l in t.split("\n"):
        l=re.sub(r"\{([^{}|]+)\}",code,l)
        if l.startswith("!rule "):
            a,b=l[6:].split(" :: ",1);l="!rule "+cite([None and 0,a] if 0 else re.match(r"(.*)",a)).replace(" ^ ","")+" :: "+b
        else:l=re.sub(r"(?:(?<=.)\s|^)\^ ([^ ]+)(?=$| =)",lambda m:cite(m).lstrip() if m.start()==0 else cite(m),l)
        out.append(l)
    return "\n".join(out)
if __name__=="__main__":
    want=sys.argv[1:]
    for f in sorted((R/"text").glob("*.txt")):
        if want and f.stem not in want:continue
        (R.parent/"en"/f.name).write_text(go(f.read_text()))
