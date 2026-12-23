import re,sys,glob,os
from collections import Counter
V={}
for ks,v in(("AIJQY",1),("BKR",2),("CGLS",3),("DMT",4),("EHNX",5),("UVW",6),("OZ",7),("FP",8)):
    for k in ks:V[k]=v
one=lambda n:n if n<10 else one(sum(map(int,str(n))))
ds=lambda s:sum(int(c) for c in s if c.isdigit())
wv=lambda w:sum(V[c] for c in w.upper() if c in V)
def name(n):
    w=[x for x in re.sub(r'[^A-Za-z ]',' ',n).split()]
    return wv(w[0]) if len(w)==1 else sum(one(wv(x)) for x in w)
MO="January February March April May June July August September October November December".split()
def dt(s):
    m=re.search(r'(\d+) (\w+) (\d{4})',s)
    return (int(m[1]),MO.index(m[2])+1,int(m[3])) if m and m[2] in MO else None
bh=lambda d:one(ds("%d%d%d"%d))
cons="Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha|Purva Phalguni|Uttara Phalguni|Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula|Purva Ashadha|Uttara Ashadha|Shravana Dhanishta Shatabhisha|Purva Bhadrapada|Uttara Bhadrapada|Revati"
ST=[]
for p in cons.split('|'):
    ST+= [p] if p.split()[0] in('Purva','Uttara') else p.split()
assert len(ST)==27
SY="Chu Che Cho La Li Lu Le Lo A I U E O Va Vi Vu Ve Vo Ka Ki Ku Gha Ng Chha Ke Ko Ha Hi Hu He Ho Da Di Du De Do Ma Mi Mu Me Mo Ta Ti Tu Te To Pa Pi Pu Sha Na Tha Pe Po Ra Ri Ru Re Ro Ta Ti Tu Te To Na Ni Nu Ne No Ya Yi Yu Ye Yo Bha Bhi Bhu Dha Pha Dha Bhe Bho Ja Ji Khi Khu Khe Kho Ga Gi Gu Ge Go Sa Si Su Se So Da Di Du Tha Jha Tra De Do Cha Chi".split()
assert len(SY)==108
cnt=Counter();bad=[]
def ok(k,c,why):
    cnt[k]+=1
    if not c: bad.append((k,why))
f=sys.argv[1]
h=open(f).read();h=re.sub(r'base64,[A-Za-z0-9+/=]*','',h);h=re.sub(r'<(style|svg|script)[\s\S]*?</\1>',' ',h)
cl=lambda c:re.sub(r'\s+',' ',re.sub('<[^>]+>','',c).replace('&amp;','&').replace('−','-')).strip()
txt=cl(re.sub(r'</(td|th|p|div|li|h\d|span)>',' \u2016 ',h))
for m in re.finditer(r'(?<![\d×.+] )(?<!\d)((?:\d+ \+ )+\d+) = (\d+)(?:, (\d)(?!\d))?',txt):
    pre=txt[max(0,m.start()-4):m.start()]
    if '×' in pre or '(' in pre and 0: continue
    s=sum(map(int,m[1].split(' + ')));ok('sum',s==int(m[2]),m[0])
    if m[3]:ok('reduce',one(int(m[2]))==int(m[3]),m[0])
for m in re.finditer(r'(\d+) × (\d+) \+ (\d+) = (\d+)',txt): ok('mult',int(m[1])*int(m[2])+int(m[3])==int(m[4]),m[0])
names=open('/tmp/chk/names').read().split()if os.path.exists('/tmp/chk/names')else[]
for r in re.findall(r'<tr[^>]*>([\s\S]*?)</tr>',h):
    R=[cl(c) for c in re.findall(r'<t[dh][^>]*>([\s\S]*?)</t[dh]>',r)]
    lat=[re.sub(r'\s*[\u0900-\u097f]+.*','',x) for x in R]
    for i,x in enumerate(lat[:-1]):
        # a name cell followed within the row by "c, d"
        if re.fullmatch(r'[A-Z][a-z]+(?: [A-Z][a-z]*){0,3}',x) and i<2:
            for y in R[i+1:i+4]:
                m=re.fullmatch(r'(\d\d), (\d)',y) or re.fullmatch(r'(\d)',y)
                if m and x not in('Number','Support','Pressure','Mulank','Bhagyank') and len(m[0])>1:
                    c=int(m[1]);n=name(x);ok('name',n==c and one(n)==int(m[2]),(x,n,R))
                    break
                if x in('Mulank','Bhagyank'):break
                if y.count('+')>=1 and re.fullmatch(r'[\d +]+',y): ok('letters',[int(q) for q in y.split(' + ')]==([V[c] for c in x.upper() if c in V] if ' ' not in x else [one(wv(w)) for w in x.split()]),R)
        d=dt(x)
        if d and len(R)>i+2:
            dig=[re.search(r'(\d)$',y) for y in R[i+1:]]
            nums=[int(q[1]) for q in dig if q]
            if re.fullmatch(r'\d',R[i+1]): ok('mulank',int(R[i+1])==one(d[0]),R)
            if len(R)>i+2 and re.search(r'= \d+, \d$|^\d$',R[i+2]): ok('bhagyank',int(R[i+2][-1])==bh(d),R)
    for y in R:
        for m in re.finditer(r'([A-Z][a-z]+(?: [A-Z][a-z]*){0,3}|\d{3,10}|\d{1,3}) \((\d+)(?:, (\d))?\)',y):
            if len(R)<5: continue
            n=name(m[1]) if m[1][0].isalpha() else ds(m[1]); 
            if m[3] : ok('option',n==int(m[2]) and one(n)==int(m[3]),(m[0],n))
    if len(R)==5 and 'degrees' in R[1]:
        m=re.search(r'= (\d+) \w+ (\d+)',R[1])
        if m:
            p=(int(m[1])*60+int(m[2]))//200; ok('star',ST[p//4]==R[2] and str(p%4+1)==R[3] and SY[p].lower()==R[4].split()[0].lower().rstrip(','),(R,ST[p//4],p%4+1,SY[p]))
    if len(R)>=4 and re.fullmatch(r'\d{10}',R[1]) and '=' in R[2]:
        ok('phone',ds(R[1])==int(re.search(r'= (\d+)',R[2])[1]) and one(ds(R[1]))==int(R[3]) and R[4].startswith(str(ds(R[1][-4:]))),R)
    if len(R)==5 and re.match(r'[A-Z]{2}\d\d ',R[1]) and R[2]:
        n=ds(R[1])+sum(V[c] for c in R[1] if c.isalpha());m=re.search(r'(?:= )?(\d+)(?:, \d)?$',R[3])
        ok('plate',n==int(m[1]) and R[2].startswith(str(ds(R[1][-4:]))),(R,n))
# dates in running text: "D Month YYYY: Mulank m. Bhagyank ... = N, d"
for m in re.finditer(r'(\d+ \w+ \d{4}): Mulank (\d)\. Bhagyank ([\d +]+) = (\d+)(?:, (\d))?',txt):
    d=dt(m[1]);ok('case date',one(d[0])==int(m[2]) and bh(d)==int(m[5] or m[4]),m[0])
for m in re.finditer(r'(\d)[×] ?',''):pass
print(os.path.basename(f),dict(cnt),'BAD',len(bad))
for b in bad[:25]:print('  ',str(b)[:260])
