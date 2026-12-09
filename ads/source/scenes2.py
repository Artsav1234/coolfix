import sys
from lib import *
from scenes import S,LEFT,RIGHT,f_title,MONO_R,MONO_B,line_h,logo,price_block
NOA=dict(audio=False)

def h1():
    dy=160
    tf=f_title("Сколько стоит",884); sf=fit(IN+"Inter-Regular.otf","Открытые цены. Вы знаете, за что платите.",794)
    lf=MONO_B(26); lt="ДИЗАЙН ИНТЕРЬЕРА · КИШИНЁВ"; tr=(548-lf.getlength(lt))/(len(lt)-1)
    label=Txt(lt,lf,LEFT,306+dy,track=tr)
    lines=[Txt(t,tf,78,b+dy) for t,b in (("Сколько стоит",448),("дизайн",572),("квартиры?",696))]
    sub=Txt("Открытые цены. Вы знаете, за что платите.",sf,181,792+dy)
    def ov(b,t):
        label.wipe(b,eo(seg(t,0.10,0.55),3))
        for k,l in enumerate(lines): l.up(b,eo(seg(t,0.30+0.14*k,0.80)))
        p=eo(seg(t,1.05,0.45),3)
        if p>0: rect(b,76,775+dy,76+78*p,779+dy,RED)
        sub.up(b,eo(seg(t,1.15,0.70)))
        line_h(b,81,987,812+dy,eo(seg(t,1.25,0.85),3))
    return dict(src=S+"v1.mov",dur=3.5,speed=8.0667/3.5,overlay=ov,scrim=make_scrim(400,1060,0.25),**NOA)

def h2():
    lab=Txt("ДИЗАЙН-ПРОЕКТ · КВАРТИРА 55 М²",MONO_R(30),LEFT,560,track=6)
    pf=F(IN+"Inter-Bold.otf",60); nf=F(IN+"Inter-Black.otf",330); ef=F(IN+"Inter-Bold.otf",120)
    pre=Txt("ОТ",pf,LEFT,880); nx=LEFT+pf.getlength("ОТ")+26
    num=Txt("900",nf,nx,880,feat=["tnum"]); ex=nx+nf.getlength("900",features=["tnum"])+20
    eur=Txt("€",ef,ex,880)
    sf=F(IN+"Inter-Regular.otf",42)
    s1=Txt("Стоимость дизайн-проекта, не ремонта.",sf,LEFT,990,fill=WHITE)
    def ov(b,t):
        lab.wipe(b,eo(seg(t,0.15,0.6),3))
        p=eo(seg(t,0.45,0.45),3)
        if p>0: rect(b,LEFT,590,LEFT+150*p,594,RED)
        pre.fade(b,eo(seg(t,0.55,0.5)),rise=14)
        num.up(b,eo(seg(t,0.65,0.9)))
        eur.fade(b,eo(seg(t,1.1,0.6)),rise=14)
        line_h(b,LEFT,RIGHT,935,eo(seg(t,1.4,0.8),3),a=120)
        s1.fade(b,eo(seg(t,1.7,0.6)),rise=16)
    return dict(src=S+"v2.mov",dur=4.0,speed=1.0,overlay=ov,scrim=make_scrim(500,1040,0.38),**NOA)

def h3():
    y0=400
    lab=Txt("В ПРОЕКТ ВХОДИТ",MONO_R(30),LEFT,y0,track=8)
    items=[("plan","Планировка"),("monitor","3D-визуализации"),("layers","Рабочие чертежи"),("clip","Полный список материалов")]
    rh=118; cy0=y0+70; ch=30+rh*4+10
    glass=Glass(70,cy0,930,ch)
    tf=F(IN+"Inter-SemiBold.otf",44); nf=F(MO+"JetBrainsMono-Regular.ttf",26)
    rows=[]
    for i,(ic,tx) in enumerate(items):
        cy=cy0+30+rh*(i+0.5)
        rows.append((icon(ic,84),cy,Txt(f"0{i+1}",nf,258,cy+9,shadow=False,fill=SOFT),Txt(tx,tf,330,cy+15,shadow=False)))
    nf2=F(IN+"Inter-Italic.otf",34)
    note=["Всё необходимое, чтобы строители могли","реализовать ремонт по готовому проекту."]
    ny=cy0+ch+80; nl=[Txt(l,nf2,112,ny+k*44,fill=SOFT) for k,l in enumerate(note)]
    def ov(b,t):
        lab.wipe(b,eo(seg(t,0.15,0.6),3))
        p=eo(seg(t,0.45,0.45),3)
        if p>0: rect(b,LEFT,y0+22,LEFT+150*p,y0+26,RED)
        glass.draw(b,eo(seg(t,0.5,0.5),2))
        for i,(ic,cy,n,tx) in enumerate(rows):
            s=0.9+0.8*i; p=eo(seg(t,s,0.6),3)
            if p<=0: continue
            if i>0: rect(b,112,cy0+30+rh*i,960,cy0+30+rh*i+1,(255,255,255,255),0.22*p)
            comp(b,ic,118,cy-42+16*(1-p),p); rect(b,226,cy-36,228,cy+36,(255,255,255,255),0.30*p)
            n.fade(b,p,rise=14); tx.fade(b,p,rise=16)
        s=0.9+0.8*4+0.1; p=eo(seg(t,s,0.6),3)
        if p>0:
            rect(b,80,ny-32,86,ny-32+100*p,WHITE,0.85)
            for k,l in enumerate(nl): l.fade(b,eo(seg(t,s+0.1+0.12*k,0.6)),rise=14)
    return dict(src=S+"v3.mov",dur=6.0,speed=5.0/6.0,overlay=ov,scrim=make_scrim(380,1300,0.42),**NOA)

def h4():
    pf=F(IN+"Inter-Bold.otf",74)
    l1=Txt("Партнёрские скидки",pf,LEFT-2,590); l2=Txt([("возвращают часть",RED)],pf,LEFT-2,680); l3=Txt("стоимости проекта.",pf,LEFT-2,770)
    bf=F(IN+"Inter-Black.otf",150); mf=MONO_R(26)
    c1=Txt("30+",bf,LEFT,1060,feat=["tnum"]); c1l=Txt("ПРОЕКТОВ",mf,LEFT+4,1115,track=6)
    c2=Txt("10+",bf,560,1060,feat=["tnum"]); c2l=Txt("ЛЕТ ОПЫТА",mf,564,1115,track=6)
    def ov(b,t):
        p=eo(seg(t,0.15,0.5),3)
        if p>0: rect(b,LEFT,470,LEFT+150*p,474,WHITE,0.85)
        for k,l in enumerate((l1,l2,l3)): l.up(b,eo(seg(t,0.3+0.14*k,0.8)))
        line_h(b,LEFT,RIGHT,880,eo(seg(t,1.3,0.8),3),a=120)
        c1.up(b,eo(seg(t,1.7,0.8))); c1l.fade(b,eo(seg(t,2.0,0.5)),rise=10)
        c2.up(b,eo(seg(t,2.0,0.8))); c2l.fade(b,eo(seg(t,2.3,0.5)),rise=10)
    return dict(src=S+"v4.mov",dur=5.0,start=1.5,speed=1.0,overlay=ov,scrim=make_scrim(430,1160,0.50),**NOA)

def h5():
    lg=logo(); lg=lg.resize((int(lg.width*1.5),int(lg.height*1.5)),Image.LANCZOS)
    tf=F(IN+"Inter-Regular.otf",46)
    t1=Txt("Квартиры, дома и коммерция.",tf,LEFT,640,shadow=False)
    mf=MONO_R(30); t2=Txt("НАПИШИТЕ В ДИРЕКТ",mf,LEFT+44,800,track=7,shadow=False)
    bf=F(IN+"Inter-Black.otf",112); t3=Txt("«ПРОЕКТ»",bf,LEFT+44,930,shadow=False)
    t4=Txt("MIK.MD",MONO_R(30),LEFT,1100,track=6,shadow=False,fill=(255,255,255,170))
    def ov(b,t):
        comp(b,lg,LEFT,440,eo(seg(t,0.1,0.6),2))
        t1.fade(b,eo(seg(t,0.45,0.6)),rise=16)
        line_h(b,LEFT,RIGHT,700,eo(seg(t,0.7,0.8),3),a=90)
        p=eo(seg(t,1.0,0.7),3)
        if p>0:
            w=int(920*p); rect(b,80,740,80+w,1000,RED,1.0,radius=0)
        if p>0.8:
            a=eo(seg(t,1.5,0.5)); t2.fade(b,a,rise=10); t3.fade(b,a,rise=14)
        t4.fade(b,eo(seg(t,1.9,0.5)),rise=10)
    return dict(src=None,dur=4.0,speed=1.0,overlay=ov,scrim=None,bg=(20,19,18),**NOA)

if __name__=="__main__":
    n=sys.argv[1]; cfg=globals()["h"+n]()
    if len(sys.argv)>2: render(out=f"still_h{n}_{sys.argv[2]}.png",still=float(sys.argv[2]),**cfg)
    else: render(out=f"h{n}.mp4",**cfg)
