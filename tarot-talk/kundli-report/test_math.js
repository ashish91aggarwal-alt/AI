const K=require('./dist/kundli_engine.js');const C=require('./swe_cases.json');const T=K._t;
const d2=x=>Math.abs(((x%360)+540)%360-180);
const mx={},signMiss={};let n=0;
for(const c of C){const ms=(c.jd-2440587.5)*86400000;n++;
  for(const p of ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu"]){const v=T.sidLon(p,ms);const e=d2(v-c[p]);mx[p]=Math.max(mx[p]||0,e);if(Math.floor(v/30)!==Math.floor(c[p]/30))signMiss[p]=(signMiss[p]||0)+1;}
  if(Math.abs(c.lat)<60){const a=T.ascendant(ms,c.lat,c.lon);mx.Asc=Math.max(mx.Asc||0,d2(a-c.Asc));if(Math.floor(a/30)!==Math.floor(c.Asc/30))signMiss.Asc=(signMiss.Asc||0)+1;}
}
console.log(n,'cases. max error in arc-minutes:');for(const k in mx)console.log(' ',k,(mx[k]*60).toFixed(2));console.log('sign mismatches',signMiss);
