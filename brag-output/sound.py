import numpy as np, wave, sys
SR=44100; L=1.7; N=8; TE=13.6; TOTAL=16.2
y=np.zeros(int(TOTAL*SR)+SR); rng=np.random.default_rng(3)
def add(t,x):
    t=max(0,t); i=int(t*SR); y[i:i+len(x)]+=x[:len(y)-i]
def tone(f,d,a=1,dec=8,harm=(1,.4,.2)):
    t=np.arange(int(d*SR))/SR
    return a*sum(h*np.sin(2*np.pi*f*(k+1)*t) for k,h in enumerate(harm))*np.exp(-dec*t)
def whoosh(d,a=.3):
    n=int(d*SR); t=np.arange(n)/SR; r=rng.standard_normal(n)
    k=np.convolve(r,np.ones(10)/10,'same'); return a*k*np.sin(np.pi*t/d)**2
def thump(a=.9):
    t=np.arange(int(.35*SR))/SR; f=110*np.exp(-t*14)+45
    return a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def tick(a=.3,f=1800): return tone(f,.07,a,50,(1,.5))
scale=[392,440,523,587,659,784,880,1046]
for k in range(N):
    s=k*L
    if k>0: add(s-.16,whoosh(.4,.3))
    add(s+.02,thump(.8 if k else .7)); add(s+.02,tone(scale[k]/2,.4,.18,6))
    for j in range(6): add(s+.14+j*.09+.1,tick(.22,1300+j*140+k*40))
    add(s+.95,tick(.14,2600)); add(s+1.05,tick(.14,3000))
add(TE-.16,whoosh(.45,.35)); add(TE,thump(.8))
for i in range(8): add(TE+.05+i*.045+.15,tick(.18,1000+i*160))
add(TE+.7,thump(.6)); add(TE+.7,tone(1046,.9,.2,3))
add(TE+1.0,tone(1568,1.2,.22,2.5)); add(TE+1.0,thump(.6))
y=y[:int(TOTAL*SR)]; y*=np.minimum(1,(TOTAL-np.arange(len(y))/SR)/.5).clip(0,1); y/=np.abs(y).max()*1.15
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
