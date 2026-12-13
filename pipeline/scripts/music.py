import numpy as np,wave
import os,subprocess; W=os.path.join(os.environ.get('WORK','work'),'')
SR=44100; DUR=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',W+'vo.mp3'],capture_output=True,text=True).stdout); N=int(SR*DUR)+SR
out=np.zeros((N,2),np.float32)
f=lambda m:440*2**((m-69)/12)
dark=[[50,53,57],[46,50,53],[43,46,50],[45,49,52]]   # Dm Bb Gm A
warm=[[41,45,48],[48,52,55],[50,53,57],[46,50,53]]   # F C Dm Bb
SEG=8.0; rng=np.random.default_rng(7)
t=np.arange(int(SR*(SEG+4)))/SR
env=np.minimum(1,t/2.5)*np.clip((SEG+4-t)/3.5,0,1)
k=0; pos=0.0; WARM=float(os.environ.get('WARM_AT',DUR-95))  # time (s) to switch to warm ending chords
while pos<DUR:
    ch=(warm if pos>=WARM else dark)[k%4]
    sig=np.zeros((len(t),2),np.float32)
    for m in ch+[ch[0]+12]:
        for det,pan in((-0.07,0.25),(0.07,0.75)):
            fr=f(m+det); x=sum(np.sin(2*np.pi*fr*h*t+rng.uniform(0,6.28))/h**1.6 for h in range(1,6))
            sig[:,0]+=x*(1-pan); sig[:,1]+=x*pan
    sub=np.sin(2*np.pi*f(ch[0]-12)*t)*1.4
    sig+=sub[:,None]
    sig*=(env*(1+0.15*np.sin(2*np.pi*0.18*t)))[:,None]
    a=int(pos*SR); b=min(a+len(t),N); out[a:b]+=sig[:b-a]
    pos+=SEG; k+=1
# soft low pulse in dark section (every 2 s), gone for the warm ending
pt=np.arange(int(SR*0.5))/SR; thump=(np.sin(2*np.pi*55*pt)*np.exp(-pt*9)).astype(np.float32)
for s in np.arange(4,WARM,2.0):
    a=int(s*SR); out[a:a+len(thump)]+=thump[:,None]*1.2
out=out[:int(SR*DUR)]
fade=np.ones(len(out),np.float32); fi=int(SR*4); fo=int(SR*6)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo); out*=fade[:,None]
out/=np.abs(out).max()*1.05
with wave.open(W+'music.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
