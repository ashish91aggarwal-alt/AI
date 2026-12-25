#!/usr/bin/env python3
"""Turn one plan file (edl.json) into a finished cut. The plan is the edit; change the plan, not the video.
  edit.py check  JOB/edl.json                 -> reads the plan against the rules (free, instant)
  edit.py render JOB/edl.json out.mp4 [--draft] [--range 4 12]
Schema: references/edl-schema.md. All timeline times are OUTPUT seconds; in/out and words are SOURCE seconds."""
import json, os, re, subprocess, sys, tempfile, shutil, hashlib
import numpy as np
SR=48000
ZONES={'organic':(270,400,60,150),'ads':(270,672,65,227),'none':(0,0,0,0)}   # top,bottom,left,right px on 1080x1920
def sh(c,cwd=None):
    r=subprocess.run(c,capture_output=True,text=True,errors='replace',cwd=cwd)
    if r.returncode: sys.exit('FAIL ffmpeg: '+' '.join(map(str,c))[:300]+'\n'+r.stderr[-1500:])
    return r
def load(p):
    E=json.load(open(p)); E['_dir']=os.path.dirname(os.path.abspath(p)); E.setdefault('size',[1080,1920]); E.setdefault('fps',30); E.setdefault('zone','organic' if E['size'][1]>E['size'][0] else 'none'); return E
def path(E,s):
    s=E.get('sources',{}).get(s,s); return s if os.path.isabs(s) else os.path.join(E['_dir'],s)
def info(p):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout or '{}')
    if not j.get('streams'): sys.exit(f'FAIL cannot read {p}')
    v=next((s for s in j['streams'] if s['codec_type']=='video'),{}); return {'dur':float(j['format'].get('duration',0) or 0),'audio':any(s['codec_type']=='audio' for s in j['streams']),'transfer':v.get('color_transfer'),'still':v.get('codec_name') in('png','mjpeg','webp','bmp') and float(j['format'].get('duration',0) or 0)<.2}
def timeline(E):
    """exact frame-true placement; a transition overlaps two shots, so it shortens the total"""
    f=E['fps']; n=0; out=[]
    for i,s in enumerate(E['segments']):
        L=round((s['out']-s['in'])/s.get('speed',1)*f); tr=s.get('transition') or {}; ov=round(tr.get('dur',0)*f) if i else 0; a=n-ov; out.append({'i':i,'a':a,'n':L,'ov':ov,'t0':a/f,'t1':(a+L)/f,'type':tr.get('type')}); n=a+L
    return out,n
def role(E,s):
    """how a kept sound is levelled. Without a words file nothing is assumed to be speech"""
    c=E.get('captions'); return s.get('level') or (('voice' if s['src'] in c.get('words',{}) else 'ambience') if isinstance(c,dict) else 'none')
def voices(E): v=E.get('voice'); return v if isinstance(v,list) else [v] if v else []
def spoken(E,TL,key,ws):
    """every place a source word is heard in the output, including J/L audio, repeats and narration"""
    out=[]; hit=False
    for s,k in zip(E['segments'],TL):
        if s['src']!=key or s.get('audio','keep')!='keep': continue
        hit=True; sp=s.get('speed',1); a,b=s['in']-s.get('lead',0)*sp,s['out']+s.get('trail',0)*sp
        for i,w in enumerate(ws):
            m=(w['s']+w['e'])/2
            if a<=m<b:
                h=min((w['e']-w['s'])/2,.6)/sp; t=k['t0']+(m-s['in'])/sp; out.append({'w':w['w'],'s':max(0,t-h),'e':t+h,'id':(key,i),'g':('s',k['i']),'lim':k['t1']+s.get('trail',0)})
    for j,v in enumerate(voices(E)):
        if key not in(v.get('id'),v['file'],'voice'): continue
        hit=True; a=v.get('in',0); b=a+v.get('dur',1e9)
        for i,w in enumerate(ws):
            if a<=(w['s']+w['e'])/2<b: out.append({'w':w['w'],'s':v.get('t',0)+w['s']-a,'e':v.get('t',0)+w['e']-a,'id':(key,i),'g':('v',j),'lim':1e9})
    return out,hit
def captions(E,TL):
    c=E.get('captions')
    if not c: return []
    if isinstance(c,list): return [dict(x) for x in c]
    W=[]
    for key,f in c['words'].items(): W+=spoken(E,TL,key,json.load(open(path(E,f))))[0]
    W.sort(key=lambda w:w['s']); U=[]
    for w in W:                                   # the same word carried by two neighbouring shots is heard once
        if not any(q['id']==w['id'] and abs(q['s']-w['s'])<.15 for q in U[-6:]): U.append(w)
    mc,ml=c.get('max_chars',22),c.get('max_gap',.45); G=[];cur=[]
    for w in U:
        if cur and (len(' '.join(x['w'] for x in cur+[w]))>mc or w['s']-cur[-1]['e']>ml or re.search(r'[.!?।]$',cur[-1]['w']) or w['g']!=cur[-1]['g']): G.append(cur);cur=[]
        cur.append(w)
    if cur: G.append(cur)
    out=[{'text':' '.join(w['w'] for w in g),'t0':g[0]['s'],'t1':g[-1]['e'],'words':g,'lim':g[-1]['lim']} for g in G]; end=timeline(E)[1]/E['fps']
    out=[x for x in out if x['t0']<end-.05]
    for i,x in enumerate(out):
        nx=out[i+1]['t0'] if i+1<len(out) else end; x['t1']=max(x['t0']+.2,min(max(x['t1']+.12,x['t0']+.5),nx,end,max(x['lim']+.1,x['t1']))); 
    return out
# ------------------------------------------------------------------ fonts: "size" means true font pixels
_F={}
def font(E,name):
    if name in _F: return _F[name]
    from fontTools.ttLib import TTFont
    best=None
    if E.get('fonts') and os.path.isdir(path(E,E['fonts'])):
        for f in sorted(os.listdir(path(E,E['fonts']))):
            if f.lower().endswith(('.ttf','.otf')):
                p=os.path.join(path(E,E['fonts']),f); T=TTFont(p,lazy=True); n={T['name'].getDebugName(i) for i in(1,4,16)}; fam=T['name'].getDebugName(16) or T['name'].getDebugName(1)
                if name in n:
                    w=T['OS/2'].usWeightClass; sc=abs(w-700)+(300 if T['post'].italicAngle else 0)
                    if best is None or sc<best[0]: best=(sc,p,True)
    if not best:
        q=subprocess.run(['fc-match','-f','%{file}|%{family}|%{fullname}',name+':bold'],capture_output=True,text=True).stdout.split('|'); 
        if len(q)<3: return _F.setdefault(name,(None,1.2,False))
        best=(0,q[0],name.lower() in (q[1]+','+q[2]).lower())
    try: T=TTFont(best[1],fontNumber=0,lazy=True); o=T['OS/2']; k=(o.usWinAscent+o.usWinDescent)/T['head'].unitsPerEm
    except Exception: k=1.2
    return _F.setdefault(name,(best[1],k,best[2]))
def fit(E,text,name,size,avail):
    """widest line and wrapped lines, measured with the real font"""
    from PIL import ImageFont
    p,k,_=font(E,name)
    if not p: return 0,1,0
    F=ImageFont.truetype(p,int(size)); L=[]; wide=0
    for ln in text.split('\n'):
        cur=''
        for w in ln.split(' '):
            t=(cur+' '+w).strip()
            if cur and F.getlength(t)>avail: L.append(cur); cur=w
            else: cur=t
        L.append(cur)
    return max(F.getlength(l) for l in L),len(L),len(L)*size*k
def cstyle(E): W,H=E['size']; return dict({'font':'Poppins','size':round(min(W,H)*.054),'color':'#FFFFFF','accent':'#FFD400','outline':round(min(W,H)*.0045),'y':round(H*(.70 if H>W else .88)),'mode':'word'},**(E.get('caption_style') or {}))
def quiet(E,src,cache={}):
    """20 ms map of where a source is silent"""
    p=path(E,src)
    if p not in cache:
        x=pcm(p).mean(1); h=SR//50; n=len(x)//h
        if n<5: cache[p]=None
        else: lv=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-7); cache[p]=lv<max(-50,min(np.percentile(lv,90)-24,-26))
    return cache[p]
KEYS={'top':'size fps zone lufs sources segments broll text captions caption_style music sfx voice lut look fonts fade_out crf max_static max_cps note','segment':'src in out speed zoom ease focus fit grade audio gain lead trail transition note why af level','broll':'src in t0 t1 speed zoom ease focus fit grade why note','text':'text t0 t1 y x size color box font anim note why','music':'file in t gain duck until fade_in end tail note why','sfx':'file t in dur gain hit why note','voice':'id file in dur t gain af note why'}
NEED={'segment':'src in out','broll':'src t0 t1','text':'text t0 t1','music':'file','sfx':'file t','voice':'file'}
def shape(E):
    """wrong or missing fields, found before anything else runs"""
    F=[]; X=[('plan',E,'top')]+[(f'segment {i+1}',x,'segment') for i,x in enumerate(E.get('segments',[]))]
    for k in('broll','text','sfx'): X+=[(f'{k} {i+1}',x,k) for i,x in enumerate(E.get(k,[]))]
    X+=[('music',E['music'],'music')] if E.get('music') else []; X+=[(f'voice {i+1}',x,'voice') for i,x in enumerate(voices(E))]
    if not E.get('segments'): F.append('the plan has no segments')
    xf=set(re.findall(r'^\s{5}(\w+)\s+-?\d+\s',subprocess.run(['ffmpeg','-hide_banner','-h','filter=xfade'],capture_output=True,text=True).stdout,re.M))
    for n,x,k in X:
        if not isinstance(x,dict): F.append(f'{n}: must be an object'); continue
        F+=[f'{n}: unknown field "{q}"' for q in x if q not in KEYS[k].split() and not q.startswith('_')]; F+=[f'{n}: missing "{q}"' for q in NEED.get(k,'').split() if q not in x]
        F+=[f'{n}: "{q}" must be a number' for q in('in','out','t0','t1','t','speed','gain','lead','trail','tail','until','duck','size','y') if k!='top' and q in x and not isinstance(x[q],(int,float))]
        if isinstance(x.get('in'),(int,float)) and x['in']<0: F.append(f'{n}: "in" cannot be negative'+(f'; use "in":0 and start "t" {-x["in"]:.3f}s later' if k=='voice' else ''))
        z=x.get('zoom',1); z=z if isinstance(z,list) else [z]
        if not all(isinstance(q,(int,float)) for q in z) or len(z) not in(1,2): F.append(f'{n}: zoom is a number or [from,to]'); continue
        if k in('segment','broll'):
            z=x.get('zoom',1); z=z if isinstance(z,list) else [z]
            if min(z)<1: F.append(f'{n}: zoom below 1 has no picture to show; use 1 or more, or "fit":"contain"/"blur"')
            if x.get('speed',1)<=0: F.append(f'{n}: speed must be above 0')
            if x.get('fit','cover') not in('cover','blur','contain'): F.append(f'{n}: fit is cover, blur or contain')
        t=x.get('transition') if k=='segment' else None
        if t is not None:
            if not isinstance(t,dict) or 'dur' not in t: F.append(f'{n}: transition must be {{"type":"fade","dur":0.4}}')
            elif xf and t.get('type','fade') not in xf: F.append(f'{n}: unknown transition "{t.get("type")}"')
        if k=='segment' and x.get('level','voice') not in('voice','ambience','none'): F.append(f'{n}: level is voice, ambience or none')
    if E['zone'] not in ZONES: F.append('zone is organic, ads or none')
    c=E.get('captions')
    if isinstance(c,dict):
        if 'words' not in c: F.append('captions: needs "words" or a list')
        else: F+=[f'captions: missing words file {f}' for f in c['words'].values() if not os.path.exists(path(E,f))]
    elif c: F+=[f'caption {i+1}: needs text, t0, t1' for i,x in enumerate(c) if not {'text','t0','t1'}<=set(x)]
    return F
# ------------------------------------------------------------------ plan check
def check(E,quiet_out=False):
    F=shape(E); W_=[]
    if F:
        if not quiet_out: [print('FAIL',x) for x in F]; print('RESULT FAIL')
        return F,W_
    TL,N=timeline(E); f=E['fps']; D=N/f; W,H=E['size']; top,bot,lef,rig=[v*(W/1080) for v in ZONES[E['zone']]]; vert=H>W
    for s,k in zip(E['segments'],TL):
        p=path(E,s['src'])
        if not os.path.exists(p): F.append(f"segment {k['i']+1}: missing file {p}"); continue
        I=info(p); sp=s.get('speed',1)
        if s['out']<=s['in']: F.append(f"segment {k['i']+1}: out is before in")
        if not I['still'] and s['out']>I['dur']+.05: F.append(f"segment {k['i']+1}: asks for {s['out']}s but the clip ends at {I['dur']:.2f}s")
        if s.get('audio','keep')=='keep' and I['audio'] and not .8<=sp<=1.25: W_.append(f"segment {k['i']+1}: speech at {sp}x sounds unnatural; stay within 0.8-1.25 or mute it")
        if k['ov']>=k['n'] or (k['ov'] and k['ov']>=TL[k['i']-1]['n']): F.append(f"segment {k['i']+1}: transition is longer than the shot")
        if k['i'] and k['ov'] and TL[k['i']-1]['ov']+k['ov']>TL[k['i']-1]['n']: F.append(f"segment {k['i']}: two transitions overlap inside one shot")
        z=s.get('zoom'); mz=max(z) if isinstance(z,list) else (z or 1)
        if mz>1.35: W_.append(f"segment {k['i']+1}: zoom {mz}x will look soft unless the source is larger than the output")
        if k['n']/f<.25: W_.append(f"segment {k['i']+1}: only {k['n']/f:.2f}s on screen; a viewer may not read it")
    for i,b in enumerate(E.get('broll',[]),1):
        p=path(E,b['src'])
        if not os.path.exists(p): F.append(f'broll {i}: missing file {p}'); continue
        I=info(p); end=b.get('in',0)+(b['t1']-b['t0'])*b.get('speed',1)
        if b['t1']<=b['t0']: F.append(f'broll {i}: t1 is before t0')
        if b['t1']>D+.05: W_.append(f'broll {i} runs past the end')
        if not I['still'] and end>I['dur']+.05: F.append(f"broll {i}: needs the clip up to {end:.2f}s but it ends at {I['dur']:.2f}s")
    for i,v in enumerate(voices(E),1):
        if not os.path.exists(path(E,v['file'])): F.append(f"voice {i}: missing file {v['file']}")
    if not F:
        for i,v in enumerate(voices(E),1):
            over=v.get('t',0)+min(info(path(E,v['file']))['dur']-v.get('in',0),v.get('dur',1e9))-D
            if over>.15: W_.append(f'voice {i} runs {over:.1f}s past the end of the picture and will be cut off')
        for i,s in enumerate(E['segments'],1):
            if s.get('audio','keep')=='keep' and 'level' not in s and role(E,s)!='voice' and info(path(E,s['src']))['audio']: W_.append(f'segment {i}: kept sound is treated as '+('background, about 12 dB under speech' if role(E,s)=='ambience' else 'natural sound, not levelled')+'; if someone speaks add "level":"voice", otherwise set "level" yourself or mute it')
    if isinstance(E.get('captions'),dict):
        for key,fw in E['captions']['words'].items():
            if not spoken(E,TL,key,[])[1]: F.append(f'captions: "{key}" is not a source with kept sound, nor a voice id')
        if not F and not captions(E,TL): F.append('captions were asked for but no word falls inside the cut')
    if F:
        if not quiet_out: [print('FAIL',x) for x in F]; [print('WARN',x) for x in W_]; print('RESULT FAIL')
        return F,W_
    st=cstyle(E); av=W-round(W*.07)-round(W*.12)
    for n in {st['font'] if E.get('captions') else None}|{x.get('font',st['font']) for x in E.get('text',[])}-{None}:
        if n and not font(E,n)[2]: W_.append(f'font "{n}" was not found; another font will be used')
    cap=captions(E,TL); T=[dict(x,kind='text') for x in E.get('text',[])]+[dict(x,kind='caption') for x in cap]
    cps_max=E.get('max_cps',20)
    for x in T:
        L=len(x['text'].replace('\n','')); d=x['t1']-x['t0']
        if d<=0: F.append(f"{x['kind']} \"{x['text'][:24]}\": ends before it starts"); continue
        if x['t1']>D+.1: W_.append(f"{x['kind']} \"{x['text'][:24]}\" runs past the end ({D:.2f}s)")
        if x['kind']=='text' and d<max(.8,L/15): W_.append(f"text \"{x['text'][:24]}\": {d:.1f}s is too short to read; give it {max(.8,L/15):.1f}s")
        if x['kind']=='caption' and L/d>cps_max and L>8: W_.append(f"caption at {x['t0']:.1f}s: {L/d:.0f} characters/second (limit {cps_max}); shorten or split it")
        sz=x.get('size',round(W*.075)) if x['kind']=='text' else st['size']; y=x.get('y',.3*H) if x['kind']=='text' else st['y']; X=x.get('x',W*.475 if vert else W/2) if x['kind']=='text' else (W*.475 if vert else W/2)
        wd,nl,ht=fit(E,x['text'],x.get('font',st['font']),sz,av); nm=f"{x['kind']} \"{x['text'][:24]}\""
        if vert and (y-ht/2<top-2 or y+ht/2>H-bot+2): W_.append(f"{nm} spans y {y-ht/2:.0f}-{y+ht/2:.0f}, under the app buttons or caption (safe {top:.0f}-{H-bot:.0f})")
        rr=rig if y+ht/2>H*.55 else lef; L0,R0=(lef,W-rr) if vert else (0,W)
        if X-wd/2<L0-2 or X+wd/2>R0+2: W_.append(f"{nm} spans x {X-wd/2:.0f}-{X+wd/2:.0f}, outside {L0:.0f}-{R0:.0f}; shorten it or make it smaller")
        if nl>x['text'].count('\n')+1 and x['kind']=='text': W_.append(f"{nm} wraps to {nl} lines; break it yourself or make it smaller")
        if vert and sz<44*W/1080: W_.append(f"{nm}: size {sz} is too small for a phone (min {44*W/1080:.0f})")
    busy=[(t/4,sum(x['t0']<=t/4<x['t1'] for x in T)) for t in range(int(D*4))]
    m=max([b for _,b in busy] or [0])
    if m>2: W_.append(f"{m} text items on screen at {next(t for t,b in busy if b==m):.1f}s; keep it to 2 including captions")
    # hook, dead zones, ending
    if vert and D<=180:
        first=[x['t0'] for x in E.get('text',[])]; 
        if not first or min(first)>1.: W_.append('no hook text in the first second (fine only if the first picture alone stops the scroll)')
        ev=sorted([k['t0'] for k in TL]+[x['t0'] for x in E.get('text',[])]+[b['t0'] for b in E.get('broll',[])]+[b['t1'] for b in E.get('broll',[])]+[D]); lim=E.get('max_static',4)
        for a,b in zip(ev,ev[1:]):
            s=next((E['segments'][k['i']] for k in TL if k['t0']<=a+.01<k['t1']),{})
            if b-a>lim and not isinstance(s.get('zoom'),list): W_.append(f"nothing changes from {a:.1f}s to {b:.1f}s; add a cut, punch-in, b-roll or label, or hold it on purpose (max_static)")
    mu=E.get('music')
    if mu:
        if not os.path.exists(path(E,mu['file'])): F.append('music file is missing')
        elif mu.get('end','fade') not in('fade','tail','phrase'): F.append('music must not stop abruptly: use end "fade", "tail" or "phrase"')
    if mu and os.path.exists(path(E,mu['file'])):
        have=mu.get('t',0)+info(path(E,mu['file']))['dur']-mu.get('in',0); want=mu.get('until',D)
        if have<want-.3: (W_ if 'until' in mu else F).append(f'music runs out at {have:.1f}s but is needed to {want:.1f}s; start earlier in the song or use a longer track'+('' if 'until' in mu else ', or set "until"'))
    for x in E.get('sfx',[]):
        if not os.path.exists(path(E,x['file'])): F.append(f"missing sound {x['file']}")
        if not x.get('why'): W_.append(f"sound at {x['t']}s has no reason (\"why\"); every effect needs a job")
    for a,b in zip(sorted(x['t'] for x in E.get('sfx',[])),sorted(x['t'] for x in E.get('sfx',[]))[1:]):
        if 0<b-a<.12: W_.append(f'two sounds stacked at {a:.2f}s')
    # speech edges, judged on the sound itself and on what is actually heard (lead and trail included)
    talk=E['captions'].get('words',{}) if isinstance(E.get('captions'),dict) else {}
    for s,k in zip(E['segments'],TL):
        if s.get('audio','keep')!='keep': continue
        sp=s.get('speed',1); le,tr=s.get('lead',0),s.get('trail',0)
        if s['src'] not in talk and max(le,tr)<.15: continue
        q=quiet(E,s['src'])
        if q is None: continue
        n=len(q); loud_=lambda a,b:(~q[max(0,int(a*50)):max(0,int(b*50))]).mean() if int(b*50)>max(0,int(a*50)) else 0
        if s['src'] in talk:
            for e,v in(('in',s['in']-le*sp),('out',s['out']+tr*sp)):
                i=int(v*50)
                if 2<i<n-2 and not q[max(0,i-2):i+3].any():
                    d=next((j for j in range(1,40) if (i-j>=0 and q[i-j]) or (i+j<n and q[i+j])),None); near=None if d is None else (i-d if i-d>=0 and q[i-d] else i+d)/50
                    W_.append(f"segment {k['i']+1}: its sound {'starts' if e=='in' else 'stops'} at {v:.2f} while someone is speaking"+(f'; nearest quiet spot {near:.2f}' if near is not None else ''))
        for nm,v,a,b_,o in(('lead',le,s['in']-le*sp,s['in'],k['i']-1),('trail',tr,s['out'],s['out']+tr*sp,k['i']+1)):
            if v<.15: continue
            if loud_(a,b_)<.15: W_.append(f"segment {k['i']+1}: the {nm} of {v}s is almost silent, so nobody will hear it; move the picture cut into the speech")
            elif 0<=o<len(TL) and E['segments'][o].get('audio','keep')=='keep':
                z=E['segments'][o]; zq=quiet(E,z['src']); w=v*z.get('speed',1)
                if zq is not None:
                    a2,b2=(z['out']-w,z['out']) if nm=='lead' else (z['in'],z['in']+w); y=~zq[max(0,int(a2*50)):int(b2*50)]
                    if y.mean()>.35: W_.append(f"segment {k['i']+1}: the {nm} talks over segment {o+1}; shorten it or end the other line sooner")
    if not quiet_out:
        print(f'{len(TL)} shots, {D:.2f}s, average shot {D/max(1,len(TL)):.2f}s, zone {E["zone"]}'); [print('FAIL',x) for x in F]; [print('WARN',x) for x in W_]; print('RESULT','FAIL' if F else ('OK with warnings' if W_ else 'OK'))
    return F,W_
# ------------------------------------------------------------------ picture
def hdr(I): return 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,' if I['transfer'] in('arib-std-b67','smpte2084') else ''
def shot(E,s,n,out,draft):
    W,H=E['size']; f=E['fps']; p=path(E,s['src']); I=info(p); sp=s.get('speed',1); z=s.get('zoom',1); fx,fy=s.get('focus',[.5,.5]); d=max(n/f,.04); fit=s.get('fit','cover')
    inp=['-loop','1','-framerate',str(f),'-t',str(d+.5),'-i',p] if I['still'] else ['-ss',f"{s['in']:.4f}",'-t',f"{(s['out']-s['in'])+1:.4f}",'-i',p]
    v=('' if I['still'] else f"setpts=(PTS-STARTPTS)/{sp},")+f'fps={f},'+hdr(I); ov=1
    if fit=='blur': v+=f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-.12[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
    elif fit=='contain': v+=f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,'
    # animated zoom runs on a 2x canvas so rounding does not make it shiver
    if isinstance(z,list) and z[0]!=z[1]:
        ov=1 if draft else 2; e=f"min(t/{d:.4f},1)"; e=f"({e}*{e}*(3-2*{e}))" if s.get('ease','linear')=='smooth' else e; k=f"({z[0]}+({z[1]}-{z[0]})*{e})"
        v+=f"scale={W*ov}:{H*ov}:force_original_aspect_ratio=increase:flags=bicubic,crop={W*ov}:{H*ov}:(iw-ow)*{fx}:(ih-oh)*{fy},scale=w='trunc({W*ov}*{k}/2)*2':h='trunc({H*ov}*{k}/2)*2':eval=frame:flags=bicubic,crop={W*ov}:{H*ov}:(iw-ow)*{fx}:(ih-oh)*{fy},"
    else:
        z=z[0] if isinstance(z,list) else z; v+=f"scale={round(W*z)}:{round(H*z)}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{fx}:(ih-oh)*{fy},"
    if ov>1: v+=f'scale={W}:{H}:flags=area,'
    if s.get('grade'): v+=s['grade']+','
    v+=f'tpad=stop_mode=clone:stop_duration=1,setsar=1,format=yuv420p'
    sh(['ffmpeg','-v','error','-y',*inp,'-filter_complex' if fit=='blur' else '-vf',('[0:v]'+v+'[v]') if fit=='blur' else v,*(['-map','[v]'] if fit=='blur' else []),'-an','-frames:v',str(n),'-r',str(f),'-c:v','libx264','-preset','ultrafast','-crf','20' if draft else '10','-video_track_timescale','90000',out])
def cached(E,s,n,tmp,draft):
    p=path(E,s['src']); key=hashlib.sha1(json.dumps([{k:v for k,v in s.items() if k not in('transition','audio','gain','lead','trail','note')},n,E['size'],E['fps'],draft,p,os.path.getmtime(p)],sort_keys=True).encode()).hexdigest()[:16]; o=os.path.join(tmp,key+'.mp4')
    if not os.path.exists(o): shot(E,s,n,o+'.part.mp4',draft); os.replace(o+'.part.mp4',o)
    return o
def picture(E,TL,N,tmp,draft):
    f=E['fps']; C=[cached(E,s,k['n'],tmp,draft) for s,k in zip(E['segments'],TL)]; groups=[[0]]
    for k in TL[1:]: groups.append([k['i']]) if k['ov'] else groups[-1].append(k['i'])
    G=[]
    for gi,g in enumerate(groups):
        l=os.path.join(tmp,f'g{gi}.txt'); open(l,'w').write(''.join(f"file '{os.path.basename(C[i])}'\n" for i in g)); o=os.path.join(tmp,f'g{gi}.mp4'); sh(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-c','copy',o]); G.append((o,TL[g[0]],sum(TL[i]['n'] for i in g)))
    if len(G)==1: return G[0][0]
    fc='';prev='[0:v]';acc=G[0][2]
    for i,(o,k,n) in enumerate(G[1:],1):
        off=(acc-k['ov'])/f; fc+=f"{prev}[{i}:v]xfade=transition={k['type'] or 'fade'}:duration={k['ov']/f:.4f}:offset={off:.4f}[x{i}];"; prev=f'[x{i}]'; acc+=n-k['ov']
    o=os.path.join(tmp,'base.mp4'); sh(['ffmpeg','-v','error','-y',*sum([['-i',g[0]] for g in G],[]),'-filter_complex',fc.rstrip(';'),'-map',prev,'-frames:v',str(N),'-c:v','libx264','-preset','ultrafast','-crf','20' if draft else '10','-r',str(f),o]); return o
def ts(t): t=max(0,t); return f'{int(t//3600)}:{int(t//60%60):02d}:{t%60:05.2f}'
def col(h,a=0): h=h.lstrip('#'); return f'&H{a:02X}{h[4:6]}{h[2:4]}{h[0:2]}'.upper()
def ass(E,TL,p):
    W,H=E['size']; st=cstyle(E); L=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {W}',f'PlayResY: {H}','WrapStyle: 0','ScaledBorderAndShadow: yes','','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       f"Style: B,{st['font']},{st['size']*font(E,st['font'])[1]:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,{st['outline']},{max(1,st['outline']//2)},5,{round(W*.07)},{round(W*.12)},0,1",'','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    esc=lambda t:t.replace('{','(').replace('}',')').replace('\n','\\N')
    cx=round(W*.475) if H>W else W//2
    for x in captions(E,TL):
        pos=f"{{\\an5\\pos({cx},{x.get('y',st['y'])})\\1c{col(st['color'])}}}"
        if x.get('words') and st['mode']=='word':
            ws=x['words']
            for i,w in enumerate(ws):
                a=x['t0'] if i==0 else w['s']; b=ws[i+1]['s'] if i+1<len(ws) else x['t1']; L.append(f"Dialogue: 1,{ts(a)},{ts(b)},B,,0,0,0,,{pos}"+' '.join((f"{{\\1c{col(st['accent'])}}}{esc(q['w'])}{{\\1c{col(st['color'])}}}" if j==i else esc(q['w'])) for j,q in enumerate(ws)))
        else:
          L.append(f"Dialogue: 0,{ts(x['t0'])},{ts(x['t1'])},B,,0,0,0,,{{\\an5\\pos({cx},{x.get('y',st['y'])})\\1a&HFF&\\3c&H000000&\\3a&H38&\\4a&HFF&\\bord{st['size']*.42:.0f}\\blur{st['size']*.30:.0f}\\fad({0 if x['t0']<.05 else 120},120)}}{esc(x['text']).replace('*','').replace('~','')}")   # soft shade so white text stays readable over flames
          L.append(f"Dialogue: 1,{ts(x['t0'])},{ts(x['t1'])},B,,0,0,0,,{pos}\\fad({0 if x['t0']<.05 else 120},120)}}".replace('}\\fad','\\fad')+re.sub(r'\*(.+?)\*',lambda m:f"{{\\1c{col(st['accent'])}}}{m[1]}{{\\1c{col(st['color'])}}}",re.sub(r'~(.+?)~',lambda m:f"{{\\1c{col('#A9BFE4')}}}{m[1]}{{\\1c{col(st['color'])}}}",esc(x['text']))))
    for x in E.get('text',[]):
        y=x.get('y',H*.3); X=x.get('x',cx); sz=x.get('size',round(W*.075)); an={'pop':r'\fscx82\fscy82\t(0,110,\fscx104\fscy104)\t(110,190,\fscx100\fscy100)','fade':r'\fad(160,160)','none':''}.get(x.get('anim','fade'),''); mv=f'\\move({X},{y+40:.0f},{X},{y:.0f},0,220)\\fad(160,120)' if x.get('anim')=='rise' else f'\\pos({X},{y:.0f})'
        box=f"\\bord{round(sz*.28)}\\3c{col(x['box'])}\\shad0" if x.get('box') else ''
        L.append(f"Dialogue: 2,{ts(x['t0'])},{ts(x['t1'])},B,,0,0,0,,{{\\an5{mv}\\fn{x.get('font',st['font'])}\\fs{sz*font(E,x.get('font',st['font']))[1]:.1f}\\1c{col(x.get('color','#FFFFFF'))}{box}{an}}}{esc(x['text'])}")
    open(p,'w',encoding='utf-8').write('\n'.join(L)+'\n')
# ------------------------------------------------------------------ sound (built in one piece so it can never drift)
def pcm(p,ss=0,t=None,af=None):
    c=['ffmpeg','-v','error','-ss',f'{max(0,ss):.4f}']+(['-t',f'{t:.4f}'] if t else [])+['-i',p,'-vn']+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']; b=subprocess.run(c,capture_output=True).stdout; return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def put(B,x,t,g=1.):
    i=int(round(t*SR)); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(B)-i)
    if n>0: B[i:i+n]+=x[:n]*g
def edge(x,a=.008,b=.008):
    n=min(int(a*SR),len(x)//2); m=min(int(b*SR),len(x)//2)
    if n: x[:n]*=np.linspace(0,1,n)[:,None]**.5
    if m: x[-m:]*=np.linspace(1,0,m)[:,None]**.5
    return x
def db(g): return 10**(g/20)
def sound(E,TL,N):
    D=N/E['fps']; n=int(D*SR); V=np.zeros((n,2),np.float32); S_=V.copy(); M=V.copy(); X=V.copy()
    ref=db(-20); talk=E['captions'].get('words') if isinstance(E.get('captions'),dict) else None
    def active(x):
        if len(x)<2400: return 0.
        q=np.sqrt(np.convolve((x**2).mean(1),np.ones(2400)/2400,'same')); a=q[q>max(1e-4,.12*np.percentile(q,95))]; return float(np.sqrt((a**2).mean())) if a.size else 0.
    clips=[]
    for s,k in zip(E['segments'],TL):
        p=path(E,s['src'])
        if s.get('audio','keep')!='keep' or not info(p)['audio']: continue
        sp=s.get('speed',1); le,tr=s.get('lead',0),s.get('trail',0); a=max(0,s['in']-le*sp); le=(s['in']-a)/sp; af=','.join(filter(None,[s.get('af'),f'rubberband=tempo={sp}' if sp!=1 else None])) or None
        x=pcm(p,a,(s['out']-a)+tr*sp,af); x=x[:int((k['n']/E['fps']+le+tr)*SR)]; j=k['i']+1; fi=k['ov']/E['fps'] or .008; fo=(TL[j]['ov']/E['fps'] if j<len(TL) else 0) or .008
        lv=role(E,s); clips.append([s['src'],lv,active(x),x,k['t0']-le,s.get('gain',0),max(fi,.06) if le>.15 else fi,max(fo,.12) if tr>.15 else fo])
    for i,b in enumerate(voices(E)):
        x=pcm(path(E,b['file']),b.get('in',0),b.get('dur'),b.get('af')); clips.append([('voice',b['file']),'voice',active(x),x,b.get('t',0),b.get('gain',0),.008,.008])
    # each speaker is brought to one level; a line that differs from its own source by under 4 dB keeps its natural difference
    has=False
    for src,lv,v,x,t,g,fi,fo in clips:
        same=[c[2] for c in clips if c[0]==src and c[1]==lv and c[2]>1e-4]; S0=float(np.median(same)) if same else 0; use=S0 if S0 and v>1e-4 and abs(20*np.log10(v/S0))<4 else v
        k_=1. if lv=='none' or use<1e-4 else np.clip((ref if lv=='voice' else ref*db(-12))/use,.05,db(15) if lv=='voice' else 1.5); has|=lv=='voice' and v>1e-4; y_=edge(x*k_,fi,fo); put(V,y_,t,db(g)); put(S_,y_,t,db(g)) if lv=='voice' else None
    r=np.sqrt(np.convolve((S_**2).mean(1),np.ones(2400)/2400,'same')) if n else np.zeros(1)
    mu=E.get('music')
    if mu:
        x=pcm(path(E,mu['file']),mu.get('in',0),D-mu.get('t',0)+4); end=min(mu.get('until',D)-mu.get('t',0),len(x)/SR); e=int(end*SR); x=x[:e]; how=mu.get('end','fade'); rm=np.sqrt((x[:e]**2).mean())+1e-9; x*=ref/rm; tail=min(mu.get('tail',1.8),end*.5)
        if how=='fade': m=int(tail*SR); x=x[:e]; m=min(m,len(x)); x[-m:]*=(np.linspace(1,0,m)**1.6)[:,None]
        else:           # 'tail' / 'phrase': stop the music early on a beat or phrase end and let a reverb ring out
            c=int((end-tail)*SR); dry=edge(x[:c].copy(),.008,.03); y=np.zeros((e,2),np.float32); y[:len(dry)]+=dry; src=dry[-min(int(.8*SR),len(dry)):]; rng=np.random.default_rng(3); q=int(tail*SR); ir=(rng.normal(size=(q,2))*np.exp(-np.arange(q)/SR*(4.4/tail))[:,None]).astype('f4')
            from scipy.signal import fftconvolve
            w=fftconvolve(src,ir,axes=0); w*=.85*np.sqrt((src[-SR//5:]**2).mean())/(np.sqrt((w[len(src):len(src)+SR//5]**2).mean())+1e-9); o=c-len(src); m=min(len(w),e-o); w=w[:m]; w[:len(src)]*=(np.linspace(0,1,len(src))**3)[:,None]; q=int(.35*tail*SR); w[-q:]*=(np.linspace(1,0,q)**1.3)[:,None]; y[o:o+m]+=w; x=y
        x=edge(x,mu.get('fade_in',.03),.005); put(M,x,mu.get('t',0),db(mu.get('gain',-4 if has else 0)))
        if has and mu.get('duck',8):
            k=max(1,SR//100); lv=r[::k]>max(1e-4,.18*np.percentile(r,95)); g=np.ones(len(lv)); lo=db(-mu.get('duck',8)); c=1.
            look=np.array([lv[i:i+12].any() for i in range(len(lv))])
            for i,b in enumerate(look): c+= ((lo-c)*.18 if b else (1-c)*.035); g[i]=c
            M*=np.interp(np.arange(n),np.arange(len(g))*k,g)[:,None]
    for q in E.get('sfx',[]):
        x=edge(pcm(path(E,q['file']),q.get('in',0),q.get('dur')),.002,.03); pk=np.abs(x).max() if len(x) else 0
        if pk: x*=db(-9)/pk
        put(X,x,q['t']-q.get('hit',0),db(q.get('gain',0)))     # "hit": where the impact sits inside the file
    return V,M,X
def wav(p,x):
    import soundfile as sf
    sf.write(p,x,SR,subtype='FLOAT')
def render(E,out,draft,rng=None):
    F,W_=check(E)
    if F: sys.exit('Fix the FAIL lines first.')
    TL,N=timeline(E); tmp=os.path.join(E['_dir'],'.cache_'+('d' if draft else 'f')); os.makedirs(tmp,exist_ok=True); base=picture(E,TL,N,tmp,draft); W,H=E['size']; f=E['fps']; inp=['-i',base]; fc='[0:v]null[v0];'; cur='[v0]'
    for i,b in enumerate(E.get('broll',[]),1):
        n=round((b['t1']-b['t0'])*f); s={'src':b['src'],'in':b.get('in',0),'out':b.get('in',0)+(b['t1']-b['t0'])*b.get('speed',1),**{k:b[k] for k in('zoom','focus','fit','grade','speed','ease') if k in b}}; inp+=['-i',cached(E,s,n,tmp,draft)]; fc+=f"[{i}:v]setpts=PTS-STARTPTS+{b['t0']}/TB[b{i}];{cur}[b{i}]overlay=0:0:eof_action=pass:enable='between(t,{b['t0']-.001},{b['t1']-1/f/2:.4f})'[v{i}];"; cur=f'[v{i}]'
    post=[]
    if E.get('lut'): shutil.copy(path(E,E['lut']),os.path.join(tmp,'look.cube')); post.append('lut3d=look.cube')
    if E.get('look'): post.append(E['look'])
    if E.get('text') or E.get('captions'):
        a=os.path.join(tmp,'text.ass'); ass(E,TL,a); fd=os.path.join(tmp,'fonts')
        if os.path.lexists(fd): os.remove(fd)
        if E.get('fonts'): os.symlink(path(E,E['fonts']),fd)
        post.append('ass=text.ass'+(':fontsdir=fonts' if E.get('fonts') else ''))
    if E.get('fade_out'): post.append(f"fade=t=out:st={N/f-E['fade_out']:.3f}:d={E['fade_out']}")
    fc+=cur+(','.join(post) or 'null')+',format=yuv420p[v]'; V,M,X=sound(E,TL,N); mix=V+M+X; aw=os.path.join(tmp,'mix.wav'); wav(aw,mix); stem=os.path.splitext(out)[0]
    if not draft: wav(os.path.join(tmp,'stem_voice.wav'),V); wav(os.path.join(tmp,'stem_music.wav'),M); wav(os.path.join(tmp,'stem_sfx.wav'),X)
    tgt=E.get('lufs',-14); an=''
    if np.abs(mix).max()>1e-4:
        j=re.findall(r'\{[^{}]+\}',sh(['ffmpeg','-hide_banner','-nostats','-i',aw,'-af',f'loudnorm=I={tgt}:TP=-1.5:LRA=11:print_format=json','-f','null','-']).stderr)[-1]; q=json.loads(j)
        if q['input_i']!='-inf': g=tgt-float(q['input_i']); an=f"volume={g:.2f}dB,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,"   # constant gain keeps the falling ending intact
    cut=['-ss',str(rng[0]),'-to',str(rng[1])] if rng else []
    sh(['ffmpeg','-v','error','-y',*inp,'-i',aw,'-filter_complex',fc,'-map','[v]','-map',f'{len(inp)//2}:a','-af',an+'aresample=48000',*cut,'-r',str(f),'-c:v','libx264','-preset','ultrafast' if draft else 'medium','-crf','28' if draft else str(E.get('crf',18)),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{(rng[1]-rng[0]) if rng else N/f:.4f}',out],cwd=tmp); print('wrote',out)
if __name__=='__main__':
    a=sys.argv
    if len(a)<3 or a[1] not in('check','render'): sys.exit(__doc__)
    E=load(a[2])
    if a[1]=='check': sys.exit(1 if check(E)[0] else 0)
    r=[float(a[a.index('--range')+1]),float(a[a.index('--range')+2])] if '--range' in a else None; render(E,os.path.abspath(a[3]),'--draft' in a,r)
