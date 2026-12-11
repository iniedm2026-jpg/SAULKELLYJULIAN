import subprocess, numpy as np
FF=r"C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
V2="zip/BOVEDA DE PLANOS/Portal Interno - Home and 3 more pages - Work - Microsoft_ Edge 2026-12-10 09-38-10 (1).mp4"
W,H=1920,1040
p=subprocess.Popen([FF,"-loglevel","error","-i",V2,"-vf","fps=4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
prev=None;k=0;out=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    c1=f[135,300].tolist(); c2=f[135,1000].tolist()
    small=f[::8,::8].astype(np.int16)
    d=0 if prev is None else float(np.abs(small-prev).mean())
    prev=small
    out.append((k/4,c1,d)); k+=1
last=None
for t,c,d in out:
    tipo="SP" if c[2]>70 and c[0]<40 else ("GIS" if c[0]>120 and c[2]<90 else "otro")
    if tipo!=last or d>12: print(f"{t:6.2f} {tipo} {c} dif={d:.1f}")
    last=tipo
