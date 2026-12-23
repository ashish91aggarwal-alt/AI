// The birth chart, the dasha and the gochar beside a question chart (Chapter 42). The pages, the consultations and the checks all use these lines.
// [points, English condition, Hinglish condition, English meaning, Hinglish meaning, source, test]
const X=require("./ctx"),{w12,LORD,SEVEN}=X,HARD=[6,8,12];
const YEARS={Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17},ORDER=Object.keys(YEARS),MP="Modern practice",YR=365.25;
const iso=d=>new Date(d).toISOString().slice(0,10),day=s=>Date.parse(s+"T00:00:00Z");
// main dashas and sub dashas around a day; the start dates come from charts.py
const dasha=(ch,on)=>{const t=day(on),M=ch.mds.map(([l,s],i)=>({l,s:day(s),e:i+1<ch.mds.length?day(ch.mds[i+1][1]):day(s)+YEARS[l]*YR*864e5}));const m=M.find(x=>x.s<=t&&t<x.e),k=ORDER.indexOf(m.l);
 let a=m.e-YEARS[m.l]*YR*864e5;const subs=[...Array(9).keys()].map(i=>{const l=ORDER[(k+i)%9],s=a;a+=YEARS[m.l]*YEARS[l]/120*YR*864e5;return {l,s,e:a};}),j=Math.max(0,subs.findIndex((x,i)=>i===8||t<x.e)),n=M[M.indexOf(m)+1];
 const later=n?[{l:n.l,s:n.s,e:n.s+YEARS[n.l]**2/120*YR*864e5,main:n.l}]:[];return {main:m,all:M,subs,j,sub:subs[j],next:[...subs.slice(j+1),...later].slice(0,3)};};
const linked=(b,p,hs)=>hs.includes(b.P[p].h)||(SEVEN.includes(p)&&b.owns(p).some(h=>hs.includes(h)));   // linked = it owns the house or sits in it
const from=(b,q,p)=>w12(q.P[p].s-b.P.Moon.s+1),at=(b,q,p)=>w12(q.P[p].s-b.L+1);
const touch=(b,q,p,H)=>{const h=at(b,q,p);return h===H||({Jupiter:[5,7,9],Saturn:[3,7,10]}[p]).includes(w12(H-h+1));};
const L={
base:[
[2,"A benefic is in the house of the matter in the birth chart, or looks at it.","Birth chart mein baat ke house mein benefic hai, ya use dekhta hai.","This topic gets help in life.","Is topic ko life mein help milti hai.",MP,z=>z.b.on(z.H,z.b.ben).length>0],
[-2,"Only malefics are in the house of the matter in the birth chart or look at it.","Birth chart mein baat ke house mein sirf malefics hain, ya sirf woh use dekhte hain.","This topic asks for patience.","Is topic mein patience chahiye.",MP,z=>!z.b.on(z.H,z.b.ben).length&&z.b.on(z.H,z.b.mal).length>0],
[2,"The lord of the matter is strong by the score card in the birth chart.","Birth chart mein baat ka lord score card se strong hai.","The topic stands on a strong base.","Topic ka base strong hai.",MP,z=>z.b.tot[z.x]>=2],
[-2,"The lord of the matter is weak by the score card in the birth chart.","Birth chart mein baat ka lord score card se weak hai.","The topic needs extra care.","Topic ko extra care chahiye.",MP,z=>z.b.tot[z.x]<=-1]],
dasha:[
[3,"The lord of the main dasha is linked with the house of the matter.","Main dasha ka lord baat ke house se linked hai.","The topic is active in these years.","In saalon mein yeh topic active hai.",MP,z=>linked(z.b,z.d.main.l,[z.H])],
[-2,"The lord of the main dasha is linked with house 6, 8 or 12.","Main dasha ka lord house 6, 8 ya 12 se linked hai.","Delay or expense comes with the topic.","Topic ke saath delay ya kharch aata hai.",MP,z=>linked(z.b,z.d.main.l,HARD)],
[2,"The lord of the internal dasha is linked with the house of the matter.","Internal dasha ka lord baat ke house se linked hai.","The topic can move in these months.","In months mein topic aage badh sakta hai.",MP,z=>linked(z.b,z.d.sub.l,[z.H])],
[-1,"The lord of the internal dasha is linked with house 6, 8 or 12.","Internal dasha ka lord house 6, 8 ya 12 se linked hai.","These months bring extra work or cost.","In months mein extra kaam ya kharch aata hai.",MP,z=>linked(z.b,z.d.sub.l,HARD)]],
gochar:[
[2,"Jupiter is in house 2, 5, 7, 9 or 11 from the birth Moon.","Guru birth ke Chandra se house 2, 5, 7, 9 ya 11 mein hai.","Good advice and support come more easily.","Achhi advice aur support aasaani se milta hai.","Phaladeepika 26",z=>[2,5,7,9,11].includes(from(z.b,z.q,"Jupiter"))],
[1,"Jupiter is in the house of the matter by gochar, or looks at it.","Transit mein Guru baat ke house mein hai, ya use dekhta hai.","The topic gets a helpful year.","Topic ko help wala saal milta hai.",MP,z=>touch(z.b,z.q,"Jupiter",z.H)],
[2,"Saturn is in house 3, 6 or 11 from the birth Moon.","Shani birth ke Chandra se house 3, 6 ya 11 mein hai.","Steady work brings a result.","Lagataar kaam ka result milta hai.","Phaladeepika 26",z=>[3,6,11].includes(from(z.b,z.q,"Saturn"))],
[-2,"Saturn is in house 12, 1 or 2 from the birth Moon.","Shani birth ke Chandra se house 12, 1 ya 2 mein hai.","This is Sade Sati. Duties grow, so small steps are better.","Yeh Sade Sati hai. Duties badhti hain, isliye chhote steps behtar hain.","Phaladeepika 26",z=>[12,1,2].includes(from(z.b,z.q,"Saturn"))],
[-1,"Saturn is in house 4 or 8 from the birth Moon.","Shani birth ke Chandra se house 4 ya 8 mein hai.","Home or routine takes more energy.","Ghar ya routine mein zyada energy lagti hai.","Phaladeepika 26",z=>[4,8].includes(from(z.b,z.q,"Saturn"))],
[-1,"Saturn is in the house of the matter by gochar, or looks at it.","Transit mein Shani baat ke house mein hai, ya use dekhta hai.","The topic moves slowly and needs clean work.","Topic dheere chalta hai, aur saaf kaam chahiye.",MP,z=>touch(z.b,z.q,"Saturn",z.H)]],
bridge:[
[2,"The rising sign of the question is house 2, 3, 6, 10 or 11 from the birth rising sign or the birth Moon.",null,null,null,null,z=>[z.b.L,z.b.P.Moon.s].some(s=>[2,3,6,10,11].includes(w12(z.q.L-s+1)))],
[-2,"The rising sign of the question is house 6, 8 or 12 from the birth rising sign.",null,null,null,null,z=>HARD.includes(w12(z.q.L-z.b.L+1))]]};
// b: birth chart, q: question chart (its planets are the gochar of the day), H: house of the matter in the birth chart
const judge=(bch,b,q,H,on)=>{const z={b,q,H,x:b.lord(H),d:dasha(bch,on)};const f=Object.entries(L).flatMap(([k,T])=>T.map((r,i)=>({k,i,r,p:Math.abs(r[0]),s:Math.sign(r[0])}))).filter(o=>o.r[6](z));
 const S=f.filter(o=>o.s>0).reduce((a,o)=>a+o.p,0),Q=f.filter(o=>o.s<0).reduce((a,o)=>a+o.p,0);return {...z,fired:f,S,Q,res:S>=2*Q?2:Q>=2*S?0:1};};
module.exports={L,judge,dasha,linked,from,at,touch,YEARS,ORDER,iso,day};
