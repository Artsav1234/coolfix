import sys, subprocess, json
import numpy as np
from PIL import Image
import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'images')+'/'
src,out,panel,dy,dur,phase=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
img=Image.open(D+src).convert('RGB'); S=2
big=img.resize((img.width*S,img.height*S),Image.LANCZOS)
W,H,FPS=1080,1920,30
x_lo,x_hi,y_lo,y_hi=panel; ph=y_hi-y_lo
Z0,Z1=1.10,1.15; VOUT=70.0   # output px/s, constant horizontal speed, left -> right
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
N=int(FPS*dur)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(3)
for i in range(N):
    t=i/FPS; u=i/(N-1)
    z=Z0+(Z1-Z0)*u; h=ph/z; w=h*W/H
    left=x_lo+ VOUT*(w/W)*t              # constant velocity in output space
    left=min(left,x_hi-w)
    top=y_lo+dy*(1-0)  # fixed vertical position (no vertical drift)
    top=min(max(top,y_lo),y_hi-h)
    s=w/W*S
    fr=big.transform((W,H),Image.AFFINE,(s,0,left*S,0,s,top*S),resample=Image.BICUBIC)
    a=np.asarray(fr).astype(np.float32)
    d=(xx/W*0.6+(1-yy/H)*0.4); band=np.exp(-((d-(0.15+0.7*u+phase))**2)/0.05)
    a=a*(1+0.010*np.sin(2*np.pi*(u+phase)))+(0.035*band)[...,None]*np.array([1.0,0.93,0.80],dtype=np.float32)*255*0.35
    a+=rng.normal(0,0.9,a.shape[:2]).astype(np.float32)[...,None]
    p.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
