// Which lines of the condition lists are true for a couple. The lists stand in en/ and hi/, in words, because a condition about two charts has no code in the kit.
//   node pairs.js en        fills rows=, down= and off= in every line "%reading couple=main list=a,b" of the book, so that no number is typed by hand
//   node pairs.js en check  only looks, and stops when a line is not up to date
// side=g reads a list from the side of the groom, side=b from the side of the bride. Without side a line counts when it is true from one of the two sides.
// Every list below has its tests in the order of its lines: is = present, off = cancelled, down = weaker, instead = single lines that a special combination replaces.
const fs=require("fs"),path=require("path"),LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split(" ");
const VS={1:[5,8],2:[4,5],3:[6],4:[8,9],5:[7],6:[3,12],7:[10],8:[6,4],9:[12],10:[11,1],11:[1],12:[10]},EX={Sun:0,Moon:1,Mars:9,Mercury:5,Jupiter:3,Venus:11,Saturn:6};
const SAME={good:[4,6,10,13,16,22,26,27],weak:[2,9,15,18,19,23,24,25]};   // Kalaprakasika, Chapter 13, both people with one star
const JG=[2,5,7,9,11],mod=(a,n)=>((a%n)+n)%n;
function facts(dir){const J=f=>JSON.parse(fs.readFileSync(path.join(dir,f))),ALL=J("match.json"),MA=ALL.couples,SC=J("score.json");
 return Object.fromEntries(Object.entries(MA).map(([id,c])=>{const k=c.kuta,x=c.cross,m=c.more,pt=k.points,S=[SC[c.groom],SC[c.bride]],[s1,s2]=k.sign,[n1,n2]=k.nak;
  const D=d=>d>7?14-d:d,pl=(i,p)=>S[i].planets.find(q=>q.p===p),st=(i,p)=>pl(i,p).res||pl(i,pl(i,p).lord).res,h=(i,p)=>pl(i,p).house,lord=(i,n)=>S[i].houses[n-1].lord;
  const o=(i,p)=>x.over[i?"groom_in_bride":"bride_in_groom"][p],mp=i=>c.moon_pts[1-i],row=i=>c.moonav[i].row,has=mg=>mg.status==="present",one=has(c.mangal[0])!==has(c.mangal[1]),u=c.mangal.map(q=>q.units);
  const v={c,k,pt,x,m,s1,s2,n1,n2,p1:k.pada[0],p2:k.pada[1],l1:k.lords[0],l2:k.lords[1],e1:s1%4,e2:s2%4,s:c.stars,n:c.stars.count,d:k.dist[0],D,dm:D(k.dist[0]),GD:d=>[1,3,5].includes(D(d)),
   fr:k.lords[0]===k.lords[1]||k.rel[0]===1&&k.rel[1]===1,nc:k.nadi_cancel.length>0,back:k.tara[1][0],ta:k.tara.map(q=>q[1]),g1:k.gana[0][0],g2:k.gana[1][0],vs:c.side.map(q=>q.venres),sd:c.side,mg:c.mangal,yr:c.years,both:c.both,v:c.votes,ck:c.checks,
   vk:(VS[s1+1].includes(s2+1)?1:0)+(VS[s2+1].includes(s1+1)?1:0),dina:c.stars.points.dina,ten:Object.values(c.stars.points).reduce((a,q)=>a+({agree:1,middling:.5}[q]||0),0),rj:c.stars.rajju_same?c.stars.rajju[0]:"",same:n1!==n2?"":SAME.good.includes(n1+1)?"good":SAME.weak.includes(n1+1)?"weak":"fair",
   h,st,lord,lst:(i,n)=>st(i,lord(i,n)),o,mp,mbest:i=>mp(i)===Math.max(...row(i)),mworst:i=>mp(i)===Math.min(...row(i)),l7in:i=>x.l7_in_partner[1-i],soft:(i,p)=>[1,5,7,9,11].includes(o(i,p)),hard:(i,p)=>[1,7,8].includes(o(i,p)),
   pm:w=>x.pm.some(q=>q[1]===w),EL:(a,b)=>m.element.includes(a)&&m.element.includes(b),EP:(z,a,b)=>x.el[z].includes(a)&&x.el[z].includes(b),one,oth:has(c.mangal[0])?1:0,un:!u[0]||!u[1]?"":u[0]>=u[1]&&u[0]<=u[1]*1.25?"ok":"no",
   ch2:(a,b)=>c.side.map(q=>q.check).sort().join()===[a,b].sort().join(),debl7:[0,1].some(i=>k.sign[1-i]===mod(EX[lord(i,7)]+6,12)),vmj:[0,1].some(i=>x.venus_mars[i]&&[0,1].some(j=>pl(j,"Jupiter").sign===pl(i,"Venus").sign)),
   now:[c.groom,c.bride].map(q=>(ALL.time||{})[q]?.[0]),sky:ALL.sky,tr:(p,i,z)=>mod(ALL.sky.now[p].sign-(z?S[i].rising:k.sign[i]),12)+1,   // the sub dasha of today, and the place of a transit from the Moon or, with z, from the rising sign
   mdc:c.years[0].some((y,q)=>q&&y.md!==c.years[0][q-1].md&&c.years[1][q].md!==c.years[1][q-1].md)};
  v.pl=pl;v.at=(i,p,hs)=>hs.some(h=>pl(i,p).house===h||lord(i,h)===p);v.seven=(i,p)=>p==="Venus"||v.at(i,p,[7]);
  v.jt=i=>[7,3,11,1].includes(v.tr("Jupiter",i,1));v.st7=i=>[7,5,1,10].includes(v.tr("Saturn",i,1));return [id,v];}));}
const T={
 "moon-place": [
  {is:()=>false},   // 1. The Moon is less than 1 degree from the edge of a nakshatra
  {is:()=>false},   // 2. The nakshatra lies in two signs
  {is:(v,i)=>v.s1===v.s2&&v.n1!==v.n2},   // 3. Both Moons are in one sign and in different stars
  {is:(v,i)=>v.n1===v.n2&&v.p1!==v.p2},   // 4. Both Moons are in one star and in different padas
  {is:(v,i)=>v.n1===v.n2&&v.p1===v.p2},   // 5. Both Moons are in one star and in the same pada
  {is:(v,i)=>v.dm===7},   // 6. The two Moons are in opposite signs
 ],
 "kuta-size": [
  {is:(v,i)=>(v.pt.varna===0||v.pt.vashya===0||v.pt.tara===0)&&v.pt.yoni&&v.pt.maitri&&v.pt.gana&&v.pt.bhakoot&&v.pt.nadi},   // 1. The zeros are only in Varna, Vashya or Tara
  {is:(v,i)=>!v.pt.yoni||!v.pt.gana},   // 2. There is a zero in Yoni or Gana
  {is:(v,i)=>(!v.pt.bhakoot||!v.pt.nadi)},   // 3. There is a zero in Bhakoot or Nadi
  {is:(v,i)=>v.pt.maitri>=4},   // 4. Graha Maitri has 4 or 5 points
  {is:(v,i)=>[1,2,3,4,5,6,7,8].every((m,q)=>v.pt[["varna","vashya","tara","yoni","maitri","gana","bhakoot","nadi"][q]]>=m/2)},   // 5. All eight parts have at least half of their points
 ],
 "varna-vashya": [
  {is:(v,i)=>v.pt.varna===1},   // 1. The groom's rank is equal to the bride's rank or higher
  {is:(v,i)=>v.pt.varna===0,off:(v,i)=>v.fr},   // 2. The groom's rank is lower than the bride's rank
  {is:(v,i)=>v.e1===0&&v.e2===0},   // 3. Both Moons are in fire signs
  {is:(v,i)=>v.e1===1&&v.e2===1},   // 4. Both Moons are in earth signs
  {is:(v,i)=>v.e1===2&&v.e2===2},   // 5. Both Moons are in air signs
  {is:(v,i)=>v.e1===3&&v.e2===3},   // 6. Both Moons are in water signs
  {is:(v,i)=>v.pt.vashya===2},   // 7. Both Moons are in the same Vashya group
  {is:(v,i)=>v.pt.vashya===0},   // 8. One Moon is in the Human group and the other is in Leo
  {is:(v,i)=>v.pt.vashya===1},   // 9. The two Moons are in any other pair of groups
 ],
 "varna-vashya-special": [
  {is:(v,i)=>v.pt.varna===0&&v.pt.vashya===0,down:(v,i)=>v.fr,instead:"varna-vashya.2,varna-vashya.8"},   // 1. Varna is 0 and Vashya is 0
  {is:(v,i)=>v.pt.varna===1&&v.pt.vashya===2,instead:"varna-vashya.1,varna-vashya.7"},   // 2. Varna is 1 and Vashya is 2
 ],
 "tara": [
  {is:(v,i)=>v.ta.includes(1)},   // 1. The remainder is 1, Birth
  {is:(v,i)=>v.ta.includes(2)},   // 2. The remainder is 2, Wealth
  {is:(v,i)=>v.ta.includes(3)},   // 3. The remainder is 3, Trouble
  {is:(v,i)=>v.ta.includes(4)},   // 4. The remainder is 4, Comfort
  {is:(v,i)=>v.ta.includes(5)},   // 5. The remainder is 5, Obstacle
  {is:(v,i)=>v.ta.includes(6)},   // 6. The remainder is 6, Success
  {is:(v,i)=>v.ta.includes(7)},   // 7. The remainder is 7, the weak seventh count
  {is:(v,i)=>v.ta.includes(8)},   // 8. The remainder is 8, Friend
  {is:(v,i)=>v.ta.includes(9)},   // 9. The remainder is 0, Best friend
  {is:(v,i)=>v.pt.tara===1.5},   // 10. Only one of the two counts is good
 ],
 "tara-special": [
  {is:(v,i)=>v.pt.tara===3,instead:"tara"},   // 1. Both counts are good
  {is:(v,i)=>v.pt.tara===0,instead:"tara"},   // 2. Both counts are weak
  {is:(v,i)=>v.pt.tara<3&&v.both>0,instead:"tara.3,tara.5,tara.7,tara.10"},   // 3. One count is weak, and the couple has a weak year in both dashas
 ],
 "yoni": [
  {is:(v,i)=>v.pt.yoni===4},   // 1. Both stars have the same animal
  {is:(v,i)=>v.pt.yoni===3},   // 2. The two animals are friends, 3 points
  {is:(v,i)=>v.pt.yoni===2},   // 3. The two animals are neutral, 2 points
  {is:(v,i)=>v.pt.yoni===1,down:(v,i)=>v.vs.every(x=>x==="strong")},   // 4. The two animals are unfriendly, 1 point
  {is:(v,i)=>v.pt.yoni===0,off:(v,i)=>v.fr,down:(v,i)=>v.vs.every(x=>x==="strong")},   // 5. The two animals are sworn enemies, 0 points
  {is:()=>false},   // 6. The two animals are friends in one book and enemies in another
 ],
 "yoni-special": [
  {is:(v,i)=>v.pt.yoni<2&&v.D(v.x.venus)===6,down:(v,i)=>v.fr,instead:"yoni.5,yoni.4,pairs.6"},   // 1. Yoni is 0 or 1, and the two Venus signs are 6 and 8 apart
  {is:(v,i)=>v.pt.yoni>=3&&v.GD(v.x.venus),instead:"yoni.1,yoni.2,pairs.5"},   // 2. Yoni is 3 or 4, and the two Venus signs are at a good distance
  {is:(v,i)=>v.pt.yoni===0&&v.pt.gana===0,off:(v,i)=>v.fr,instead:"yoni.5,gana.7"},   // 3. Yoni is 0, and Gana is 0
 ],
 "maitri": [
  {is:(v,i)=>v.l1===v.l2},   // 1. One planet rules both Moon signs
  {is:(v,i)=>v.l1!==v.l2&&v.pt.maitri===5},   // 2. Each lord sees the other as a friend, 5 points
  {is:(v,i)=>v.pt.maitri===4},   // 3. One lord sees a friend and the other is neutral, 4 points
  {is:(v,i)=>v.pt.maitri===3},   // 4. Both lords are neutral, 3 points
  {is:(v,i)=>v.pt.maitri===1},   // 5. One lord sees a friend and the other sees an enemy, 1 point
  {is:(v,i)=>v.pt.maitri===.5},   // 6. One lord is neutral and the other sees an enemy, ½ point
  {is:(v,i)=>v.pt.maitri===0},   // 7. Each lord sees the other as an enemy, 0 points
 ],
 "maitri-special": [
  {is:(v,i)=>v.fr&&(!v.pt.varna||!v.pt.yoni||!v.pt.gana||!v.pt.bhakoot),instead:"maitri.1,maitri.2"},   // 1. The lords are friends, and Varna, Yoni, Gana or Bhakoot is 0
  {is:(v,i)=>!v.fr&&v.dm===6,down:(v,i)=>v.pt.maitri===4,instead:"maitri.7,maitri.5,maitri.6,bhakoot.8"},   // 2. The lords are not friends, and the Moon signs are 6 and 8 apart
  {is:(v,i)=>v.pt.maitri<3&&v.st(0,"Mercury")==="weak"&&v.st(1,"Mercury")==="weak",instead:"maitri.7,maitri.5,maitri.6"},   // 3. The lords are not friends, and Mercury is Weak in both charts
  {is:(v,i)=>v.fr&&(v.st(0,"Mercury")==="strong"||v.st(1,"Mercury")==="strong"),instead:"maitri.1,maitri.2,maitri-special.1"},   // 4. The lords are friends, and Mercury is Strong in one chart or in both
 ],
 "gana": [
  {is:(v,i)=>v.g1==="D"&&v.g2==="D"},   // 1. Both are Deva
  {is:(v,i)=>v.g1==="M"&&v.g2==="M"},   // 2. Both are Manushya
  {is:(v,i)=>v.g1==="R"&&v.g2==="R"},   // 3. Both are Rakshasa
  {is:(v,i)=>v.g1==="D"&&v.g2==="M"},   // 4. The groom is Deva and the bride is Manushya
  {is:(v,i)=>v.g1==="M"&&v.g2==="D"},   // 5. The groom is Manushya and the bride is Deva
  {is:(v,i)=>v.g1==="R"&&v.g2==="M",off:(v,i)=>v.s.ease,down:(v,i)=>v.back>14},   // 6. The groom is Rakshasa and the bride is Manushya
  {is:(v,i)=>v.g1==="M"&&v.g2==="R",off:(v,i)=>v.s.ease,down:(v,i)=>v.back>14},   // 7. The groom is Manushya and the bride is Rakshasa
  {is:(v,i)=>"DR,RD".includes(v.g1+v.g2),off:(v,i)=>v.s.ease,down:(v,i)=>v.back>14},   // 8. One is Deva and the other is Rakshasa
 ],
 "gana-special": [
  {is:(v,i)=>v.pt.gana<2&&(v.h(0,"Mars")===7||v.h(1,"Mars")===7),down:(v,i)=>[0,1].some(q=>v.h(q,"Mars")===7&&v.mg[q].cancel.includes("jupiter_looks")),instead:"gana.7,gana.6,gana.8"},   // 1. Gana gives 0 or 1, and Mars is in house 7 of one chart
  {is:(v,i)=>v.pt.gana===6&&v.GD(v.x.mars),instead:"gana.1,gana.2,gana.3,pairs.7"},   // 2. Gana gives 6, and the two Mars signs are at a good distance
  {is:(v,i)=>v.g1+v.g2==="RR"&&v.mg.every(m=>m.status==="present"),instead:"gana.3"},   // 3. Both are Rakshasa, and both have Mangal dosha
 ],
 "bhakoot": [
  {is:(v,i)=>v.s1===v.s2&&v.n1!==v.n2},   // 1. Both Moons are in one sign and in different stars
  {is:(v,i)=>v.s1===v.s2&&v.n1===v.n2},   // 2. Both Moons are in one sign and in one star
  {is:(v,i)=>v.dm===7},   // 3. The Moon signs are opposite
  {is:(v,i)=>v.dm===3},   // 4. The Moon signs are 3 and 11 apart
  {is:(v,i)=>v.dm===4},   // 5. The Moon signs are 4 and 10 apart
  {is:(v,i)=>v.dm===2,off:(v,i)=>v.fr},   // 6. The Moon signs are 2 and 12 apart
  {is:(v,i)=>v.dm===5,off:(v,i)=>v.fr},   // 7. The Moon signs are 5 and 9 apart
  {is:(v,i)=>v.dm===6,off:(v,i)=>v.fr,down:(v,i)=>v.vk===2&&!v.s.vedha},   // 8. The Moon signs are 6 and 8 apart
  {is:(v,i)=>v.d>=7},   // 9. The groom's Moon is in one of the six signs from number 7 to number 12, counted from hers
  {is:(v,i)=>v.d>=2&&v.d<=6,off:(v,i)=>v.fr},   // 10. The groom's Moon is in sign 2, 3, 4, 5 or 6 from hers
  {is:(v,i)=>v.s2%2===1&&v.d===8},   // 11. Her Moon is in an even sign, and his Moon is in sign 8 from it
 ],
 "bhakoot-special": [
  {is:(v,i)=>v.pt.bhakoot===0&&!v.fr&&v.s.vedha,instead:"bhakoot.6,bhakoot.7,bhakoot.8,rajju-vedha.8,maitri-special.2"},   // 1. The distance is weak, the lords are not friends, and the stars are an opposed pair
  {is:(v,i)=>v.dm===2&&!v.fr&&(v.lst(0,2)==="weak"||v.lst(1,2)==="weak"),instead:"bhakoot.6"},   // 2. The Moon signs are 2 and 12 apart without a cancellation, and the lord of house 2 is Weak 
  {is:(v,i)=>v.pt.bhakoot===7&&v.fr,instead:"bhakoot.1,bhakoot.2,bhakoot.3,bhakoot.4,bhakoot.5,maitri.1,maitri.2"},   // 3. The distance is good, and the lords are friends
 ],
 "nadi": [
  {is:(v,i)=>v.pt.nadi===8},   // 1. The nadis are different
  {is:(v,i)=>v.pt.nadi===0&&v.k.nadi[0]==="Adi",off:(v,i)=>v.nc},   // 2. Both are Adi
  {is:(v,i)=>v.pt.nadi===0&&v.k.nadi[0]==="Madhya",off:(v,i)=>v.nc},   // 3. Both are Madhya
  {is:(v,i)=>v.pt.nadi===0&&v.k.nadi[0]==="Antya",off:(v,i)=>v.nc},   // 4. Both are Antya
  {is:(v,i)=>v.n1===v.n2&&v.p1===v.p2&&v.same==="good"},   // 5. They have the same nakshatra and the same pada, and the star is on the good list of {p13}
 ],
 "nadi-special": [
  {is:(v,i)=>v.pt.nadi===0&&v.pt.bhakoot===0&&!v.nc&&!v.fr,instead:"nadi.2,nadi.3,nadi.4,bhakoot.6,bhakoot.7,bhakoot.8"},   // 1. Nadi is 0 and Bhakoot is 0, and nothing cancels them
  {is:(v,i)=>v.pt.nadi===8&&v.pt.bhakoot===7,instead:"nadi.1,bhakoot.1,bhakoot.2,bhakoot.3,bhakoot.4,bhakoot.5"},   // 2. Nadi is 8 and Bhakoot is 7
  {is:(v,i)=>v.pt.nadi===0&&!v.nc&&v.fr&&v.pt.bhakoot===7,instead:"nadi.2,nadi.3,nadi.4,maitri.1,maitri.2"},   // 3. Nadi is 0 without a cancellation, and the lords of the Moon signs are friends
 ],
 "total": [
  {is:(v,i)=>v.k.total<12},   // 1. The total is 0 to 11½
  {is:(v,i)=>v.k.total>=12&&v.k.total<18},   // 2. The total is 12 to 17½
  {is:(v,i)=>v.k.total>=18&&v.k.total<24},   // 3. The total is 18 to 23½
  {is:(v,i)=>v.k.total>=24&&v.k.total<28},   // 4. The total is 24 to 27½
  {is:(v,i)=>v.k.total>=28},   // 5. The total is 28 to 36
  {is:(v,i)=>v.k.total>=27&&v.mg.filter(m=>m.status==="present").length===1},   // 6. The total is 27 or more, and one partner has Mangal dosha
 ],
 "total-special": [
  {is:(v,i)=>v.k.total<18&&v.fr,instead:"total.1,total.2,maitri.1,maitri.2"},   // 1. The total is below 18, and the lords of the Moon signs are friends
  {is:(v,i)=>v.k.total>=18&&v.pt.maitri<3,instead:"total.3,total.4,total.5,maitri.7,maitri.5,maitri.6"},   // 2. The total is 18 or more, but Graha Maitri is 0, ½ or 1
  {is:(v,i)=>v.k.total>=18&&v.sd.every(s=>s.check<1),instead:"total.3,total.4,total.5"},   // 3. The total is 18 or more, and neither marriage side says yes
  {is:(v,i)=>v.k.total<18&&v.sd.every(s=>s.check===1),instead:"total.1,total.2"},   // 4. The total is below 18, and both marriage sides say yes
  {is:(v,i)=>v.k.total>=24&&v.sd.every(s=>s.check===1),instead:"total.4,total.5"},   // 5. The total is 24 or more, and both marriage sides say yes
 ],
 "ten": [
  {is:(v,i)=>[2,4,6,8,9].includes(v.n)},   // 1. His star is number 2, 4, 6, 8 or 9 from hers
  {is:(v,i)=>[3,5,7].includes(v.n),off:(v,i)=>v.n===7&&v.dina==="agree"},   // 2. His star is number 3, 5 or 7 from hers
  {is:(v,i)=>[12,14,16].includes(v.n)&&v.dina==="agree"},   // 3. His star is number 12, 14 or 16 from hers
  {is:(v,i)=>v.n===22},   // 4. His star is number 22 from hers
  {is:(v,i)=>v.n===27,down:(v,i)=>v.s1===v.s2},   // 5. His star is number 27 from hers
  {is:(v,i)=>v.n%3===1&&v.n>1},   // 6. His star is number 4, 7, 10, 13, 16, 19, 22 or 25 from hers
  {is:(v,i)=>v.n>13},   // 7. His star is beyond number 13 from hers
  {is:(v,i)=>v.n>7&&v.n<14},   // 8. His star is number 8 to 13 from hers
  {is:(v,i)=>v.n<8},   // 9. His star is number 1 to 7 from hers
  {is:(v,i)=>v.vk===1},   // 10. One Moon sign is Vasya to the other
  {is:(v,i)=>v.vk===2},   // 11. Each Moon sign is Vasya to the other
  {is:(v,i)=>v.vk===0},   // 12. Neither Moon sign is Vasya to the other
 ],
 "ten-special": [
  {is:(v,i)=>v.ten>=5&&v.dina==="agree"&&v.s.points.rajju==="agree",instead:"ten.1,rajju-vedha.1"},   // 1. Five or more of the ten agree, and Dina and Rajju are among them
  {is:(v,i)=>v.ten>=5&&v.dina==="disagree"&&v.s.points.rajju==="disagree",instead:"ten.2"},   // 2. Five or more agree, but both Dina and Rajju fail
  {is:(v,i)=>v.ten<5&&v.s.ease},   // 3. Fewer than five agree, and the lords of the Moon signs are friends, the same, or the signs
  {is:(v,i)=>v.ten<5&&!v.s.ease},   // 4. Fewer than five agree, and the lords are not friends
 ],
 "same-star": [
  {is:(v,i)=>v.same==="good"},   // 1. Both have Rohini, Ardra, Magha, Hasta, Vishakha, Shravana, Uttara Bhadrapada or Revati
  {is:(v,i)=>v.same==="fair"},   // 2. Both have Ashwini, Krittika, Mrigashira, Punarvasu, Pushya, Purva Phalguni, Uttara Phalgun
  {is:(v,i)=>v.same==="weak"},   // 3. Both have Bharani, Ashlesha, Swati, Jyeshtha, Mula, Dhanishta, Shatabhisha or Purva Bhadra
  {is:(v,i)=>v.n1===v.n2&&v.s1!==v.s2&&v.p1<v.p2},   // 4. The shared star lies in two signs, and the groom's pada comes first
  {is:(v,i)=>v.s1===v.s2&&v.n1<v.n2},   // 5. Both Moons are in one sign, and the groom's star comes first
  {is:(v,i)=>v.s1===v.s2&&v.n1>v.n2&&!["1,2","7,8","22,23"].includes(v.n2+","+v.n1)},   // 6. Both Moons are in one sign, and the bride's star comes first
  {is:(v,i)=>v.n===2},   // 7. His star is the very next one after hers
 ],
 "rajju-vedha": [
  {is:(v,i)=>!v.s.rajju_same},   // 1. The two stars are in different groups
  {is:(v,i)=>v.rj==="Pada",off:(v,i)=>v.s.ease},   // 2. Both stars are in Pada
  {is:(v,i)=>v.rj==="Ooru",off:(v,i)=>v.s.ease},   // 3. Both stars are in Ooru
  {is:(v,i)=>v.rj==="Nabhi",off:(v,i)=>v.s.ease},   // 4. Both stars are in Nabhi
  {is:(v,i)=>v.rj==="Kantha",off:(v,i)=>v.s.ease},   // 5. Both stars are in Kantha
  {is:(v,i)=>v.rj==="Siro",off:(v,i)=>v.s.ease},   // 6. Both stars are in Siro
  {is:(v,i)=>!v.s.vedha},   // 7. The two stars are not an opposed pair
  {is:(v,i)=>v.s.vedha,down:(v,i)=>v.fr},   // 8. The two stars are an opposed pair
 ],
 "rajju-special": [
  {is:(v,i)=>v.s.vedha&&v.rj==="Siro",down:(v,i)=>v.s.ease,instead:"rajju-vedha.6,rajju-vedha.8"},   // 1. Mrigashira, Chitra and Dhanishta meet each other
  {is:(v,i)=>v.s.rajju_same&&!v.s.ease&&v.pt.bhakoot===0&&!v.fr,instead:"rajju-vedha.2,rajju-vedha.3,rajju-vedha.4,rajju-vedha.5,rajju-vedha.6,bhakoot.6,bhakoot.7,bhakoot.8"},   // 2. Rajju fails without an excuse, and Bhakoot is 0 without a cancellation
  {is:(v,i)=>!v.s.rajju_same&&!v.s.vedha&&v.fr,instead:"rajju-vedha.1,rajju-vedha.7,maitri.1,maitri.2"},   // 3. Rajju and Vedha both agree, and the lords are friends
 ],
 "moon-points": [
  {is:(v,i)=>v.mp(i)<3},   // 1. The partner's Moon sign has 0 to 2 points
  {is:(v,i)=>v.mp(i)===3},   // 2. The partner's Moon sign has 3 points
  {is:(v,i)=>v.mp(i)===4},   // 3. The partner's Moon sign has 4 points
  {is:(v,i)=>v.mp(i)===5},   // 4. The partner's Moon sign has 5 points
  {is:(v,i)=>v.mp(i)>5},   // 5. The partner's Moon sign has 6 to 8 points
  {is:(v,i)=>v.mbest(i)},   // 6. The partner's Moon sign has more points than any other sign
  {is:(v,i)=>v.mworst(i)},   // 7. The partner's Moon sign has fewer points than any other sign
 ],
 "moon-points-special": [
  {is:(v,i)=>v.mp(0)>4&&v.mp(1)>4,instead:"moon-points.4,moon-points.5"},   // 1. Both people get 5 points or more
  {is:(v,i)=>Math.max(v.mp(0),v.mp(1))>5&&Math.min(v.mp(0),v.mp(1))<3,instead:"moon-points.1,moon-points.5"},   // 2. One person gets 6 or more, and the other gets 2 or fewer
  {is:(v,i)=>v.mp(0)<4&&v.mp(1)<4,instead:"moon-points.1,moon-points.2"},   // 3. Both people get 3 or fewer
  {is:(v,i)=>Math.min(v.mp(0),v.mp(1))===4&&v.pt.gana<2,instead:"gana.7,gana.6,gana.8,moon-points.3"},   // 4. Both people get 4 or more, and Gana is 0 or 1
 ],
 "small-stars": [
  {is:(v,i)=>v.m.element[0]===v.m.element[1]},   // 1. Both stars have the same element
  {is:(v,i)=>v.EL(2,3)},   // 2. One star is air and the other is fire
  {is:(v,i)=>v.EL(0,1)||v.EL(0,2)||v.EL(0,3)},   // 3. One star is earth, and the other is water, fire or air
  {is:(v,i)=>v.EL(1,2)},   // 4. One star is water and the other is fire
  {is:(v,i)=>v.m.element.filter(x=>x===4).length===1},   // 5. One star is ether, and the other has another element
  {is:(v,i)=>v.m.bird[0]===v.m.bird[1]},   // 6. Both stars have the same bird
  {is:(v,i)=>v.m.family[0]===v.m.family[1]},   // 7. Both stars belong to one star family
  {is:(v,i)=>[88,108].includes(v.m.pada_count)},   // 8. His pada is number 88 or 108 from hers
  {is:(v,i)=>[4,7,10].includes(v.n)},   // 9. His star is number 4, 7 or 10 from hers
  {is:(v,i)=>v.m.pair==="happy"},   // 10. The two stars are one of the happy pairs
  {is:(v,i)=>v.m.pair==="unsuited"},   // 11. The two stars are one of the pairs to avoid
 ],
 "small-stars-special": [
  {is:(v,i)=>v.m.el_ok===1&&v.m.bird[0]===v.m.bird[1]&&v.m.family[0]!==v.m.family[1],instead:"small-stars.1,small-stars.2,small-stars.3,small-stars.6"},   // 1. The elements agree, the bird is the same, and the families are different
 ],
 "mars-pair": [
  {is:(v,i)=>v.mg.every(m=>m.status==="none")},   // 1. Neither person has the dosha
  {is:(v,i)=>v.mg.every(m=>m.status==="present")},   // 2. Both have the dosha, and nothing cancels it
  {is:(v,i)=>v.mg.every(m=>m.status!=="present")&&v.mg.some(m=>m.status==="eased")},   // 3. One or both have a cancelled dosha, and no dosha stays
  {is:(v,i)=>v.one&&[1,4,7,8,12].includes(v.h(v.oth,"Saturn"))},   // 4. One has the dosha, and Saturn is in house 1, 4, 7, 8 or 12 of the other chart
  {is:(v,i)=>v.one&&[1,4,7,8,12].includes(v.h(v.oth,"Mars"))},   // 5. One has the dosha, and Mars is in such a house of the other chart but is cancelled
  {is:(v,i)=>v.one&&["Saturn","Rahu","Ketu","Sun"].some(p=>v.h(v.oth,p)===v.h(1-v.oth,"Mars"))},   // 6. One has the dosha, and Saturn, Rahu, Ketu or the Sun is in the same house of the other cha
  {is:(v,i)=>v.one&&v.c.mangal_balance===false},   // 7. One has the dosha, and the other chart has no support
  {is:(v,i)=>v.h(0,"Mars")===v.h(1,"Mars")},   // 8. Mars is in the same house in both charts
  {is:(v,i)=>v.un==="ok"},   // 9. The units of the two people are equal, or his are higher by up to one quarter
  {is:(v,i)=>v.un==="no"},   // 10. The units differ by more than this
 ],
 "mars-pair-special": [
  {is:(v,i)=>[0,1].some(q=>v.h(q,"Mars")===7&&v.h(1-q,"Saturn")===7),instead:"mars-pair.4"},   // 1. One person has Mars in house 7, and the other has Saturn in house 7
  {is:(v,i)=>v.one&&v.c.mangal_balance===false&&!v.GD(v.x.mars),instead:"mars-pair.7,pairs.8"},   // 2. One has the dosha without support, and the two Mars signs are at a weak distance
  {is:(v,i)=>v.one&&v.mp(v.oth)>4},   // 3. One has the dosha, and the other gets 5 or more Moon points from the partner
 ],
 "two-sides": [
  {is:(v,i)=>v.sd.every(s=>s.check===1)},   // 1. Both sides say yes
  {is:(v,i)=>v.ch2(1,.5)},   // 2. One side says yes, and the other says half
  {is:(v,i)=>v.ch2(.5,.5)},   // 3. Both sides say half
  {is:(v,i)=>v.ch2(1,0)},   // 4. One side says yes, and the other says no
  {is:(v,i)=>v.ch2(.5,0)},   // 5. One side says half, and the other says no
  {is:(v,i)=>v.ch2(0,0)},   // 6. Both sides say no
  {is:(v,i)=>v.vs.includes("strong")&&v.vs.includes("weak")},   // 7. Venus is Strong in one chart and Weak in the other
  {is:(v,i)=>v.vs.every(x=>x==="weak")},   // 8. Venus is Weak in both charts
  {is:(v,i)=>v.sd.every(s=>s.signals.house===0)},   // 9. Only harsh planets touch house 7 in both charts
 ],
 "overlay": [
  {is:(v,i)=>v.o(i,"Moon")===1},   // 1. The partner's Moon is in your house 1
  {is:(v,i)=>[5,7,9,11].includes(v.o(i,"Moon"))},   // 2. The partner's Moon is in your house 5, 7, 9 or 11
  {is:(v,i)=>[6,8].includes(v.o(i,"Moon"))},   // 3. The partner's Moon is in your house 6 or 8
  {is:(v,i)=>[1,5,7,9,11].includes(v.o(i,"Venus"))},   // 4. The partner's Venus is in your house 1, 5, 7, 9 or 11
  {is:(v,i)=>[1,5,7,9,11].includes(v.o(i,"Jupiter"))},   // 5. The partner's Jupiter is in your house 1, 5, 7, 9 or 11
  {is:(v,i)=>v.o(i,"Mars")===1},   // 6. The partner's Mars is in your house 1
  {is:(v,i)=>v.o(i,"Mars")===7},   // 7. The partner's Mars is in your house 7
  {is:(v,i)=>v.o(i,"Mars")===8},   // 8. The partner's Mars is in your house 8
  {is:(v,i)=>v.o(i,"Saturn")===1},   // 9. The partner's Saturn is in your house 1
  {is:(v,i)=>v.o(i,"Saturn")===7},   // 10. The partner's Saturn is in your house 7
  {is:(v,i)=>v.o(i,"Saturn")===8},   // 11. The partner's Saturn is in your house 8
  {is:(v,i)=>[1,5,7,9,11].includes(v.l7in(i))},   // 12. The partner's lord of house 7 is in your house 1, 5, 7, 9 or 11
  {is:(v,i)=>[6,12].includes(v.l7in(i))},   // 13. The partner's lord of house 7 is in your house 6 or 12
 ],
 "overlay-special": [
  {is:(v,i)=>v.soft(i,"Moon")&&v.soft(i,"Venus"),instead:"overlay.1,overlay.2,overlay.4"},   // 1. The partner's Moon and Venus are both in your soft places
  {is:(v,i)=>v.hard(i,"Mars")&&v.hard(i,"Saturn"),instead:"overlay.6,overlay.7,overlay.8,overlay.9,overlay.10,overlay.11"},   // 2. The partner's Mars and Saturn are both in your hard places
  {is:(v,i)=>v.hard(i,"Saturn")&&v.soft(i,"Jupiter"),instead:"overlay.5,overlay.9,overlay.10,overlay.11"},   // 3. The partner's Saturn is in a hard place, and the partner's Jupiter is in a soft place
 ],
 "pairs": [
  {is:(v,i)=>v.D(v.x.sun)===2},   // 1. The two Suns are 2 and 12 apart
  {is:(v,i)=>v.D(v.x.sun)!==2},   // 2. The two Suns are in the same sign or at any other distance
  {is:(v,i)=>v.D(v.x.moon)===2},   // 3. The two Moons are 2 and 12 apart
  {is:(v,i)=>v.D(v.x.moon)!==2},   // 4. The two Moons are at any other distance
  {is:(v,i)=>v.GD(v.x.venus)},   // 5. The two Venus signs are the same, 5 and 9, or 3 and 11 apart
  {is:(v,i)=>!v.GD(v.x.venus)},   // 6. The two Venus signs are at another distance
  {is:(v,i)=>v.GD(v.x.mars)},   // 7. The two Mars signs are the same, 5 and 9, or 3 and 11 apart
  {is:(v,i)=>!v.GD(v.x.mars)},   // 8. The two Mars signs are at another distance
  {is:(v,i)=>v.GD(v.x.jup)},   // 9. The two Jupiter signs are the same, 5 and 9, or 3 and 11 apart
  {is:(v,i)=>!v.GD(v.x.jup)},   // 10. The two Jupiter signs are at another distance
 ],
 "across": [
  {is:(v,i)=>v.x.mars12.some(Boolean)},   // 1. One person's Mars is in sign 12 from the other person's Venus
  {is:(v,i)=>v.x.venus_saturn.some(Boolean)},   // 2. One person's Venus is in the sign of the other person's Saturn
  {is:(v,i)=>v.x.venus_mars.some(Boolean)},   // 3. One person's Venus is in the sign of the other person's Mars
  {is:(v,i)=>v.x.venus_rahu.some(Boolean)},   // 4. One person's Venus is in the sign of the other person's Rahu
  {is:(v,i)=>v.x.links.includes("opp")},   // 5. The two rising signs are opposite
  {is:(v,i)=>v.x.links.includes("m_g")||v.x.links.includes("m_b")},   // 6. One person's Moon sign is the other person's rising sign
  {is:(v,i)=>v.pm("l7")},   // 7. One person's Moon sign holds the other person's lord of house 7
  {is:(v,i)=>v.pm("exalt")},   // 8. One person's Moon sign is the sign in which the other person's lord of house 7 is exalted
  {is:(v,i)=>v.pm("venus")},   // 9. One person's Moon sign holds the other person's Venus
  {is:(v,i)=>v.pm("lagnalord")},   // 10. One person's Moon sign holds the other person's lord of the rising sign
  {is:(v,i)=>v.debl7},   // 11. One person's Moon sign is the sign in which the other person's lord of house 7 is debilita
 ],
 "pairs-special": [
  {is:(v,i)=>v.GD(v.x.venus)&&v.GD(v.x.mars)&&v.GD(v.x.jup),instead:"pairs.5,pairs.7,pairs.9"},   // 1. Venus, Mars and Jupiter all stand at a good distance
  {is:(v,i)=>new Set(v.x.pm.map(q=>q[0])).size===2,instead:"across.7,across.8,across.9,across.10"},   // 2. A Moon link goes both ways
  {is:(v,i)=>v.k.total<18&&(v.x.pm.length||v.x.links.some(q=>q!=="opp")),instead:"total.2,total.1,across.6,across.7,across.8,across.9,across.10"},   // 3. A Moon link is present, and the 36 points are below 18
  {is:(v,i)=>v.vmj,instead:"across.3"},   // 4. Venus and Mars meet across the charts, and Jupiter of either person is in that sign
  {is:(v,i)=>v.D(v.x.moon)===2&&!v.GD(v.x.venus)&&!v.GD(v.x.mars),instead:"pairs.3,pairs.6,pairs.8"},   // 5. Venus, Mars and the Moons are all at weak distances
 ],
 "rising-pair": [
  {is:(v,i)=>v.x.lords[0]===v.x.lords[1]},   // 1. One planet rules both rising signs
  {is:(v,i)=>v.x.lords[0]!==v.x.lords[1]&&v.x.lords_ok},   // 2. The lords of the rising signs are friends from both sides
  {is:(v,i)=>v.x.rel.filter(q=>q===1).length===1&&v.x.lords[0]!==v.x.lords[1]},   // 3. Only one lord sees the other as a friend
  {is:(v,i)=>v.x.rel.includes(-1)&&!v.x.rel.includes(1)},   // 4. One lord or both lords see an enemy, and neither sees a friend
  {is:(v,i)=>v.m.star_ok},   // 5. The lords of the birth stars are friends
  {is:(v,i)=>v.m.mercury12.every(Boolean)},   // 6. Mercury is in house 12 in both charts
  {is:(v,i)=>v.x.el[0][0]===v.x.el[0][1]},   // 7. Both rising signs have the same element
  {is:(v,i)=>v.EP(0,"Fire","Air")},   // 8. One rising sign is fire and the other is air
  {is:(v,i)=>v.EP(0,"Earth","Water")},   // 9. One rising sign is earth and the other is water
  {is:(v,i)=>v.EP(0,"Fire","Earth")},   // 10. One rising sign is fire and the other is earth
  {is:(v,i)=>v.EP(0,"Water","Fire")||v.EP(0,"Water","Air")},   // 11. One rising sign is water, and the other is fire or air
 ],
 "rising-special": [
  {is:(v,i)=>(v.EP(0,"Water","Fire")||v.EP(0,"Water","Air"))&&(v.EP(1,"Water","Fire")||v.EP(1,"Water","Air")),instead:"rising-pair.11"},   // 1. The rising signs and the Moon signs show the same clash of elements
  {is:(v,i)=>v.x.lords_ok&&v.fr,instead:"rising-pair.2,rising-pair.1,maitri.1,maitri.2"},   // 2. The lords of the rising signs are friends, and the lords of the Moon signs are friends
  {is:(v,i)=>!v.x.lords_ok&&v.m.mercury12.every(Boolean),instead:"rising-pair.4,rising-pair.6"},   // 3. The lords of the rising signs are not friends, and Mercury is in house 12 in both charts
 ],
 "d9-pair": [
  {is:(v,i)=>v.c.d9.dist===1},   // 1. The two D9 rising signs are the same
  {is:(v,i)=>v.c.d9.dist===7},   // 2. The D9 rising signs are 7 and 7 apart
  {is:(v,i)=>[3,5].includes(v.D(v.c.d9.dist))},   // 3. The D9 rising signs are 5 and 9, or 3 and 11 apart
  {is:(v,i)=>v.D(v.c.d9.dist)===4},   // 4. The D9 rising signs are 4 and 10 apart
  {is:(v,i)=>[2,6].includes(v.D(v.c.d9.dist)),down:(v,i)=>v.c.d9.friends},   // 5. The D9 rising signs are 2 and 12, or 6 and 8 apart
  {is:(v,i)=>v.sd.every(s=>s.signals.d9===1)},   // 6. The lord of house 7 in the D9 chart is well placed for both
  {is:(v,i)=>v.sd.every(s=>s.signals.d9===0)},   // 7. The lord of house 7 in the D9 chart is badly placed for both
  {is:(v,i)=>v.sd.filter(s=>s.signals.d9===1).length===1},   // 8. The lord of house 7 in the D9 chart is well placed for one person only
 ],
 "d9-special": [
  {is:(v,i)=>[1,7,3,5].includes(v.D(v.c.d9.dist))&&v.sd.every(s=>s.signals.d9===1),instead:"d9-pair.3,d9-pair.6,d9-pair.1,d9-pair.2"},   // 1. The D9 rising signs are at a good distance, and the lord of house 7 in D9 is well placed f
  {is:(v,i)=>[2,6].includes(v.D(v.c.d9.dist))&&!v.c.d9.friends&&v.pt.maitri<3,instead:"d9-pair.5,maitri.7,maitri.5,maitri.6"},   // 2. The D9 distance is weak, and Graha Maitri is 0, ½ or 1
 ],
 "two-dashas": [
  {is:(v,i)=>v.both===0},   // 1. There is no shared weak year in the next five years
  {is:(v,i)=>v.both>0&&v.both<3},   // 2. There are one or two shared weak years
  {is:(v,i)=>v.both>2},   // 3. There are three or more shared weak years
  {is:(v,i)=>v.yr[0].some((y,q)=>y.res[1]==="strong"&&v.yr[1][q].res[1]==="strong")},   // 4. In at least one year the antardasha lord is Strong in both charts
  {is:(v,i)=>v.yr[0].some((y,q)=>(y.res[1]==="weak")!==(v.yr[1][q].res[1]==="weak"))},   // 5. The antardasha lord is Weak in one chart only
  {is:(v,i)=>v.yr.some((a,q)=>a.some(y=>y.ad==="Venus"||y.ad===v.sd[q].l7))},   // 6. The lord of house 7 or Venus rules the antardasha of one person
  {is:(v,i)=>v.mdc},   // 7. Both change their mahadasha in the same year
 ],
 "dasha-special": [
  {is:(v,i)=>v.yr[0][0].res[1]==="weak"&&v.yr[1][0].res[1]==="weak",instead:"two-dashas.2"},   // 1. The first year after the wedding is a shared weak year
  {is:(v,i)=>v.yr[0].some((y,q)=>y.res[1]==="weak"&&v.yr[1][q].res[1]==="weak"&&[y,v.yr[1][q]].every((z,w)=>[6,8,12].some(h=>v.lord(w,h)===z.ad))),instead:"two-dashas.2"},   // 2. A shared weak year falls in the antardasha of the lord of house 6, 8 or 12 of both charts
  {is:(v,i)=>v.yr[0].some((y,q)=>[y,v.yr[1][q]].every((z,w)=>z.ad==="Venus"||z.ad===v.sd[w].l7)),instead:"two-dashas.6"},   // 3. Both have the antardasha of Venus or of the lord of house 7 in the same year
 ],
 "main-sub": [
  {is:(v,i)=>[2,3,4,5,9,10,11].includes(v.now[i].place)},   // 1. The sub lord is in place 2, 3, 4, 5, 9, 10 or 11 from the main lord
  {is:(v,i)=>v.now[i].place===7||v.now[i].place===1&&v.now[i].md!==v.now[i].ad},   // 2. The sub lord sits with the main lord or opposite to it
  {is:(v,i)=>[6,8,12].includes(v.now[i].place)},   // 3. The sub lord is in place 6, 8 or 12 from the main lord
  {is:(v,i)=>v.now[i].md===v.now[i].ad},   // 4. The main dasha and the sub dasha have the same lord
  {is:(v,i)=>v.seven(i,v.now[i].ad)},   // 5. The sub lord is Venus, rules house 7 or sits in it
  {is:(v,i)=>v.at(i,v.now[i].ad,[2,4])},   // 6. The sub lord rules house 2 or 4 or sits there
  {is:(v,i)=>v.at(i,v.now[i].ad,[10])},   // 7. The sub lord rules house 10 or sits there
  {is:(v,i)=>v.at(i,v.now[i].ad,[6,8,12])},   // 8. The sub lord rules house 6, 8 or 12 or sits there
 ],
 "main-sub-special": [
  {is:(v,i)=>v.now[i].md!==v.now[i].ad&&v.seven(i,v.now[i].md)&&v.seven(i,v.now[i].ad),instead:"main-sub.5"},   // 1. The main lord and the sub lord are both linked with house 7 or are Venus
  {is:(v,i)=>[6,8,12].includes(v.now[i].place)&&v.now[i].res==="weak",instead:"main-sub.3"},   // 2. The sub lord is in place 6, 8 or 12 from the main lord, and it is Weak
 ],
 "transit-pair": [
  {is:(v,i)=>!i&&[0,1].every(q=>JG.includes(v.tr("Jupiter",q)))},   // 1. Jupiter is in place 2, 5, 7, 9 or 11 from the Moon of both people
  {is:(v,i)=>!i&&[0,1].filter(q=>JG.includes(v.tr("Jupiter",q))).length===1},   // 2. Jupiter is in one of these places for one person only
  {is:(v,i)=>v.jt(i)},   // 3. Jupiter is in house 7 of a chart or looks at it
  {is:(v,i)=>[1,5,9].includes(mod(v.sky.now.Jupiter.sign-v.pl(i,v.sd[i].l7).sign,12)+1)},   // 4. Jupiter is in the sign of the lord of house 7, or in the fifth or ninth sign from it
  {is:(v,i)=>[3,6,11].includes(v.tr("Saturn",i))},   // 5. Saturn is in place 3, 6 or 11 from the Moon of a person
  {is:(v,i)=>!i&&[0,1].filter(q=>[12,1,2].includes(v.tr("Saturn",q))).length===1},   // 6. Saturn is in place 12, 1 or 2 from the Moon of one person
  {is:(v,i)=>!i&&[0,1].every(q=>[12,1,2].includes(v.tr("Saturn",q)))},   // 7. Saturn is in place 12, 1 or 2 from the Moon of both people
  {is:(v,i)=>[4,8].includes(v.tr("Saturn",i))},   // 8. Saturn is in place 4 or 8 from the Moon of a person
  {is:(v,i)=>v.st7(i)},   // 9. Saturn is in house 7 of a chart or looks at it
 ],
 "transit-pair-special": [
  {is:(v,i)=>!i&&v.jt(0)&&v.jt(1),instead:"transit-pair.3"},   // 1. Jupiter touches house 7 in both charts
  {is:(v,i)=>v.jt(i)&&v.st7(i),instead:"transit-pair.3,transit-pair.9"},   // 2. Jupiter and Saturn both touch house 7 of one chart
  {is:(v,i)=>JG.includes(v.tr("Jupiter",i))&&v.now[i].res==="strong",instead:"transit-pair.1,transit-pair.2"},   // 3. Jupiter is in a good place from the Moon of a person, and the lord of the running sub dasha is Strong
 ],
 "sheet": [
  {is:(v,i)=>v.v.every(Boolean)},   // 1. Stars, Charts and Time say yes
  {is:(v,i)=>v.v[1]&&(v.v[0]!==v.v[2])},   // 2. Charts and one other vote say yes
  {is:(v,i)=>v.v[0]&&v.v[2]&&!v.v[1]},   // 3. Stars and Time say yes, and Charts says no
  {is:(v,i)=>v.v.filter(Boolean).length===1},   // 4. Only one vote says yes
  {is:(v,i)=>!v.v.some(Boolean)},   // 5. No vote says yes
  {is:(v,i)=>v.ck.points===0&&v.ck.big===1},   // 6. Check 1 is a no, and check 2 is a yes
  {is:(v,i)=>v.ck.points===1&&v.ck.big===0},   // 7. Check 1 is a yes, and check 2 is a no
  {is:(v,i)=>v.ck.mangal===0},   // 8. Check 4 is a no
  {is:(v,i)=>v.ck.groom===1&&v.ck.bride===1},   // 9. Checks 5 and 6 are both a yes
  {is:(v,i)=>v.ck.groom===0&&v.ck.bride===0},   // 10. Checks 5 and 6 are both a no
  {is:(v,i)=>v.ck.moons===1},   // 11. Check 7 is a yes
  {is:(v,i)=>v.ck.moons===0},   // 12. Check 7 is a no
  {is:(v,i)=>v.ck.cross===1},   // 13. Check 8 is a yes
  {is:(v,i)=>v.ck.cross===0},   // 14. Check 8 is a no
  {is:(v,i)=>v.ck.d9===0},   // 15. Check 9 is a no
  {is:(v,i)=>v.ck.time<1},   // 16. Check 10 is a no or a half
 ],
 "sheet-special": [
  {is:(v,i)=>v.c.sums[1]===4&&["mangal","groom","bride","moons","cross","d9"].filter(q=>v.ck[q]===.5).length>1},   // 1. Charts reaches exactly 4 points, and at least two of them come from halves
  {is:(v,i)=>v.pt.gana<2&&v.ck.mangal===0},   // 2. Gana gives 0 or 1, and check 4 is a no
  {is:(v,i)=>v.pt.bhakoot===0&&!v.fr&&(v.lst(0,2)==="weak"||v.lst(1,2)==="weak")},   // 3. Bhakoot is 0 without a cancellation, and the lord of house 2 is Weak in one chart
  {is:(v,i)=>v.pt.maitri<3&&v.ck.cross===0},   // 4. Graha Maitri is below 3, and check 8 is a no
  {is:(v,i)=>v.pt.maitri>3&&v.ck.cross===1},   // 5. Graha Maitri is 4 or 5, and check 8 is a yes
 ],
 "disagree": [
  {is:(v,i)=>v.v[0]&&!v.v[1]},   // 1. The stars say yes, and the charts say no
  {is:(v,i)=>!v.v[0]&&v.v[1]},   // 2. The stars say no, and the charts say yes
  {is:(v,i)=>v.v[0]&&v.v[1]&&!v.v[2]},   // 3. The stars and the charts say yes, and time says no
  {is:(v,i)=>!v.v[0]&&!v.v[1]&&v.v[2]},   // 4. The stars and the charts say no, and time says yes
  {is:(v,i)=>v.fr&&v.sd.every(s=>s.check<1)},   // 5. The minds agree in Graha Maitri, and the marriage sides are weak
  {is:(v,i)=>v.pt.maitri<3&&v.sd.every(s=>s.check===1)},   // 6. The marriage sides are strong, and Graha Maitri is below 3
  {is:(v,i)=>(v.ck.mangal<1||v.ck.big<1||v.ck.rajju<1)&&Object.values(v.ck).filter(q=>q===1).length>6},   // 7. One dosha stays, and seven or more of the ten checks are a yes
 ],
 "agreements": [
  {is:(v,i)=>v.pt.gana<2&&(v.ck.mangal<1||[0,1].some(q=>v.h(q,"Mars")===7))},   // 1. Gana is weak, and Mars is in house 7 or the dosha stays
  {is:(v,i)=>v.pt.bhakoot===0&&!v.fr&&(v.lst(0,2)==="weak"||v.lst(1,2)==="weak")},   // 2. Bhakoot is weak, and the lord of house 2 is Weak in one chart
  {is:(v,i)=>v.pt.nadi===0&&!v.nc&&v.lst(0,12)==="weak"&&v.lst(1,12)==="weak"},   // 3. Nadi is weak, and the lord of house 12 is Weak in both charts
  {is:(v,i)=>v.pt.maitri<3&&[0,1].some(q=>v.h(q,"Mercury")===12||v.st(q,"Mercury")==="weak")},   // 4. Graha Maitri is weak, and Mercury is in house 12 or Weak in one chart
  {is:(v,i)=>v.pt.yoni<2&&v.vs.includes("weak")},   // 5. Yoni is weak, and Venus is Weak in one chart
  {is:(v,i)=>[0,1].some(q=>v.mp(q)<4&&v.hard(q,"Mars"))},   // 6. A Moon point is 3 or lower, and the partner's Mars falls in a hard place
  {is:(v,i)=>v.ck.d9===0&&v.both>0},   // 7. The D9 distance is weak, and a shared weak year is near
 ],};
// the numbers of the lines, as %reading wants them: the kit counts the named lists in the order of the book, which is the order of T
function rows(v,lists,side){const at={},all=[],who=side?[side==="b"?1:0]:[0,1],any=f=>who.some(i=>f(v,i));let n=0;
 lists.forEach(l=>{if(!T[l])throw Error("pairs.js has no tests for list "+l);});
 for(const l of Object.keys(T).filter(q=>lists.includes(q))){T[l].forEach((t,q)=>{all.push({t,id:l+"."+(q+1),l,n:++n,on:any(t.is)});});}
 const gone=new Set(all.filter(a=>a.on&&a.t.instead).flatMap(a=>a.t.instead.split(",")));
 const hit=all.filter(a=>a.on&&!gone.has(a.id)&&!(gone.has(a.l)));
 const no=k=>hit.filter(a=>a.t[k]&&any((w,i)=>a.t.is(w,i)&&a.t[k](w,i))).map(a=>a.n);
 return {all:all.filter(a=>a.on).map(a=>a.n),rows:hit.map(a=>a.n),off:no("off"),down:no("down").filter(q=>!no("off").includes(q)),up:no("up")};}
const line=(couple,lists,side,r)=>`%reading couple=${couple}${side?" side="+side:""} list=${lists.join(",")} rows=${r.rows.join(",")}${["up","down","off"].map(k=>r[k].length?` ${k}=${r[k].join(",")}`:"").join("")}`;
module.exports={facts,rows};
if(require.main===module){const [dir,mode]=process.argv.slice(2),V=facts(__dirname);let bad=0,num=0;
 for(const f of fs.readdirSync(dir).filter(x=>/^\d+\.txt$/.test(x))){const p=path.join(dir,f),src=fs.readFileSync(p,"utf8");
  // the lists of the book must have as many lines as their tests
  let cur=null;const cnt={};src.split("\n").forEach(l=>{const m=l.match(/^%list ([\w-]+)/);if(m)cnt[cur=m[1]]=0;else if(/^!(if|combo) /.test(l))cnt[cur]++;});
  for(const l in cnt)if(T[l]&&T[l].length!==cnt[l])throw Error(`${f}: list ${l} has ${cnt[l]} lines and ${T[l].length} tests`);
  const out=src.replace(/^%reading couple=(\w+)(?: side=(\w))? list=(\S+).*$/gm,(old,c,side,ls)=>{num++;const r=rows(V[c],ls.split(","),side);if(!r.rows.length)throw Error(`${f}: nothing is present: ${old}`);const now=line(c,ls.split(","),side,r);if(now!==old)bad++;return now;});
  if(mode!=="check"&&out!==src)fs.writeFileSync(p,out);}
 console.log(`${num} readings of couples, ${bad} ${mode==="check"?"not up to date":"written"}`);if(mode==="check"&&bad)process.exit(1);}
