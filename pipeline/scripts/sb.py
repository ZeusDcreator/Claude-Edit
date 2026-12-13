import sys,json,base64,re,html
import os,sys; W=os.path.join(os.environ.get('WORK','work'),''); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import rlib,cv2
P=json.load(open(W+'plan.json'))
words=[(w,a,b) for s in json.load(open(W+'vo_words.json')) for w,a,b in s['words']]
fmt=lambda t:f"{int(t//60)}:{t%60:04.1f}"
MV={'in':'slow push-in','out':'slow pull-out','drift':'lateral drift'}
cards=[]
for p in P:
    if p['caps']: t=min(p['caps'][0]['t0']+0.6,p['caps'][0]['t1']-0.05)
    else: t=(p['shots'][0]['t0']+p['shots'][0]['t1'])/2
    sh=[s for s in p['shots'] if s['t0']<=t<s['t1']] or [p['shots'][0]]
    fr=cv2.resize(rlib.render(p,sh[0],t),((384,216) if rlib.WIDE else (216,384)),interpolation=cv2.INTER_AREA)
    ok,buf=cv2.imencode('.jpg',fr,[cv2.IMWRITE_JPEG_QUALITY,72])
    narr=''.join(w for w,a,b in words if p['t0']-0.05<=a<p['t1']-0.05).strip()
    cards.append(dict(n=p['img'],a=fmt(p['t0']),b=fmt(p['t1']),d=round(p['t1']-p['t0'],1),
        shots=[f"{fmt(s['t0'])} {MV[s['mode']]} {'→' if s['dir']>0 else '←'}" if s['mode']=='drift' else f"{fmt(s['t0'])} {MV[s['mode']]}" for s in p['shots']],
        caps=[dict(t=fmt(c['t0']),x=c['text'].replace('\n',' '),s=c['style']) for c in p['caps']],
        v=narr,img='data:image/jpeg;base64,'+base64.b64encode(buf).decode()))
json.dump(cards,open(W+'cards.json','w'))
print(len(cards))
