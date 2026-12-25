import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[l for l in open('script_hi.txt').read().split('\n') if l.strip()]
for i,l in enumerate(L):
    a,sr=k.create(l,voice='hf_alpha',speed=0.95,lang='hi'); a=np.trim_zeros(np.where(abs(a)<.004,0,a)); sf.write(f'g{i}.wav',a,sr); print(i,round(len(a)/sr,2),l[:50])
