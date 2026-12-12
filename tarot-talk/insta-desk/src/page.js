export const PAGE = String.raw`<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TT Insta Desk</title>
<script src="https://accounts.google.com/gsi/client" async defer></script>
<style>
:root{--bg:#0f0b1a;--card:#1a1428;--line:#2e2546;--text:#f1ecff;--mute:#a99cc8;--acc:#d9a441;--ok:#4cc38a;--bad:#e5484d}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text)}
header{display:flex;align-items:center;justify-content:space-between;padding:14px 18px;border-bottom:1px solid var(--line)}
h1{font-size:18px;margin:0;color:var(--acc)}nav{display:flex;gap:6px;padding:10px 18px;flex-wrap:wrap}
nav button,.btn{background:var(--card);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:8px 14px;cursor:pointer;font-size:14px}
nav button.on{background:var(--acc);color:#1a1200;border-color:var(--acc)}.btn.pri{background:var(--acc);color:#1a1200;border-color:var(--acc)}
.btn.red{border-color:var(--bad);color:var(--bad)}main{padding:8px 18px 60px;max-width:1100px;margin:auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin:10px 0}
label{display:block;font-size:13px;color:var(--mute);margin:10px 0 4px}input,textarea,select{width:100%;background:#120d1f;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:9px;font-size:14px;font-family:inherit}
textarea{min-height:90px}.row{display:flex;gap:10px;flex-wrap:wrap}.row>*{flex:1;min-width:200px}
.posts{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:8px}
.post{border:2px solid transparent;border-radius:10px;overflow:hidden;cursor:pointer;background:#120d1f;font-size:11px}
.post.sel{border-color:var(--acc)}.post img{width:100%;aspect-ratio:9/12;object-fit:cover;display:block}.post div{padding:5px;color:var(--mute);height:38px;overflow:hidden}
.tag{display:inline-block;font-size:11px;padding:2px 8px;border-radius:20px;background:#2a2040;color:var(--mute);margin-right:4px}
.on-tag{background:#173a2a;color:var(--ok)}.off-tag{background:#3a1717;color:var(--bad)}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:7px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--mute);font-weight:500}
.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}.kpi{background:#120d1f;border-radius:10px;padding:10px}.kpi b{display:block;font-size:22px}.kpi span{font-size:12px;color:var(--mute)}
.muted{color:var(--mute);font-size:13px}#login{display:flex;flex-direction:column;align-items:center;gap:16px;margin-top:15vh}.hide{display:none}
</style></head><body>
<div id="login"><h1 style="font-size:26px">TT Insta Desk</h1><div class="muted">Tarot Talk By Sakshi — sign in with Google</div>
<div id="g_id_onload" data-client_id="%%CLIENT_ID%%" data-callback="onGoogle" data-auto_prompt="false"></div>
<div class="g_id_signin" data-type="standard" data-size="large" data-theme="filled_black" data-text="signin_with"></div><div id="lerr" class="muted"></div></div>

<div id="app" class="hide">
<header><h1>TT Insta Desk</h1><div><span id="who" class="muted"></span> <button class="btn" onclick="logout()">Logout</button></div></header>
<nav><button data-t="rules" class="on">Auto Replies</button><button data-t="activity">Activity</button><button data-t="analytics">Analytics</button></nav>
<main>
<section id="t-rules">
 <div class="card"><div class="row" style="align-items:center"><div><b id="status"></b><div class="muted" id="lastrun"></div></div>
 <div style="flex:0"><button class="btn" id="pausebtn" onclick="togglePause()"></button></div><div style="flex:0"><button class="btn" onclick="runNow()">Run now</button></div></div></div>
 <div class="card"><h3 style="margin-top:0" id="ftitle">New auto-reply</h3>
  <input type="hidden" id="f_id">
  <label>Name (for you)</label><input id="f_name" placeholder="e.g. 2027 Mulank reel – REPORT keyword">
  <label>Which post?</label><select id="f_scope" onchange="scopeChange()"><option value="*">All recent posts</option><option value="pick">Pick one post…</option></select>
  <div id="postpick" class="hide"><div class="muted" style="margin:6px 0">Tap a post</div><div class="posts" id="posts"></div></div>
  <label>Trigger words (comma separated). Empty = reply to every comment</label><input id="f_kw" placeholder="report, pdf, yes, haan">
  <label>Public reply — write 3+ different versions, one per line. {name} = commenter</label>
  <textarea id="f_rep" placeholder="{name} aapko DM check karna hai ✨&#10;Thank you {name}! Details DM mein bhej diye 🙏&#10;{name} DM dekhiye, sab wahan hai"></textarea>
  <label>Private DM text (optional — sent once, only if DM permission is on)</label><textarea id="f_dm" style="min-height:60px"></textarea>
  <div class="row"><div><label>Priority (higher wins)</label><input id="f_pri" type="number" value="0"></div><div><label>Active</label><select id="f_act"><option value="1">On</option><option value="0">Off</option></select></div></div>
  <div style="margin-top:12px;display:flex;gap:8px"><button class="btn pri" onclick="saveRule()">Save</button><button class="btn" onclick="resetForm()">Clear</button></div>
  <div id="ferr" class="muted"></div>
 </div>
 <div class="card"><h3 style="margin-top:0">Your auto-replies</h3><div id="rules"></div></div>
</section>
<section id="t-activity" class="hide"><div class="card"><h3 style="margin-top:0">Replies sent</h3><div id="acts"></div></div><div class="card"><h3 style="margin-top:0">System log</h3><div id="logs" class="muted"></div></div></section>
<section id="t-analytics" class="hide"><div class="card"><div class="row" style="align-items:center"><h3 style="margin:0">Profile — last 28 days</h3><div style="flex:0"><button class="btn" onclick="loadAnalytics()">Refresh</button></div></div><div id="prof" class="muted">Loading…</div></div>
<div class="card"><h3 style="margin-top:0">Posts</h3><div id="minsights" class="muted">Loading…</div></div></section>
</main></div>
<script>
let POSTS=[],RULES=[],SEL=null,PAUSED=false;
const $=id=>document.getElementById(id);
const esc=s=>(s??'').toString().replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function api(p,o={}){const r=await fetch(p,{...o,headers:{'content-type':'application/json'},body:o.body?JSON.stringify(o.body):undefined});const d=await r.json();if(r.status===401){show(false);throw 0}if(d.error)throw new Error(d.error);return d}
async function onGoogle(resp){try{const r=await fetch('/api/login',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({credential:resp.credential})});const d=await r.json();if(d.error){$('lerr').textContent=d.error;return}boot()}catch(e){$('lerr').textContent=e}}
function show(a){$('login').classList.toggle('hide',a);$('app').classList.toggle('hide',!a)}
async function logout(){await fetch('/api/logout');show(false)}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('on',x===b));['rules','activity','analytics'].forEach(t=>$('t-'+t).classList.toggle('hide',t!==b.dataset.t));if(b.dataset.t==='activity')loadAct();if(b.dataset.t==='analytics')loadAnalytics()});
async function boot(){try{const m=await api('/api/me');show(true);$('who').textContent=m.email;PAUSED=m.paused;paint();loadRules();loadPosts();loadAct(true)}catch(e){show(false)}}
function paint(){$('status').innerHTML=PAUSED?'<span class="tag off-tag">Paused</span> Auto-replies are stopped':'<span class="tag on-tag">Running</span> Checks comments every 2 min';$('pausebtn').textContent=PAUSED?'Resume':'Pause all';$('pausebtn').className='btn'+(PAUSED?' pri':' red')}
async function togglePause(){await api('/api/pause',{method:'POST',body:{paused:!PAUSED}});PAUSED=!PAUSED;paint()}
async function runNow(){$('lastrun').textContent='Running…';try{const r=await api('/api/run',{method:'POST'});$('lastrun').textContent='Done: checked '+r.checked+', replied '+r.replied+(r.errors?', errors '+r.errors:'')+(r.busy?' (already running)':'')}catch(e){$('lastrun').textContent=e.message}}
async function loadPosts(){try{POSTS=await api('/api/posts');drawPosts()}catch(e){$('posts').textContent=e.message}}
function thumb(p){return p.thumbnail_url||p.media_url||''}
function drawPosts(){$('posts').innerHTML=POSTS.map(p=>'<div class="post'+(SEL===p.id?' sel':'')+'" onclick="pick(\''+p.id+'\')"><img loading="lazy" src="'+esc(thumb(p))+'"><div>'+esc((p.caption||'').slice(0,60))+'</div></div>').join('')}
function pick(id){SEL=id;drawPosts()}
function scopeChange(){$('postpick').classList.toggle('hide',$('f_scope').value!=='pick')}
async function loadRules(){RULES=await api('/api/rules');$('rules').innerHTML=RULES.length?'<table><tr><th>Name</th><th>Post</th><th>Words</th><th>Replies</th><th></th></tr>'+RULES.map(r=>'<tr><td>'+esc(r.name)+'<br><span class="tag '+(r.active?'on-tag':'off-tag')+'">'+(r.active?'On':'Off')+'</span>'+(r.dm_text?'<span class="tag">+DM</span>':'')+'</td><td>'+(r.media_id==='*'?'All recent':esc(r.media_label||r.media_id))+'</td><td>'+esc(r.keywords||'any')+'</td><td>'+r.replies.split('\n').filter(Boolean).length+' versions</td><td style="white-space:nowrap"><button class="btn" onclick="editRule('+r.id+')">Edit</button> <button class="btn red" onclick="delRule('+r.id+')">Delete</button></td></tr>').join('')+'</table>':'<div class="muted">No auto-replies yet.</div>'}
function editRule(id){const r=RULES.find(x=>x.id===id);$('f_id').value=r.id;$('f_name').value=r.name;$('f_kw').value=r.keywords;$('f_rep').value=r.replies;$('f_dm').value=r.dm_text||'';$('f_pri').value=r.priority;$('f_act').value=r.active?'1':'0';if(r.media_id==='*'){$('f_scope').value='*';SEL=null}else{$('f_scope').value='pick';SEL=r.media_id}scopeChange();drawPosts();$('ftitle').textContent='Edit auto-reply';scrollTo(0,0)}
function resetForm(){['f_id','f_name','f_kw','f_rep','f_dm'].forEach(i=>$(i).value='');$('f_pri').value=0;$('f_act').value='1';$('f_scope').value='*';SEL=null;scopeChange();drawPosts();$('ftitle').textContent='New auto-reply';$('ferr').textContent=''}
async function saveRule(){const pickMode=$('f_scope').value==='pick';if(pickMode&&!SEL){$('ferr').textContent='Tap a post first';return}const lines=$('f_rep').value.split('\n').filter(s=>s.trim());if(lines.length<3){$('ferr').textContent='Write at least 3 different reply versions (safer for Instagram)';return}const p=POSTS.find(x=>x.id===SEL);try{await api('/api/rules',{method:'POST',body:{id:$('f_id').value||undefined,name:$('f_name').value,media_id:pickMode?SEL:'*',media_label:p?(p.caption||'').slice(0,50):null,keywords:$('f_kw').value,replies:$('f_rep').value,dm_text:$('f_dm').value,priority:$('f_pri').value,active:$('f_act').value==='1'}});resetForm();loadRules()}catch(e){$('ferr').textContent=e.message}}
async function delRule(id){if(!confirm('Delete this auto-reply?'))return;await api('/api/rules/'+id,{method:'DELETE'});loadRules()}
const ist=t=>new Date(Number(t)).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
async function loadAct(quiet){const d=await api('/api/activity');$('lastrun').textContent=d.last_run?'Last check: '+ist(d.last_run)+' IST':'Not run yet';if(quiet)return;$('acts').innerHTML=d.replies.length?'<table><tr><th>Time (IST)</th><th>Comment</th><th>Reply</th><th>Status</th></tr>'+d.replies.map(r=>'<tr><td>'+ist(r.at)+'</td><td><b>@'+esc(r.username)+'</b> '+esc(r.comment_text)+'</td><td>'+esc(r.reply_text)+'</td><td>'+esc(r.status)+(r.dm_status?'<br><span class="muted">DM: '+esc(r.dm_status)+'</span>':'')+'</td></tr>').join('')+'</table>':'<div class="muted">No replies yet.</div>';$('logs').innerHTML=d.log.map(l=>ist(l.at)+' — '+esc(l.msg)).join('<br>')}
const fmt=n=>n==null?'–':Number(n).toLocaleString('en-IN');
async function loadAnalytics(){$('prof').textContent='Loading…';try{const d=await api('/api/insights');const p=d.profile;const t=d.totals;const v=k=>t[k]?.value;$('prof').innerHTML='<div style="margin:8px 0"><b>@'+esc(p.username)+'</b> · '+esc(p.account_type)+'</div><div class="kpis">'+[['Followers',p.followers_count],['Posts',p.media_count],['Views',v('views')],['Reach',v('reach')],['Accounts engaged',v('accounts_engaged')],['Interactions',v('total_interactions')],['Likes',v('likes')],['Comments',v('comments')],['Shares',v('shares')],['Saves',v('saves')],['Link taps',v('profile_links_taps')]].map(([a,b])=>'<div class="kpi"><b>'+fmt(b)+'</b><span>'+a+'</span></div>').join('')+'</div>'+(['city','age','gender'].map(k=>(d.demographics[k]||[]).length?'<div style="margin-top:12px"><b>Followers by '+k+'</b><br>'+d.demographics[k].sort((a,b)=>b.value-a.value).slice(0,8).map(x=>'<span class="tag">'+esc(x.dimension_values.join(' '))+': '+fmt(x.value)+'</span>').join('')+'</div>':'').join(''))}catch(e){$('prof').textContent=e.message}
$('minsights').textContent='Loading…';try{const m=await api('/api/media-insights');$('minsights').innerHTML='<table><tr><th>Date</th><th>Post</th><th>Views</th><th>Reach</th><th>Likes</th><th>Comm.</th><th>Shares</th><th>Saves</th></tr>'+m.map(r=>{const i=r.insights||{};return '<tr><td>'+new Date(r.timestamp).toLocaleDateString('en-IN',{day:'2-digit',month:'short'})+'</td><td><a style="color:var(--acc)" target="_blank" href="'+esc(r.permalink)+'">'+esc(r.caption.slice(0,50)||'(no caption)')+'</a></td><td>'+fmt(i.views)+'</td><td>'+fmt(i.reach)+'</td><td>'+fmt(i.likes)+'</td><td>'+fmt(i.comments)+'</td><td>'+fmt(i.shares)+'</td><td>'+fmt(i.saved)+'</td></tr>'}).join('')+'</table>'}catch(e){$('minsights').textContent=e.message}}
boot();
</script></body></html>`;
