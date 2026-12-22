import numpy as np,wave
R=44100;T=10.5;n=int(R*T);x=np.zeros(n);t=np.arange(n)/R
def add(s,at,g=1):
  i=int(at*R);s=s[:n-i];x[i:i+len(s)]+=g*s
bpm=110;b=60/bpm
# soft beat bed: kick + pluck chords
for k in range(int(T/b)):
  tt=np.arange(int(0.3*R))/R
  add(np.sin(2*np.pi*(55+60*np.exp(-tt*30))*tt)*np.exp(-tt*12),k*b,0.35)
  f=[261.6,329.6,392,440][(k//4)%4]
  tt=np.arange(int(0.6*R))/R
  add((np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*2*f*tt))*np.exp(-tt*5),k*b+b/2,0.12)
env=np.ones(n);fs=8.5;env[t>fs]=np.clip(1-(t[t>fs]-fs)/2.0,0,1);x*=env
# whoosh 2.0
tt=np.arange(int(0.5*R))/R;nz=np.random.randn(len(tt));
from numpy.fft import rfft,irfft
w=np.convolve(nz,np.ones(30)/30,'same')*np.sin(np.pi*tt/0.5);add(w,2.0,0.6)
# click 2.5
tt=np.arange(int(0.04*R))/R;add(np.random.randn(len(tt))*np.exp(-tt*200)+np.sin(2*np.pi*2000*tt)*np.exp(-tt*150),2.5,0.6)
# spin ticks 3-8 slowing
tk=3.0
while tk<8.0:
  tt=np.arange(int(0.02*R))/R;add(np.sin(2*np.pi*1500*tt)*np.exp(-tt*300),tk,0.25)
  tk+=0.05+0.2*((tk-3)/5)**2
for s in [7.2,7.7]:
  tt=np.arange(int(0.08*R))/R;add(np.sin(2*np.pi*180*tt)*np.exp(-tt*50),s,0.5)
# ding 8.05
tt=np.arange(int(2.2*R))/R
add(sum(a*np.sin(2*np.pi*f*tt) for f,a in [(1318,1),(2637,.4),(3951,.2)])*np.exp(-tt*2.2),8.05,0.6)
x/=np.max(np.abs(x))*1.1
w=wave.open('a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
