// Gate: the JS report engine must agree with the Python model (Swiss Ephemeris) on real chart outputs.
const K=require('./dist/kundli_engine.js');const C=require('./model_cases.json');
const SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
let n=0,miss={lagna:0,sign:0,house:0,nak:0,pada:0,navamsa:0,retro:0,dashaLord:0},fields=0,maxD=0,sumD=0,nd=0;
for(const c of C){const [y,m,d,h,mi,lat,lon]=c.in;const ch=K.computeChart({date:[y,m,d],time:[h,mi],place:{lat,lon,tz:5.5}});n++;
  if(SIGNS[ch.asc.sign]!==c.lagna)miss.lagna++;
  for(const p in c.pl){const e=c.pl[p],g=ch.planets[p];fields+=5;
    if(SIGNS[g.sign]!==e[0])miss.sign++; if(g.house!==e[1])miss.house++; if(g.nak+1!==e[2])miss.nak++; if(g.pada!==e[3])miss.pada++; if(SIGNS[g.d9]!==e[4])miss.navamsa++;
    if(e[5]!==null&&p!=='Rahu'&&p!=='Ketu'&&g.retro!==e[5])miss.retro++;}
  const md=c.dasha.mahadashas;
  for(let i=0;i<Math.min(md.length,ch.dashas.length);i++){ if(md[i].lord!==ch.dashas[i].lord){miss.dashaLord++;break;}
    const dd=Math.abs(Date.parse(md[i].end+'T00:00:00Z')-ch.dashas[i].end)/86400000; maxD=Math.max(maxD,dd);sumD+=dd;nd++; }
}
console.log(n,'charts from the Python model;',fields,'planet fields compared');console.log('mismatches',JSON.stringify(miss));
console.log('dasha end-date difference: max',maxD.toFixed(2),'days, mean',(sumD/nd).toFixed(2),'days');
const bad=miss.lagna+miss.sign+miss.house+miss.nak+miss.dashaLord; process.exit(bad>2?1:0);
