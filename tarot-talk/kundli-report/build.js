// Builds one engine file from src/ plus the remedy rulebook (same file runs in the browser and in Node).
// No remedy text lives in src/: it comes from ../astro-engine/rules/remedy_rulebook.json, rebuilt here from its
// Python sources every time, and the build fails if the rulebook does not match those sources.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),{execFileSync}=require('child_process');
const RULES=path.join(__dirname,'../astro-engine/rules');
try{execFileSync('python3',[path.join(RULES,'remedy_rulebook.py')],{stdio:['ignore','ignore','pipe']});}
catch(e){console.error('could not rebuild the remedy rulebook: '+(e.stderr||e.message));process.exit(1);}
const book=JSON.parse(fs.readFileSync(path.join(RULES,'remedy_rulebook.json'),'utf8'));
const h=crypto.createHash('sha256');book._meta.sources.forEach(f=>h.update(fs.readFileSync(path.join(RULES,f))));
if(h.digest('hex').slice(0,16)!==book._meta.source_hash){console.error('remedy rulebook is stale against its sources');process.exit(1);}
for(const p of Object.keys(book.planets)) delete book.planets[p].catalog;   // the catalog stays in Python (Python engine reads it)
// Batch D3: every report carries the engine version and the commit it was built from (+local = uncommitted changes)
const EV=(fs.readFileSync(path.join(__dirname,'../astro-engine/engine/plan_safety.py'),'utf8').match(/ENGINE_VERSION = "([^"]+)"/)||[])[1]||'?';
let GIT='unknown';try{GIT=execFileSync('git',['-C',__dirname,'rev-parse','--short','HEAD']).toString().trim();if(execFileSync('git',['-C',__dirname,'status','--porcelain','--','..']).toString().trim())GIT+='+local';}catch(e){}
const BP=JSON.parse(fs.readFileSync(path.join(RULES,'birth_panchang.json'),'utf8'));   // Mansagari janma phala (owner 14 Dec 2026)
const parts=['const RULEBOOK = '+JSON.stringify(book)+';','const BIRTH_PANCHANG = '+JSON.stringify(BP)+';','const BUILD_INFO = '+JSON.stringify({engine:EV,git:GIT})+';'].concat(['data.js','daylife.js','astro.js','faults.js','report.js','render.js','guide.js','numero.js','fullread.js','mechanism.js','phal_lib.js','phal.js','client.js'].map(f=>fs.readFileSync(path.join(__dirname,'src',f),'utf8')));
const out=`/* Tarot Talk By Sakshi - Kundli report engine (rulebook ${book._meta.source_hash}). One engine for the web page and the skill. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./astronomy.js'));else root.KundliEngine=factory(root.Astronomy);})(typeof self!=='undefined'?self:this,function(A){
"use strict";
${parts.join('\n')}
return {VERSION,RULEBOOK_HASH:RULEBOOK._meta.source_hash,SCOPES,DEPTH_INFO,depthOf,computeChart,buildReport:typeof buildReport==='function'?buildReport:null,buildClientReport:typeof buildClientReport==='function'?buildClientReport:null,renderHTML:typeof renderHTML==='function'?renderHTML:null,renderText:typeof renderText==='function'?renderText:null,REPORT_CSS,renderDocument,FONT_LINK,findCity:typeof findCity==='function'?findCity:null,
 _t:{sidLon,ascendant,vimshottari,subPeriods,localToUTC,tzOffsetMin,nakOf,saturnWindows,skyEvents,moonPhases,eclipses,nameNumber,reduce9,fmtDate,loShu,personalYear,personalMonth,cleanPhone,cleanPlate,chaldean,numRel,spellings,red9,NUM_REL,numbersChapter}};
});
`;
fs.mkdirSync(path.join(__dirname,'dist'),{recursive:true});fs.writeFileSync(path.join(__dirname,'dist/kundli_engine.js'),out);
fs.copyFileSync(path.join(__dirname,'node_modules/astronomy-engine/astronomy.js'),path.join(__dirname,'dist/astronomy.js'));
console.log('built',out.length,'rulebook',book._meta.source_hash);
