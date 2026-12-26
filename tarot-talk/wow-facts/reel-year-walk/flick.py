"""Flicker: how much small areas change brightness back and forth beyond a smooth change; and leftover change once motion is removed. usage flick.py a.mp4 b.mp4"""
import cv2,numpy as np,sys
for v in sys.argv[1:]:
    c=cv2.VideoCapture(v); F=[]
    while 1:
        ok,f=c.read()
        if not ok: break
        F.append(cv2.resize(cv2.cvtColor(f,6),(360,640),interpolation=3))
    F=F[1:-1]; b=np.array([cv2.resize(f.astype('f'),(27,48),interpolation=3) for f in F]); d2=np.abs(b[2:]-2*b[1:-1]+b[:-2]); D=cv2.DISOpticalFlow_create(1); R=[]
    y,x=np.mgrid[0:640,0:360].astype('f')
    for a,q,e in zip(F,F[1:],F[2:]):
        f1=D.calc(q,a,None); f2=D.calc(q,e,None); A=cv2.remap(a,x+f1[...,0],y+f1[...,1],1).astype('f'); E=cv2.remap(e,x+f2[...,0],y+f2[...,1],1).astype('f'); R.append(np.abs(cv2.GaussianBlur((A+E)/2-q,(0,0),1.5))[40:-40,30:-30].mean())
    print(v,'flicker %.3f'%d2.mean(),'busiest areas %.2f'%np.percentile(d2,99.5),'shimmer after motion %.3f'%np.mean(R))
