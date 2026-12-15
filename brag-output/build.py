import json,os
from PIL import Image
from chapters import *
fav=open('/tmp/claude-0/s/422750595355/scratchpad/fav.txt').read().strip()
S2='/tmp/claude-0/s/422750595355/scratchpad/site/img2/'; S1='/tmp/claude-0/s/422750595355/scratchpad/site/img/'
os.makedirs('img4',exist_ok=True)
def find(n):
    b=os.path.splitext(n)[0]
    for d in (S2,S1):
        for e in ('.jpg','.png','.webp'):
            if os.path.exists(d+b+e): return d+b+e
asp={}
for c in CH:
    for r in c['rows']:
        for it in r['items']:
            if 'src' in it and it['src'] not in asp:
                p=find(it['src']); im=Image.open(p); asp[it['src']]=im.size[0]/im.size[1]
                if it['k']!='win' or True:
                    im.thumbnail((1100,1400)); im.convert('RGB').save('img4/'+it['src'],quality=85)
out=[]
for c in CH:
    # natural heights
    rs=[]
    for r in c['rows']:
        its=r['items']; n=len(its)
        imgs=[i for i in its if i['k'] in('img','reel')]; fl=[i for i in its if i['k'] not in('img','reel')]
        if r['h'] is None:
            assert not fl
            h=(W-(n-1)*G)/sum(asp[i['src']] for i in imgs)
        else: h=r['h']
        rs.append(h)
    tot=sum(rs)+G*(len(rs)-1); f=H/tot
    print(c['name'],'natural',round(tot,1),'stretch',round(f,3))
    y=Y0; tiles=[]
    for r,h in zip(c['rows'],rs):
        h=h*f; its=r['items']; n=len(its)
        fixed=sum(asp[i['src']]*(h/f) for i in its if i['k'] in('img','reel'))  # natural widths
        fixed*=1.0
        fl=[i for i in its if i['k'] not in('img','reel')]
        rem=W-(n-1)*G-fixed
        tw=sum(i.get('fw',1) for i in fl) or 1
        # scale natural widths to keep row exact if no flex
        x=X0
        if not fl:
            sc=(W-(n-1)*G)/fixed
        else: sc=1
        for i in its:
            if i['k'] in('img','reel'): w=asp[i['src']]*(h/f)*sc
            else: w=rem*i.get('fw',1)/tw
            t=dict(i); t.update(x=round(x,1),y=round(y,1),w=round(w,1),h=round(h,1))
            if i['k'] in('img','reel'): t['crop']=round(abs((w/h)/asp[i['src']]-1),3)
            tiles.append(t); x+=w+G
        if fl: print('  flex w',[round(rem*i.get('fw',1)/tw) for i in fl],'h',round(h))
        y+=h+G
    print('  max crop',max([t.get('crop',0) for t in tiles]))
    out.append(dict(name=c['name'],g1=c['g1'],g2=c['g2'],base=c['base'],tiles=tiles))
tpl=open('template.html').read().replace('/*CH*/',json.dumps(out)).replace('FAV',fav)
open('index.html','w').write(tpl); print('ok')
