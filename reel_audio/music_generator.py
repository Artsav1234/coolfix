import numpy as np, wave
sr=48000; DUR=38.0; N=int(sr*DUR); rng=np.random.default_rng(7)
bpm=76; beat=60/bpm; bar=4*beat
def midi(m): return 440*2**((m-69)/12)
t_all=np.arange(N)/sr
L=np.zeros(N);R=np.zeros(N)
def add(sig,start,pan=0.5):
    i=int(start*sr); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]; L[i:j]+=s*(1-pan); R[i:j]+=s*pan
def pluck(f,dur,vel=1.0):
    n=int(sr*dur); t=np.arange(n)/sr
    s=np.zeros(n)
    for k,(a,dec) in enumerate([(1,1.0),(.5,1.6),(.28,2.4),(.14,3.2),(.07,4.5)],1):
        s+=a*np.sin(2*np.pi*f*k*t*(1+0.0004*k*k))*np.exp(-t*dec*1.6)
    s*=np.minimum(1,t/0.004)
    nz=rng.normal(0,1,n)*np.exp(-t*90)*0.02
    return (s+nz)*vel
def pad(freqs,dur,vel=0.5):
    n=int(sr*dur); t=np.arange(n)/sr; s=np.zeros(n)
    for f in freqs:
        for d in (-0.15,0,0.12):
            s+=np.sin(2*np.pi*f*(1+d/100)*t+rng.uniform(0,6.28))
            s+=0.3*np.sin(2*np.pi*2*f*(1+d/100)*t+rng.uniform(0,6.28))
    s/=len(freqs)*3
    env=np.minimum(1,t/1.2)*np.minimum(1,(dur-t)/1.5)
    return s*env*vel
def bass(f,dur,vel=0.5):
    n=int(sr*dur); t=np.arange(n)/sr
    return (np.sin(2*np.pi*f*t)+0.2*np.sin(2*np.pi*2*f*t))*np.minimum(1,t/0.05)*np.exp(-t*0.6)*vel
# progression (root midi, chord tones) per bar: Cmaj7 Am7 Fmaj7 G6 | repeated, final Cmaj7
chords=[(48,[60,64,67,71]),(45,[57,60,64,67]),(41,[57,60,65,69]),(43,[59,62,67,64])]
nb=int(DUR/bar)+1
for b in range(nb):
    root,tones=chords[b%4]; st=b*bar
    last=(b==nb-1)
    add(pad([midi(x-12) for x in tones],bar+1.0,0.55),st,0.5)
    add(bass(midi(root-12),bar*1.1,0.55),st,0.5)
    # arpeggio, 8th notes
    pattern=[0,1,2,3,2,1,2,1] if b%2==0 else [0,2,1,3,1,2,3,2]
    for k,pi in enumerate(pattern):
        if b<1 and k<2: continue
        if b>=4 or k%2==0:
            note=tones[pi]+(12 if k%4==3 else 0)
            vel=0.20+0.08*((k%2)==0)
            add(pluck(midi(note),2.2,vel),st+k*beat/2,0.35+0.3*(k%3)/2)
    if b>=2 and b%2==0: add(pluck(midi(tones[-1]+12),3.0,0.14),st+beat*2.5,0.7)
# very light hat / shaker from bar 3
for b in range(3,nb):
    for k in range(8):
        tt=b*bar+k*beat/2+(beat/4 if k%2 else 0)
        if tt>DUR-3: continue
        n=int(sr*0.05); h=rng.normal(0,1,n)*np.exp(-np.arange(n)/sr*90)*(0.008 if k%2 else 0.004)
        h=np.convolve(h,np.ones(4)/4,mode="same"); add(h,tt,0.6 if k%2 else 0.4)
# reverb (stereo, decaying noise IR)
def reverb(x,decay=2.4,wet=0.32):
    n=int(sr*decay); ir=rng.normal(0,1,n)*np.exp(-np.arange(n)/sr*(6.9/decay)); ir[0]=0
    from numpy.fft import rfft,irfft
    m=len(x)+n; X=rfft(x,m); Y=irfft(X*rfft(ir,m),m)[:len(x)]
    return x*(1-wet)+Y*wet*0.35
L=reverb(L);R2=reverb(R)
R=R2
# gentle low-pass via moving average to soften
def lp(x,k=3):
    return np.convolve(x,np.ones(k)/k,mode='same')
L=lp(L);R=lp(R)
# fade in/out
fade_in=np.minimum(1,t_all/1.5); fade_out=np.minimum(1,np.maximum(0,(DUR-t_all)/2.5))
L*=fade_in*fade_out;R*=fade_in*fade_out
m=max(abs(L).max(),abs(R).max()); L/=m;R/=m
out=(np.stack([L,R],1)*0.9*32767).astype(np.int16)
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(out.tobytes());w.close()
print('ok')
