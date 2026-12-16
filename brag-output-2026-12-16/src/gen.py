import os, json
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
OUT = BASE + "/composition"
B = 1080 / 1280          # base scale
CXS, CYS, BAR = 540, 572, 64
SH = 3200

# stop: (t_arrive, move_dur, cx, cy, zoom, ease, cursor(px,py) or None)
SC = [
 dict(id="home", url="shanjaydesign.com", dur=2.75, start=(640, 640, 1.18), cur0=(900, 900), intro="first", stops=[
    (0.15, 0.9, 640, 640, 1.0, "power2.out", (720, 600)),
    (0.95, 0.85, 640, 2040, 1.0, "power3.inOut", (1046, 1760)),
    (2.3, 0.45, 1046, 1750, 3.2, "power3.in", (1046, 1750))], click=2.12),
 dict(id="oks", url="shanjaydesign.com/#oks", dur=3.1, start=(640, 640, 1.25), intro="zoom", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (640, 700)),
    (0.7, 0.7, 640, 1720, 1.0, "power3.inOut", (500, 1500)),
    (1.5, 0.45, 430, 1560, 1.55, "power2.inOut", (400, 1450)),
    (2.15, 0.7, 640, 2960, 1.0, "power3.inOut", (700, 3000))]),
 dict(id="roki-overtime", url="shanjaydesign.com/#roki-overtime", dur=3.3, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (800, 800)),
    (0.55, 0.45, 640, 900, 1.35, "power2.inOut", (700, 1000)),
    (1.15, 0.8, 640, 3700, 1.0, "power3.inOut", (560, 3600)),
    (2.05, 0.35, 640, 3800, 1.3, "power2.inOut", (640, 3850)),
    (2.5, 0.65, 640, 6500, 1.0, "power3.inOut", (500, 6500))]),
 dict(id="prx-vault", url="shanjaydesign.com/#prx-vault", dur=3.0, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (500, 900)),
    (0.6, 0.65, 640, 1900, 1.0, "power3.inOut", (640, 1890)),
    (1.35, 0.7, 640, 2950, 1.3, "power3.inOut", (420, 2900)),
    (2.15, 0.65, 640, 3980, 1.0, "power3.inOut", (700, 3900))]),
 dict(id="elle", url="shanjaydesign.com/#elle", dur=2.7, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (400, 950)),
    (0.6, 0.7, 640, 2950, 1.0, "power3.inOut", (760, 2900)),
    (1.45, 0.75, 560, 5380, 1.3, "power3.inOut", (500, 5300))]),
 dict(id="clearline", url="shanjaydesign.com/#clearline", dur=2.7, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (860, 760)),
    (0.6, 0.6, 640, 1890, 1.0, "power3.inOut", (300, 1620)),
    (1.3, 0.55, 640, 2500, 1.2, "power3.inOut", (640, 2580)),
    (1.95, 0.6, 640, 3400, 1.0, "power3.inOut", (330, 3180))]),
 dict(id="playstone", url="shanjaydesign.com/#playstone", dur=2.3, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (640, 780)),
    (0.6, 0.65, 640, 1760, 1.0, "power3.inOut", (450, 1800)),
    (1.35, 0.7, 640, 3090, 1.2, "power3.inOut", (640, 3100))]),
 dict(id="outro", page="home", url="shanjaydesign.com", dur=2.6, start=(640, 900, 1.0), intro="whip", stops=[
    (0.0, 0.5, 640, 640, 1.0, "expo.out", (900, 500)),
    (0.6, 0.8, 640, 620, 1.9, "power2.inOut", (756, 733))], outro=True),
]
pages = json.load(open(BASE + "/src/pages.json"))
CUR = '<svg width="44" height="44" viewBox="0 0 24 24"><path d="M5 2.5v17l4.6-4.3 3 6.6 2.7-1.2-3-6.5H18.5z" fill="#fff" stroke="#000" stroke-width="1.4" stroke-linejoin="round"/></svg>'

def cam(cx, cy, z):
    s = B * z
    return dict(x=round(CXS - cx * s, 1), y=round(CYS - cy * s, 1), scale=round(s, 4))
def scr(px, py, c):  # page -> screen under camera (cx,cy,z)
    s = B * c[2]
    return round((px - c[0]) * s + CXS, 1), round((py - c[1]) * s + CYS, 1)

prev_cursor = (820, 860)
total = 0; hosts = []
for sc in SC:
    sid = sc["id"]; page = sc.get("page", sid); H = pages[page]["H"]
    maxy = max(s[3] for s in sc["stops"]) + 900
    imgs = []
    i = 0
    while i * SH < min(maxy, H, 8000) and os.path.exists(f"{OUT}/assets/caps/{page}-{i}.jpg"):
        im = Image.open(f"{OUT}/assets/caps/{page}-{i}.jpg")
        imgs.append(f'<img src="assets/caps/{page}-{i}.jpg" style="position:absolute;left:0;top:{i*SH}px;width:1280px;height:{im.height/1.5:.0f}px" alt="">')
        i += 1
    js = []
    c0 = sc["start"]; k0 = cam(*c0)
    if sc["intro"] == "whip": k0["y"] += 420
    js.append(f'tl.set("#{sid}-cam",{{x:{k0["x"]},y:{k0["y"]},scale:{k0["scale"]},transformOrigin:"0 0"}},0);')
    if sc["intro"] != "first":
        js.append(f'tl.fromTo("#{sid}-view",{{opacity:0}},{{opacity:1,duration:.14,ease:"none"}},0);')
    cx0, cy0 = prev_cursor
    js.append(f'tl.set("#{sid}-cur",{{x:{cx0},y:{cy0}}},0);')
    last = c0
    for (t, d, cx, cy, z, ease, cur) in sc["stops"]:
        k = cam(cx, cy, z)
        js.append(f'tl.to("#{sid}-cam",{{x:{k["x"]},y:{k["y"]},scale:{k["scale"]},duration:{d},ease:"{ease}"}},{t});')
        if cur:
            sx, sy = scr(cur[0], cur[1], (cx, cy, z))
            sx = min(max(sx, 60), 1010); sy = min(max(sy, BAR + 40), 1010)
            js.append(f'tl.to("#{sid}-cur",{{x:{sx},y:{sy},duration:{d+0.12:.2f},ease:"power2.inOut"}},{t});')
            prev_cursor = (sx, sy)
        last = (cx, cy, z)
    if sc.get("click"):
        ct = sc["click"]
        js.append(f'tl.to("#{sid}-curi",{{scale:.78,duration:.07,ease:"power2.in"}},{ct});tl.to("#{sid}-curi",{{scale:1,duration:.16,ease:"back.out(2)"}},{ct+.07});')
        js.append(f'tl.fromTo("#{sid}-ring",{{opacity:.9,scale:.3}},{{opacity:0,scale:1.6,duration:.4,ease:"power2.out"}},{ct+.04});')
        js.append(f'tl.to("#{sid}-view",{{opacity:0,duration:.12,ease:"power2.in"}},{sc["dur"]-.12:.2f});')
    elif sc.get("outro"):
        js.append(f'tl.fromTo("#{sid}-chip",{{opacity:0,y:30,scale:.9}},{{opacity:1,y:0,scale:1,duration:.5,ease:"back.out(1.5)"}},1.2);')
    else:
        kl = cam(*last)
        js.append(f'tl.to("#{sid}-cam",{{y:{kl["y"]-520},duration:.2,ease:"power3.in"}},{sc["dur"]-.2:.2f});')
        js.append(f'tl.to("#{sid}-view",{{opacity:0,duration:.1,ease:"none"}},{sc["dur"]-.1:.2f});')
    ring = f'<div id="{sid}-ring" style="position:absolute;left:-26px;top:-26px;width:60px;height:60px;border-radius:50%;border:3px solid #0099FF;opacity:0"></div>'
    chip = f'<div id="{sid}-chip" style="position:absolute;left:0;right:0;bottom:120px;display:flex;justify-content:center;opacity:0"><span style="background:#0099FF;color:#fff;font-weight:800;font-size:48px;letter-spacing:-.02em;padding:22px 48px;border-radius:999px;box-shadow:0 20px 60px #000a">shanjaydesign.com</span></div>' if sc.get("outro") else ""
    tpl = f'''<template>
<style>
#root{{position:absolute;inset:0;background:#000;overflow:hidden;font-family:Inter,sans-serif}}
#root .view{{position:absolute;left:0;top:0;width:1080px;height:1080px;overflow:hidden;background:#000}}
#root .cam{{position:absolute;left:0;top:0;width:1280px;height:{min(H,i*SH)}px;will-change:transform}}
#root .bar{{position:absolute;left:0;top:0;width:1080px;height:{BAR}px;background:#0c0c0c;border-bottom:1px solid #1f1f1f;display:flex;align-items:center;gap:10px;padding:0 24px;z-index:20}}
#root .bar i{{width:14px;height:14px;border-radius:50%;background:#2c2c2c;display:block}}
#root .url{{margin-left:18px;flex:1;height:40px;border-radius:999px;background:#161616;border:1px solid #232323;color:#bdbdbd;font-weight:600;font-size:22px;display:flex;align-items:center;padding:0 22px}}
#root .url b{{color:#0099FF;font-weight:600}}
#root .cur{{position:absolute;left:0;top:0;z-index:30;filter:drop-shadow(0 4px 8px #0009)}}
</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1080" data-layout-allow-overflow>
<div id="{sid}-view" class="view"><div id="{sid}-cam" class="cam" data-layout-allow-overflow>{"".join(imgs)}</div></div>
{chip}
<div class="bar"><i></i><i></i><i></i><div class="url">{sc["url"].replace("#", "<b>#") + ("</b>" if "#" in sc["url"] else "")}</div></div>
<div id="{sid}-cur" class="cur">{ring}<div id="{sid}-curi">{CUR}</div></div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["{sid}"] = tl;
</script>
</template>'''
    open(f"{OUT}/compositions/{sid}.html", "w").write(tpl)
    hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{total:.2f}" data-duration="{sc["dur"]}" data-track-index="1" data-width="1080" data-height="1080"></div>')
    total += sc["dur"]
total = round(total, 2)
open(f"{OUT}/index.html", "w").write(f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1080">
<script src="assets/vendor/gsap.min.js"></script>
<style>
@font-face{{font-family:Inter;font-weight:600;src:url(assets/fonts/Inter-600.woff2) format("woff2")}}
@font-face{{font-family:Inter;font-weight:800;src:url(assets/fonts/Inter-800.woff2) format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1080px;overflow:hidden;background:#000;font-family:Inter,sans-serif}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1080">
{chr(10).join(hosts)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{paused:true}});
</script></body></html>''')
print("total", total)
