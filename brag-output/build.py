import json
fav=open('/tmp/claude-0/s/422750595355/scratchpad/fav.txt').read().strip()
G1=[12,18,5,16,1,14,13,2,17,4,3,21]; G2=[20,24,19,23,22,25,15,10,6,4,3,21]
c1=[3,11,15,21,13]; c2=[6,8,10,23,7]; c3=[12,14,20,18,19]
r1=['g-ui-02','g-ui-01','g-ui-03','g-ui-25','g-ui-02','g-ui-01']
r2=['g-ui-09','g-ui-12','g-ui-18','g-ui-20','g-ui-15','g-ui-05','g-ui-16','g-ui-19']
cfg=dict(G1=[f'g-br-{n:02d}' for n in G1],G2=[f'g-br-{n:02d}' for n in G2],
 C=[[f'g-so-{n:02d}' for n in c] for c in (c1,c2,c3)],R1=r1,R2=r2,
 W=['g-web-01-full','g-web-03-full'],B=['g-3d-07','g-3d-08','g-3d-10','g-3d-05','g-3d-11','g-3d-03'])
html=open('template.html').read().replace('/*CFG*/',json.dumps(cfg)).replace('FAV',fav)
open('index.html','w').write(html)
