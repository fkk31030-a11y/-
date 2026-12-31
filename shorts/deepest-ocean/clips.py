"""assets/clips_src/*.mp4 (24 fps) -> clips/<name>/NNN.jpg at 48 fps, optical-flow midpoints.
Run: uv run --with opencv-python-headless --with numpy python clips.py"""
import cv2, glob, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def go(p):
    cv2.setNumThreads(1); n=os.path.basename(p)[:-4]; o=f"clips/{n}"
    if os.path.exists(o+"/.ok"): return n,"skip"
    os.makedirs(o,exist_ok=True); c=cv2.VideoCapture(p); fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); i=0; prev=None
    small=lambda f:cv2.cvtColor(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    def w(f):
        nonlocal i; i+=1; cv2.imwrite(f"{o}/{i:03d}.jpg",f,[cv2.IMWRITE_JPEG_QUALITY,93])
    gy,gx=np.mgrid[0:1920,0:1080].astype(np.float32)
    while True:
        ok,f=c.read()
        if not ok: break
        g=small(f)
        if prev is not None:
            pf,pg=prev; F=cv2.resize(fl.calc(pg,g,None),(1080,1920))*4; B=cv2.resize(fl.calc(g,pg,None),(1080,1920))*4
            a=cv2.remap(pf,gx+.5*B[...,0],gy+.5*B[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            b=cv2.remap(f,gx+.5*F[...,0],gy+.5*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            w(cv2.addWeighted(a,.5,b,.5,0))
        w(f); prev=(f,g)
    open(o+"/.ok","w").close(); return n,i
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        for r in p.map(go,sorted(glob.glob("assets/clips_src/*.mp4"))): print(*r,flush=True)
