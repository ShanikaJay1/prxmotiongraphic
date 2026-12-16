import os
BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
OUT = BASE + "/composition"
BAR = 64
# id, clip, media_start, dur, url, label, zoom(from,to), origin
SC = [
 ("home", "home", 0.5, 2.8, "shanjaydesign.com", None, (1.0, 1.1), "60% 55%"),
 ("grid", "grid", 0.9, 3.0, "shanjaydesign.com", None, (1.0, 1.06), "50% 45%"),
 ("prxbrand", "prxbrand", 0.3, 2.2, "shanjaydesign.com/#prx-vault", ("Branding", "PRX Vault"), (1.12, 1.24), "30% 35%"),
 ("oksbrand", "oksbrand", 0.3, 2.0, "shanjaydesign.com/#oks", ("Branding", "OKS"), (1.1, 1.2), "35% 30%"),
 ("prxui", "prxui", 0.3, 2.0, "shanjaydesign.com/#prx-vault", ("Product UI", "PRX Vault"), (1.12, 1.24), "55% 45%"),
 ("roki", "roki", 0.6, 2.2, "shanjaydesign.com/#roki-overtime", ("Campaigns", "Roki Overtime"), (1.08, 1.18), "60% 60%"),
 ("clsocial", "clsocial", 0.1, 1.9, "shanjaydesign.com/#clearline", ("Social assets", "Clearline"), (1.32, 1.42), "50% 8%"),
 ("motion", "motion", 0.5, 2.4, "shanjaydesign.com/#prx-vault", ("Motion design", "PRX Vault"), (1.2, 1.55), "90% 78%"),
 ("elle", "elle", 0.4, 2.2, "shanjaydesign.com/#elle", ("Web design", "Ellë Football Academy"), (1.15, 1.35), "28% 98%"),
 ("end", "end", 0.2, 2.6, "shanjaydesign.com", None, (1.0, 1.12), "50% 45%"),
]
total = 0; hosts = []
for i, (sid, clip, ms, d, url, label, (z0, z1), org) in enumerate(SC):
    js = [f'tl.fromTo("#{sid}-zoom",{{scale:{z0}}},{{scale:{z1},duration:{d},ease:"power1.inOut"}},0);']
    if i > 0:
        js.append(f'tl.fromTo("#{sid}-view",{{opacity:0,filter:"blur(10px)",scale:1.04}},{{opacity:1,filter:"blur(0px)",scale:1,duration:.22,ease:"power2.out"}},0);')
    if i < len(SC) - 1:
        js.append(f'tl.to("#{sid}-view",{{opacity:0,filter:"blur(10px)",duration:.14,ease:"power2.in"}},{d-.14:.2f});')
    lab = ""
    if label:
        lab = f'<div id="{sid}-lab" class="lab"><b>{label[0]}</b><span>{label[1]}</span></div>'
        js.append(f'tl.fromTo("#{sid}-lab",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},.12);')
        js.append(f'tl.to("#{sid}-lab",{{opacity:0,duration:.12}},{d-.14:.2f});')
    chip = ""
    if sid == "end":
        chip = f'<div id="{sid}-chip" class="chipx"><span>shanjaydesign.com</span></div>'
        js.append(f'tl.fromTo("#{sid}-chip",{{opacity:0,y:30,scale:.9}},{{opacity:1,y:0,scale:1,duration:.5,ease:"back.out(1.5)"}},1.0);')
    u = url.replace("#", "<b>#") + ("</b>" if "#" in url else "")
    tpl = f'''<template>
<style>
#root{{position:absolute;inset:0;background:#000;overflow:hidden;font-family:Inter,sans-serif}}
#root .view{{position:absolute;left:0;top:{BAR}px;width:1080px;height:{1080-BAR}px;overflow:hidden;background:#000}}
#root .zoom{{position:absolute;inset:0;transform-origin:{org}}}
#root video{{position:absolute;inset:0;width:100%;height:100%;display:block}}
#root .bar{{position:absolute;left:0;top:0;width:1080px;height:{BAR}px;background:#0c0c0c;border-bottom:1px solid #1f1f1f;display:flex;align-items:center;gap:10px;padding:0 24px;z-index:20}}
#root .bar i{{width:14px;height:14px;border-radius:50%;background:#2c2c2c;display:block}}
#root .url{{margin-left:18px;flex:1;height:40px;border-radius:999px;background:#161616;border:1px solid #232323;color:#bdbdbd;font-weight:600;font-size:22px;display:flex;align-items:center;padding:0 22px}}
#root .url b{{color:#0099FF;font-weight:600}}
#root .lab{{position:absolute;left:36px;bottom:36px;z-index:22;display:flex;align-items:center;gap:14px;background:#0a0a0aee;border:1px solid #262626;border-radius:999px;padding:12px 26px 12px 14px;box-shadow:0 16px 40px #000c}}
#root .lab b{{background:#0099FF;color:#fff;font-weight:800;font-size:30px;padding:8px 20px;border-radius:999px;letter-spacing:-.01em}}
#root .lab span{{color:#e6e6e6;font-weight:600;font-size:30px}}
#root .chipx{{position:absolute;left:0;right:0;bottom:110px;display:flex;justify-content:center;opacity:0;z-index:25}}
#root .chipx span{{background:#0099FF;color:#fff;font-weight:800;font-size:48px;letter-spacing:-.02em;padding:22px 48px;border-radius:999px;box-shadow:0 20px 60px #000a}}
</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1080">
<div id="{sid}-view" class="view"><div id="{sid}-zoom" class="zoom"><video id="{sid}-v" class="clip" data-start="0" data-duration="{d}" data-media-start="{ms}" muted playsinline src="assets/rec/{clip}.mp4"></video></div></div>
{lab}{chip}
<div class="bar"><i></i><i></i><i></i><div class="url">{u}</div></div>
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
