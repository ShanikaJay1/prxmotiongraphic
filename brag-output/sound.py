import numpy as np, wave, sys
SR=44100; T0,CD,N=2.3,0.9,6; TC=T0+N*CD; TOTAL=TC+3.7
y=np.zeros(int(TOTAL*SR)+SR)
def add(t,x):
    i=int(t*SR); y[i:i+len(x)]+=x[:len(y)-i]
def tone(f,d,a=1,dec=8,harm=(1,.4,.2)):
    t=np.arange(int(d*SR))/SR
    return a*sum(h*np.sin(2*np.pi*f*(k+1)*t) for k,h in enumerate(harm))*np.exp(-dec*t)
def whoosh(d,a=.3,f0=300,f1=3000):
    n=int(d*SR); t=np.arange(n)/SR; r=np.random.default_rng(1).standard_normal(n)
    env=np.sin(np.pi*t/d)**2; f=f0+(f1-f0)*t/d
    # crude band-limit: modulate by moving average
    k=np.convolve(r,np.ones(8)/8,'same')
    return a*k*env*(0.6+0.4*np.sin(2*np.pi*f*t/20))
def thump(a=.9):
    t=np.arange(int(.35*SR))/SR; f=110*np.exp(-t*14)+45
    return a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
# hook
add(0.05,whoosh(.5,.25)); add(.75,thump(.8)); add(.75,tone(880,.3,.2,10))
# pulse bed (subtle)
for i in range(int(TOTAL*2.5)): 
    t=i*0.4
    if t>1.2: add(t,tone(70,.2,.18,14,(1,.3)))
# cards
notes=[392,440,523,587,659,784]
for i in range(N):
    t=T0+i*CD
    add(t-.05,whoosh(.28,.28)); add(t,thump(.55)); add(t+.02,tone(notes[i],.5,.22,6))
    add(t+.35,tone(notes[i]*2,.2,.05,12))
# outro
add(TC-.1,whoosh(.4,.3))
add(TC+.05,tone(523,.8,.2,3)) 
add(TC+1.85,thump(.7)); add(TC+1.85,tone(1046,.9,.2,3)); add(TC+2.15,tone(1568,1.2,.22,2.5)); add(TC+2.15,thump(.7))
fade=np.minimum(1,(TOTAL-np.arange(len(y))/SR)/.5).clip(0,1); y*=fade
y=y[:int(TOTAL*SR)]; y/=np.abs(y).max()*1.15
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
