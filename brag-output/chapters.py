W=1000; G=12; X0=40; Y0=128; H=912
def img(src): return dict(k='img',src=src)
def reel(src): return dict(k='reel',src=src)
def win(src,fw=1): return dict(k='win',src=src,fw=fw)
def sw(cols,fw=1): return dict(k='sw',cols=cols,fw=fw)
def pal(items,fw=1): return dict(k='pal',items=items,fw=fw)
def typ(brand,font,fg,bg,stretch=100,weight=700,fw=1): return dict(k='typ',brand=brand,font=font,fg=fg,bg=bg,stretch=stretch,weight=weight,fw=fw)
def row(items,h=None): return dict(items=items,h=h)
CH=[
 dict(name='Branding',g1='#F12852',g2='#4a1a8a',base='#0b0709',rows=[
  row([img('g-br-12.jpg'),img('g-br-18.jpg'),img('g-br-15.jpg')]),
  row([img('clc-cover.jpg'),img('ss-logo-violet.jpg'),img('g-br-17.jpg')]),
  row([typ('Roki','Archivo','#fff','#8D0606',125,900),typ('Ellë','Bebas Neue','#B4DA68','#0D0D0D',100,400),typ('Drift','Cabin','#F6F0E2','#7B26C1'),typ('Clearline','Figtree','#F1F1F1','#002842',100,800)],h=200),
  row([pal([('OKS','#23E484'),('Drift','#F12852'),('Polarity','#F46D37'),('Roki','#8D0606'),('Clearline','#5AA8CD'),('PRX','#753FE4'),('SiteSync','#4D79D1'),('Ellë','#B4DA68')])],h=70),
  row([img('rkf-fists.jpg'),img('rkf-grappler.jpg'),img('rkf-kamogawa.jpg'),img('rkb-kit.jpg'),img('rk-e-hood.jpg')]),
 ]),
 dict(name='Website',g1='#5AA8CD',g2='#26360f',base='#070b10',rows=[
  row([img('g-web-05.jpg'),img('g-web-04.jpg'),img('el-web-hero.jpg')]),
  row([win('dr-site.jpg'),win('clc-home.jpg'),win('psx-home.jpg')],h=330),
  row([img('g-web-09.jpg'),img('prx2-hero.jpg')],h=336),
 ]),
 dict(name='Product',g1='#753FE4',g2='#0b3a28',base='#08060f',rows=[
  row([img('ps-home.jpg'),img('prx5-d-lohome.jpg')]),
  row([img('g-ui-09.jpg'),img('g-ui-12.jpg'),img('g-ui-18.jpg'),img('g-ui-20.jpg'),img('pm-home.jpg'),img('pm-betslip.jpg'),img('g-ui-15.jpg')]),
  row([img('g-ui-02.jpg'),img('prx5-d-wallet.jpg')]),
 ]),
 dict(name='Motion',g1='#C0151B',g2='#1d2f6a',base='#0a0707',rows=[
  row([reel('g-mo-01.jpg'),reel('rkv-ritual.jpg'),reel('g-mo-05.jpg'),reel('rkv-strength.jpg'),reel('g-mo-11.jpg')]),
  row([reel('g-mo-14.jpg'),reel('g-mo-13.jpg')]),
  row([reel('g-mo-12.jpg'),reel('prx4-linkcard-poster.jpg')]),
 ]),
]
