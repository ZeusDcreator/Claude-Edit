import cv2,numpy as np,math,json
cv2.setNumThreads(1)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os,sys; W=os.path.join(os.environ.get('WORK','work'),''); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
WIDE=os.environ.get('FMT','169')=='169'   # FMT=169 (1920x1080, default) or FMT=916 (1080x1920)
OW,OH=(1920,1080) if WIDE else (1080,1920); FPS=30
SS=1 if WIDE else 2
_img={}
def src(n):
    if n not in _img:
        if len(_img)>3: _img.clear()
        _img[n]=cv2.resize(cv2.cvtColor(np.asarray(Image.open(f'{W}imgs/{n:03d}.webp').convert('RGB')),cv2.COLOR_RGB2BGR),(1920*SS,1080*SS),interpolation=cv2.INTER_LANCZOS4)
    return _img[n]
def ease(u): return u*u*(3-2*u)*0.5+u*0.5   # gentle ease, never stops dead
def camera(shot,t):
    u=min(max((t-shot['t0'])/max(shot['t1']-shot['t0'],1e-3),0),1); e=ease(u)
    m=shot['mode']; cx=shot['fx']*1920
    if m=='in': Z=1.0+0.07*e
    elif m=='out': Z=1.07-0.07*e
    else: Z=1.04; cx+=shot['dir']*(e-0.5)*0.05*1920
    if WIDE:
        Z=Z if m!='drift' else 1.07
        cx=960+(shot['fx']*1920-960)*0.6 if m!='drift' else 960+shot['dir']*(e-0.5)*0.06*1920
    h=1080/Z; w=h*OW/OH
    cx=min(max(cx,w/2),1920-w/2); cy=540
    return cx,cy,h
def frame(img_n,shot,t):
    cx,cy,h=camera(shot,t); cx,cy,h=cx*SS,cy*SS,h*SS; s=OH/h
    M=np.float32([[s,0,OW/2-s*cx],[0,s,OH/2-s*cy]])
    return cv2.warpAffine(src(img_n),M,(OW,OH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---------- captions ----------
FH=ImageFont.truetype(os.path.join(HERE,'..','fonts','Kalam-Bold.ttf'),100 if WIDE else 112); FP=ImageFont.truetype(os.path.join(HERE,'..','fonts','Anton-Regular.ttf'),128 if WIDE else 150)
_cap={}
def _fit(text,font,maxw):
    size=font.size
    while True:
        f=font.font_variant(size=size); d=ImageDraw.Draw(Image.new('L',(1,1)))
        bb=d.multiline_textbbox((0,0),text,font=f,align='center',spacing=8,stroke_width=0)
        if bb[2]-bb[0]<=maxw or size<50: return f,bb
        size-=6
def cap_layers(text,style):
    """returns (text RGBA, underline RGBA or None, center y) at full opacity"""
    k=(text,style)
    if k in _cap: return _cap[k]
    if style=='hand':
        f,bb=_fit(text,FH,1500 if WIDE else 900); sw=10; pad=60
        tw,th=int(math.ceil(bb[2]-bb[0])),int(math.ceil(bb[3]-bb[1])); Wd,Hd=tw+2*pad,th+2*pad+40
        im=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(im)
        org=(pad-bb[0],pad-bb[1])
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).multiline_text((org[0]+6,org[1]+8),text,font=f,fill=(0,0,0,150),align='center',spacing=8,stroke_width=sw,stroke_fill=(0,0,0,150))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(7)))
        ImageDraw.Draw(im).multiline_text(org,text,font=f,fill=(250,247,240,255),align='center',spacing=8,stroke_width=sw,stroke_fill=(20,20,20,255))
        ul=Image.new('RGBA',im.size,(0,0,0,0)); du=ImageDraw.Draw(ul)
        y=pad+th+22; x0,x1=pad-10,pad+tw+10
        pts=[(x0+(x1-x0)*i/40, y+4*math.sin(i/40*math.pi*1.3)-6*i/40) for i in range(41)]
        du.line(pts,fill=(20,20,20,255),width=17,joint='curve'); du.line(pts,fill=(214,38,38,255),width=9,joint='curve')
        im=im.rotate(-2.0,resample=Image.BICUBIC,expand=True); ul=ul.rotate(-2.0,resample=Image.BICUBIC,expand=True)
        r=(np.asarray(im),np.asarray(ul),150 if WIDE else 470)
    else:
        f,bb=_fit(text,FP,1600 if WIDE else 960); sw=11; pad=60
        tw,th=int(math.ceil(bb[2]-bb[0])),int(math.ceil(bb[3]-bb[1])); im=Image.new('RGBA',(tw+2*pad,th+2*pad),(0,0,0,0))
        org=(pad-bb[0],pad-bb[1])
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).multiline_text((org[0]+7,org[1]+10),text,font=f,fill=(0,0,0,170),align='center',spacing=10,stroke_width=sw,stroke_fill=(0,0,0,170))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(im).multiline_text(org,text,font=f,fill=(255,210,30,255),align='center',spacing=10,stroke_width=sw,stroke_fill=(48,28,6,255))
        r=(np.asarray(im),None,790 if WIDE else 1290)
    _cap[k]=r; return r
def blend(dst,rgba,cx,cy,alpha,scale=1.0):
    if alpha<=0: return
    if scale!=1.0: rgba=cv2.resize(rgba,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
    h,w=rgba.shape[:2]; x0,y0=int(cx-w/2),int(cy-h/2)
    xa,ya,xb,yb=max(x0,0),max(y0,0),min(x0+w,OW),min(y0+h,OH)
    if xa>=xb or ya>=yb: return
    s=rgba[ya-y0:yb-y0,xa-x0:xb-x0]; a=(s[...,3:4].astype(np.float32)/255)*alpha
    roi=dst[ya:yb,xa:xb].astype(np.float32); dst[ya:yb,xa:xb]=(roi*(1-a)+s[...,2::-1].astype(np.float32)*a).astype(np.uint8)
def draw_caption(fr,c,t):
    if not(c['t0']<=t<c['t1']): return
    txt,ul,cy=cap_layers(c['text'],c['style'])
    u=(t-c['t0']); v=(c['t1']-t)
    a=min(1,u/0.12,v/0.15); sc=0.86+0.14*min(1,u/0.12) if c['style']=='hand' else (0.7+0.42*min(1,u/0.1) if u<0.1 else 1.12-0.12*min(1,(u-0.1)/0.08))
    blend(fr,txt,OW/2,cy,a,sc)
    if ul is not None:
        p=min(1,max(0,(u-0.15)/0.3))
        if p>0:
            m=ul.copy(); cut=int(m.shape[1]*p); m[:,cut:,3]=0; blend(fr,m,OW/2,cy,a,sc)
def render(plan_item,shot,t):
    fr=frame(plan_item['img'],shot,t)
    for c in plan_item['caps']: draw_caption(fr,c,t)
    return fr
