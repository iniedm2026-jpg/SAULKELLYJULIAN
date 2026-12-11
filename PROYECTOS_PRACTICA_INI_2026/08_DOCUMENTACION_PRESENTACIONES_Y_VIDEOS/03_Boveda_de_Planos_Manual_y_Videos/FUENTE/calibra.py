import cv2, numpy as np, subprocess, json, glob
FF=r"C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
V1="zip/BOVEDA DE PLANOS/Screen Recording 2026-12-10 092525.mp4"
caps=sorted(glob.glob("zip/BOVEDA DE PLANOS/*.png")); C={f"C{i+1:02d}":c for i,c in enumerate(caps)}
muestras={"C18":20,"C07":55,"C06":65,"C08":80,"C09":75,"C10":115,"C11":138,"C01":160,"C12":178,"C13":186,"C14":197,"C17":208,"C16":215,"C05":166.2}
def frame(t):
    b=subprocess.run([FF,"-loglevel","error","-ss",str(t),"-i",V1,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(1040,1918,3)
out={}
for k,t in muestras.items():
    im=cv2.imread(C[k]); h,w=im.shape[:2]
    f=frame(t)
    r=cv2.matchTemplate(f,im,cv2.TM_CCOEFF_NORMED) if (h<=1040 and w<=1918) else None
    _,mx,_,loc=cv2.minMaxLoc(r)
    # cabecera azul: primera fila con azul en x=300
    top=0
    for y in range(0,120):
        b,g,rr=im[y,300].tolist()
        if b>120 and rr<50 and g<110: top=y; break
    bottom=h if k=="C09" else h-70
    out[k]={"pos":loc,"score":round(mx,3),"size":[w,h],"top":top,"bottom":bottom}
    print(k,out[k])
json.dump(out,open("calibra.json","w"),indent=1)
