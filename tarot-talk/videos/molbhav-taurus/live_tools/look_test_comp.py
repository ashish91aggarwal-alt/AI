import sys, numpy as np, os
from PIL import Image, ImageFilter
look = sys.argv[1]; out = f'/tmp/lt/{look}'; os.makedirs(out, exist_ok=True)
W,H=1080,1920; SH=1560; SW=round(576*SH/1024); X0,Y0=330,H-SH+190
rng=np.random.default_rng(3); grain=rng.normal(0,1,(SH,SW)).astype(np.float32)
grain=np.array(Image.fromarray(((grain*40)+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255-0.5
def load(d,i): return Image.open(f'/tmp/lt/{d}/f_{i}.png').convert('RGBA')
for k in range(150):
    j=min(59,int(k/30*12))
    m=Image.open(f'/tmp/rvm/m/{k:04d}.png').resize((SW,SH),Image.LANCZOS)
    f=np.array(m,np.float32); rgb=f[...,:3]/255; a=f[...,3]/255
    if look=='C':
        src=Image.open(f'/tmp/rvm/m/{k:04d}.png').convert('RGB').resize((W,round(1024*W/576)),Image.LANCZOS)
        src=src.crop((0,0,W,H)); sh=Image.new('RGB',(W,H)); sh.paste(src,(260,0)); sh.paste(src.crop((0,0,260,H)).transpose(Image.FLIP_LEFT_RIGHT),(0,0)); frame=sh.convert('RGBA'); frame.alpha_composite(load('vis',j)); frame.alpha_composite(load('fg',j))
        frame.convert('RGB').save(f'{out}/{k:04d}.png'); continue
    a=np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),np.float32)/255
    if look=='A':
        # morning-light grade: warm, slightly softer contrast, lift toward the scene's cream paper
        rgb=rgb*np.array([1.04,1.0,0.92]); rgb=0.94*rgb+0.06*np.array([1.0,0.93,0.8])
        # sun rim on the frame-right edge (scene sun is right)
        sh=np.zeros_like(a); sh[:,:-10]=a[:,10:]; rim=np.clip(a-sh,0,1)
        rim=np.array(Image.fromarray((rim*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)),np.float32)/255
        rgb=rgb+rim[...,None]*np.array([0.35,0.25,0.08])
        rgb=rgb+grain[...,None]*0.04
    else:  # B printed
        im=Image.fromarray((rgb.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
        q=np.array(im,np.float32)/255; q=np.round(q*4)/4
        q=0.85*q+0.15*np.array([0.98,0.93,0.82]); q=q*(1+grain[...,None]*0.18)
        rgb=q
    rgb=rgb.clip(0,1)
    frame=load('bg',j)
    if look=='B':  # off-register ink shadow of the silhouette
        ink=np.zeros((SH,SW,4),np.uint8); ink[...,:3]=[142,27,44]; ink[...,3]=(a*200).astype(np.uint8)
        frame.alpha_composite(Image.fromarray(ink),(X0+9,Y0-6))
    lay=np.dstack([(rgb*255).astype(np.uint8),(a*255).astype(np.uint8)])
    lay=Image.fromarray(lay).crop((0,0,min(SW,W-X0),H-Y0)); frame.alpha_composite(lay,(X0,Y0))
    frame.alpha_composite(load('fg',j))
    frame.convert('RGB').save(f'{out}/{k:04d}.png')
