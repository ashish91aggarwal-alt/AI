# own-work upbeat 124 bpm loop, 4.2 s, with a tape-stop slowdown over the last 0.3 s
import numpy as np,wave,sys
sr=48000;bpm=124;b=60/bpm;T=4.2;n=int(sr*T);x=np.zeros(n)
t=np.arange(n)/sr
def add(s,at):
  i=int(at*sr);x[i:i+len(s)]+=s[:n-i]
k=np.arange(int(0.25*sr))/sr;kick=np.sin(2*np.pi*(50+90*np.exp(-k*30))*k)*np.exp(-k*9)
h=np.arange(int(0.05*sr))/sr;hat=np.random.randn(len(h))*np.exp(-h*80)*0.25
notes=[523,659,784,659,587,740,880,740]
for i in range(int(T/b*2)):
  at=i*b/2
  if i%2==0: add(kick*0.9,at)
  else: add(hat,at)
  f=notes[i%8];s=np.arange(int(b/2*sr))/sr
  add(0.18*np.sign(np.sin(2*np.pi*f*s))*np.exp(-s*6),at)
# tape stop
st=int((T-0.3)*sr);r=np.linspace(1,0.2,n-st);idx=st+np.cumsum(r).astype(int);idx=np.clip(idx,0,n-1)
x[st:]=x[idx]*np.linspace(1,0,n-st)
x=x/np.abs(x).max()*0.8
w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype(np.int16).tobytes())
