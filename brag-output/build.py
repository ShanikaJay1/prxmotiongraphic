import json,os,re
from PIL import Image
from beats import BEATS
fav=open('/tmp/claude-0/s/422750595355/scratchpad/fav.txt').read().strip()
S2='/tmp/claude-0/s/422750595355/scratchpad/site/img2/'; S1='/tmp/claude-0/s/422750595355/scratchpad/site/img/'
os.makedirs('img3',exist_ok=True)
def find(n):
    b=os.path.splitext(n)[0]
    for d in (S2,S1):
        for e in ('.jpg','.png','.webp'):
            if os.path.exists(d+b+e): return d+b+e
srcs=set()
for b in BEATS:
    for t in b['tiles']:
        for k in ('src','alt'):
            if t.get(k): srcs.add(t[k])
for n in sorted(srcs):
    p=find(n)
    if not p: print('MISSING',n); continue
    im=Image.open(p); png=n.endswith('.png')
    im.thumbnail((1000,1400) if not png else (900,900))
    o='img3/'+n
    if png: im.convert('RGBA').save(o)
    else: im.convert('RGB').save(o,quality=85)
for b in BEATS:
    for t in b['tiles']:
        if t.get('bg')=='auto':
            p=find(t['src']);t['bg']='#%02x%02x%02x'%Image.open(p).convert('RGB').getpixel((4,4))
tpl=open('template.html').read()
tpl=tpl.replace('/*BEATS*/',json.dumps(BEATS)).replace('FAV',fav)
open('index.html','w').write(tpl)
print(len(srcs),'images')
