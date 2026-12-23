"""Writes chs/00.txt, the list of sources: every book, and which verses or pages the course uses. Collected from the
"rule" and source lines in ch/*.txt. Usage: python3 sources.py"""
import re,glob
B=[("Rigveda","Rigveda","Rishi parampara","p"),("Yavanajataka","Yavanajataka","Sphujidhvaja","p"),("Tetrabiblos","Tetrabiblos","Ptolemy (Greek)","p"),("BPHS","Brihat Parashara Hora Shastra (BPHS)","Rishi Parashar ke naam se","p"),("Brihat Jataka","Brihat Jataka","Varahamihira","p"),("Saravali","Saravali","Kalyana Varma","p"),
("Phaladeepika","Phaladeepika","Mantreswara","p"),("Uttara Kalamrita","Uttara Kalamrita","Kalidasa","p"),("Hora Ratnam","Hora Ratnam","Balabhadra","p"),("Jataka Parijata","Jataka Parijata","Vaidyanatha Dikshita","p"),
("Jataka Tatva","Jataka Tatva","Mahadeva","p"),("Bhavartha Ratnakara","Bhavartha Ratnakara","Ramanujacharya","p"),("Chamatkar Chintamani","Chamatkar Chintamani","Bhatta Narayana","p"),
("Laghu Parashari","Laghu Parashari","Parashar parampara","p"),("Deva Keralam","Deva Keralam","Achyuta","p"),("Prasna Marga","Prasna Marga","Kerala parampara","p"),("Kalaprakasika","Kalaprakasika","Narasimha","p"),
("Muhurta Chintamani","Muhurta Chintamani","Rama Daivajna","p"),("Matsya Purana","Matsya Purana","Purana","p"),("Jyotishsar","Jyotishsar","Shukdeva","p"),
("Raman 1","How to Judge a Horoscope 1","B.V. Raman","n"),("Raman 2","How to Judge a Horoscope 2","B.V. Raman","n"),("Astrology of Professions","Astrology of Professions","A.K. Gour","n"),
("Phalit Rajendra","Phalit Rajendra","Brajesh Pathak","n"),("Narasimha Rao, Lessons 2","Lessons on Vedic Astrology 2","P.V.R. Narasimha Rao","n"),("KP Reader","KP Reader 5 aur 6","K.S. Krishnamurti","n"),("Saral Jyotish 5","Saral Jyotish 5","V.P. Goel","n"),("Future Point","Kaalsarp Dosh","Future Point","n")]
use={b[0]:{} for b in B};rules=tips=0
for f in sorted(glob.glob("ch/*.txt")):
    c=int(f[3:5])
    if c in(0,41):continue
    for l in open(f):
        l=l.strip()
        src=l[6:l.index("::")] if l.startswith("!rule") and "::" in l else l[2:] if l.startswith("^ ") else ""
        src+=" ; "+" ; ".join(re.findall(r"\(([^()]*\d[^()]*)\)",l)) if not l.startswith("^") else ""
        src+=" ; "+" ; ".join(re.findall(r"Kalaprakasika 13",l))
        if l.startswith("!rule"):
            rules+=1;tips+=bool(re.search("swabhav|parampara",src,re.I))
        src=re.sub(r"B\.V\. Raman, How to Judge a Horoscope (\d)",r"Raman \1",src);src=re.sub(r"B\.V\. Raman \((\d),",r"Raman \1,",src)
        pos=sorted((m.start(),b[0],m.end()) for b in B for m in re.finditer(re.escape(b[0]),src))
        for i,(s,k,e) in enumerate(pos):
            seg=src[e:pos[i+1][0] if i+1<len(pos) else len(src)]
            m=re.match(r"(?:\s|,|\baur\b|\badhyay\b|(?:p\.|Q\.|D\.|I\.)?\d+[a-z]*\d*(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)*",seg);page=False
            for r in re.findall(r"(?:p\.|Q\.|D\.|I\.)?\d+[a-z]*\d*(?:\.\d+)?(?:-\d+(?:\.\d+)?)?",m.group(0)):
                page=page or r.startswith("p.")
                if re.fullmatch(r"[\d-]+",r): r="p."+r if page else "adhyay "+r
                if k!="KP Reader": use[k].setdefault(r,set()).add(c)
            use[k].setdefault("",set()).add(c)
def key(r): return [int(x) for x in re.findall(r"\d+",r)]
def tab(kind):
    o=["| Kitaab aur lekhak | Kaun se shlok ya page | Chapter |"]
    for k,n,a,t in B:
        if t!=kind or not use[k]:continue
        refs=sorted((r for r in use[k] if r),key=key);ch=sorted(use[k][""])
        o.append(f"| {n}: {a} | {', '.join(refs) or 'poori kitaab ka vishay'} | {', '.join(map(str,ch))} |")
    return "\n".join(o)
open("chs/00.txt","w").write(f"""@sec Srot: kaun si baat kahan se
Jyotish Course mein **{rules} "Rule" wale dabbe** hain. Inme se {rules-tips} seedhe kitaab se hain, aur {tips} par "parampara" likha hai, yani woh aam chalan hai, kisi ek shlok ka naam nahi. "Tip" wale dabbe kisi kitaab ka niyam nahi, kaam ki salah hain.
!remember Number ka matlab: **24.13** yani adhyay 24, shlok 13. **p.246** yaani page 246. "Chapter" Jyotish Course ka chapter hai.
!caution Purani kitaabein alag alag chhapi hain, isliye aapke anuvaad mein shlok ka number ek do upar neeche ho sakta hai.
## Purani kitaabein
{tab('p')}
===
## Nayi kitaabein
Inke niyam saaransh mein hain, page number ke saath.
{tab('n')}
## Kitaab ke bahar ki jaankari
| Kya | Kahan se |
| Sab kundli, dasha aur gochar ki tareekhein | Swiss Ephemeris se hisaab, Lahiri ayanamsha, 22 December 2026 |
| Emergency 112, mahila 181, bachche 1098 | Bharat sarkar ki helpline directory, india.gov.in |
| Tele-MANAS 14416, buzurg 14567, thagi 1930 | Press Information Bureau, pib.gov.in |
| Muft kanooni madad 15100 | NALSA, nalsa.gov.in |
| Sharir, neend, bachat, baat karne ki salah | Aam salah; doctor ya jaankar se poochhna zaroori |
| Practice ke sab log | Banaye hue naam aur janm ki jaankari |
| Teen vote, saat kadam, score card ke number, 40 din ka upay | Padhne ka aasaan tareeka, kisi kitaab ka niyam nahi |
""")
print(rules,tips)
