// The whole judgement of one question: four tests, the condition list of the topic, one answer.
const C=require("./conditions");
// points on the ladder of the course series: 1 small hint, 2 plain condition, 3 strong condition or small combination, 4 special combination
const combo=r=>/, and /.test(r[2])&&!/and it is not (the lord|house)/.test(r[2]);
const pts=r=>{const w=Math.abs(r[0]);return combo(r)?(w===2?4:3):w===2?3:r[1]==="mp"||/looks at|sign rises/.test(r[2])?1:2;};
// a special combination that is present replaces these single lines (their place in the list, counted from 0)
const COVER={lost:{0:[10],1:[10,8,9],15:[12]},trip:{9:[14],10:[14]},money:{3:[0],4:[1]},deal:{1:[],4:[]},home:{4:[]},exam:{},news:{3:[2]},marriage:{5:[6]}};
const order=t=>C.T[t].map((r,i)=>i).sort((a,b)=>combo(C.T[t][a])-combo(C.T[t][b])||a-b);   // single lines first, combinations after them: the order on the page
const judge=(c,topic)=>{const t=C.TOPIC[topic],l=c.lord(1),H=t.H,x=c.lord(H);
 const o={c,topic,H,l,x,t1:c.t1(),t2:c.t2()};
 if(t.vs){o.t3={vs:c.versus(c.lord(12),c.lord(6))};o.t3.r=o.t3.vs.r;o.t4={vs:c.versus(l,c.lord(7))};o.t4.r=o.t4.vs.r;}else{o.t3=c.t3(H);o.t4=c.meet(l,x);}
 o.sum=o.t1.r+o.t2.r+o.t3.r+o.t4.r;o.base=o.sum>=3?2:o.sum>=2?1:0;
 const all=C.T[topic].map((r,i)=>({r,i})).filter(z=>z.r[6](c)),cov=new Set(all.flatMap(z=>(COVER[topic]||{})[z.i]||[])),ord=order(topic);
 o.fired=all.filter(z=>!cov.has(z.i)).map(z=>({...z,row:ord.indexOf(z.i)+1,p:pts(z.r),s:Math.sign(z.r[0])})).sort((a,b)=>a.row-b.row);
 o.S=o.fired.reduce((s,z)=>s+(z.s>=0?z.p:0),0);o.Q=o.fired.reduce((s,z)=>s+(z.s<=0?z.p:0),0);
 o.step0=o.S+o.Q<3?0:o.S>=2*o.Q?1:o.Q>=2*o.S?-1:0;o.level=Math.max(0,Math.min(2,o.base+o.step0));o.step=o.level-o.base;return o;};
module.exports=Object.assign(judge,{pts,combo,order});
