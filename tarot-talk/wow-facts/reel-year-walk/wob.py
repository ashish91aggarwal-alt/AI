"""How much the picture shakes: tracks points, removes the smooth camera path, reports leftover jitter in pixels (720 wide). usage wob.py video a:b .."""
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(cv2.resize(cv2.cvtColor(f,6),(720,1280),interpolation=3))
for r in sys.argv[2:]:
    a,b=map(int,r.split(':')); p=cv2.goodFeaturesToTrack(F[a][:900],500,.01,12); P=[p[:,0]]; ok=np.ones(len(p),bool); q=p
    for i in range(a+1,b):
        n,s,_=cv2.calcOpticalFlowPyrLK(F[i-1],F[i],q,None,winSize=(21,21)); bk,s2,_=cv2.calcOpticalFlowPyrLK(F[i],F[i-1],n,None,winSize=(21,21)); ok&=(s[:,0]==1)&(np.abs(bk-q).max((1,2))<.5); q=n; P.append(n[:,0])
    P=np.array(P)[:,ok]; acc=P[2:]-2*P[1:-1]+P[:-2]; g=np.median(acc,1); loc=acc-g[:,None]
    k=np.abs(acc).mean((1,2)); print(r,'pts',ok.sum(),'whole-picture shake %.2f px'%np.abs(g).mean(),'local wobble %.2f px'%np.abs(loc).mean(),'by phase of 3',[round(k[j::3].mean(),2) for j in range(3)])
