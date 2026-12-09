import cv2, numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; FPS=30
IN="/usr/share/fonts/opentype/inter/"; MO="/usr/share/fonts/truetype/jetbrains-mono/"
def F(p,s): return ImageFont.truetype(p,s)
WHITE=(255,255,255,255); RED=(212,59,27,255); SOFT=(255,255,255,215)
def fit(path,text,target,track=0):
    lo,hi=10,400
    for _ in range(30):
        m=(lo+hi)/2; f=F(path,m); w=f.getlength(text)+track*(len(text)-1)
        lo,hi=(m,hi) if w<target else (lo,m)
    return F(path,round(lo))
def clamp(x): return min(1,max(0,x))
def seg(t,a,d): return clamp((t-a)/d)
def eo(t,p=4): t=clamp(t); return 1-(1-t)**p
def eio(t): t=clamp(t); return 3*t*t-2*t**3

def comp(base,img,x,y,a=1.0):
    x,y=int(round(x)),int(round(y))
    if a<=0: return
    w,h=img.size
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    im=img.crop((x0-x,y0-y,x1-x,y1-y))
    if a<1:
        arr=np.array(im); arr[...,3]=(arr[...,3]*a).astype(np.uint8); im=Image.fromarray(arr)
    base.alpha_composite(im,(x0,y0))

def parts_of(p,fill):
    return [(p,fill)] if isinstance(p,str) else p
class Txt:
    def __init__(s,parts,font,x,baseline,track=0,shadow=True,align='l',fill=WHITE,feat=None):
        parts=parts_of(parts,fill); asc,desc=font.getmetrics()
        adv=[(t,c,font.getlength(t,features=feat) if feat else font.getlength(t)) for t,c in parts]
        n=sum(len(t) for t,_,_ in adv)
        tw=sum(a for _,_,a in adv)+track*max(0,n-1)
        s.w=int(tw)+6; s.h=asc+desc; s.track=track
        s.x=x if align=='l' else (x-tw if align=='r' else x-tw/2); s.top=baseline-asc
        s.img=Image.new("RGBA",(s.w,s.h),(0,0,0,0)); d=ImageDraw.Draw(s.img)
        s._draw(d,0,asc,font,adv,feat,None)
        s.shadow=None
        if shadow:
            pad=50; a=Image.new("L",(s.w+2*pad,s.h+2*pad),0); d2=ImageDraw.Draw(a)
            s._draw(d2,pad,pad+asc+3,font,adv,feat,255)
            big=np.array(a.filter(ImageFilter.GaussianBlur(14)),np.float32)/255*0.60
            tight=np.array(a.filter(ImageFilter.GaussianBlur(4)),np.float32)/255*0.35
            al=np.clip(big+tight,0,0.85)
            sh=np.zeros((a.size[1],a.size[0],4),np.uint8); sh[...,3]=(al*255).astype(np.uint8); sh[...,:3]=(8,5,3)
            s.shadow=(Image.fromarray(sh),pad)
    def _draw(s,d,x0,base,font,adv,feat,force):
        cx=x0
        for t,c,a in adv:
            fill=force if force is not None else c
            if s.track:
                for ch in t:
                    d.text((cx,base),ch,font=font,fill=fill,anchor="ls",features=feat); cx+=font.getlength(ch)+s.track
            else:
                d.text((cx,base),t,font=font,fill=fill,anchor="ls",features=feat); cx+=a
    def shade(s,base,p,a=1): 
        if s.shadow: comp(base,s.shadow[0],s.x-s.shadow[1],s.top-s.shadow[1],p*a)
    def up(s,base,p,a=1,dx=0,dy=0):       # rise from behind a mask
        if p<=0: return
        s.shade(base,p,a)
        off=int(s.h*(1-p)); tmp=Image.new("RGBA",(s.w,s.h),(0,0,0,0)); tmp.alpha_composite(s.img,(0,off))
        comp(base,tmp,s.x+dx,s.top+dy,min(1,p*2.2)*a)
    def fade(s,base,p,a=1,rise=22):       # soft fade + small lift
        if p<=0: return
        s.shade(base,p,a); comp(base,s.img,s.x,s.top+rise*(1-p),p*a)
    def wipe(s,base,p,a=1):
        if p<=0: return
        s.shade(base,p,a); w=max(1,int(s.w*p)); comp(base,s.img.crop((0,0,w,s.h)),s.x,s.top,min(1,p*3)*a)

def rect(base,x0,y0,x1,y1,fill,a=1.0,radius=0,outline=None,width=2):
    w,h=int(x1-x0)+2,int(y1-y0)+2
    if w<=0 or h<=0: return
    S=3; im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    box=(0,0,(w-2)*S,(h-2)*S)
    if radius: d.rounded_rectangle(box,radius=radius*S,fill=fill,outline=outline,width=width*S)
    else: d.rectangle(box,fill=fill,outline=outline,width=width*S)
    comp(base,im.resize((w,h),Image.LANCZOS),x0,y0,a)

class Glass:
    def __init__(s,x,y,w,h,radius=34,tint=(18,12,8),ta=0.52,border=(255,255,255,70)):
        s.x,s.y,s.w,s.h=x,y,w,h; s.tint=tint; s.ta=ta
        S=3; m=Image.new("L",(w*S,h*S),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*S-1,h*S-1),radius=radius*S,fill=255)
        s.mask=m.resize((w,h),Image.LANCZOS)
        b=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); ImageDraw.Draw(b).rounded_rectangle((0,0,w*S-1,h*S-1),radius=radius*S,outline=border,width=2*S)
        s.border=b.resize((w,h),Image.LANCZOS)
    def draw(s,base,a):
        if a<=0: return
        reg=base.crop((s.x,s.y,s.x+s.w,s.y+s.h)).convert("RGB")
        arr=cv2.GaussianBlur(np.array(reg),(0,0),22).astype(np.float32)
        arr=arr*(1-s.ta)+np.array(s.tint,np.float32)*s.ta
        im=Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
        m=np.array(s.mask,np.float32)*a; im.putalpha(Image.fromarray(m.astype(np.uint8)))
        base.alpha_composite(im,(s.x,s.y)); comp(base,s.border,s.x,s.y,a)

def wrap(text,font,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if font.getlength(t)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines

# ---------- icons (thin line, 4x supersampled) ----------
def icon(name,size=96,col=(255,255,255),sw=3.2):
    S=4; N=96; im=Image.new("RGBA",(N*S,N*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    c=col+(235,); lw=int(sw*S)
    def L(pts,close=False):
        pts=[(x*S,y*S) for x,y in pts]
        if close: pts=pts+[pts[0]]
        d.line(pts,fill=c,width=lw,joint="curve")
        for p in pts: d.ellipse((p[0]-lw/2,p[1]-lw/2,p[0]+lw/2,p[1]+lw/2),fill=c)
    def E(x0,y0,x1,y1): d.ellipse((x0*S,y0*S,x1*S,y1*S),outline=c,width=lw)
    def A(x0,y0,x1,y1,a0,a1): d.arc((x0*S,y0*S,x1*S,y1*S),a0,a1,fill=c,width=lw)
    def R(x0,y0,x1,y1,r=6): d.rounded_rectangle((x0*S,y0*S,x1*S,y1*S),radius=r*S,outline=c,width=lw)
    if name=="tape":
        E(12,26,56,50); A(12,38,56,62,0,180); L([(12,38),(12,50)]); L([(56,38),(56,50)]); E(26,32,42,44)
        R(56,48,88,70,3)
        for i in range(5): L([(62+i*5.5,48),(62+i*5.5,56 if i%2==0 else 53)])
    elif name=="layers":
        L([(48,16),(84,34),(48,52),(12,34)],True); L([(12,48),(48,66),(84,48)]); L([(12,62),(48,80),(84,62)])
    elif name=="plan":
        R(22,22,74,74,3); L([(34,22),(34,74)]) ; R(40,32,66,48,2); L([(40,58),(66,58)]); L([(40,66),(58,66)])
        A(12,18,32,38,90,270); A(12,60,32,80,90,270)
    elif name=="swatch":
        d.pieslice((0,0,0,0),0,0,fill=None)
        for ang in (-38,0,38):
            a=math.radians(ang-90); cx,cy=40,78; r1,r2=14,64
            pts=[(cx+r1*math.cos(a-0.16),cy+r1*math.sin(a-0.16)),(cx+r2*math.cos(a-0.2),cy+r2*math.sin(a-0.2)),
                 (cx+r2*math.cos(a+0.2),cy+r2*math.sin(a+0.2)),(cx+r1*math.cos(a+0.16),cy+r1*math.sin(a+0.16))]
            L(pts,True)
        E(22,66,58,90)
    elif name=="monitor":
        R(10,16,86,64,5); L([(48,64),(48,78)]); L([(32,80),(64,80)])
        R(26,40,70,54,4); L([(26,40),(26,34),(70,34),(70,40)])
        L([(34,48),(34,54)]); L([(62,48),(62,54)])
    elif name=="calendar":
        R(14,20,82,80,7); L([(14,38),(82,38)]); L([(32,12),(32,26)]); L([(64,12),(64,26)]); L([(36,60),(45,69),(62,50)])
    elif name=="helmet":
        A(20,20,76,76,180,360); L([(20,48),(76,48)]); R(10,48,86,62,4); L([(48,24),(48,48)]); L([(36,30),(36,48)]); L([(60,30),(60,48)])
    elif name=="clip":
        R(22,18,74,84,6); R(36,10,60,26,4)
        for i,y in enumerate((42,56,70)): L([(30,y),(35,y+5),(42,y-4)]); L([(48,y),(66,y)])
    elif name=="sofa":
        R(26,26,70,52,8); R(14,44,32,72,6); R(64,44,82,72,6); R(26,48,70,68,5); L([(24,72),(24,80)]); L([(72,72),(72,80)])
    elif name=="truck":
        R(8,28,56,64,3); L([(56,40),(76,40),(88,52),(88,64),(56,64)]); E(18,60,34,76); E(62,60,78,76)
    elif name=="house":
        L([(12,46),(48,16),(84,46)]); L([(22,38),(22,80),(74,80),(74,38)]); R(40,54,56,80,2)
    return im.resize((N*size//96,N*size//96),Image.LANCZOS)

# ---------- scrim ----------
def make_scrim(y0,y1,amax,soft=140):
    a=np.zeros((H,),np.float32)
    ys=np.arange(H,dtype=np.float32)
    up=np.clip((ys-(y0-soft))/soft,0,1); dn=np.clip(((y1+soft)-ys)/soft,0,1)
    a=np.minimum(up,dn); a=a*a*(3-2*a)*amax
    arr=np.zeros((H,W,4),np.uint8); arr[...,0]=8; arr[...,1]=5; arr[...,2]=3; arr[...,3]=(a[:,None]*255).astype(np.uint8)
    return Image.fromarray(arr)

# ---------- render ----------
def render(src,out,dur,overlay,start=0.0,speed=1.0,scrim=None,scrim_t=(0.1,0.7),audio_fade=0.3,still=None,audio=True,bg=(18,20,22)):
    gen=src if callable(src) else None
    if gen: src=None
    cap=cv2.VideoCapture(src) if src else None; fr=[]
    if src is None and not gen: fr=[np.full((H,W,3),bg[::-1],np.uint8)]
    while cap is not None:
        ok,f=cap.read()
        if not ok: break
        if f.shape[:2]!=(H,W):
            sc=H/f.shape[0]; f=cv2.resize(f,None,fx=sc,fy=sc,interpolation=cv2.INTER_LANCZOS4); x0=(f.shape[1]-W)//2; f=f[:H,x0:x0+W]
        fr.append(f)
    nf=len(fr); N=int(round(dur*FPS))
    def get(i):
        pos=(start+i/FPS*speed)*30
        if speed<1:
            p=min(nf-1,pos); a=int(p); b=min(nf-1,a+1); w=p-a
            f=cv2.addWeighted(fr[a],1-w,fr[b],w,0) if w>0.02 else fr[a]
        else: f=fr[min(nf-1,int(round(pos)))]
        return f
    def frame(i):
        t=i/FPS
        base=gen(t).convert("RGBA") if gen else Image.fromarray(cv2.cvtColor(get(i),cv2.COLOR_BGR2RGB)).convert("RGBA")
        if scrim is not None: comp(base,scrim,0,0,eo(seg(t,*scrim_t),2))
        overlay(base,t); return base
    if still is not None:
        frame(int(still*FPS)).convert("RGB").save(out); return
    # audio tempo chain
    chain=[]; sp=speed
    while sp>2.0: chain.append("atempo=2.0"); sp/=2.0
    chain.append(f"atempo={sp:.4f}")
    af=",".join(chain)+f",afade=t=out:st={dur-audio_fade:.2f}:d={audio_fade}"
    if audio and src:
        cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-",
        "-ss",str(start),"-i",src,"-filter_complex",f"[1:a]{af}[a]","-map","0:v","-map","[a]","-t",str(dur),
        "-c:v","libx264","-crf","16","-preset","slow","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
    else:
        cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-t",str(dur),
        "-c:v","libx264","-crf","16","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",out]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(N):
        enc.stdin.write(np.array(frame(i).convert("RGB")).tobytes())
    enc.stdin.close(); enc.wait()
