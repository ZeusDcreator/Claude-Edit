import sys,json,subprocess,bisect,os
import os,sys; W=os.path.join(os.environ.get('WORK','work'),''); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import rlib
f0,f1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
P=json.load(open(W+'plan.json'))
S=[(s['t0'],p,s) for p in P for s in p['shots']]; T=[x[0] for x in S]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{rlib.OW}x{rlib.OH}','-r','30','-i','-',
  '-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
for fi in range(f0,f1):
    t=fi/30; _,p,s=S[max(0,bisect.bisect_right(T,t)-1)]
    ff.stdin.write(rlib.render(p,s,t).tobytes())
    if fi%900==0: print(out,fi,flush=True)
ff.stdin.close(); ff.wait(); print('done',out,ff.returncode,flush=True)
