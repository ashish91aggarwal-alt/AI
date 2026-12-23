"""Writes the list of sources of a book: every outside book, and which verses or pages the course uses.
Usage: python3 sources.py <book folder> <folder of the source list>   (language comes from book.json; edit T and the BOOKS list for a new course)"""
import re,glob,json,sys
src,dst=sys.argv[1:3];hi=json.load(open(src+"/book.json")).get("lang")=="hi"
BOOKS=[("Brihat Parashara Hora Shastra","Rishi Parashara","o"),("Brihat Jataka","Varahamihira","o"),("Brihat Samhita","Varahamihira","o"),("Saravali","Kalyana Varma","o"),("Phaladeepika","Mantreswara","o"),("Uttara Kalamrita","Kalidasa","o"),("Hora Ratnam","Balabhadra","o"),("Jataka Parijata","Vaidyanatha Dikshita","o"),("Jataka Tatva","Mahadeva","o"),("Bhavartha Ratnakara","Ramanujacharya","o"),("Chamatkar Chintamani","Bhatta Narayana","o"),("Laghu Parashari","Parashara tradition","o"),("Deva Keralam","Achyuta","o"),("Prasna Marga","Kerala tradition","o"),("Kalaprakasika","Narasimha","o"),("Muhurta Chintamani","Rama Daivajna","o"),("Matsya Purana","Purana","o"),("Sarvartha Chintamani","Venkatesha","o"),("Vishnu Purana","Purana","o"),("Brahma Purana","Purana","o"),("Shiva Purana","Purana","o"),("Bhagavata Purana","Purana","o"),("Mahabharata","Sage Vyasa, by tradition","o"),("Hora Sara","Prithuyasas","o"),("Mansagari","Tradition, with the Hindi commentary of Vanshidhar" if not hi else "Tradition, Vanshidhar ki Hindi commentary ke saath","o"),("Bhrigu Sutras","Maharishi Bhrigu, by tradition","o"),("Tattva Bodha","Adi Shankara, by tradition","o"),("Rigveda","Vedic rishis","o"),("Yavanajataka","Sphujidhvaja","o"),("Tetrabiblos","Ptolemy","o"),("Jyotishsar","Shukdeva","o"),
("How to Judge a Horoscope 1","B. V. Raman","m"),("How to Judge a Horoscope 2","B. V. Raman","m"),("Astrology of Professions","A. K. Gour","m"),("Phalit Rajendra","Brajesh Pathak","m"),("Lessons 2","P. V. R. Narasimha Rao","m"),("KP Reader","K. S. Krishnamurti","m"),("Saral Jyotish 5","V. P. Goel","m"),("Kaalsarp Dosh","Future Point","m"),("Manglik Dosh","Rekha Kalpdev","m"),("Saral Jyotish 1","V. P. Goel","m"),("Bansal, Saral Jyotish","Arun Kumar Bansal","m"),("Bharatiya Jyotish","Nemichandra Shastri","m"),("Jyotish Ratnakar","Devakinandan Singh","m"),("Jyotish Piyush","Kalyandatta Sharma","m"),("Jyotish Swayam Shikshak","P. N. Oak","m"),("Graha Vichaar","H. N. Katwe","m"),("Hora Shatak","J. N. Bhasin","m"),("Commentary on Sapta Rishi Nadi","J. N. Bhasin","m"),("Sampurna Prachin Vastushastra","P. C. Gupta","m")]
FULL={"Bansal, Saral Jyotish":"Saral Jyotish","Lessons 2":"Lessons on Vedic Astrology 2","KP Reader":"KP Reader 5, 6"}
use={b[0]:{} for b in BOOKS};rules=trad=lines=custom=modern=0
names=re.compile("|".join(re.escape(b[0]) for b in BOOKS))
for f in sorted(glob.glob(src+"/[0-9]*.txt")):
    ch=int(re.findall(r"(\d+)\.txt",f)[0])
    if ch in(0,41):continue
    for l in open(f):
        l=l.strip();dot=False
        if l.startswith("!rule "):
            s=l[6:l.index(" ::")];rules+=1;trad+=l[6:l.index(" ::")] in("Common tradition","Common parampara");s+="; Kalaprakasika 13" if "Kalaprakasika 13" in l else ""
        elif l.startswith("!remedy ") and " :: " in l: s=l[8:l.index(" ::")]
        elif re.match(r"!(if|combo) ",l): s=l.rsplit(" ^ ",1)[1].rsplit(" =",1)[0];lines+=1;custom+=s=="Common tradition";modern+=s=="Modern practice"
        elif l.startswith(("!together ","!rem ")): s=l.rsplit(" ^ ",1)[1]
        elif l.startswith("^ "): s=l[2:]
        else: dot=True;s=". ".join(re.findall(r"\(([^()]*)\)",l))+" . "+(l if re.search(r"Kalaprakasika 13|Rigveda|Yavanajataka|Tetrabiblos",l) else "")
        pos=list(names.finditer(s))
        for i,m in enumerate(pos):
            seg=s[m.end():pos[i+1].start() if i+1<len(pos) else len(s)];seg=re.split(r"\. (?=[A-Z])|;",seg)[0]
            seg=re.sub(r"[Hh]ouses? \d+(?![.\d]*\d)(?:(?:, | and | aur )\d+(?!\.?\d))*"," ",seg);k=m[0];use[k].setdefault("",set()).add(ch)
            if k=="KP Reader":continue
            page=False;sec=""
            for t in re.finditer(r"(section [A-Z]|[A-Z]\w+ Khanda|[A-Z]\w+ Parva)|(p\.|Chapter )?((?:[IVX]+(?:\.|, ))?\d+(?:\.\w+){0,2})((?:-| to | se )\d+(?:\.\d+)?)?",seg):
                if t[1]:
                    if t[1].endswith("Parva"):use[k].setdefault(t[1],set()).add(ch)
                    sec=t[1]+" ";continue
                if t[2]=="p.":page=True
                if t[3].isdigit() and not t[2] and not sec and not page:
                    if dot:continue
                    sec0="Chapter "
                else:sec0=sec
                r=("p." if page else (sec0 if sec0.endswith("Khanda ") else "")+t[2] if t[2] else sec0)+t[3]+(t[4] or "").replace(" to ","-").replace(" se ","-")
                use[k].setdefault(r,set()).add(ch)
key=lambda r:[int(x) for x in re.findall(r"\d+",r)]
T=dict(sec="Where each rule comes from",a="The book has **{n} boxes with the name \"Rule\"**. {b} of them come directly from an outside book. {t} of them have the words \"Common tradition\", because the custom is widely used and we did not find one verse for it. A box with the name \"Tip\" is practical advice, and it is not a rule from a book.",cond="The condition lists have **{n} lines**. {b} of them come from an outside book, and its name is at the end of the line. {t} of them have the words \"Common tradition\". {m} of them have the words \"Modern practice\", because astrologers of today use them and no old verse says them in this form.",r="**How to read the numbers:** 24.13 is verse 13 of Chapter 24, and p.246 is page 246. The last column gives the chapters of our course.",c="Old books were printed in many editions. In your translation, the number of a verse can be one or two higher or lower.",old="The old books",new="The modern books",newt="The rules of these books are written in our own words, together with the page number.",h=["Book and author","Verses or pages","Our chapters"],whole="Whole book",out="Facts from outside these books",oh=["What","Where it comes from"],
o=[["All charts, dashas and dates of transits","Swiss Ephemeris, Lahiri ayanamsha, 22 December 2026"],["Emergency 112, women 181, children 1098","Government of India, india.gov.in"],["Tele-MANAS 14416, old people 14567, fraud 1930","Press Information Bureau, pib.gov.in"],["Free legal help 15100","NALSA, nalsa.gov.in"],["Advice on body, sleep, savings and talking","It is general advice, so please ask a doctor or an expert too."],["All people in the practice charts","Their names and birth details are made up."],["Three votes, seven steps, points of the score card and of the condition lists, 40 days of a remedy","They are a simple method for learning, and they are not from any book."]])
if hi:T=json.load(open(dst+"/text.json"))
def tab(kind):
    o=["| "+" | ".join(T["h"])+" |"]
    for k,a,t in BOOKS:
        if t==kind and use[k]:o.append(f"| **{FULL.get(k,k)}**, {a} | {', '.join(sorted((r for r in use[k] if r),key=key)) or T['whole']} | {', '.join(map(str,sorted(use[k][''])))} |")
    return "\n".join(o)
open(dst+"/00.txt","w").write("\n".join([f"@sec {T['sec']}",T["a"].format(n=rules,b=rules-trad,t=trad),*([T["cond"].format(n=f"{lines:,}",b=f"{lines-custom-modern:,}",t=custom,m=modern)] if lines and "cond" in T else []),"!remember "+T["r"],"!caution "+T["c"],"## "+T["old"],tab("o"),"====","## "+T["new"],T["newt"],tab("m"),"## "+T["out"],"| "+" | ".join(T["oh"])+" |",*["| "+" | ".join(x)+" |" for x in T["o"]]])+"\n")
print(rules,trad,lines,custom,modern,{k:len(v)-1 for k,v in use.items()})
