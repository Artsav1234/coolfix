import subprocess,sys
def join(files,out,audio,xf=0.25):
    durs=[float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode()) for f in files]
    cmd=["ffmpeg","-v","error","-y"]
    for f in files: cmd+=["-i",f]
    v="[0:v]"; a="[0:a]"; fc=[]; acc=durs[0]
    for i in range(1,len(files)):
        off=acc-xf; fc.append(f"{v}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.3f}[v{i}]"); v=f"[v{i}]"
        if audio: fc.append(f"{a}[{i}:a]acrossfade=d={xf}[a{i}]"); a=f"[a{i}]"
        acc=off+durs[i]
    cmd+=["-filter_complex",";".join(fc),"-map",v]+(["-map",a,"-c:a","aac","-b:a","160k"] if audio else [])
    cmd+=["-c:v","libx264","-crf","16","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",out]
    subprocess.run(cmd,check=True); print(out,round(acc,2))
join([f"n_s{i}.mp4" for i in range(1,7)],"new_full_ad.mp4",True)
join([f"n_h{i}.mp4" for i in range(1,6)],"new_ad_v2.mp4",False)
