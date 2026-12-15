import os, shutil, json, subprocess
from PIL import Image

SITE = "/tmp/claude-0/s/422750595355/scratchpad/site"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/../composition"
W, G, X0, Y0, HMAX = 1000, 12, 40, 124, 916

def find(name):
    for d in ("img2", "img"):
        for ext in ("", ".jpg", ".png", ".webp"):
            p = f"{SITE}/{d}/{name}{ext}"
            if os.path.isfile(p):
                return p
    raise SystemExit("missing " + name)

def imginfo(name):
    p = find(name)
    im = Image.open(p)
    dst = f"{OUT}/assets/img/{os.path.basename(p)}"
    shutil.copy(p, dst)
    return f"assets/img/{os.path.basename(p)}", im.width / im.height

def vidinfo(name):
    p = f"{SITE}/vid/{name}.mp4"
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height:format=duration", "-of", "json", p])
    j = json.loads(o)
    s = j["streams"][0]
    shutil.copy(p, f"{OUT}/assets/vid/{name}.mp4")
    return f"assets/vid/{name}.mp4", s["width"] / s["height"], float(j["format"]["duration"])

# scene = dict(id, dur, skill, glow, rows=[[item,...]])  item = "img" or ("vid", name, media_start)
def layout(rows):
    infos = []
    for r in rows:
        infos.append([(vidinfo(i[1]) if isinstance(i, tuple) else imginfo(i)) + (i,) for i in r])
    hs = [(W - G * (len(r) - 1)) / sum(x[1] for x in r) for r in infos]
    H = sum(hs) + G * (len(rows) - 1)
    s = min(1, HMAX / H)
    H *= s
    y = Y0 + (HMAX - H) / 2
    tiles = []
    for r, h in zip(infos, hs):
        h *= s
        tw = sum(x[1] * h for x in r) + G * (len(r) - 1)
        x = X0 + (W - tw) / 2
        for it in r:
            w = it[1] * h
            tiles.append(dict(x=round(x, 1), y=round(y, 1), w=round(w, 1), h=round(h, 1), it=it))
            x += w + G
        y += h + G
    return tiles

SKILLS = ["Branding", "Website", "Product", "Motion"]
SCENES = [
    dict(id="s1", dur=3.6, skill=0, glow="#23E484", rows=[["g-br-12", "g-br-18"], ["g-br-15", "g-br-16"], ["g-br-13", "g-br-14"]]),
    dict(id="s2", dur=3.6, skill=0, glow="#F12852", rows=[["drift-badges", "drift-bottles"], ["pol-shapes", "pol-posters", "oksb-ico"], ["clc-logos", "ss-icons", "wg-graphics"], ["jtb-logos", "psx-logos", "wg-logos"]]),
    dict(id="s3", dur=3.4, skill=1, glow="#0099FF", rows=[["g-web-05", "g-web-04"], ["el-web-hero", "clc-hero"], ["prx2-hero", "psx-hero"]]),
    dict(id="s4", dur=3.4, skill=2, glow="#753FE4", rows=[["ps-home", "prx5-d-lohome"], ["g-ui-09", "g-ui-12", "g-ui-18", "g-ui-20", "pm-home"], ["g-ui-02", "prx5-d-wallet"]]),
    dict(id="s5", dur=5.6, skill=3, glow="#8D0606", rows=[[("vid", "g-mo-02", 1.0), ("vid", "g-mo-05", 2.0), ("vid", "g-mo-09", 3.0), ("vid", "g-mo-11", 1.5)], [("vid", "g-mo-14", 2.0), ("vid", "g-mo-13", 3.0)]]),
]
END = 2.4

def pills(active):
    return "".join(f'<span class="pill{" on" if i == active else ""}">{s}</span>' for i, s in enumerate(SKILLS))

def build_scene(sc):
    sid = sc["id"]
    tiles = layout(sc["rows"])
    html = []
    js = []
    n = len(tiles)
    dirs = [(-40, 0), (40, 0), (0, 40), (0, -40)]
    for i, t in enumerate(tiles):
        it = t["it"][-1]
        tid = f"{sid}-t{i}"
        inner = ""
        if isinstance(it, tuple):
            dur = min(sc["dur"] - 0.2 - i * 0.07, t["it"][2] - it[2] - 0.1)
            inner = (f'<video id="{tid}-v" class="clip" data-start="{i*0.07:.2f}" data-duration="{sc["dur"]-i*0.07:.2f}" '
                     f'data-media-start="{it[2]}" muted playsinline src="{t["it"][0]}"></video>')
        else:
            inner = f'<img src="{t["it"][0]}" alt="">'
        html.append(f'<div id="{tid}" class="tile" style="left:{t["x"]}px;top:{t["y"]}px;width:{t["w"]}px;height:{t["h"]}px">{inner}</div>')
        dx, dy = dirs[i % 4]
        d = 0.15 + i * 0.07
        js.append(f'tl.fromTo("#{tid}",{{opacity:0,x:{dx},y:{dy},scale:.96,filter:"blur(10px)"}},'
                  f'{{opacity:1,x:0,y:0,scale:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{d:.2f});')
    dur = sc["dur"]
    js.append(f'tl.fromTo("#{sid}-pills",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},0);')
    js.append(f'tl.to("#{sid}-stage",{{opacity:0,filter:"blur(8px)",duration:.26,ease:"power3.in"}},{dur-0.28:.2f});')
    glow = sc["glow"]
    tpl = f'''<template>
<style>
#root{{position:absolute;inset:0;background:#000;overflow:hidden;font-family:Inter,sans-serif}}
#root .bg{{position:absolute;inset:0;background:radial-gradient(ellipse 70% 55% at 50% 38%,{glow}2e 0%,#0000 70%),radial-gradient(ellipse 60% 45% at 85% 100%,{glow}1f 0%,#0000 70%),#050505}}
#root .pills{{position:absolute;left:40px;top:34px;display:flex;gap:10px}}
#root .pill{{font-weight:600;font-size:28px;letter-spacing:-.01em;color:#8a8a8a;border:1px solid #2a2a2a;border-radius:999px;padding:9px 24px;background:#0d0d0d}}
#root .pill.on{{background:#0099FF;border-color:#0099FF;color:#fff}}
#root .tile{{position:absolute;border-radius:14px;overflow:hidden;border:1px solid #1f1f1f;background:#0b0b0b}}
#root .tile img,#root .tile video{{position:absolute;inset:0;width:100%;height:100%;display:block}}
</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1080">
<div class="bg"></div>
<div id="{sid}-stage" style="position:absolute;inset:0">
<div id="{sid}-pills" class="pills">{pills(sc["skill"])}</div>
{"".join(html)}
</div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["{sid}"] = tl;
</script>
</template>'''
    open(f"{OUT}/compositions/{sid}.html", "w").write(tpl)

for sc in SCENES:
    build_scene(sc)

# root
t = 0.0
hosts = []
for sc in SCENES:
    hosts.append(f'<div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
                 f'data-start="{t:.2f}" data-duration="{sc["dur"]}" data-track-index="1" data-width="1080" data-height="1080"></div>')
    t += sc["dur"]
TOTAL = round(t + END, 2)
dots = ["#23E484", "#F12852", "#F46D37", "#8D0606", "#5AA8CD", "#753FE4", "#4D79D1", "#B4DA68"]
dothtml = "".join(f'<i class="dot" style="background:{c}"></i>' for c in dots)
fav = open("/tmp/claude-0/s/422750595355/scratchpad/fav.txt").read().strip()
root = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1080">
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
#chip{{position:absolute;left:50%;top:620px;transform:translateX(-50%);background:#0099FF;color:#fff;font-weight:800;font-size:44px;letter-spacing:-.02em;padding:22px 46px;border-radius:999px;white-space:nowrap}}
#who{{position:absolute;left:0;right:0;top:760px;text-align:center;color:#8a8a8a;font-weight:600;font-size:28px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1080">
{chr(10).join(hosts)}
<div id="end" class="clip" data-start="{t:.2f}" data-duration="{END}" data-track-index="2">
  <div id="dots">{dothtml}</div>
  <div id="line">Design that ships.</div>
  <div id="chip">shanjaydesign.com</div>
  <div id="who">Shan Jay · Product Designer, Sydney</div>
</div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused:true}});
const e = {t:.2f};
tl.fromTo(".dot",{{opacity:0,scale:.2,y:20}},{{opacity:1,scale:1,y:0,duration:.6,ease:"back.out(1.4)",stagger:.05}},e+.05);
tl.fromTo("#line",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.5,ease:"power4.out"}},e+.25);
tl.fromTo("#chip",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},e+.5);
tl.fromTo("#who",{{opacity:0}},{{opacity:1,duration:.4}},e+.7);
window.__timelines["main"] = tl;
</script>
</body>
</html>'''
open(f"{OUT}/index.html", "w").write(root)
print("total", TOTAL)
