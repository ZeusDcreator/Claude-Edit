import json
import os,sys; W=os.path.join(os.environ.get('WORK','work'),''); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
cards=json.load(open(W+'cards.json'))
data=json.dumps(cards).replace('</','<\\/')
html='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>POV storyboard</title>
<meta name="claude:search" content="A vertical-video storyboard: a grid of thumbnails, each with its time range, camera moves per shot, on-screen caption and the narration it covers. Dark film-strip styling with yellow and red accents, like an editor's shot list or animatic board.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Kalam:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#111214;--card:#1b1c20;--ink:#ecebe6;--dim:#9a9a94;--y:#ffd21e;--r:#e03131}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}
header{padding:28px 20px 18px;max-width:1240px;margin:auto}
h1{font:400 44px/1.05 Anton,Impact,sans-serif;margin:0 0 10px;color:var(--y)}
.spec{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--dim);margin:0 0 14px}
.spec b{color:var(--ink);font-weight:600}
.style{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:10px;margin:0}
.style div{background:var(--card);padding:12px 14px;border-radius:8px}
.style h2{font:600 13px/1.3 Inter;margin:0 0 4px;color:var(--y)}
.style p{margin:0;font-size:14px;color:#cfcec8}
nav{position:sticky;top:0;z-index:2;background:#111214ee;backdrop-filter:blur(6px);padding:10px 20px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;max-width:1240px;margin:auto}
input{font:16px Inter;background:var(--card);color:var(--ink);border:1px solid #333;border-radius:6px;padding:9px 12px;flex:1;min-width:180px}
nav span{color:var(--dim);font-size:13px}
main{max-width:1240px;margin:auto;padding:6px 20px 60px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:14px}
article{background:var(--card);border-radius:10px;display:grid;grid-template-columns:120px minmax(0,1fr);gap:12px;padding:10px}
article img{width:120px;aspect-ratio:9/16;border-radius:6px;display:block;background:#000}
.hd{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.n{font:400 24px/1 Anton,Impact,sans-serif;color:var(--y)}
.t{font-size:13px;color:var(--dim);font-variant-numeric:tabular-nums}
ul{margin:6px 0;padding:0;list-style:none;font-size:13px;color:#cfcec8;font-variant-numeric:tabular-nums}
.cap{margin:4px 0;font-size:15px}
.cap.pop{font:400 18px/1.15 Anton,Impact,sans-serif;color:var(--y)}
.cap.hand{font:700 16px/1.2 Kalam,cursive;text-decoration:underline var(--r) 2px;text-underline-offset:4px}
.cap small{font:12px Inter;color:var(--dim);text-decoration:none;margin-inline-start:6px}
.v{font-size:13px;color:var(--dim);margin:6px 0 0;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
.none{font-size:13px;color:#6d6d68;margin:4px 0}
</style></head><body>
<header><h1>POV storyboard</h1>
<div class="spec"><span><b>9:16</b> 1080×1920, 30 fps</span><span><b>17:18.5</b> (voiceover length)</span><span><b>160</b> images in filename order</span><span><b>326</b> shots, median 3.2 s</span><span><b>103</b> captions</span></div>
<div class="style">
<div><h2>Pacing and transitions</h2><p>The reference cuts every ~3 s (median 2.97 s) with hard cuts and no dissolves. Each image is split into 3-ish-second shots, and every cut lands in a pause between words.</p></div>
<div><h2>Motion</h2><p>The reference holds near-still frames. Each shot gets one gentle move: push-in 7%, pull-out 7%, or a slow sideways drift. 16:9 art is reframed to 9:16 around the subject, and alternate shots of the same image switch to a second focal point.</p></div>
<div><h2>Captions</h2><p>Keyword cards, not subtitles, timed to the spoken word. White marker hand-lettering with a red underline that draws in (top third), or heavy yellow block caps for punch words and the "price" beats (lower third). Each pops in over about 4 frames.</p></div>
<div><h2>Music</h2><p>The reference has a quiet bed (~-40 dB between words). This video gets a low, dark minor-key pad under the narration, which turns warmer for the retirement ending and fades out at 17:18.</p></div>
</div></header>
<nav><input id="q" type="search" placeholder="Search narration, caption or image number" aria-label="Search storyboard"><span id="c"></span></nav>
<main id="g"></main>
<script>
{const D=__DATA__;
const e=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const g=document.getElementById('g'),q=document.getElementById('q'),c=document.getElementById('c');
const card=d=>`<article><img loading="lazy" src="${d.img}" alt="Frame from image ${d.n}"><div><div class="hd"><span class="n">${String(d.n).padStart(3,'0')}</span><span class="t">${e(d.a)}–${e(d.b)} · ${d.d}s</span></div>
<ul>${d.shots.map(s=>`<li>${e(s)}</li>`).join('')}</ul>
${d.caps.length?d.caps.map(x=>`<p class="cap ${e(x.s)}">${e(x.x)}<small>@ ${e(x.t)}</small></p>`).join(''):'<p class="none">No caption</p>'}
<p class="v">${e(d.v)}</p></div></article>`;
const draw=()=>{const s=q.value.trim().toLowerCase();const L=D.filter(d=>!s||String(d.n).padStart(3,'0').includes(s)||d.v.toLowerCase().includes(s)||d.caps.some(x=>x.x.toLowerCase().includes(s)));g.innerHTML=L.map(card).join('');c.textContent=L.length+' of '+D.length+' images'};
q.addEventListener('input',draw);draw();}
</script></body></html>'''
open(W+'storyboard.html','w').write(html.replace('__DATA__',data))
