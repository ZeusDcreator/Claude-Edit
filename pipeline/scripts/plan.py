import json,re,sys
import os,sys; W=os.path.join(os.environ.get('WORK','work'),''); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import importlib.util as _iu; _s=_iu.spec_from_file_location('plan_data',W+'plan_data.py'); _m=_iu.module_from_spec(_s); _s.loader.exec_module(_m); IMAGES,CAPTIONS=_m.IMAGES,_m.CAPTIONS
import subprocess; DUR=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',W+'vo.mp3'],capture_output=True,text=True).stdout)
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower().replace("’","'").replace("'",""))
words=[(norm(w),a,b) for seg in json.load(open(W+'vo_words.json')) for w,a,b in seg['words']]
words=[w for w in words if w[0]]
def find(phrase,cur):
    t=[norm(x) for x in phrase.split()]
    for i in range(cur,len(words)-len(t)+1):
        if all(words[i+k][0]==t[k] for k in range(len(t))): return i
    raise SystemExit(f"NOT FOUND after {cur}: {phrase}")
# gaps between words: candidate cut points
gaps=[]  # (time, gapsize)
for i in range(len(words)-1):
    gaps.append(((words[i][2]+words[i+1][1])/2, words[i+1][1]-words[i][2]))
def cut_before(i):  # cut point just before word i: middle of the gap, leaning early
    if i==0: return 0.0
    a=words[i-1][2]; b=words[i][1]; return max(a, b-0.12) if b-a<0.5 else b-0.25
cur=0; starts={}
for n in sorted(IMAGES):
    i=find(IMAGES[n][0],cur); cur=i+1; starts[n]=0.0 if n==1 else cut_before(i)
ids=sorted(IMAGES); plan=[]
for k,n in enumerate(ids):
    a=starts[n]; b=starts[ids[k+1]] if k+1<len(ids) else DUR
    assert b>a, (n,a,b)
    D=b-a; ns=max(1,round(D/3.3)); cuts=[a]
    for j in range(1,ns):
        target=a+D*j/ns
        cand=[g for g in gaps if abs(g[0]-target)<0.9 and g[0]-cuts[-1]>1.6 and b-g[0]>1.6]
        cuts.append(max(cand,key=lambda g:g[1]-abs(g[0]-target)*0.3)[0] if cand else target)
    cuts.append(b)
    foc=IMAGES[n][1]; shots=[]
    for j in range(ns):
        mode=['in','out','drift'][(k+j)%3]
        shots.append(dict(t0=round(cuts[j],3),t1=round(cuts[j+1],3),fx=foc[j%len(foc)],mode=mode,dir=1 if (k+j)%2 else -1))
    plan.append(dict(img=n,t0=round(a,3),t1=round(b,3),shots=shots,caps=[]))
cur=0
for ph,txt,sty in CAPTIONS:
    i=find(ph,cur); cur=i+1; t=words[i][1]
    im=[p for p in plan if p['t0']<=t<p['t1']][0]
    nxt=[c for c in CAPTIONS]
    im['caps'].append(dict(t0=round(t,3),text=txt,style=sty))
# caption end: min(t0+2.8, image end, next caption start-0.1) but at least 1.0s
allc=sorted([(c['t0'],p,c) for p in plan for c in p['caps']],key=lambda x:x[0])
for j,(t,p,c) in enumerate(allc):
    end=min(t+2.8,p['t1'])
    if j+1<len(allc): end=min(end,allc[j+1][0]-0.1)
    c['t1']=round(max(end,min(t+1.0,p['t1'] if p['t1']-t>=0.6 else t+1.0)),3)
json.dump(plan,open(W+'plan.json','w'),indent=1)
d=[p['t1']-p['t0'] for p in plan]; s=[x['t1']-x['t0'] for p in plan for x in p['shots']]
print('images',len(plan),'shots',len(s),'img dur min/max',round(min(d),2),round(max(d),2),'shot min/med/max',round(min(s),2),round(sorted(s)[len(s)//2],2),round(max(s),2),'caps',len(allc))
for p in plan:
    if p['t1']-p['t0']<1.5 or p['t1']-p['t0']>20: print('note',p['img'],p['t0'],p['t1'])
