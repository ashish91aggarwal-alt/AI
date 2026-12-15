// node build.js [--still=t]  (needs `npm install` in tarot-talk/cartoon-puppet)
const path=require('path'),fs=require('fs'),cp=require('child_process');
const CPD=path.join(__dirname,'../../cartoon-puppet');
const E=require(CPD+'/engine'),V=require(CPD+'/char_vishnu'),CV=require(CPD+'/cast_vishnu'),L=require(CPD+'/loc');
const {Resvg}=require(CPD+'/node_modules/@resvg/resvg-js');
const DUR=7.5,FPS=30,cl=(x)=>Math.max(0,Math.min(1,x));
const NAMES=[['Narayan',-0.2,235,500],['Hari',0.5,255,385],['Keshav',1.0,540,300],['Madhav',1.5,815,385],['Govind',2.0,825,500]];
const txt=(s,x,y,sz,o,w=500)=>o<=0?'':`<text x="${x}" y="${y}" font-family="Poppins" font-weight="${w}" font-size="${sz}" text-anchor="middle" fill="#1A1A1A" opacity="${o.toFixed(3)}">${s}</text>`;
function cloud(){const c=[[300,1440,120],[420,1400,130],[560,1390,140],[690,1405,130],[800,1445,115],[660,1500,130],[430,1500,130],[550,1520,135]];
 const d=c.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}"/>`).join('');
 const i=c.map(([x,y,r])=>`<circle cx="${x}" cy="${y-9}" r="${r-13}"/>`).join('');
 return `<g fill="#2a1d1a" stroke="#2a1d1a" stroke-width="9">${d}</g><g fill="#c9d6e4">${d}</g><g fill="#ffffff">${i}</g>`;}
function svg(t){
 const sway=4*Math.sin(t*2*Math.PI/1.5), br=Math.sin(t*2);
 let lid=0.12;for(const b of[1.4,4.3,6.2]){const d=t-b;if(d>0&&d<0.2)lid=0.12+0.88*Math.sin(Math.PI*d/0.2);}
 const p={...CV.base,mouthShape:process.env.MOUTH||'cat',browSoft:0.6,lid,tilt:sway,head:[540+sway*1.6,690-br*3],breath:br,eyeMode:'happy',earSwing:-sway*1.6,t};
 const out=1-cl((t-2.6)/0.3);
 const names=NAMES.map(([s,t0,x,y])=>txt(s,x,y,66,cl((t-t0)/0.2)*out)).join('');
 return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><radialGradient id="halo"><stop offset="0" stop-color="#fff4c4"/><stop offset="0.6" stop-color="#ffe07a" stop-opacity="0.6"/><stop offset="1" stop-color="#ffe07a" stop-opacity="0"/></radialGradient></defs>
 <rect width="1080" height="1920" fill="#F2E5D4"/><rect y="1500" width="1080" height="420" fill="#EFE8DC"/><path d="M0 1500H1080" stroke="#2a1d1a" stroke-width="4"/><path d="M0 1690H1080M250 1500L90 1920M830 1500L990 1920M540 1500V1920" stroke="#d8ccba" stroke-width="4"/>
 <g transform="translate(540 1190) scale(1.0) translate(-540 -1000)"><g transform="translate(0 ${(br*4).toFixed(2)})">${cloud()}${V.drawSeated(p)}</g></g>
 ${L.diya(130,1760,t,1,1.5)}${L.diya(950,1760,t,4,1.5)}${names}${txt('Vishnu ji',540,375,84,cl((t-3)/0.12),700)}</svg>`;}
const FD='/usr/share/fonts/truetype/google-fonts/';
const opt={font:{fontFiles:[FD+'Poppins-Medium.ttf',FD+'Poppins-Bold.ttf'],loadSystemFonts:false,defaultFontFamily:'Poppins'}};
const png=t=>new Resvg(svg(t),opt).render();
const s=process.argv.find(a=>a.startsWith('--still='));
if(s){s.slice(8).split(',').forEach(x=>fs.writeFileSync(`${process.env.OUT}/v_${x}.png`,png(+x).asPng()));process.exit();}
const ff=cp.spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',process.env.OUT+'/v_silent.mp4'],{stdio:['pipe','inherit','inherit']});
(async()=>{for(let f=0;f<DUR*FPS;f++)if(!ff.stdin.write(png(f/FPS).pixels))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();})();
