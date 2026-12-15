# tile: dict(c,r,w,h,t=type,...) ; grid 4x4
def I(c,r,w,h,src,fit='cover',bg='#111',alt=None,pad=0,pos='50% 50%',e=None): return dict(c=c,r=r,w=w,h=h,t='img',src=src,fit=fit,bg=bg,alt=alt,pad=pad,pos=pos,e=e)
def S(c,r,w,h,cols,label='Colour',txt='#fff',names=None,bg='#0c0c0c'): return dict(c=c,r=r,w=w,h=h,t='sw',cols=cols,label=label,txt=txt,names=names,bg=bg)
def T(c,r,w,h,text,font,size,color,bg,label=None,weight=700,stretch=100,ls='-0.03em',lh=1.0,align='left',tt='none'): return dict(c=c,r=r,w=w,h=h,t='type',text=text,font=font,size=size,color=color,bg=bg,label=label,weight=weight,stretch=stretch,ls=ls,lh=lh,align=align,tt=tt)
def D(c,r,w,h,kind,a,b,c2=None): return dict(c=c,r=r,w=w,h=h,t='shape',kind=kind,a=a,b=b,c2=c2)
BEATS=[
 dict(name='OKS',bg='#141216',tiles=[
  I(0,0,2,2,'oksb-white.png','contain','#23E484',pad=90),
  I(2,0,1,1,'oksb-ico.png','contain','#0c0b0e',pad=40),
  S(3,0,1,2,['#23E484','#141216','#C6F8DF','#FFFFFF'],'Colour','#fff',bg='#0c0b0e'),
  T(2,1,1,1,'PLAY\nSMARTER.','Inter',36,'#23E484','#0c0b0e','Voice',weight=900,ls='-0.05em',lh=.95),
  I(0,2,1,2,'g-ui-09.jpg',alt='g-ui-15.jpg'),I(1,2,1,2,'g-ui-12.jpg',alt='g-ui-13.jpg'),I(2,2,1,2,'g-ui-13.jpg',alt='g-ui-12.jpg'),
  I(3,2,1,2,'g-br-23.jpg',alt='g-br-22.jpg')]),
 dict(name='Drift',bg='#F12852',tiles=[
  I(0,0,2,2,'drift-logo.jpg'),
  S(2,0,2,1,['#F12852','#F6F0E2','#7B26C1','#F5A623','#2DC9B0'],'Colour','#fff',bg='#1a0e14'),
  T(2,1,2,1,'Follow the\ncurrent.','Cabin',64,'#F6F0E2','#7B26C1','Type · Cabin',weight=700,ls='-0.02em',lh=.98),
  I(0,2,2,1,'drift-badges.jpg',alt='dr-badges.jpg'),I(2,2,2,1,'drift-bottles.jpg',alt='dr-labels.jpg'),
  I(0,3,2,1,'drift-card.jpg'),I(2,3,1,1,'drift-craft.jpg'),I(3,3,1,1,'drift-menu.jpg')]),
 dict(name='Polarity',bg='#F46D37',tiles=[
  I(0,0,2,1,'pol-cover.jpg'),I(2,0,2,1,'pol-shapes.jpg',alt='pol-logos.jpg'),
  S(0,1,2,1,['#F46D37','#F8DB56','#F1DFAD','#080808'],'Colour','#080808',bg='#F1DFAD'),
  I(2,1,2,1,'pol-posters.jpg'),
  I(0,2,1,2,'g-gd-01.jpg'),I(1,2,1,2,'g-gd-02.jpg'),I(2,2,1,2,'g-gd-03.jpg'),
  I(3,2,1,2,'g-so-22.jpg',alt='pol-social.jpg')]),
 dict(name='Roki',bg='#090B0D',tiles=[
  I(0,0,1,2,'rkt-label.png','contain','#ffffff',pad=24),
  T(1,0,2,1,'FIVE WRAPS.\nPICK YOUR\nFIGHTER.','Archivo',40,'#fff','#8D0606','Type · Archivo',weight=900,stretch=125,ls='-0.02em',lh=.95,tt='uppercase'),
  D(3,0,1,1,'dots','#F3F3F0','#090B0D','#8D0606'),
  I(1,1,1,2,'rkf-grappler.jpg',alt='rkb-breaking.jpg'),I(2,1,1,2,'rkf-fists.jpg',alt='rkv-manga.jpg'),I(3,1,1,2,'g-so-12.jpg',alt='rkb-wraps.jpg'),
  S(0,2,1,2,['#090B0D','#F3F3F0','#8D0606','#6B2FA0'],'Colour','#fff',bg='#101214'),
  I(1,3,3,1,'rkg-ippo.png','contain','#ffffff',pad=10,alt='rkg-gear5s.png')]),
 dict(name='Clearline',bg='#101518',tiles=[
  I(0,0,2,2,'clc-cover.jpg'),
  S(2,0,2,1,['#101518','#002842','#5AA8CD','#8B9EAE','#F1F1F1'],'Colour','#fff',bg='#0b0f11'),
  I(2,1,1,1,'clc-gradients.jpg'),
  T(3,1,1,1,'Capital\nstructured\nwith purpose','Figtree',27,'#F1F1F1','#002842','Type · Figtree',weight=800,ls='-0.02em',lh=1.05),
  I(0,2,2,1,'clc-mockups.jpg',alt='clp-cover2.jpg'),I(2,2,2,1,'clc-logos.jpg'),
  I(0,3,2,1,'clp-banners.jpg',alt='clp-banners2.jpg'),I(2,3,2,1,'clp-social.jpg',alt='clp-social2.jpg')]),
 dict(name='PRX Vault',bg='#0B0915',tiles=[
  I(0,0,2,2,'prx5-logo.png','contain','#753FE4',pad=70),
  S(2,0,2,1,['#753FE4','#DF9BFF','#E6B070','#01D37F','#E44F19'],'Colour','#fff',bg='#1C1833'),
  T(2,1,2,1,'Spend smarter.\nEarn more.','Momo Trust Display',46,'#F2EBFF','#1C1833','Type · Momo Trust',weight=400,ls='-0.03em',lh=1.05),
  I(0,2,1,2,'prx5-m-home.jpg',alt='prx5-m-onb5.jpg'),I(1,2,1,2,'prx5-m-offer.jpg',alt='prx5-m-linkcard.jpg'),I(2,2,1,2,'prx5-m-wallet.jpg',alt='prx5-m-notif.jpg'),I(3,2,1,2,'prx5-m-login.jpg',alt='prx5-m-merchant.jpg')]),
 dict(name='SiteSync',bg='#2D2050',tiles=[
  I(0,0,2,1,'ss-logo-violet.jpg'),I(2,0,1,1,'ss-mark.jpg','contain','#EEEAE7',pad=40),I(3,0,1,1,'ss-icons.jpg',alt='ss-logo-sky.jpg'),
  S(0,1,2,1,['#4D79D1','#2D2050','#90D0E2','#EEEAE7','#42307F'],'Colour','#fff',bg='#1a1233'),
  I(2,1,2,1,'ss-dash.jpg'),
  I(0,2,2,2,'ss-mobile.jpg','contain','auto',pad=0),I(2,2,2,1,'ss-logo-sky.jpg'),I(2,3,2,1,'sitesync-ch.jpg')]),
 dict(name='Ellë',bg='#0D0D0D',tiles=[
  T(0,0,2,2,'LOVE\nTHE\nBALL','Bebas Neue',160,'#B4DA68','#0D0D0D','Type · Bebas Neue',weight=400,ls='0.005em',lh=.86),
  I(2,0,2,1,'el-web-hero.jpg',alt='ell-hero.jpg'),
  S(2,1,2,1,['#0D0D0D','#2C3A17','#B4DA68','#DDE2D2'],'Colour','#fff',bg='#141414'),
  I(0,2,1,2,'ell-app-home.jpg',alt='ell-app-login.jpg'),I(1,2,1,2,'ell-app-events.jpg',alt='ell-app-menu.jpg'),I(2,2,1,2,'ell-app-report.jpg',alt='ell-app-select.jpg'),I(3,2,1,2,'ell-app-profile.jpg',alt='ell-app-sessions.jpg')]),
]

META={
 'OKS':('#0e0d10','#23E484','#0b3a28','#23E484','Brand and betting platform'),
 'Drift':('#17070c','#F12852','#5a0f22','#F12852','Brand and packaging'),
 'Polarity':('#140a06','#F46D37','#5a2a12','#F46D37','Event identity'),
 'Roki':('#08090b','#C0151B','#3a0a0c','#E0262D','Founder · Creative lead'),
 'Clearline':('#070d11','#5AA8CD','#0a3556','#5AA8CD','Two brand systems and websites'),
 'PRX Vault':('#0a0813','#753FE4','#2a1466','#B089FF','Rebrand and product design'),
 'SiteSync':('#120c24','#4D79D1','#2b2160','#6C8BFF','Brand, UI kit and screens'),
 'Ellë':('#090b08','#B4DA68','#26360f','#B4DA68','Product and web design'),
}
for b_ in BEATS:
    m=META[b_['name']];b_['base']=m[0];b_['g1']=m[1];b_['g2']=m[2];b_['acc']=m[3];b_['sub']=m[4]
