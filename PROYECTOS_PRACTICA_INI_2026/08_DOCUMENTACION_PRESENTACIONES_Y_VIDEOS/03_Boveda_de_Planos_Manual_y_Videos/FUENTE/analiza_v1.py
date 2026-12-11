import cv2, glob, os, subprocess, numpy as np, json
FF=r"C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
V1="zip/BOVEDA DE PLANOS/Screen Recording 2026-12-10 092525.mp4"
S=0.25
caps=sorted(glob.glob("zip/BOVEDA DE PLANOS/*.png"))
tpl=[]
for i,c in enumerate(caps):
    im=cv2.imread(c, cv2.IMREAD_GRAYSCALE)
    t=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_AREA)
    tpl.append((f"C{i+1:02d}",t))
W,H=1918,1040
p=subprocess.Popen([FF,"-loglevel","error","-i",V1,"-vf","fps=2,scale=480:260,format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE)
res=[]; k=0
while True:
    b=p.stdout.read(480*260)
    if len(b)<480*260: break
    fr=np.frombuffer(b,np.uint8).reshape(260,480)
    best=("-",0.0)
    for n,t in tpl:
        if t.shape[0]>fr.shape[0] or t.shape[1]>fr.shape[1]: continue
        r=cv2.matchTemplate(fr,t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        if mx>best[1]: best=(n,mx,loc)
    res.append((k/2,best[0],round(best[1],3), best[2] if len(best)>2 else None)); k+=1
# compactar
seg=[]; 
for t,n,sc,loc in res:
    lab=n if sc>0.80 else "otro"
    if seg and seg[-1][2]==lab: seg[-1][1]=t
    else: seg.append([t,t,lab,sc,loc])
for s in seg: print(f"{s[0]:6.1f}-{s[1]:6.1f}  {s[2]}  {s[3]}  {s[4]}")
json.dump([(t,n,sc) for t,n,sc,_ in res],open("v1_match.json","w"))
