// 672 diyas on night water: 337 lit, 335 unlit. Every unlit one meets a lit one and both go; two lit ones stay.
// Frame = pure function of time. usage: lamps W H SPP t0 t1 dt < timeline  -> rgb24 frames on stdout
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <array>
#include <omp.h>
using namespace std;
typedef float F;
struct V{F x,y,z;V(F a=0,F b=0,F c=0):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,F s){return V(a.x*s,a.y*s,a.z*s);} static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V nrm(V a){return a*(1/sqrtf(dot(a,a)+1e-12f));}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;} static inline F sm(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline F smr(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*x*(x*(x*6-15)+10);}
static inline F mix(F a,F b,F t){return a+(b-a)*t;} static inline V mix(V a,V b,F t){return a+(b-a)*t;}
static inline unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline F h1(unsigned a,unsigned b=0){return (hs(a*0x9E3779B9u+hs(b+77))&0xffffff)/16777216.f;}
static F vn(F x,F y,F z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 auto g=[&](int a,int b,int c){return h1(a*73856093u^b*19349663u,c);};
 return mix(mix(mix(g(i,j,k),g(i+1,j,k),x),mix(g(i,j+1,k),g(i+1,j+1,k),x),y),mix(mix(g(i,j,k+1),g(i+1,j,k+1),x),mix(g(i,j+1,k+1),g(i+1,j+1,k+1),x),y),z);}
static F fbm(F x,F y,F z){return .5f*vn(x,y,z)+.27f*vn(2.1f*x,2.1f*y,2.1f*z)+.15f*vn(4.3f*x,4.3f*y,4.3f*z)+.08f*vn(8.7f*x,8.7f*y,8.7f*z);}

static inline F rim(F c){F q=(1-c); return 1+.30f*expf(-q*q*26.f);}  // c = cos(angle to the spout)
static F reach(F yaw,F dx,F dz){return rim(dx*cosf(yaw)+dz*sinf(yaw))+.02f;}
const int NX=21,NZ=32; const F SP=3.7f;
F T_RISE0=3.0,T_RISE1=9.0,T_MARK=10.0,T_CUT0=16.4,T_CUT1=24.6,T_DOWN0=20.5,T_DOWN1=28.6,T_PULL=38.0,T_END=45,T_MID0=17.4,T_MID1=19.9,T_UP=22.8,T_GOOD=10.7,T_BAD=12.9,T_JOIN=35.4; F FX=11,FZ=-17,COOL=0;
struct L{F x,z;bool lit;int mate;bool keep;F tm;F yaw,seed;};      // base state
struct S{V p;F lit;F yaw,seed,cy,sy,bx,bz,fade;V ld,lc;F alive;};        // state at time t
F LIFT=1; vector<L> base; vector<S> st; F T; int KA,KB,HA,HB;
void layout(){ base.resize(NX*NZ);
 int kx=10,kz=16;   // the pair that stays; the opening pair is the one beside it
 for(int z=0;z<NZ;z+=2)for(int x=0;x<NX;x++){int a=z*NX+x,b=a+NX; bool keep=(x==kx&&z==kz); bool sw=h1(a,5)<.5f;
  for(int q=0;q<2;q++){int i=q?b:a; L&l=base[i]; l.x=(x-(NX-1)/2.f)*SP+(h1(i,1)-.5f)*1.25f; l.z=((z+q)-(NZ-1)/2.f)*SP+(h1(i,2)-.5f)*1.25f;
   l.lit=keep?true:(q==(int)sw); l.mate=q?a:b; l.keep=keep; l.yaw=h1(i,3)*6.2832f; l.seed=h1(i,4)*100;}
  if(keep){KA=a;KB=b;}
  F r=hypotf((x-kx)*1.f,(z+.5f-kz-.5f)*.75f)/13.f; F u=cl(1-r)*.80f+.20f*h1(a,9);            // the outside goes first, the middle last
  base[a].tm=base[b].tm=u; }
 int N=base.size(); for(auto&l:base){int i=&l-&base[0]; l.x+=(h1(i,21)-.5f)*2.6f;l.z+=(h1(i,22)-.5f)*2.6f; F e=l.z/(NZ*SP/2); l.x*=1.06f-.20f*e*e; F g=l.x/(NX*SP/2); l.z*=1.05f-.13f*g*g;}
 for(int it=0;it<400;it++){ for(int i=0;i<N;i++)for(int j=i+1;j<min(N,i+NX*3+3);j++){F dx=base[j].x-base[i].x,dz=base[j].z-base[i].z,d=sqrtf(dx*dx+dz*dz)+1e-4f; F w=(2.95f-d)*.35f; if(d<2.95f){base[i].x-=dx/d*w*.5f;base[i].z-=dz/d*w*.5f;base[j].x+=dx/d*w*.5f;base[j].z+=dz/d*w*.5f;} else if(j==base[i].mate&&d>3.3f){F v=(d-3.3f)*.12f;base[i].x+=dx/d*v;base[i].z+=dz/d*v;base[j].x-=dx/d*v;base[j].z-=dz/d*v;}} }
 // rank so the pace is even
 vector<pair<F,int>> o; for(int i=0;i<(int)base.size();i++) if(!base[i].keep&&i<base[i].mate) o.push_back({base[i].tm,i});
 {F best=1e9;int bi=0; for(auto&p:o){int i=p.second,m=base[i].mate;F x=(base[i].x+base[m].x)/2,z=(base[i].z+base[m].z)/2,d=hypotf(x-FX,z-FZ);if(d<best){best=d;bi=i;}} FX=(base[bi].x+base[base[bi].mate].x)/2;FZ=(base[bi].z+base[base[bi].mate].z)/2;}
 for(auto&p:o){int i=p.second,m=base[i].mate; F dx=(base[i].x+base[m].x)/2-FX,dz=(base[i].z+base[m].z)/2-FZ,d=hypotf(dx,dz); if(d<.1f)p.first=-99; else if(d<9.f&&dz<2.f)p.first=-10+d;} sort(o.begin(),o.end()); int nf=0;for(auto&p:o)nf+=p.first<0; fprintf(stderr,"first %d\n",nf); F mu=(T_MID1-T_CUT0-.3f)/(T_CUT1-T_CUT0); for(size_t k=0;k<o.size();k++){F v; if((int)k<nf)v=k==0?0:mu*(.40f+.60f*k/(F)nf); else {F u=(k-nf+.5f)/(o.size()-nf); v=mu+(1-mu)*(.55f*u+.45f*pow(u,.75f));} base[o[k].second].tm=base[base[o[k].second].mate].tm=v;}
 // opening pair: neighbours of the survivors, placed side by side for the first shot
 HA=(kz)*NX+kx+1; HB=HA+NX; F cx=2.9f+base[KA].x; if(!base[HA].lit) swap(HA,HB);
 { struct P{int i;F x,z;} pin[4]={{HA,1.95f,6.2f},{HB,4.75f,6.55f},{KA,-1.75f,-.7f},{KB,1.75f,.5f}}; for(auto&p:pin){base[p.i].x=p.x;base[p.i].z=p.z;}
  for(int it=0;it<260;it++)for(int i=0;i<N;i++){bool pi=false;for(auto&p:pin)pi|=p.i==i; if(pi)continue; for(int j=0;j<N;j++)if(j!=i){bool pj=false;for(auto&p:pin)pj|=p.i==j; F dx=base[i].x-base[j].x,dz=base[i].z-base[j].z,d=sqrtf(dx*dx+dz*dz)+1e-4f,m=pj?3.4f:2.85f; if(d<m){F k=(m-d)*(pj?.6f:.3f);base[i].x+=dx/d*k;base[i].z+=dz/d*k;}}
   F dx=base[i].x-3.35f,dz=base[i].z-13.f,d=sqrtf(dx*dx+dz*dz)+1e-4f; if(d<4.4f){base[i].x+=dx/d*(4.4f-d)*.5f;base[i].z+=dz/d*(4.4f-d)*.5f;}} }
 base[HA].yaw=.5;base[HB].yaw=2.7; }
vector<array<F,3>> rip;  // x,z,age
F tmeet(const L&l){return T_CUT0+l.tm*(T_CUT1-T_CUT0);}
struct Cell{int n;int id[10];}; const int GX=30,GZ=42; Cell grid[GX*GZ]; const F GS=3.7f;
static inline int gx(F x){return (int)floorf(x/GS+GX/2.f);} static inline int gz(F z){return (int)floorf(z/GS+GZ/2.f);}
const int LMX=560,LMZ=780; const F LMS=.2f; vector<F> lm;           // light on the water
void state(F t){ T=t; st.assign(base.size(),S()); rip.clear(); memset(grid,0,sizeof grid);
 F gather=smr(T_CUT1-1.5f,T_DOWN1+1.f,t), close=smr(T_JOIN,T_JOIN+2.9f,t);
 for(int i=0;i<(int)base.size();i++){L&l=base[i];S&s=st[i];
  F dx=.22f*sinf(t*.31f+l.seed)+.12f*sinf(t*.53f+l.seed*2),dz=.22f*cosf(t*.27f+l.seed*1.7f)+.10f*sinf(t*.47f+l.seed);
  F x=l.x+dx,z=l.z+dz,y=0; s.lit=l.lit?1:0; s.alive=1; s.fade=1; s.yaw=l.yaw+.10f*sinf(t*.23f+l.seed);
  if(l.keep){ // the two that stay come to rest side by side
   F tx=(i==KA?-1:1)*mix(1.62f,rim(cosf(.47f))+.03f,close), tz=(i==KA?0.15f:-.15f)*(1-close); x=mix(x,tx+dx*.35f*(1-close),gather); z=mix(z,tz+dz*.35f*(1-close),gather);
   s.yaw=mix(s.yaw,(i==KA?.45f:2.72f),gather);
  } else { L&m=base[l.mate]; F tm=tmeet(l); F u=smr(tm-2.6f,tm,t);
   F mx=(l.x+m.x)/2,mz=(l.z+m.z)/2, ddx=l.x-m.x,ddz=l.z-m.z,d=hypotf(ddx,ddz)+1e-3f; F ux=ddx/d,uz=ddz/d,half=(reach(l.yaw,-ux,-uz)+reach(m.yaw,ux,uz))/2; F ex=mx+ux*half,ez=mz+uz*half;
   x=mix(x,ex,u); z=mix(z,ez,u); F a=t-tm; if(a>0){ s.lit*=1-sm(0.02f,.34f,a); y=-1.9f*smr(.38f,1.6f,a); s.alive=a<.86f; s.fade=1-sm(.12f,.82f,a); }
   if(l.lit&&a>-.0f&&a<3.2f) rip.push_back({mx,mz,a}); }
  // bob and tilt
  F hgt=.035f*sinf(t*1.1f+x*.4f)+.03f*sinf(t*.83f+z*.5f); s.p=V(x,y+hgt,z); s.bx=.045f*sinf(t*.9f+l.seed); s.bz=.045f*sinf(t*1.07f+l.seed*3);
  s.seed=l.seed; s.cy=cosf(s.yaw); s.sy=sinf(s.yaw);
  if(s.alive) for(int a=gx(x-1.75f);a<=gx(x+1.75f);a++)for(int b=gz(z-1.75f);b<=gz(z+1.75f);b++) if(a>=0&&b>=0&&a<GX&&b<GZ){Cell&c=grid[b*GX+a]; if(c.n<10)c.id[c.n++]=i;}
 }
 auto flick=[&](S&s){return .90f+.07f*sinf(t*9.1f+s.seed*5)+.05f*sinf(t*15.7f+s.seed*9)+.04f*sinf(t*4.3f+s.seed);};
 {F g=sm(T_GOOD,T_GOOD+.7f,t)*(1-sm(T_BAD-.6f,T_BAD,t)); COOL=sm(T_BAD-.4f,T_BAD+.4f,t)*(1-sm(T_BAD+1.9f,T_BAD+2.7f,t)); for(auto&s:st) if(s.lit>0) s.lit*=flick(s)*(1+1.1f*g)*(1-.72f*COOL)*(1+.35f*close);}
 lm.assign(LMX*LMZ,0);
 #pragma omp parallel for schedule(dynamic,8)
 for(int b=0;b<LMZ;b++)for(int a=0;a<LMX;a++){F x=(a-LMX/2)*LMS,z=(b-LMZ/2)*LMS,s=0;int cx=gx(x),cz=gz(z);
  for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int p=cx+i,q=cz+j;if(p<0||q<0||p>=GX||q>=GZ)continue;Cell&c=grid[q*GX+p];
   for(int k=0;k<c.n;k++){S&l=st[c.id[k]]; if(l.lit<=0||gx(l.p.x)!=p||gz(l.p.z)!=q)continue; F d2=(l.p.x-x)*(l.p.x-x)+(l.p.z-z)*(l.p.z-z); if(d2<75){F h=1.05f; F e=h/powf(d2+h*h,1.5f)*(1-d2/75); e*=sm(.55f,1.7f,sqrtf(d2)); s+=l.lit*e;}}}
  lm[b*LMX+a]=s;}
 #pragma omp parallel for schedule(dynamic,16)
 for(int i=0;i<(int)st.size();i++){S&s=st[i]; V D;F E=0; int cx=gx(s.p.x),cz=gz(s.p.z); for(int j=-2;j<=2;j++)for(int a=-2;a<=2;a++){int p=cx+a,q=cz+j;if(p<0||q<0||p>=GX||q>=GZ)continue;Cell&c=grid[q*GX+p];
   for(int k=0;k<c.n;k++){int id=c.id[k];if(id==i)continue;S&l=st[id];if(l.lit<=0||gx(l.p.x)!=p||gz(l.p.z)!=q)continue;V d=V(l.p.x,1.15f,l.p.z)-V(s.p.x,.3f,s.p.z);F r2=dot(d,d);F e=l.lit/(r2+.4f);D=D+nrm(d)*e;E+=e;}}
  s.ld=nrm(D+V(0,.02f,0)); s.lc=V(1.f,.52f,.19f)*E; }
}
static inline F lmap(F x,F z){F a=x/LMS+LMX/2,b=z/LMS+LMZ/2;int i=floorf(a),j=floorf(b);if(i<0||j<0||i>=LMX-1||j>=LMZ-1)return 0;a-=i;b-=j;const F*p=&lm[j*LMX+i];return mix(mix(p[0],p[1],a),mix(p[LMX],p[LMX+1],a),b);}
// ---------------------------------------------------------------- diya: clay bowl with a pinched spout at +x
static F bowl(V p){F rho=sqrtf(p.x*p.x+p.z*p.z)+1e-5f,c=p.x/rho,r=rim(c); F top=.50f+.07f*(r-1)/.3f-.03f; F q=rho/r;
 F o=(sqrtf(q*q+(p.y-top)*(p.y-top)*2.25f)-1)*.62f; F in=(sqrtf(q*q*1.28f+(p.y-top)*(p.y-top)*3.4f)-1)*.56f;
 F k=p.y-top+.012f*sinf(c*9); F d=max(o,-in); F e=.045f; F a=d+e,b=k+e; F f=min(max(a,b),0.f)+sqrtf(max(a,0.f)*max(a,0.f)+max(b,0.f)*max(b,0.f))-e; return f;}
static inline F wick(V p){ // cotton wick lying from the middle to the spout, tip raised
 V a(.15f,.27f,0),b(.98f,.50f,0),c(1.10f,.62f,0); auto seg=[&](V a,V b,F r){V ab=b-a,ap=p-a;F h=cl(dot(ap,ab)/dot(ab,ab));V q=ap-ab*h;return sqrtf(dot(q,q))-r;}; return min(seg(a,b,.052f),seg(b,c,.042f));}
static V flame(V o,V d,const S&s,F tmax){ // local ray; teardrop of light above the wick tip
 V c(1.10f,1.02f,0); V oc=o-c; F b=dot(oc,d),q=dot(oc,oc)-.72f*.72f,h=b*b-q; if(h<0)return V(); h=sqrtf(h); F a=max(-b-h,0.f),e=min(-b+h,tmax); if(e<=a)return V();
 const int N=14; F dt=(e-a)/N; V sum; F t=T;
 for(int i=0;i<N;i++){V p=o+d*(a+(i+.5f)*dt); F y=(p.y-.60f)/.98f; if(y<-.02f||y>1)continue; F w=y*y;
  F bx=w*(.13f*sinf(t*3.1f+s.seed*3)+.06f*sinf(t*7.7f+s.seed)), bz=w*(.11f*sinf(t*2.7f+s.seed*5)+.05f*sinf(t*8.9f+s.seed*2));
  F px=p.x-1.10f-bx,pz=p.z-bz; F r=sqrtf(px*px+pz*pz); F R=.165f*powf(cl(y+.03f),.42f)*powf(cl(1-y),.80f)*1.75f+.004f; F k=r/R; if(k>1.25f)continue;
  F dens=expf(-k*k*2.2f); F core=expf(-k*k*5)*sm(.02f,.22f,y)*(1-.35f*y);
  V col=mix(V(1.f,.33f,.045f),V(1.f,.70f,.27f),core); F base=1-sm(.0f,.20f,y); col=mix(col,V(.10f,.16f,.55f),base*.75f); F dark=1-.55f*expf(-((y-.10f)*(y-.10f))*90)*expf(-k*k*6);
  sum=sum+col*(dens*(.55f+1.9f*core)*(1-.82f*base)*dark*dt);}
 return sum*(34.f*s.lit);}
const V MOON=nrm(V(-.42f,.62f,-.55f)); const V MOONC(.078f,.100f,.142f); const V AMB(.0085f,.0125f,.021f);
static V shade(V p,V n,V rd,const S&s,int mat,V ldl,V mol){
 V alb,spec; F gl; F nn=fbm(p.x*5+s.seed,p.y*7,p.z*5); 
 if(mat==0){alb=mix(V(.30f,.115f,.052f),V(.47f,.20f,.095f),nn)*(.72f+.5f*vn(p.x*23+s.seed,p.y*60,p.z*23)); F soot=expf(-((p.x-1.2f)*(p.x-1.2f)+p.z*p.z)*9)*sm(.3f,.5f,p.y); alb=alb*(1-.8f*soot); F wet=1-sm(.02f,.20f,p.y+.04f*nn); alb=alb*(1-.5f*wet); gl=.05f+.25f*wet;}
 else if(mat==1){alb=V(.30f,.27f,.21f)*(1-.85f*sm(.75f,1.05f,p.x)); gl=.02f;}
 else {alb=V(.16f,.085f,.018f); gl=1;}
 V c=(alb*AMB*(.6f+.4f*n.y)+alb*MOONC*max(dot(n,mol),0.f))*LIFT; if(mat==0||mat==2)c=c+V(.055f,.090f,.150f)*(COOL*(s.lit>0?.12f:1.f)*(mat==0?(.35f+1.5f*max(dot(n,mol),0.f))*(.55f+.9f*nn):.30f));
 V nl=ldl; c=c+alb*s.lc*(max(dot(n,nl)*.8f+.2f,0.f)*.62f);
 if(s.lit>0){V fp(1.10f+.0f,1.0f,0); V l=fp-p; F r2=dot(l,l); l=l*(1/sqrtf(r2)); F nd=dot(n,l); F sh=1; if(mat==0&&nd>0){for(F q=.08f;q<1.4f;q+=.12f){F d=bowl(p+l*q); if(d<.004f){sh=.0f;break;} sh=min(sh,.35f+d*9);} }
  V I=V(1.f,.55f,.20f)*(2.5f*s.lit/(r2+.10f)); c=c+alb*I*(max(nd,0.f)*sh);
  if(mat==0){F thin=sm(.12f,.48f,p.y)*expf(-r2*.75f); c=c+V(1.f,.24f,.05f)*(thin*.30f*s.lit);} // light through the clay lip
  V h=nrm(l-rd); F sp=powf(max(dot(n,h),0.f),mat==2?130.f:38.f); c=c+I*(sp*sh*(mat==2?1.1f:gl*.5f)); }
 V hm=nrm(mol-rd); c=c+MOONC*(powf(max(dot(n,hm),0.f),mat==2?200.f:30.f)*(mat==2?.8f:.6f+gl));
 V hn=nrm(ldl-rd); if(mat!=2)c=c+s.lc*(powf(max(dot(n,hn),0.f),26.f)*(.10f+gl*.6f));
 return c;}
static inline V toL(V v,const S&s){F x=v.x*s.cy+v.z*s.sy,z=-v.x*s.sy+v.z*s.cy; return V(x+v.y*s.bx,v.y-x*s.bx-z*s.bz,z+v.y*s.bz);}
static thread_local F HF=1; // how solid the lamp just hit still is, as it slips under
static bool hitLamp(const S&s,V ro,V rd,F&tb,V&col,V&em){ V o=toL(ro-s.p,s),d=toL(rd,s); V c(.18f,.62f,0),oc=o-c; F b=dot(oc,d),q=dot(oc,oc)-1.62f*1.62f,h=b*b-q; if(h<0)return false; h=sqrtf(h); F t0=max(-b-h,0.f),t1=min(-b+h,tb); if(t1<=t0)return false;
 bool hit=false; F t=t0;
 V e1(.12f,.18f,0); V o2=o-e1; F b2=dot(o2,d),q2=dot(o2,o2)-1.30f*1.30f,h2=b2*b2-q2;
 if(h2>0){h2=sqrtf(h2); t=max(-b2-h2,0.f); F te=min(-b2+h2,tb);
  // oil surface
  F to=1e9; if(fabsf(d.y)>1e-5f){to=(.33f-o.y)/d.y; if(to>0){V p=o+d*to;F rho=sqrtf(p.x*p.x+p.z*p.z)+1e-5f; if(rho/rim(p.x/rho)>.868f)to=1e9;} else to=1e9;}
  for(int i=0;i<54&&t<te;i++){V p=o+d*t; F a=bowl(p),w=wick(p),m=min(a,w); if(m<.0022f*(1+t*.02f)){ if(to<t)break; hit=true; int mat=w<a?1:0; auto f=[&](V q){return mat?wick(q):bowl(q);}; F e=.004f; V n=nrm(V(f(p+V(e,0,0))-f(p-V(e,0,0)),f(p+V(0,e,0))-f(p-V(0,e,0)),f(p+V(0,0,e))-f(p-V(0,0,e)))); if(mat==0){F g=.10f;n=nrm(n+V(vn(p.x*17,p.y*40,p.z*17+s.seed)-.5f,vn(p.x*17+9,p.y*40,p.z*17)-.5f,vn(p.x*17,p.y*40+5,p.z*17)-.5f)*g);} col=shade(p,n,d,s,mat,toL(s.ld,s),toL(MOON,s)); break;} t+=m*.86f; }
  if(!hit&&to<te&&to<1e8){V p=o+d*to; hit=true;t=to; F w=.02f; V n=nrm(V(w*sinf(p.x*9+T*2+s.seed),1,w*cosf(p.z*8+T*1.7f))); col=shade(p,n,d,s,2,toL(s.ld,s),toL(MOON,s));}
 }
 if(s.lit>0.002f) em=em+flame(o,d,s,hit?t:tb);
 if(hit&&t<tb){tb=t;HF=s.fade;return true;} return false;}
static V sky(V d,F st=1){ F e=d.y; V c=mix(V(.0105f,.0165f,.034f),V(.0022f,.0040f,.0110f),powf(cl(e*1.6f),.55f)); c=c+V(.020f,.014f,.013f)*expf(-max(e,0.f)*16);
 F az=atan2f(d.x,-d.z); // milky way
 {F a=d.x*.80f+d.y*.52f-d.z*.10f-.30f; F b=expf(-a*a*30); F n=fbm(d.x*5+3,d.y*5,d.z*5),n2=fbm(d.x*13,d.y*13+4,d.z*13); c=c+V(.050f,.048f,.062f)*(b*cl(n*1.9f-.55f)*(.45f+1.0f*n2)*sm(.03f,.28f,e));}
 if(e>.0f){ for(int L=0;L<2;L++){F g=L?.0105f:.026f; F v=asinf(cl(e))/g; int j=floorf(v); F ce=cosf((j+.5f)*g); F u=az*ce/g; int i=floorf(u); unsigned k=hs(i*7919u+j*104729u+L*31u); F r=(k&0xffff)/65536.f; if(r<(L?.30f:.34f)){F sx=.2f+.6f*h1(k,1),sy=.2f+.6f*h1(k,2); F dx=(u-i-sx)*g,dy=(v-j-sy)*g; F mag=powf(h1(k,3),L?5.f:3.2f); F sz=(L?.00042f:.00062f)*(1+.7f*mag); F tw=1+.35f*sinf(T*(2+3*h1(k,5))+h1(k,6)*6.3f)*(1-e); F s=expf(-(dx*dx+dy*dy)/(sz*sz)); F hue=h1(k,4); V sc=mix(V(1.f,.80f,.60f),V(.72f,.84f,1.f),hue); c=c+sc*(s*(L?.10f+.5f*mag:.16f+2.6f*mag)*tw*st*sm(.015f,.12f,e)); } } }
 // far bank: low hills with a few trees, lost in mist
 F hl=.012f+.016f*fbm(az*3.2f+5,1.3f,0)+.0045f*vn(az*60,3,0)+.003f*vn(az*170,8,0); F k=1-sm(hl-.0012f,hl+.0012f,e); V bank=mix(V(.010f,.0125f,.020f),V(.0040f,.0050f,.0085f),cl(e/hl)); c=mix(c,bank,k); return c;}
static F hw(F x,F z,F&gxo,F&gzo){ // water slope
 static const F D[9][4]={{.93f,.36f,.55f,.020f},{-.5f,.86f,.83f,.016f},{.2f,-.98f,1.3f,.012f},{-.88f,-.47f,2.1f,.0085f},{.6f,.8f,3.3f,.0062f},{-.2f,.98f,4.9f,.0044f},{.99f,-.1f,7.1f,.0030f},{-.7f,.71f,10.3f,.0021f},{.45f,-.89f,14.9f,.0013f}};
 F a=0,b=0; for(int i=0;i<9;i++){F w=sqrtf(9.f*D[i][2])*.42f; F ph=(D[i][0]*x+D[i][1]*z)*D[i][2]-w*T+i*1.7f+.9f*sinf(.13f*x*(i&1?1:-1)+.17f*z); F s=cosf(ph)*D[i][2]*D[i][3]; a+=s*D[i][0]; b+=s*D[i][1];} 
 F gust=.45f+.9f*vn(x*.06f+T*.05f,z*.06f,2); gxo=a*gust;gzo=b*gust; return 0;}
struct RG{int n;int id[6];}; vector<RG> rg; // ripples by coarse cell
void ripgrid(){rg.assign(GX*GZ,RG()); for(int i=0;i<(int)rip.size();i++){F R=.8f+rip[i][2]*2.6f; for(int a=gx(rip[i][0]-R);a<=gx(rip[i][0]+R);a++)for(int b=gz(rip[i][1]-R);b<=gz(rip[i][1]+R);b++)if(a>=0&&b>=0&&a<GX&&b<GZ){RG&c=rg[b*GX+a];if(c.n<6)c.id[c.n++]=i;}}}
static void ripple(F x,F z,F&a,F&b){int i=gx(x),j=gz(z);if(i<0||j<0||i>=GX||j>=GZ)return;RG&c=rg[j*GX+i];for(int k=0;k<c.n;k++){auto&r=rip[c.id[k]];F dx=x-r[0],dz=z-r[1],d=sqrtf(dx*dx+dz*dz)+1e-3f,f=.5f+r[2]*2.3f,q=d-f;F s=sinf(q*5.f)*expf(-q*q*1.5f)*.13f*expf(-r[2]*1.6f)*sm(0,.12f,r[2]);a+=s*dx/d;b+=s*dz/d;}}
static V trace(V ro,V rd,int depth,unsigned&seed,F&depthOut){ F tw=1e9; if(depth==0&&rd.y<-1e-5f)tw=-ro.y/rd.y; F tb=min(tw,900.f); V col,em; bool hit=false;
 // walk the grid between y=2.6 and the water
 F ta=0,te=tb; if(ro.y>2.6f){ if(rd.y>=0)te=-1; else ta=(2.6f-ro.y)/rd.y; } else if(rd.y>1e-5f) te=min(te,(2.6f-ro.y)/rd.y);
 if(te>ta){ V p=ro+rd*ta; F x=p.x/GS+GX/2.f,z=p.z/GS+GZ/2.f,dx=rd.x/GS,dz=rd.z/GS; // clip
  F a=ta,b=te; auto clip=[&](F o,F d,F N){ if(fabsf(d)<1e-8f){if(o<0||o>=N)b=-1;return;} F u=(0-o)/d+ta,v=(N-o)/d+ta; if(u>v)swap(u,v); a=max(a,u+1e-4f); b=min(b,v-1e-4f);}; clip(x,dx,GX);clip(z,dz,GZ);
  if(b>a){ F cx=x+dx*(a-ta),cz=z+dz*(a-ta); int i=cl(floorf(cx),0,GX-1),j=cl(floorf(cz),0,GZ-1); int si=dx>0?1:-1,sj=dz>0?1:-1; F tx=fabsf(dx)>1e-8f?a+((i+(dx>0))-cx)/dx:1e9f,tz=fabsf(dz)>1e-8f?a+((j+(dz>0))-cz)/dz:1e9f; F ix=fabsf(dx)>1e-8f?fabsf(1/dx):1e9f,iz=fabsf(dz)>1e-8f?fabsf(1/dz):1e9f;
   int seen[24],ns=0; while(true){Cell&c=grid[j*GX+i]; for(int k=0;k<c.n;k++){int id=c.id[k];bool s=false;for(int q=0;q<ns;q++)if(seen[q]==id){s=true;break;} if(s)continue; seen[ns%24]=id; if(ns<23)ns++; if(hitLamp(st[id],ro,rd,tb,col,em))hit=true;}
    F tn=min(tx,tz); if(tn>b||tn>tb+3.6f)break; if(tx<tz){i+=si;tx+=ix;if(i<0||i>=GX)break;}else{j+=sj;tz+=iz;if(j<0||j>=GZ)break;} } } }
 depthOut=tb; F hf=hit?HF:0; if(hf>=.999f||(hit&&tw>=900))return col+em;
 if(tw<900){ V p=ro+rd*tw; F a,b; hw(p.x,p.z,a,b); F ra=0,rb=0; ripple(p.x,p.z,ra,rb); a+=ra;b+=rb; F far=tw; F u1=h1(seed++,11),u2=h1(seed++,12); F r=.010f*sqrtf(-2*logf(u1*.80f+.19f)); a+=r*cosf(6.2832f*u2); b+=r*sinf(6.2832f*u2); V n=nrm(V(-a,1,-b)); V rr=rd-n*(2*dot(rd,n)); if(rr.y<.002f)rr.y=.002f; rr=nrm(rr); F ci=cl(-dot(rd,n)); F fr=.021f+.979f*powf(1-ci,5); F dd; V rc=trace(p,rr,1,seed,dd); {F m=max(rc.x,max(rc.y,rc.z)); if(m>9)rc=rc*(9/m);}
  F e=lmap(p.x+a*4,p.z+b*4); V sc=V(.105f,.052f,.017f)*(e*(.95f+1.2f*(a*.6f-b*.8f)))+V(.0011f,.0021f,.0036f)+V(.17f,.15f,.13f)*max(rb*.8f-ra*.5f,0.f)*(.35f+min(e,1.2f));
  V c=rc*fr+sc*(1-fr); F fog=1-expf(-max(far-60.f,0.f)*.0028f); if(ro.y>30)fog=0; c=mix(c,V(.0105f,.0135f,.0215f),fog*.85f); return mix(c,col,hf)+em; }
 return sky(rd,depth?.12f:1.f)+em;}
struct Cam{V p;F yaw,pit,fov,foc,ap;};
static Cam mixc(Cam a,Cam b,F u,F up){Cam c;c.p=mix(a.p,b.p,u);F la=logf(a.p.y),lb=logf(b.p.y);c.p.y=expf(mix(la,lb,u));c.yaw=mix(a.yaw,b.yaw,u);c.pit=mix(a.pit,b.pit,up);c.fov=mix(a.fov,b.fov,u);c.foc=0;c.ap=mix(a.ap,b.ap,u);return c;}
Cam camera(F t){ // hold close, rise, hold over all 672, go down to one patch, up again as the lake empties, down to the two
 struct Kf{F t;Cam c;}; const F P=-1.5707f;
 Kf k[]={{0,{V(3.35f,3.5f,20.6f),0,-.185f,.80f,0,.018f}},{T_RISE0,{V(3.35f,3.1f,18.5f),0,-.185f,.80f,0,.018f}},{T_RISE1,{V(0,243,4),0,P,.62f,0,0}},{T_MARK,{V(0,240,3.5f),0,P,.62f,0,0}},
  {T_MID0,{V(FX,33,FZ+2.2f),0,P,.62f,0,0}},{T_MID1,{V(FX,38,FZ+2.2f),0,P,.62f,0,0}},{T_UP,{V(0,176,.02f),0,P,.62f,0,0}},{T_DOWN0,{V(0,165,.02f),0,P,.62f,0,0}},{T_DOWN1,{V(0,1.75f,13.0f),0,-.045f,.80f,0,.012f}},{T_PULL,{V(0,1.25f,11.5f),0,-.020f,.80f,0,.012f}},{T_END+1.5f,{V(0,3.6f,20.5f),0,-.075f,.80f,0,.010f}}};
 int n=sizeof k/sizeof k[0],i=0; while(i<n-2&&t>=k[i+1].t)i++; F u=(t-k[i].t)/(k[i+1].t-k[i].t); bool slow=(i==2||i==4||i==6); F v=slow?sm(0,1,u):smr(0,1,u); F up=v; if(i==1)up=smr(0,.80f,u); Cam c=mixc(k[i].c,k[i+1].c,v,up); if(i==7){F q=smr(0,.86f,u); c.p.z=mix(k[7].c.p.z,k[8].c.p.z,q); c.pit=-atan2f(c.p.y-1.165f,c.p.z);} return c;}
int main(int c,char**v){ int W=atoi(v[1]),H=atoi(v[2]),SPP=atoi(v[3]); F t0=atof(v[4]),t1=atof(v[5]),dt=atof(v[6]);
 if(c>7){FILE*f=fopen(v[7],"r"); if(f){if(fscanf(f,"%f %f %f %f %f %f %f %f %f %f %f %f %f %f %f",&T_RISE0,&T_RISE1,&T_MARK,&T_CUT0,&T_CUT1,&T_DOWN0,&T_DOWN1,&T_PULL,&T_END,&T_MID0,&T_MID1,&T_UP,&T_GOOD,&T_BAD,&T_JOIN)!=15)return 2;fclose(f);}}
 layout(); int nl=0;for(auto&l:base)nl+=l.lit; fprintf(stderr,"lamps %zu lit %d unlit %zu\n",base.size(),nl,base.size()-nl);
 vector<V> im(W*H); vector<unsigned char> out(W*H*3);
 int n=(int)lroundf((t1-t0)/dt); for(int f=0;f<max(n,1);f++){ F t=t0+f*dt; state(t); ripgrid(); Cam K=camera(t); LIFT=1+2.6f*sm(40,170,K.p.y); int alive=0;for(auto&s:st)alive+=s.lit>0.05f;
  V fw(sinf(K.yaw)*cosf(K.pit),sinf(K.pit),-cosf(K.yaw)*cosf(K.pit)),rt(cosf(K.yaw),0,sinf(K.yaw)),up=cross(rt,fw); F th=tanf(K.fov/2); 
  F foc= (t<T_DOWN0? 13.f:12.6f); V tg= t<T_DOWN0?V(3.25f,.5f,6.3f):V(0,.6f,0); foc=max(dot(tg-K.p,fw),4.f); F ap=K.ap; int fr=(int)lroundf(t*240);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ V s; F lo=1e9,hi=-1e9; int used=0; unsigned sd=hs(y*W+x+fr*0u)+hs(fr)*3u; F ox=h1(x+y*W,fr),oy=h1(x+y*W,fr+9);
   for(int k=0;k<SPP;k++){ if(k==3&&hi-lo<.035f)break; F jx=fmodf(ox+k*.754877666f,1),jy=fmodf(oy+k*.569840296f,1); F px=((x+jx)*2-W)/H*th,py=-((y+jy)*2-H)/(F)H*th; V d=fw+rt*px+up*py; V o=K.p; if(ap>0.004f){F a=6.2832f*(ox+k*.618034f),r=ap*sqrtf(fmodf(k+oy,(F)SPP)/SPP); V q=rt*(r*cosf(a))+up*(r*sinf(a)); V fp=o+d*foc; o=o+q; d=fp-o;} d=nrm(d); unsigned se=sd+k*977u; F dd; V c=trace(o,d,0,se,dd); F m=max(c.x,max(c.y,c.z)); if(!(m<=9))c=c*(9/max(m,9.f)); s=s+c; used++; F q=sqrtf(sqrtf(max(c.x+c.y+c.z,0.f)*.33f)); q=q*q; lo=min(lo,q);hi=max(hi,q);}
   im[y*W+x]=s*(1.f/used);}
  // bloom at quarter size, three widths
  int w=W/4,h=H/4; vector<V> q(w*h); 
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){V s;for(int j=0;j<4;j++)for(int i=0;i<4;i++)s=s+im[(y*4+j)*W+x*4+i];q[y*w+x]=s*(1/16.f);}
  auto blur=[&](vector<V> a,F sg){int r=ceilf(sg*2.6f);vector<F>g(r+1);F S0=0;for(int i=0;i<=r;i++){g[i]=expf(-i*i/(2*sg*sg));S0+=i?2*g[i]:g[i];}for(auto&z:g)z/=S0;vector<V>b(w*h);
   #pragma omp parallel for
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){V s;for(int i=-r;i<=r;i++)s=s+a[y*w+min(max(x+i,0),w-1)]*g[abs(i)];b[y*w+x]=s;}
   #pragma omp parallel for
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){V s;for(int i=-r;i<=r;i++)s=s+b[min(max(y+i,0),h-1)*w+x]*g[abs(i)];a[y*w+x]=s;} return a;};
  F sc=W/1080.f; auto b1=blur(q,2.2f*sc),b2=blur(q,9*sc),b3=blur(q,34*sc); F ex=1.55f;
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){F a=(x+.5f)/4-.5f,b=(y+.5f)/4-.5f;int i=min(max((int)floorf(a),0),w-2),j=min(max((int)floorf(b),0),h-2);a=cl(a-i);b=cl(b-j);auto S1=[&](vector<V>&z){return mix(mix(z[j*w+i],z[j*w+i+1],a),mix(z[(j+1)*w+i],z[(j+1)*w+i+1],a),b);};
   V c=im[y*W+x]*.90f+S1(b1)*.10f+S1(b2)*.055f+S1(b3)*V(.050f,.038f,.030f); F vx=(x-W/2.f)/W,vy=(y-H/2.f)/H; c=c*(ex*(1-.55f*(vx*vx+vy*vy)));
   F gr=(h1(x+y*W,fr*3+1)+h1(x+y*W,fr*3+2)-1)*.010f; F*C=&c.x; for(int k=0;k<3;k++){F z=C[k]; z=z*(2.51f*z+.03f)/(z*(2.43f*z+.59f)+.14f); z=powf(cl(z),1/2.2f)+gr; out[(y*W+x)*3+k]=(unsigned char)(cl(z)*255+.5f);} }
  fwrite(out.data(),1,out.size(),stdout); if(f%30==0)fprintf(stderr,"t %.2f lit %d\n",t,alive); }
}
