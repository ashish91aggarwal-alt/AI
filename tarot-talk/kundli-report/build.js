// Builds one engine file from src/ (same file runs in the browser and in Node)
const fs=require('fs');
// planet persona (character, metaphors, fault-specific remedies) from the astro engine, embedded so the page and skill agree
const PERSONA_SRC=['../astro-engine/rules/planet_persona.json','persona/planet_persona.json'].find(f=>fs.existsSync(f));
const persona=PERSONA_SRC?fs.readFileSync(PERSONA_SRC,'utf8'):'{}';
fs.mkdirSync('persona',{recursive:true}); if(PERSONA_SRC) fs.writeFileSync('persona/planet_persona.json',persona);
const parts=['const PERSONA = '+persona.trim()+';'].concat(['data.js','astro.js','faults.js','report.js','render.js'].filter(f=>fs.existsSync('src/'+f)).map(f=>fs.readFileSync('src/'+f,'utf8')));
const out=`/* Tarot Talk By Sakshi - Kundli report engine. One engine for the web page and the skill. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./astronomy.js'));else root.KundliEngine=factory(root.Astronomy);})(typeof self!=='undefined'?self:this,function(A){
"use strict";
${parts.join('\n')}
return {VERSION,SCOPES,DEPTH_INFO,depthOf,computeChart,buildReport:typeof buildReport==='function'?buildReport:null,renderHTML:typeof renderHTML==='function'?renderHTML:null,renderText:typeof renderText==='function'?renderText:null,REPORT_CSS,renderDocument,FONT_LINK,findCity:typeof findCity==='function'?findCity:null,
 _t:{sidLon,ascendant,vimshottari,subPeriods,localToUTC,tzOffsetMin,nakOf,saturnWindows,skyEvents,moonPhases,eclipses,nameNumber,reduce9,fmtDate}};
});
`;
fs.mkdirSync('dist',{recursive:true});fs.writeFileSync('dist/kundli_engine.js',out);fs.copyFileSync('node_modules/astronomy-engine/astronomy.js','dist/astronomy.js');console.log('built',out.length);
