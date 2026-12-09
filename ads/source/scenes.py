import sys
from lib import *
S="/tmp/claude-0/s/312078080713/scratchpad/src/"
LEFT=80; RIGHT=1000
f_title=lambda text,w: fit(IN+"Inter-Bold.otf",text,w)
MONO_R=lambda s: F(MO+"JetBrainsMono-Regular.ttf",s)
MONO_B=lambda s: F(MO+"JetBrainsMono-Bold.ttf",s)

def line_h(base,x0,x1,y,p,a=110,th=2):
    w=int((x1-x0)*p)
    if w>0: rect(base,x0,y,x0+w,y+th,(255,255,255,255),a/255)

# ======================= SCENE 1 =======================
def scene1():
    dy=160
    tf=f_title("Сколько стоит",884); sf=fit(IN+"Inter-Regular.otf","Открытые цены. Вы знаете, за что платите.",794)
    lf=MONO_B(26); lt="ДИЗАЙН ИНТЕРЬЕРА · КИШИНЁВ"; tr=(548-lf.getlength(lt))/(len(lt)-1)
    hf=fit(MO+"JetBrainsMono-Medium.ttf","@mikdesign.workshop",315)
    label=Txt(lt,lf,LEFT,306+dy,track=tr)
    lines=[Txt(t,tf,78,b+dy) for t,b in (("Сколько стоит",448),("дизайн",572),("квартиры",696))]
    sub=Txt("Открытые цены. Вы знаете, за что платите.",sf,181,792+dy)
    han=Txt("@mikdesign.workshop",hf,LEFT,860+dy)
    def ov(b,t):
        label.wipe(b,eo(seg(t,0.10,0.55),3))
        for k,l in enumerate(lines): l.up(b,eo(seg(t,0.30+0.14*k,0.80)))
        p=eo(seg(t,1.05,0.45),3)
        if p>0: rect(b,76,775+dy,76+78*p,779+dy,RED)
        sub.up(b,eo(seg(t,1.15,0.70)))
        line_h(b,81,987,812+dy,eo(seg(t,1.25,0.85),3))
        han.wipe(b,eo(seg(t,1.70,0.55),3))
    return dict(src=S+"v1.mov",
        dur=3.5,speed=8.0667/3.5,overlay=ov,scrim=make_scrim(400,1060,0.25))

# ======================= SCENE 2 =======================
def scene2():
    tf=fit(IN+"Inter-Bold.otf","У нас цифры",764,-2)
    sf=fit(IN+"Inter-Regular.otf","За квадратный метр. Три пакета.",719)
    l1=Txt("У нас цифры",tf,78,690,track=-2)
    l2=Txt([("сразу",RED),(".",WHITE)],tf,78,826,track=-2)
    sub=Txt("За квадратный метр. Три пакета.",sf,LEFT,918)
    hf=MONO_R(26); han=Txt("@MIKDESIGN.WORKSHOP",hf,LEFT,1440,track=3.5); pr=Txt("ЦЕНЫ 2026",hf,RIGHT,1440,track=3.5,align='r')
    def ov(b,t):
        l1.up(b,eo(seg(t,0.15,0.75))); l2.up(b,eo(seg(t,0.30,0.75)))
        sub.fade(b,eo(seg(t,0.90,0.60)),rise=18)
        line_h(b,LEFT,RIGHT,985,eo(seg(t,1.05,0.80),3),a=120)
        line_h(b,LEFT,RIGHT,1385,eo(seg(t,1.30,0.80),3),a=110)
        han.fade(b,eo(seg(t,1.55,0.5)),rise=12); pr.fade(b,eo(seg(t,1.65,0.5)),rise=12)
    return dict(src=S+"v2.mov",dur=3.0,start=0,speed=1.0,overlay=ov,scrim=make_scrim(560,1460,0.30))

# ======================= package scenes =======================
def price_block(prefix,num,baseline,x=LEFT):
    pf=F(IN+"Inter-Bold.otf",50); nf=F(IN+"Inter-Black.otf",262); sf=F(IN+"Inter-Bold.otf",62)
    tn=["tnum"]
    pre=Txt(prefix,pf,x,baseline)
    nx=x+pf.getlength(prefix)+22
    numt=Txt(num,nf,nx,baseline,feat=tn)
    sx=nx+nf.getlength(num,features=tn)+26
    suf=Txt("€ / м²",sf,sx,baseline)
    return pre,numt,suf

def card_rows(items,card_y,rh=108,font=None,lh=42):
    font=font or F(IN+"Inter-Regular.otf",35)
    n=len(items); ch=44+rh*n+16
    glass=Glass(70,card_y,930,ch)
    rows=[]
    for i,(ic,text) in enumerate(items):
        cy=card_y+44+rh*(i+0.5)
        icn=icon(ic,80)
        lines=text if isinstance(text,(list,tuple)) else wrap(text,font,690)
        base0=cy-(len(lines)-1)*lh/2+11
        tx=[Txt(l,font,262,base0+k*lh,shadow=False) for k,l in enumerate(lines)]
        rows.append((icn,(120,cy-40),cy,tx))
    return glass,rows,ch

def pill(text,x,y,dark=True):
    f=F(IN+"Inter-Bold.otf",27); tr=3.2
    t=Txt(text,f,0,0,track=tr,shadow=False,fill=(46,34,26,255) if dark else WHITE)
    w=t.w+68; h=62
    return t,w,h

def package(video,dur,label,price,desc,items,y0,scrim_a,note=None,badge=None,speed=1.0,start=0.0,final=None,extra=None):
    lf=MONO_R(30)
    lab=Txt(label,lf,LEFT,y0+42,track=8.5)
    pre,numt,suf=price_block("ОТ",price,y0+310)
    df=F(IN+"Inter-Regular.otf",38)
    dl=desc if isinstance(desc,(list,tuple)) else wrap(desc,df,900)
    dls=[Txt(l,df,LEFT,y0+388+k*50,shadow=True,fill=WHITE) for k,l in enumerate(dl)]
    card_y=y0+388+(len(dl)-1)*50+90
    glass,rows,ch=card_rows(items,card_y)
    ptxt,pw,ph=pill("ЧТО ВХОДИТ В ПАКЕТ:",0,0)
    notes=[]
    if note:
        nf=F(IN+"Inter-Italic.otf",33); nl=wrap(note,nf,860)
        ny=card_y+ch+72
        notes=[Txt(l,nf,112,ny+k*42,fill=SOFT) for k,l in enumerate(nl)]
        note_bar=(80,ny-30,len(nl)*42+10)
    bd=None
    if badge:
        bf=F(IN+"Inter-Bold.otf",24)
        bt=Txt(badge,bf,0,0,track=2.5,shadow=False)
        bd=(bt,bt.w+52,54)
    T=dict(row0=2.6 if not final else 2.5,step=0.55 if not final else 0.7)
    def ov(b,t):
        fo=1.0
        if final: fo=1-eio(seg(t,final['out'],0.55))
        lab.wipe(b,eo(seg(t,0.20,0.6),3),a=fo)
        p=eo(seg(t,0.55,0.5),3)
        if p>0: rect(b,LEFT,y0+64,LEFT+150*p,y0+68,RED,fo)
        if bd:
            bt,bw,bh=bd; a=eo(seg(t,0.7,0.5),3)
            if a>0:
                rect(b,RIGHT-bw,y0+8,RIGHT,y0+8+bh,(0,0,0,0),a,radius=27,outline=(255,255,255,235),width=2)
                comp(b,bt.img,RIGHT-bw+26,y0+8+bh/2+9-bt.h+ (bt.h-18)/1 -0 -0 ,a) if False else None
                bt.x=RIGHT-bw+26; bt.top=y0+8+(bh-bt.h)/2; bt.fade(b,a,rise=0)
        pre.fade(b,eo(seg(t,0.65,0.5)),rise=14)
        numt.up(b,eo(seg(t,0.75,0.8)))
        suf.fade(b,eo(seg(t,1.15,0.55)),rise=14)
        for k,d in enumerate(dls): d.fade(b,eo(seg(t,1.45+0.15*k,0.6)),a=fo,rise=16)
        ga=eo(seg(t,T['row0']-0.55,0.5),2)*fo
        glass.draw(b,ga)
        if ga>0:
            pa=eo(seg(t,T['row0']-0.35,0.5))*fo
            rect(b,92,card_y-31,92+pw,card_y-31+ph,(236,226,212,255),pa,radius=31)
            ptxt.x=92+34; ptxt.top=card_y-31+(ph-ptxt.h)/2; ptxt.fade(b,pa,rise=0)
        for i,(icn,(ix,iy),cy,tx) in enumerate(rows):
            s=T['row0']+T['step']*i; p=eo(seg(t,s,0.6),3)*fo
            if p<=0: continue
            if i>0:
                rect(b,112,card_y+44+108*i,960,card_y+44+108*i+1,(255,255,255,255),0.22*p)
            comp(b,icn,ix,iy+16*(1-p),p)
            rect(b,226,cy-32,228,cy+32,(255,255,255,255),0.30*p)
            for tl in tx: tl.fade(b,p,rise=16)
        if note:
            s=T['row0']+T['step']*len(rows)+0.3; p=eo(seg(t,s,0.6),3)
            if p>0:
                rect(b,80,note_bar[1],86,note_bar[1]+note_bar[2]*p,WHITE,0.85)
                for k,nl_ in enumerate(notes): nl_.fade(b,eo(seg(t,s+0.1+0.12*k,0.6)),rise=14)
        if final: final['draw'](b,t)
    sc=make_scrim(330,1480,scrim_a)
    if extra: sc=Image.alpha_composite(sc,make_scrim(*extra))
    return dict(src=video,dur=dur,start=start,speed=speed,overlay=ov,scrim=sc)

def scene3():
    items=[("tape",["Замеры и варианты","планировки"]),("layers",["Планы мебели, полов,","потолков, света и сантехники"]),
           ("plan",["Чертежи стен и список","материалов"]),("swatch",["Коллажи будущего интерьера","без 3D"])]
    return package(S+"v3.mov",6.0,"ПАКЕТ 01 — BASIC","11",["Всё необходимое для ремонта","без полноценного дизайн-проекта."],
        items,y0=330,scrim_a=0.42,speed=5.0/6.0,
        note="Всё необходимое, чтобы строители могли реализовать ремонт по готовому проекту.")

def scene4():
    items=[("monitor",["3D-визуализации","всех помещений"]),("calendar",["2 выезда на объект","(по 8 часов)"]),
           ("swatch",["Подбор материалов","в салонах (до 8 часов)"]),("helmet",["Консультации для строителей","по проекту"])]
    return package(S+"v4.mov",6.5,"ПАКЕТ 02 — STANDARD","19",["Всё из пакета Basic, плюс 3D-визуализация","и поддержка на ремонте."],
        items,y0=360,scrim_a=0.50,speed=8.0/6.5,badge="ВЫБИРАЮТ ЧАЩЕ",extra=(700,880,0.55,90))

def scene5():
    items=[("clip",["Авторский надзор","и контроль качества работ"]),("helmet",["Проверка каждого","этапа ремонта"]),
           ("sofa",["Подбор мебели,","освещения и декора"]),("truck",["Контроль доставки","и монтажа мебели"])]
    pf=F(IN+"Inter-Bold.otf",64); bf=F(IN+"Inter-Regular.otf",42)
    l1=Txt("Вы не остаётесь",pf,112,880); l2=Txt([("один на один",RED)],pf,112,958); l3=Txt("с ремонтом.",pf,112,1036)
    b1=Txt("Мы сопровождаем проект",bf,112,1128,fill=SOFT); b2=Txt("до последней детали.",bf,112,1182,fill=SOFT)
    def draw(b,t):
        s=6.1; p=eo(seg(t,s,0.6),3)
        if p>0: rect(b,80,826,86,826+404*p,WHITE,0.85)
        for k,l in enumerate((l1,l2,l3)): l.up(b,eo(seg(t,s+0.15+0.14*k,0.8)))
        for k,l in enumerate((b1,b2)): l.fade(b,eo(seg(t,s+0.75+0.15*k,0.7)),rise=16)
    return package(S+"v5.mov",8.0,"ПАКЕТ 03 — PREMIUM","23",
        ["Всё из пакета Standard + полное","сопровождение ремонта до","финального результата."],
        items,y0=330,scrim_a=0.55,final=dict(out=5.5,draw=draw))

# ======================= SCENE 6 =======================
def logo():
    S3=3; w,h=226,56; im=Image.new("RGBA",(w*S3,h*S3),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,w*S3-1,h*S3-1),outline=(255,255,255,255),width=3*S3)
    d.text((14*S3,(h-6)*S3),"MIK",font=F(IN+"Inter-ExtraBold.otf",40*S3),fill=WHITE,anchor="ls")
    x=100*S3
    d.text((x,26*S3),"DESIGN",font=F(IN+"Inter-ExtraBold.otf",23*S3),fill=WHITE,anchor="ls")
    d.text((x,47*S3),"WORKSHOP",font=F(IN+"Inter-Medium.otf",19*S3),fill=WHITE,anchor="ls")
    return im.resize((w,h),Image.LANCZOS)
def scene6():
    dy=170
    lg=logo()
    lf=F(MO+"JetBrainsMono-Light.ttf",26); lab=Txt("ПРИМЕР · СРЕДНЯЯ КВАРТИРА В КИШИНЁВЕ",lf,LEFT,470+dy,track=4)
    tf=fit(IN+"Inter-Bold.otf","Квартира 57 м²",880)
    title=Txt("Квартира 57 м²",tf,LEFT-2,640+dy)
    rf=F(MO+"JetBrainsMono-Regular.ttf",40); pf=F(IN+"Inter-ExtraBold.otf",74)
    rows=[("BASIC","€969"),("STANDARD","€1 425"),("PREMIUM","€1 653")]
    rl=[]; 
    for i,(a,p) in enumerate(rows):
        bl=790+dy+i*135
        rl.append((Txt(a,rf,LEFT+8,bl-8,track=9),Txt(p,pf,RIGHT,bl,align='r'),bl+40))
    def ov(b,t):
        comp(b,lg,LEFT,340+dy,eo(seg(t,0.10,0.6),2))
        lab.wipe(b,eo(seg(t,0.30,0.7),3))
        title.up(b,eo(seg(t,0.65,0.8)))
        line_h(b,LEFT,RIGHT,690+dy,eo(seg(t,1.05,0.8),3),a=130)
        for i,(a,p,ly) in enumerate(rl):
            s=1.45+0.5*i
            a.wipe(b,eo(seg(t,s,0.5),3)); p.up(b,eo(seg(t,s+0.1,0.7)))
            if i<2: line_h(b,LEFT+60 if i else LEFT+60,RIGHT,ly,eo(seg(t,s+0.25,0.7),3),a=110)
    return dict(src=S+"v6.mov",dur=5.0,speed=1.0,overlay=ov,scrim=make_scrim(380+dy,1130+dy,0.46))

if __name__=="__main__":
    n=sys.argv[1]; cfg=globals()["scene"+n]()
    if len(sys.argv)>2: render(out=f"still{n}_{sys.argv[2]}.png",still=float(sys.argv[2]),**cfg)
    else: render(out=f"scene{n}.mp4",**cfg)
