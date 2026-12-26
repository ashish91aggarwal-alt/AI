import cv2, numpy as np, cpost, sys, glob
def ss(a,b,x): x=min(max((x-a)/(b-a),0),1); return x*x*(3-2*x)
def day(nm,i):
    t=i/24; return {'A':0,'B':0,'C':ss(.7,2.3,t),'D':1,'E':1-ss(.45,2.0,t),'F':.55,'G':ss(1.7,4.6,t)}[nm]
def fin(d,nm,i): return cpost.finish(f'{d}/{nm}{i:03d}.exr',0,.5+.4*day(nm,i),0)
if __name__=='__main__':
    L=[]
    for f in sorted(glob.glob(sys.argv[1]+'/*.exr')):
        b=f.split('/')[-1]; L.append(fin(sys.argv[1],b[0],int(b[1:4])))
    n=7; L+=[L[0]*0]*(-len(L)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[k:k+n]) for k in range(0,len(L),n)]))
