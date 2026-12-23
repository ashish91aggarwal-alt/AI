// Name and number arithmetic for the whole course: the pages, the quick guide and the practice book use only this file, so no sum is typed by hand.
const VAL={A:1,I:1,J:1,Q:1,Y:1,B:2,K:2,R:2,C:3,G:3,L:3,S:3,D:4,M:4,T:4,E:5,H:5,N:5,X:5,U:6,V:6,W:6,O:7,Z:7,F:8,P:8};
const digits=s=>String(s).replace(/\D/g,"").split("").map(Number),sum=a=>a.reduce((x,y)=>x+y,0);
const one=n=>{while(n>9)n=sum(digits(n));return n;};
// every step of a reduction: 47 -> [47,11,2]
const chain=n=>{const a=[n];while(a[a.length-1]>9)a.push(sum(digits(a[a.length-1])));return a;};
const PLANET=[null,"Sun","Moon","Jupiter","Rahu","Mercury","Venus","Ketu","Saturn","Mars"];
const FRIENDS=[null,[1,2,4,7],[1,2,4,7],[3,6,9],[1,2,4,7,8],[1,2,3,4,5,6,7,8,9],[3,6,9],[1,2,4,7],[4,8],[3,6,9]];
// a name: every word is brought to one digit and the digits are added (Cheiro, Chapter 14). One word keeps its own total.
function name(n){const w=n.toUpperCase().split(/[^A-Z0-9]+/).filter(Boolean).map(x=>{const l=[...x].map(c=>[c,/\d/.test(c)?+c:VAL[c]]),s=sum(l.map(a=>a[1]));return {w:x,l,s,one:one(s)};});
 const c=w.length>1?sum(w.map(x=>x.one)):w[0].s;return {w,c,one:one(c)};}
const date=(d,m,y)=>({mul:one(d),bhag:one(sum(digits(""+d+m+y))),total:sum(digits(""+d+m+y)),dig:digits(""+d+m+y)});
// Lo Shu: digits of the date without zeros, the Bhagyank, and the Mulank when the day has two digits
const grid=(d,m,y)=>{const x=date(d,m,y),g=x.dig.filter(Boolean);g.push(x.bhag);if(d>9)g.push(x.mul);return g;};
const LINES=[[4,9,2],[3,5,7],[8,1,6],[4,3,8],[9,5,1],[2,7,6],[4,5,6],[2,5,8]];
const year=(d,m,y)=>one(sum(digits(""+d+m+y)));
const num=s=>{const t=sum(digits(s));return {t,one:one(t)};};             // house, phone and account: digits only
const plate=s=>{const m=s.match(/(\d{1,4})\s*$/);return {all:name(s.replace(/\s/g,"")),last:num(m[1])};};
// how a number suits a person. Cheiro: 1 5 6 3 for people of 4 and 8, friends for everyone else
const fit=(n,own)=>{if(own===4||own===8){if([1,3,5,6].includes(n))return "good";if(n===4||n===8||n===9)return "care";return "plain";}if(n===own)return "same";if(n===5||own===5)return "easy";if(FRIENDS[own].includes(n))return n===4||n===8?"plain":"good";return "plain";};
const SY=`Chu Che Cho La|Li Lu Le Lo|A I U E|O Va Vi Vu|Ve Vo Ka Ki|Ku Gha Nga Chha|Ke Ko Ha Hi|Hu He Ho Da|Di Du De Do|Ma Mi Mu Me|Mo Ta Ti Tu|Te To Pa Pi|Pu Sha Na Tha|Pe Po Ra Ri|Ru Re Ro Ta|Ti Tu Te To|Na Ni Nu Ne|No Ya Yi Yu|Ye Yo Bha Bhi|Bhu Dha Pha Dha|Bhe Bho Ja Ji|Khi Khu Khe Kho|Ga Gi Gu Ge|Go Sa Si Su|Se So Da Di|Du Tha Jha Na|De Do Cha Chi`.split("|").map(x=>x.split(" "));
const DV=`चू चे चो ला|ली लू ले लो|अ ई उ ए|ओ वा वी वू|वे वो का की|कु घ ङ छ|के को हा ही|हू हे हो डा|डी डू डे डो|मा मी मू मे|मो टा टी टू|टे टो पा पी|पू ष ण ठ|पे पो रा री|रू रे रो ता|ती तू ते तो|ना नी नू ने|नो या यी यू|ये यो भा भी|भू धा फा ढा|भे भो जा जी|खी खू खे खो|गा गी गू गे|गो सा सी सू|से सो दा दी|दू थ झ ञ|दे दो चा ची`.split("|").map(x=>x.split(" "));
const NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",");
const SIGN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split(" ");
const quarter=lon=>{const q=Math.floor(lon/(10/3)+1e-9);return {star:Math.floor(q/4),pada:q%4+1,sign:Math.floor(q/9),syl:SY[Math.floor(q/4)][q%4],dv:DV[Math.floor(q/4)][q%4]};};
// first Hindi letter -> letter group and vowel of the Swara method
const GROUP=[["a","Eagle","east","a, i, u, e, o"],["ka","Cat","south-east","ka, kha, ga, gha"],["cha","Lion","south","cha, chha, ja, jha"],["Ta","Dog","south-west","hard Ta, Tha, Da, Dha"],["ta","Snake","west","soft ta, tha, da, dha, na"],["pa","Mouse","north-west","pa, pha, ba, bha, ma"],["ya","Deer","north","ya, ra, la, va"],["sha","Ram","north-east","sha, sa, ha"]];
const VOWEL={a:"ka chha Da dha bha va",i:"kha ja Dha na ma sha",u:"ga jha ta pa ya Sha",e:"gha Ta tha pha ra sa",o:"cha Tha da ba la ha"};
// kakini: own group number twice plus the other's, divided by 8. The one with the larger rest gives (Muhurta Chintamani 12.1)
const kakini=(a,b)=>({a:(2*a+b)%8,b:(2*b+a)%8});
module.exports={VAL,digits,sum,one,chain,PLANET,FRIENDS,name,date,grid,LINES,year,num,plate,fit,SY,DV,NAK,SIGN,quarter,GROUP,VOWEL,kakini};
