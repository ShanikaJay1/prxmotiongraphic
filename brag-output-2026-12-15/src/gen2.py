import os, shutil, json, subprocess
from PIL import Image
SITE = "/tmp/claude-0/s/422750595355/scratchpad/site"
BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
OUT = BASE + "/composition"
for d in ("compositions", "assets/img", "assets/vid"):
    shutil.rmtree(f"{OUT}/{d}", ignore_errors=True); os.makedirs(f"{OUT}/{d}")

def find(n):
    for d in ("img2", "img"):
        for e in ("", ".jpg", ".png", ".webp"):
            p = f"{SITE}/{d}/{n}{e}"
            if os.path.isfile(p): return p
    raise SystemExit("missing " + n)
def im(n):
    p = find(n); i = Image.open(p)
    shutil.copy(p, f"{OUT}/assets/img/{os.path.basename(p)}")
    return f"assets/img/{os.path.basename(p)}", i.width / i.height
def vid(n):
    p = f"{SITE}/vid/{n}.mp4"
    j = json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",p]))["streams"][0]
    shutil.copy(p, f"{OUT}/assets/vid/{n}.mp4")
    return f"assets/vid/{n}.mp4", j["width"]/j["height"]

SK = ["Branding","Website","Product","Motion"]
def pills(a): return "".join(f'<span class="pill{" on" if i==a else ""}">{s}</span>' for i,s in enumerate(SK))

CSS = lambda glow: f'''
#root{{position:absolute;inset:0;background:#050505;overflow:hidden;font-family:Inter,sans-serif}}
#root .bg{{position:absolute;inset:0;background:radial-gradient(ellipse 75% 60% at 50% 40%,{glow}33 0%,#0000 72%),#050505}}
#root .pills{{position:absolute;left:40px;top:30px;display:flex;gap:10px;z-index:50}}
#root .pill{{font-weight:600;font-size:28px;color:#9a9a9a;border:1px solid #2a2a2a;border-radius:999px;padding:9px 24px;background:#0d0d0dee}}
#root .pill.on{{background:#0099FF;border-color:#0099FF;color:#fff}}
#root .abs{{position:absolute}}
#root .tile{{position:absolute;border-radius:14px;overflow:hidden;border:1px solid #1f1f1f;background:#0b0b0b}}
#root .tile img,#root .tile video{{position:absolute;inset:0;width:100%;height:100%;display:block}}
'''
def scene(sid, dur, skill, glow, body, js, extra_css=""):
    t = f'''<template>
<style>{CSS(glow)}{extra_css}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1080" data-layout-allow-overflow>
<div class="bg"></div>
{body}
<div id="{sid}-pills" class="pills">{pills(skill)}</div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
tl.fromTo("#{sid}-pills",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.35,ease:"power3.out"}},0);
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>'''
    open(f"{OUT}/compositions/{sid}.html","w").write(t)

# ---------- S1 logo slams + app grid burst
slams = ["g-br-12","g-br-18","g-br-15","g-br-16","g-br-13","g-br-14","g-br-17"]
SL = 0.46
body, js = [], []
wipes = ["inset(0 100% 0 0)","inset(0 0 0 100%)","inset(100% 0 0 0)","inset(0 0 100% 0)"]
for i, n in enumerate(slams):
    p,_ = im(n); t0 = i*SL
    body.append(f'<div id="s1-L{i}" class="abs" style="inset:0;z-index:{i+1};overflow:hidden"><img src="{p}" style="position:absolute;left:50%;top:50%;height:1080px;width:auto;transform:translate(-50%,-50%)" id="s1-Li{i}"></div>')
    if i == 0:
        js.append(f'tl.fromTo("#s1-Li0",{{scale:1.25}},{{scale:1,duration:{SL+.3},ease:"power3.out"}},0);')
    else:
        js.append(f'tl.fromTo("#s1-L{i}",{{clipPath:"{wipes[i%4]}"}},{{clipPath:"inset(0 0 0 0)",duration:.2,ease:"expo.out"}},{t0});')
        js.append(f'tl.fromTo("#s1-Li{i}",{{scale:1.3}},{{scale:1,duration:.7,ease:"power3.out"}},{t0});')
# grid burst
gstart = len(slams)*SL
rows = [["drift-badges","drift-bottles"],["pol-shapes","pol-posters","oksb-ico"],["clc-logos","ss-icons","wg-graphics"],["jtb-logos","psx-logos","wg-logos"]]
G,W,X0,Y0,HM = 10,1000,40,112,930
infos=[[im(n)+(n,) for n in r] for r in rows]
hs=[(W-G*(len(r)-1))/sum(x[1] for x in r) for r in infos]
H=sum(hs)+G*(len(rows)-1); s=min(1,HM/H); H*=s; y=Y0+(HM-H)/2
GD = 2.4
body.append(f'<div id="s1-grid" class="abs" style="inset:0;z-index:20;background:#050505;opacity:0"></div>')
k=0; tiles=[]
for r,h in zip(infos,hs):
    h*=s; tw=sum(x[1]*h for x in r)+G*(len(r)-1); x=X0+(W-tw)/2
    for it in r:
        w=it[1]*h
        tiles.append(f'<div id="s1-g{k}" class="tile" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;z-index:25;opacity:0"><img src="{it[0]}"></div>')
        js.append(f'tl.fromTo("#s1-g{k}",{{opacity:0,scale:.7,y:{40 if k%2 else -40}}},{{opacity:1,scale:1,y:0,duration:.45,ease:"back.out(1.3)"}},{gstart+0.05+k*0.08:.2f});')
        x+=w+G; k+=1
    y+=h+G
body.append(f'<div id="s1-gridwrap" class="abs" style="inset:0;z-index:25">{"".join(tiles)}</div>')
js.append(f'tl.to("#s1-grid",{{opacity:1,duration:.25}},{gstart-.05:.2f});')
js.append(f'tl.fromTo("#s1-gridwrap",{{scale:1}},{{scale:1.05,duration:{GD},ease:"none"}},{gstart:.2f});')
S1 = gstart + GD
js.append(f'tl.to("#s1-gridwrap",{{opacity:0,duration:.2,ease:"power3.in"}},{S1-.22:.2f});')
scene("s1", S1, 0, "#23E484", "\n".join(body), "\n".join(js))
# pills above slams
# ---------- S2 website columns
cols = [["g-web-05-full","dr-site","el-web-home"],["g-web-04-full","clc-home","g-web-01-full"],["g-web-09-full","psx-home","g-web-03-full"]]
CW=326; body=[]; js=[]; S2=3.0
for ci,c in enumerate(cols):
    y=0; items=[]
    for n in c:
        p,a=im(n); h=CW/a
        items.append(f'<img src="{p}" style="position:absolute;left:0;top:{y:.0f}px;width:{CW}px;height:{h:.0f}px;border-radius:12px">'); y+=h+12
    body.append(f'<div id="s2-c{ci}" class="abs" style="left:{40+ci*(CW+11)}px;top:0;width:{CW}px;height:{y:.0f}px">{"".join(items)}</div>')
    a,b = [(0,-900),(-1000,-100),(-150,-1050)][ci]
    js.append(f'tl.fromTo("#s2-c{ci}",{{y:{a}+({-120 if ci%2==0 else 120}),opacity:0}},{{y:{b},opacity:1,duration:{S2},ease:"power1.inOut"}},0);'.replace(f'{a}+(','(',1))
scene("s2", S2, 1, "#0099FF", "\n".join(body), "\n".join(js))
# ---------- S3 product rows
S3=3.0
r1=["g-ui-09","g-ui-12","g-ui-18","pm-home","g-ui-20","prx5-m-home","g-ui-15","pm-leader","g-ui-10","prx5-m-offer"]
r2=["prx5-m-wallet","pm-betslip","g-ui-16","prx5-m-onb2","g-ui-19","pm-mybets","g-ui-13","g-ui-05","g-ui-11","g-ui-06"]
body=[];js=[]
for ri,(r,top) in enumerate(((r1,112),(r2,568))):
    h=440; x=0; items=[]
    for n in r:
        p,a=im(n); w=a*h
        items.append(f'<div class="tile" style="left:{x:.0f}px;top:0;width:{w:.0f}px;height:{h}px"><img src="{p}"></div>'); x+=w+12
    body.append(f'<div id="s3-r{ri}" class="abs" style="left:0;top:{top}px;width:{x:.0f}px;height:{h}px">{"".join(items)}</div>')
    a,b = (80,-620) if ri==0 else (-1000,-300)
    js.append(f'tl.fromTo("#s3-r{ri}",{{x:{a},opacity:0}},{{x:{b},opacity:1,duration:{S3},ease:"power1.inOut"}},{0.0 if ri==0 else 0.12});')
scene("s3", S3, 2, "#753FE4", "\n".join(body), "\n".join(js))
# ---------- S4 motion
reels=["g-mo-02","g-mo-05","g-mo-09","g-mo-11","g-mo-08"]
RW=608; GAP=30; STEP=0.7
body=[];js=[]
# carousel track centred: reel i centre x = 540 + i*(RW+GAP)
trackx=lambda i: -(i*(RW+GAP))
for i,n in enumerate(reels):
    p,a=vid(n)
    body.append(f'<div id="s4-r{i}" class="tile" style="left:{540-RW/2+i*(RW+GAP):.0f}px;top:0;width:{RW}px;height:1080px;border-radius:0;border:none"><video id="s4-v{i}" class="clip" data-start="0" data-duration="{STEP*4+0.5+2.1}" data-media-start="{i*1.2}" muted playsinline src="{p}"></video></div>')
track="".join(f'<!--{i}-->' for i in range(0))
# wrap in track div via JS-free: put all reel tiles into a track
body=[f'<div id="s4-track" class="abs" style="left:0;top:0;width:1080px;height:1080px">'+"\n".join(body)+'</div>']
C4=STEP*4+0.5   # carousel duration
js.append(f'tl.fromTo("#s4-track",{{x:80,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"expo.out"}},0);')
for k in range(4):
    js.append(f'tl.to("#s4-track",{{x:{trackx(k+1)},duration:.38,ease:"power3.inOut"}},{0.4+k*STEP:.2f});')
for i in range(5):
    js.append(f'tl.fromTo("#s4-r{i}",{{opacity:.35}},{{opacity:1,duration:.2}},{0.4+max(i-1,0)*STEP+.2:.2f});')
    if i<4: js.append(f'tl.to("#s4-r{i}",{{opacity:.35,duration:.2}},{0.4+i*STEP+.15:.2f});')
# landscape beat
lands=[("g-mo-14","#23E484"),("g-mo-13","#F12852"),("g-mo-12","#5AA8CD")]
LB=2.1; L0=C4
body.append(f'<div id="s4-lb" class="abs" style="inset:0;z-index:10;opacity:0;background:#050505"></div>')
for i,(n,col) in enumerate(lands):
    p,a=vid(n); t0=L0+i*0.7
    body.append(f'<div id="s4-w{i}" class="abs" style="inset:0;z-index:{11+i};background:{col}22;opacity:0"><div class="tile" style="left:40px;top:259px;width:1000px;height:562px"><video id="s4-wv{i}" class="clip" data-start="{t0:.2f}" data-duration="0.7" data-media-start="{2+i*2}" muted playsinline src="{p}"></video></div></div>')
    js.append(f'tl.fromTo("#s4-w{i}",{{opacity:0,x:{120 if i%2==0 else -120},scale:1.06}},{{opacity:1,x:0,scale:1,duration:.3,ease:"expo.out"}},{t0:.2f});')
    if i<2: js.append(f'tl.to("#s4-w{i}",{{opacity:0,duration:.12}},{t0+.62:.2f});')
js.append(f'tl.to("#s4-lb",{{opacity:1,duration:.2}},{L0-.05:.2f});')
S4=round(L0+3*0.7,2)
js.append(f'tl.to("#s4-w2",{{opacity:0,duration:.2,ease:"power3.in"}},{S4-.22:.2f});')
# fix: first video clips need duration only for carousel
body=[b.replace(f'data-duration="{STEP*4+0.5+2.1}"',f'data-duration="{C4:.2f}"') for b in body]
scene("s4", S4, 3, "#8D0606", "\n".join(body), "\n".join(js))

# ---------- root
SCN=[("s1",S1),("s2",S2),("s3",S3),("s4",S4)]
t=0;hosts=[]
for sid,d in SCN:
    hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t:.2f}" data-duration="{d}" data-track-index="1" data-width="1080" data-height="1080"></div>'); t+=d
END=2.2; TOTAL=round(t+END,2)
dots=["#23E484","#F12852","#F46D37","#8D0606","#5AA8CD","#753FE4","#4D79D1","#B4DA68"]
dh="".join(f'<i class="dot" style="background:{c}"></i>' for c in dots)
open(f"{OUT}/index.html","w").write(f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1080">
<script src="assets/vendor/gsap.min.js"></script>
<style>
@font-face{{font-family:Inter;font-weight:600;src:url(assets/fonts/Inter-600.woff2) format("woff2")}}
@font-face{{font-family:Inter;font-weight:800;src:url(assets/fonts/Inter-800.woff2) format("woff2")}}
@font-face{{font-family:Inter;font-weight:900;src:url(assets/fonts/Inter-900.woff2) format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1080px;overflow:hidden;background:#000;font-family:Inter,sans-serif}}
#end{{position:absolute;inset:0;background:radial-gradient(ellipse 70% 55% at 50% 45%,#0099ff26 0%,#0000 70%),#050505}}
#dots{{position:absolute;left:0;right:0;top:330px;display:flex;justify-content:center;gap:16px}}
.dot{{width:36px;height:36px;border-radius:50%;display:block}}
#line{{position:absolute;left:0;right:0;top:420px;text-align:center;color:#fff;font-weight:900;font-size:100px;letter-spacing:-.04em}}
#chip{{position:absolute;left:50%;top:620px;transform:translateX(-50%);background:#0099FF;color:#fff;font-weight:800;font-size:44px;padding:22px 46px;border-radius:999px;white-space:nowrap}}
#who{{position:absolute;left:0;right:0;top:760px;text-align:center;color:#8a8a8a;font-weight:600;font-size:28px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1080">
{chr(10).join(hosts)}
<div id="end" class="clip" data-start="{t:.2f}" data-duration="{END}" data-track-index="2"><div id="dots">{dh}</div><div id="line">Design that ships.</div><div id="chip">shanjaydesign.com</div><div id="who">Shan Jay · Product Designer, Sydney</div></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused:true}}); const e={t:.2f};
tl.fromTo(".dot",{{opacity:0,scale:.2,y:20}},{{opacity:1,scale:1,y:0,duration:.5,ease:"back.out(1.4)",stagger:.04}},e+.05);
tl.fromTo("#line",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.4,ease:"power4.out"}},e+.2);
tl.fromTo("#chip",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},e+.4);
tl.fromTo("#who",{{opacity:0}},{{opacity:1,duration:.3}},e+.55);
window.__timelines["main"] = tl;
</script></body></html>''')
print("total",TOTAL)
