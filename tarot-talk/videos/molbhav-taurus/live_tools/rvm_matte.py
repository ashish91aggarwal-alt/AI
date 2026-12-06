import sys, numpy as np, onnxruntime as o, subprocess, os
src, t0, dur, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
W,H=576,1024
os.makedirs(out,exist_ok=True)
p=subprocess.Popen(['ffmpeg','-v','error','-ss',t0,'-t',dur,'-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
s=o.InferenceSession('rvm.onnx')
rec=[np.zeros([1,1,1,1],np.float32)]*4; dr=np.array([0.4],np.float32); i=0
from PIL import Image
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    x=(f.astype(np.float32)/255).transpose(2,0,1)[None]
    fgr,pha,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':dr})
    a=(pha[0,0]*255).clip(0,255).astype(np.uint8)
    rgba=np.dstack([f,a]); Image.fromarray(rgba).save(f'{out}/{i:04d}.png'); i+=1
print(i)
