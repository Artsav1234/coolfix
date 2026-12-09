# Пересборка с замедлением: K = во сколько раз медленнее весь тайминг (появление, паузы, длительность кадра)
import sys,subprocess
import scenes as A, scenes2 as B
from lib import render
def slow(cfg,K,dur=None):
    ov=cfg["overlay"]; cfg=dict(cfg)
    newd=dur if dur else round(cfg["dur"]*K,2)
    cfg["speed"]=cfg.get("speed",1.0)*cfg["dur"]/newd; cfg["dur"]=newd
    cfg["overlay"]=lambda b,t,ov=ov: ov(b,t/K); cfg["audio"]=False
    return cfg
# (модуль, функция, K, файл)
PLAN={
 "s1":(A.scene1,1.35),"s2":(A.scene2,1.4),"s3":(A.scene3,1.6),"s4":(A.scene4,1.6),"s5":(A.scene5,1.6),"s6":(A.scene6,1.35),
 "h1":(B.h1,1.35),"h2":(B.h2,1.4),"h3":(B.h3,1.5),"h4":(B.h4,1.4),"h5":(B.h5,1.4)}
# пауза >=1.5 с после конца анимации текста в каждом пакете (конец анимации ×K + 1.5 с)
DUR={"s3":11.0,"s5":13.8}
if __name__=="__main__":
    k=sys.argv[1]; fn,K=PLAN[k]; cfg=slow(fn(),K,DUR.get(k))
    if len(sys.argv)>2:
        render(out=f"still_{k}_{sys.argv[2]}.png",still=float(sys.argv[2]),**cfg)
    else: render(out=f"n_{k}.mp4",**cfg)
