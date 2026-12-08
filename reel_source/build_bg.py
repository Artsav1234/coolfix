# 2) Склейка панорам в фон 36.5 с с растворением 0.5 с. Результат: bg.mp4
import subprocess
# (клип, сдвиг начала, начало сцены, конец сцены)  — меняйте длительности сцен здесь
segs=[('img5L',0,0,5.5),('img2R',2.8,5.5,10.5),('img3L',0,10.5,15.5),('img3R',0,15.5,20.5),('img1L',0,20.5,25.5),('img2L',0,25.5,30.5),('img5R',0,30.5,36.5)]
X=0.5; h=X/2
inputs=[];filt=[];L=[]
for i,(c,ss,a,b) in enumerate(segs):
    start=max(a-h,0) if i else 0
    end=b+h if i<len(segs)-1 else b
    l=end-start; L.append(l)
    inputs+=['-ss',str(ss),'-t',f'{l:.3f}','-i',f'segs/{c}.mp4']
    filt.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{i}]')
acc=L[0];cur='v0'
for i in range(1,len(segs)):
    filt.append(f'[{cur}][v{i}]xfade=transition=fade:duration={X}:offset={acc-X:.3f}[x{i}]')
    cur=f'x{i}';acc=acc+L[i]-X
subprocess.run(['ffmpeg','-y','-loglevel','error']+inputs+['-filter_complex',';'.join(filt),'-map','['+cur+']','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','bg.mp4'],check=True)
print('длительность',acc)
