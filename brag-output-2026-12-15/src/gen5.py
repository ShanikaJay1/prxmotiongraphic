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


import math
END = 2.2
def marquee_row(rid, items, top, h, x0, x1, dur, gap=12, delay=0.0):
    """items: list of names (img) or ('v',name,ms). Repeats items until row covers travel."""
    tiles=[]; x=0; seq=list(items); k=0
    need = 1080 + abs(x1 - x0) + 40
    while x < need:
        it = seq[k % len(seq)]; k += 1
        if isinstance(it, tuple):
            p, a = vid(it[1]); w = a * h
            inner = f'<video id="{rid}-v{k}" class="clip" data-start="0" data-duration="{dur}" data-media-start="{it[2]}" muted playsinline src="{p}"></video>'
        else:
            p, a = im(it); w = a * h
            inner = f'<img src="{p}">'
        tiles.append(f'<div class="tile" style="left:{x:.0f}px;top:0;width:{w:.0f}px;height:{h}px">{inner}</div>')
        x += w + gap
    html = f'<div id="{rid}" class="abs" style="left:0;top:{top}px;width:{x:.0f}px;height:{h}px">{"".join(tiles)}</div>'
    js = (f'tl.fromTo("#{rid}",{{x:{x0 + (200 if x1 < x0 else -200)},opacity:0}},{{opacity:1,duration:.3,ease:"power2.out"}},{delay});'
          f'tl.fromTo("#{rid}",{{x:{x0 + (200 if x1 < x0 else -200)}}},{{x:{x1},duration:{dur},ease:"power2.out"}},{delay});')
    return html, js

def exit_js(sid, d):
    return f'tl.to("#{sid}-stage",{{scale:1.08,opacity:0,filter:"blur(12px)",duration:.22,ease:"power3.in"}},{d-.22:.2f});'

SCN = []
# ---------- S1 logo wall: 5 rows of 16:9 logo boards, each cell cycles brands, rows drift
logos = ["g-br-12","g-br-18","g-br-15","g-br-16","g-br-13","g-br-14","g-br-17","g-br-02","g-br-03","g-br-05","g-br-19","g-br-21","g-br-01","g-br-06","g-br-20"]
D1 = 3.2; TW, TH, G = 368, 207, 10
body, js = [], []
cell = 0
for r in range(5):
    top = 8 + r * (TH + G)
    xs = -200 if r % 2 else -30
    cells = []
    for c in range(4):
        imgs = []
        for k in range(3):
            n = logos[(cell * 2 + k * 5) % len(logos)]
            p, _ = im(n)
            imgs.append(f'<img id="s1-c{cell}-{k}" src="{p}" style="z-index:{k}">')
        cells.append(f'<div id="s1-c{cell}" class="tile" style="left:{c*(TW+G)}px;top:0;width:{TW}px;height:{TH}px">{"".join(imgs)}</div>')
        js.append(f'tl.fromTo("#s1-c{cell}",{{opacity:0,scale:.6,rotate:{(-6 if c%2 else 6)}}},{{opacity:1,scale:1,rotate:0,duration:.5,ease:"back.out(1.6)"}},{0.02*cell:.2f});')
        for k in (1, 2):
            t = 0.75 + k * 0.85 + ((r + c) % 4) * 0.07
            wipe = ["inset(0 100% 0 0)","inset(100% 0 0 0)","inset(0 0 0 100%)","inset(0 0 100% 0)"][(cell + k) % 4]
            js.append(f'tl.fromTo("#s1-c{cell}-{k}",{{clipPath:"{wipe}"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:.28,ease:"expo.out"}},{t:.2f});')
            js.append(f'tl.set("#s1-c{cell}-{k}",{{clipPath:"{wipe}"}},0);')
        cell += 1
    body.append(f'<div id="s1-r{r}" class="abs" style="left:{xs}px;top:{top}px;width:{4*TW+3*G}px;height:{TH}px">{"".join(cells)}</div>')
    js.append(f'tl.fromTo("#s1-r{r}",{{x:0}},{{x:{-120 if r%2==0 else 120},duration:{D1},ease:"none"}},0);')
body = [f'<div id="s1-stage" class="abs" style="inset:0">{"".join(body)}</div>']
js.append(exit_js("s1", D1))
scene("s1", D1, 0, "#23E484", "\n".join(body), "\n".join(js)); SCN.append(("s1", D1))

# ---------- S2 brand applications: 3 marquee rows
D2 = 3.0
rows = [["drift-badges","pol-posters","oksb-ico","drift-bottles","ss-icons","clc-logos"],
        ["pol-shapes","psx-mockups","wg-graphics","drift-labels","jtb-logos","oksb-v2"],
        ["drift-craft","psx-logos","clc-gradients","g-br-24","wg-logos","prx2-palette","oksb-mint"]]
body, js = [], []
for i, r in enumerate(rows):
    h, j = marquee_row(f"s2-r{i}", r, 30 + i * 345, 330, 0 if i % 2 else -420, -360 if i % 2 else -60, D2, delay=i * 0.06)
    body.append(h); js.append(j)
body = [f'<div id="s2-stage" class="abs" style="inset:0">{"".join(body)}</div>']
js.append(exit_js("s2", D2))
scene("s2", D2, 0, "#F12852", "\n".join(body), "\n".join(js)); SCN.append(("s2", D2))

# ---------- S3 website: 4 parallax columns
D3 = 3.0
cols = [["g-web-05-full","dr-site","el-web-home"],["g-web-04-full","clc-home","g-web-06-full"],
        ["g-web-09-full","psx-home","g-web-03-full"],["clp-home","g-web-10-full","prx2-home"]]
CW = 258; body = []; js = []
for ci, c in enumerate(cols):
    y = 0; items = []
    for n in c:
        p, a = im(n); h = CW / a
        items.append(f'<img src="{p}" style="position:absolute;left:0;top:{y:.0f}px;width:{CW}px;height:{h:.0f}px;border-radius:12px">'); y += h + 12
    body.append(f'<div id="s3-c{ci}" class="abs" style="left:{8+ci*(CW+8)}px;top:0;width:{CW}px;height:{y:.0f}px">{"".join(items)}</div>')
    a, b = [(-80, -1300), (-1500, -200), (-300, -1600), (-1300, -100)][ci]
    js.append(f'tl.fromTo("#s3-c{ci}",{{y:{a + (300 if ci%2==0 else -300)},opacity:0}},{{y:{a},opacity:1,duration:.4,ease:"expo.out"}},{ci*0.04:.2f});')
    js.append(f'tl.to("#s3-c{ci}",{{y:{b},duration:{D3-0.4:.2f},ease:"power1.inOut"}},.4);')
body = [f'<div id="s3-stage" class="abs" style="inset:0">{"".join(body)}</div>']
js.append(exit_js("s3", D3))
scene("s3", D3, 1, "#0099FF", "\n".join(body), "\n".join(js)); SCN.append(("s3", D3))

# ---------- S4 product: 3 rows, phones + desktops
D4 = 3.0
rows = [["g-ui-09","g-ui-12","g-ui-01","pm-home","g-ui-18","prx5-d-lohome","g-ui-20","prx5-m-home"],
        ["g-ui-24","prx5-m-wallet","pm-betslip","ps-home","g-ui-16","prx5-m-onb2","g-ui-03"],
        ["g-ui-15","pm-leader","g-ui-23","g-ui-10","prx5-m-offer","prx5-d-wallet","pm-mybets","g-ui-13"]]
body, js = [], []
for i, r in enumerate(rows):
    h, j = marquee_row(f"s4-r{i}", r, 30 + i * 345, 330, -500 if i % 2 else 0, 0 if i % 2 else -520, D4, delay=i * 0.06)
    body.append(h); js.append(j)
body = [f'<div id="s4-stage" class="abs" style="inset:0">{"".join(body)}</div>']
js.append(exit_js("s4", D4))
scene("s4", D4, 2, "#753FE4", "\n".join(body), "\n".join(js)); SCN.append(("s4", D4))

# ---------- S5 motion: wall of playing footage, 3 rows
D5 = 4.0
rows = [[("v","g-mo-02",1.0),("v","g-mo-05",2.0),("v","g-mo-09",3.0),("v","g-mo-11",1.5),("v","g-mo-08",0.5)],
        [("v","g-mo-14",2.0),("v","g-mo-13",3.0),("v","g-mo-12",4.0),("v","prx4-linkcard",3.0)],
        [("v","g-mo-03",1.0),("v","g-mo-04",2.0),("v","g-mo-10",1.0),("v","g-mo-06",0.5),("v","rkv-strength",1.0)]]
body, js = [], []
tops = [20, 420, 690]; hs = [388, 258, 388]
for i, r in enumerate(rows):
    h, j = marquee_row(f"s5-r{i}", r, tops[i], hs[i], -60 if i % 2 else -300, -340 if i % 2 else -20, D5, delay=i * 0.06)
    body.append(h); js.append(j)
body = [f'<div id="s5-stage" class="abs" style="inset:0">{"".join(body)}</div>']
js.append(f'tl.fromTo("#s5-stage",{{scale:1}},{{scale:1.06,duration:{D5},ease:"none"}},0);')
js.append(exit_js("s5", D5))
scene("s5", D5, 3, "#8D0606", "\n".join(body), "\n".join(js)); SCN.append(("s5", D5))
# ---------- root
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
