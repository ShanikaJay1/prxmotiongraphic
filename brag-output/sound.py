import numpy as np, wave, sys
SR=44100; TS=dict(A=2.0,B=5.2,C=8.0,D=10.8,E=13.4,O=15.8); TOTAL=19.4
y=np.zeros(int(TOTAL*SR)+SR); rng=np.random.default_rng(3)
def add(t,x):
    i=int(t*SR); y[i:i+len(x)]+=x[:len(y)-i]
def tone(f,d,a=1,dec=8,harm=(1,.4,.2)):
    t=np.arange(int(d*SR))/SR
    return a*sum(h*np.sin(2*np.pi*f*(k+1)*t) for k,h in enumerate(harm))*np.exp(-dec*t)
def whoosh(d,a=.3):
    n=int(d*SR); t=np.arange(n)/SR; r=rng.standard_normal(n)
    k=np.convolve(r,np.ones(10)/10,'same'); return a*k*np.sin(np.pi*t/d)**2
def thump(a=.9):
    t=np.arange(int(.35*SR))/SR; f=110*np.exp(-t*14)+45
    return a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def tick(a=.3,f=1800):
    return tone(f,.06,a,60,(1,.5))
# hook
add(.05,whoosh(.5,.25)); add(.75,thump(.8)); add(.75,tone(880,.3,.2,10))
# bed pulse: 0.4s grid from 1.2s to end of E
t=1.2
while t<TS['O']: add(t,tone(70,.2,.16,14,(1,.3))); t+=0.4
# wipes + hits at each scene boundary
for k in 'ABCDEO':
    b=TS[k]; add(b-.2,whoosh(.4,.3)); add(b,thump(.6))
# scene details
for i in range(12): add(TS['A']+.12+i*.05+.12,tick(.25,1500+i*90))
for i in range(9): add(TS['A']+1.5+i*.07+.14,tick(.2,2400))
for i,f in enumerate([523,659,784]): add(TS['B']+.15+i*.18,tone(f,.4,.14,7))
for i in range(5): add(TS['C']+.2+i*.45,tick(.15,1200))
for i,f in enumerate([587,740]): add(TS['D']+.2+i*.15,tone(f,.5,.15,6))
for i in range(3): add(TS['E']+.1+i*.12+.2,tick(.25,1000+i*300))
for i in range(2): add(TS['E']+1.35+i*.12+.14,tick(.2,2200))
O=TS['O']
add(O+.1,tone(523,.8,.18,3))
add(O+1.75,thump(.7)); add(O+1.75,tone(1046,.9,.2,3)); add(O+2.05,tone(1568,1.2,.22,2.5)); add(O+2.05,thump(.7))
fade=np.minimum(1,(TOTAL-np.arange(len(y))/SR)/.5).clip(0,1); y*=fade
y=y[:int(TOTAL*SR)]; y/=np.abs(y).max()*1.15
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
