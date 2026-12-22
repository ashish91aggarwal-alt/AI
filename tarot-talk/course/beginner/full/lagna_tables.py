"""Adds a 'har lagna ke liye' lookup page to the consultation chapters (25-33), between %% markers. Usage: python3 lagna_tables.py"""
import re
R="Mesh Vrishabh Mithun Kark Simha Kanya Tula Vrishchik Dhanu Makar Kumbh Meen".split()
L="Mangal Shukra Budh Chandra Surya Budh Shukra Mangal Guru Shani Shani Guru".split()
K=["","aap khud","dhan, vaani","himmat","ghar, sukh","buddhi","mukabla, seva","saathi, log","badlaav","kismat","kaam","kamai","door, kharch"]
T={25:(5,"bachche","Reading rules: sukh"),26:(10,"kaam","Reading rules: taraqqi"),27:(2,"bachat","Reading rules: paisa"),28:(8,"sasural","Reading rules"),29:(6,"mukabla","Reading rules"),31:(4,"ghar","Reading rules: ghar milna"),32:(5,"padhai","Reading rules"),33:(12,"videsh","Reading rules")}
SAY={5:"Bachche aur {} jude",10:"Kaam {} se juda",2:"Bachat {} se judi",8:"Sasural aur {} jude",6:"Mukabla aur {} jude",4:"Ghar aur {} jude",12:"Door ka raasta {} se"}
def table(ch):
    h,name,_=T[ch];say=SAY[h] if ch!=32 else "Padhai aur {} jude"
    rows=[]
    for l in range(12):
        g=L[(l+h-1)%12];o=[x for x in range(1,13) if x!=h and L[(l+x-1)%12]==g]
        rows.append(f"| {R[l]} | {R[(l+h-1)%12]} | **{g}** | {o[0] if o else 'koi nahi'} | {say.format(K[o[0]]) if o else 'Poora dhyan isi ghar par'} |")
    return f"%% LT\n## Har lagna ke liye: {name} ka swami\nClient ka lagna dekhiye, line pakadiye, aur seedha us grah ko chart mein dhoondhiye.\n| Lagna | Ghar {h} mein rashi | Swami | Doosra ghar | Ek line |\n"+"\n".join(rows)+f"\n^ Swami: Brihat Jataka 1.6. Do ghar jodne ka tareeka: Chapter 8, course ki tarkeeb\n!remember Yeh table sirf batati hai **kis grah ko dekhna hai**. Woh grah kahan baitha hai aur kitna mazboot hai, wahi jawab deta hai.\n===\n%% /LT\n"
if __name__=="__main__":
    for ch,(h,n,a) in T.items():
        p=f"ch/{ch}.txt";s=re.sub(r"%% LT\n.*?%% /LT\n","",open(p).read(),flags=re.S);i=s.index("## "+a)
        open(p,"w").write(s[:i]+table(ch)+s[i:])
