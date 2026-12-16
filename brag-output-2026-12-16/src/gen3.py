import os, json
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
OUT = BASE + "/composition"
B = 1080 / 1280; CXS, CYS, BAR = 540, 572, 64; SH = 3200
pages = json.load(open(BASE + "/src/pages.json"))
CUR = '<svg width="44" height="44" viewBox="0 0 24 24"><path d="M5 2.5v17l4.6-4.3 3 6.6 2.7-1.2-3-6.5H18.5z" fill="#fff" stroke="#000" stroke-width="1.4" stroke-linejoin="round"/></svg>'
# frame: (cx,cy,z) settle -> push target; cursor: page point for the push
SC = [
 dict(id="hero", page="prx-vault", url="shanjaydesign.com/#prx-vault", dur=2.2, label=("Case study", "PRX Vault"),
      frame=(640, 640, 1.0), push=(300, 330, 1.6), cur=(110, 255), cur0=(700, 900)),
 dict(id="brand", page="prx-vault", url="shanjaydesign.com/#prx-vault", dur=2.6, label=("Branding", "PRX Vault"),
      frame=(640, 2880, 1.0), push=(300, 2770, 1.75), cur=(330, 2760)),
 dict(id="ui", page="prx-vault", url="shanjaydesign.com/#prx-vault", dur=2.6, label=("Product UI", "PRX Vault"),
      frame=(640, 3900, 1.0), push=(800, 3910, 1.7), cur=(800, 3930)),
 dict(id="social", page="clearline", url="shanjaydesign.com/#clearline", dur=2.6, label=("Social assets", "Clearline"),
      frame=(640, 4330, 1.2), push=(880, 4300, 1.75), cur=(860, 4330)),
 dict(id="motion", page="prx-vault", url="shanjaydesign.com/#prx-vault", dur=3.2, label=("Motion design", "PRX Vault"),
      frame=(640, 5000, 1.0), push=(857, 5290, 1.58), cur=(1100, 5420),
      video=dict(src="assets/vid/prx4-linkcard.mp4", x=466, y=5072, w=774, h=436, ms=3.0)),
 dict(id="outro", page="home", url="shanjaydesign.com", dur=2.4, label=None,
      frame=(640, 640, 1.0), push=(640, 620, 1.9), cur=(756, 733), outro=True),
]
def cam(cx, cy, z):
    s = B * z; return dict(x=round(CXS - cx * s, 1), y=round(CYS - cy * s, 1), scale=round(s, 4))
def scr(px, py, c):
    s = B * c[2]; return round((px - c[0]) * s + CXS, 1), round((py - c[1]) * s + CYS, 1)
total = 0; hosts = []; prev = (760, 860)
for sc in SC:
    sid, page = sc["id"], sc["page"]; H = pages[page]["H"]
    imgs = []; i = 0
    while i * SH < min(H, 9600) and os.path.exists(f"{OUT}/assets/caps/{page}-{i}.jpg"):
        im = Image.open(f"{OUT}/assets/caps/{page}-{i}.jpg")
        lo, hi = i * SH, i * SH + im.height / 1.5
        fy = sc["frame"][1]
        if hi > fy - 1400 and lo < fy + 1400:  # only chunks near the frame
            imgs.append(f'<img src="assets/caps/{page}-{i}.jpg" style="position:absolute;left:0;top:{lo}px;width:1280px;height:{im.height/1.5:.0f}px" alt="">')
        i += 1
    v = sc.get("video")
    if v:
        imgs.append(f'<div style="position:absolute;left:{v["x"]}px;top:{v["y"]}px;width:{v["w"]}px;height:{v["h"]}px;border-radius:12px;overflow:hidden;background:#000">'
                    f'<video id="{sid}-vid" class="clip" data-start="0" data-duration="{sc["dur"]}" data-media-start="{v["ms"]}" muted playsinline src="{v["src"]}" style="width:100%;height:100%;display:block;object-fit:cover"></video></div>')
    d = sc["dur"]; f = sc["frame"]; p = sc["push"]
    k0 = cam(f[0], f[1], f[2] * 1.1); kf = cam(*f); kp = cam(*p)
    js = [f'tl.set("#{sid}-cam",{{x:{k0["x"]},y:{k0["y"]},scale:{k0["scale"]},transformOrigin:"0 0"}},0);',
          f'tl.fromTo("#{sid}-view",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:.18,ease:"power2.out"}},0);',
          f'tl.to("#{sid}-cam",{{x:{kf["x"]},y:{kf["y"]},scale:{kf["scale"]},duration:.7,ease:"expo.out"}},0);']
    pt = 0.75 if sc.get("outro") else d * 0.42
    js.append(f'tl.to("#{sid}-cam",{{x:{kp["x"]},y:{kp["y"]},scale:{kp["scale"]},duration:{d-pt-(0 if sc.get("outro") else .05):.2f},ease:"power2.inOut"}},{pt:.2f});')
    sx0, sy0 = prev; sx, sy = scr(sc["cur"][0], sc["cur"][1], p)
    sx = min(max(sx, 60), 1000); sy = min(max(sy, BAR + 40), 990)
    js.append(f'tl.set("#{sid}-cur",{{x:{sx0},y:{sy0}}},0);')
    js.append(f'tl.to("#{sid}-cur",{{x:{sx},y:{sy},duration:{min(1.1, d*.5):.2f},ease:"power2.inOut"}},.25);')
    prev = (sx, sy)
    if sc.get("outro"):
        js.append(f'tl.fromTo("#{sid}-chip",{{opacity:0,y:30,scale:.9}},{{opacity:1,y:0,scale:1,duration:.5,ease:"back.out(1.5)"}},1.1);')
    else:
        js.append(f'tl.to("#{sid}-view",{{opacity:0,filter:"blur(8px)",duration:.14,ease:"power2.in"}},{d-.14:.2f});')
    lab = ""
    if sc["label"]:
        a, b = sc["label"]
        lab = (f'<div id="{sid}-lab" class="lab"><b>{a}</b><span>{b}</span></div>')
        js.append(f'tl.fromTo("#{sid}-lab",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},.15);')
        js.append(f'tl.to("#{sid}-lab",{{opacity:0,duration:.12}},{d-.14:.2f});')
    chip = (f'<div id="{sid}-chip" style="position:absolute;left:0;right:0;bottom:120px;display:flex;justify-content:center;opacity:0;z-index:25"><span style="background:#0099FF;color:#fff;font-weight:800;font-size:48px;letter-spacing:-.02em;padding:22px 48px;border-radius:999px;box-shadow:0 20px 60px #000a">shanjaydesign.com</span></div>' if sc.get("outro") else "")
    url = sc["url"].replace("#", "<b>#") + ("</b>" if "#" in sc["url"] else "")
    tpl = f'''<template>
<style>
#root{{position:absolute;inset:0;background:#000;overflow:hidden;font-family:Inter,sans-serif}}
#root .view{{position:absolute;left:0;top:0;width:1080px;height:1080px;overflow:hidden;background:#000}}
#root .cam{{position:absolute;left:0;top:0;width:1280px;height:{H}px}}
#root .bar{{position:absolute;left:0;top:0;width:1080px;height:{BAR}px;background:#0c0c0c;border-bottom:1px solid #1f1f1f;display:flex;align-items:center;gap:10px;padding:0 24px;z-index:20}}
#root .bar i{{width:14px;height:14px;border-radius:50%;background:#2c2c2c;display:block}}
#root .url{{margin-left:18px;flex:1;height:40px;border-radius:999px;background:#161616;border:1px solid #232323;color:#bdbdbd;font-weight:600;font-size:22px;display:flex;align-items:center;padding:0 22px}}
#root .url b{{color:#0099FF;font-weight:600}}
#root .lab{{position:absolute;left:36px;bottom:36px;z-index:22;display:flex;align-items:center;gap:14px;background:#0a0a0aee;border:1px solid #262626;border-radius:999px;padding:12px 26px 12px 14px;box-shadow:0 16px 40px #000c}}
#root .lab b{{background:#0099FF;color:#fff;font-weight:800;font-size:30px;padding:8px 20px;border-radius:999px;letter-spacing:-.01em}}
#root .lab span{{color:#e6e6e6;font-weight:600;font-size:30px}}
#root .cur{{position:absolute;left:0;top:0;z-index:30;filter:drop-shadow(0 4px 8px #0009)}}
</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1080" data-layout-allow-overflow>
<div id="{sid}-view" class="view"><div id="{sid}-cam" class="cam" data-layout-allow-overflow>{"".join(imgs)}</div></div>
{lab}{chip}
<div class="bar"><i></i><i></i><i></i><div class="url">{url}</div></div>
<div id="{sid}-cur" class="cur">{CUR}</div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["{sid}"] = tl;
</script>
</template>'''
    open(f"{OUT}/compositions/{sid}.html", "w").write(tpl)
    hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{total:.2f}" data-duration="{d}" data-track-index="1" data-width="1080" data-height="1080"></div>')
    total += d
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
