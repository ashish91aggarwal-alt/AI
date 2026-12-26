"""Steady clip from finished pictures. usage: sclip.py shot n0 n1 step out.mp4"""
import sys,subprocess,numpy as np,cv2,time,splat,cpost,post
from functools import lru_cache; from reelpost import ss
_l=post.load; post.load=lambda f:_l(f) if isinstance(f,str) else f.copy()
nm,a,b,st,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
K=lru_cache(2)(lambda i:splat.Key(f'stk/{nm}{i:03d}.exr',f'stp1/{nm}{i:03d}.exr',f'stp1/{nm}{i:03d}.npz'))
import glob,os
HAVE=sorted(int(f[-7:-4]) for f in glob.glob(f'stk/{nm}*.exr') if 'tmp' not in f and os.path.exists(f.replace('stk','stp1'))); HAVE=[h for h in HAVE if st==0 or h%st==0]
def near(i): lo=max([h for h in HAVE if h<=i] or HAVE[:1]); return lo,min([h for h in HAVE if h>i] or [lo])
W,H=1080,1920; G=np.random.default_rng(1).normal(0,1,(H+200,W+200)).astype(np.float32); G=np.round(cv2.GaussianBlur(G,(0,0),.7)*2.3*1.3).astype(np.int16)
ONLY=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
if ONLY:
    R=[]
    for i in ONLY: k,k2=near(i); z=np.load(f'stc/{nm}{i:03d}.npz'); im,_,h=splat.frame(K(k),K(k2),(i-k)/max(k2-k,1),z['cam'],z['ball'],float(z['fov']),float(z['foc'])); R.append(cv2.resize(cpost.finish(im.astype('f'),0,.5+.4*float(z['day']),0),(540,960),interpolation=3)); print(i,k,k2,h,flush=True)
    cv2.imwrite(out,np.hstack(R)); sys.exit()
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(),stdin=subprocess.PIPE); t0=time.time(); hs=[]
for i in range(a,b):
    k,k2=near(i); z=np.load(f'stc/{nm}{i:03d}.npz'); im,_,h=splat.frame(K(k),K(k2),(i-k)/max(k2-k,1),z['cam'],z['ball'],float(z['fov']),float(z['foc'])); hs.append(h); d=float(z['day'])
    f=cpost.finish(im.astype('f'),0,.5+.4*d,0); g=np.random.default_rng(i).integers(0,200,2); g=G[g[0]:,g[1]:][:H,:W]; p.stdin.write(cv2.add(f,cv2.merge([g]*3),dtype=cv2.CV_8U).tobytes())
p.stdin.close(); p.wait(); print('frames',b-a,'seconds',round(time.time()-t0,1),'worst hole %.2f%%'%(max(hs)*100))
