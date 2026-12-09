"""Drift launch film soundtrack: surf, plucked beach guitar, soft groove. Synthesised, no samples.
Timeline constants mirror index.html. Output: out/drift-sound.wav"""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000; TOTAL = 36.0; BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT
TB, TC, TD, BEER, TE, TF, TG = 5.0, 7.5, 12.5, 3.75, 23.75, 27.5, 30.0
N = int(SR * TOTAL); rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[:N - i]; L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2); R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2)

def bp(x, lo, hi): return signal.sosfilt(signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return signal.sosfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return signal.sosfilt(signal.butter(2, f, 'high', fs=SR, output='sos'), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def pluck(m, dur=1.2, bright=0.5):
    """Karplus-Strong nylon string."""
    n = int(SR * dur); p = int(SR / hz(m)); buf = lp(rng.uniform(-1, 1, p), 2500 + 5000 * bright)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * np.minimum(1, np.linspace(0, 1, n) * 400) * np.exp(-np.linspace(0, dur, n) * 1.2)

def surf(dur, peak=0.6):
    n = int(SR * dur); x = np.linspace(0, 1, n)
    env = np.sin(np.pi * x ** 0.7) ** 2
    return (bp(rng.normal(0, 1, n), 300, 3500) * 0.5 + lp(rng.normal(0, 1, n), 400)) * env * peak

def kick():
    n = int(SR * 0.3); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (48 * t + 30 * (1 - np.exp(-t * 28)) / 28 * 3)) * np.exp(-t * 13)
def rim():
    n = int(SR * 0.09); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 820 * t) + 0.6 * bp(rng.normal(0, 1, n), 1500, 5000)) * np.exp(-t * 60)
def shaker(g=1.0):
    n = int(SR * 0.07); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 5500) * np.exp(-t * 55) * g
def bass(m, dur):
    n = int(SR * dur); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 200) * np.exp(-t * 2.4)
def pop():
    """Bottle cap: short pitched thunk plus fizz."""
    n = int(SR * 0.5); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (300 + 500 * np.exp(-t * 40)) * t) * np.exp(-t * 30) + hp(rng.normal(0, 1, n), 6000) * np.exp(-t * 7) * 0.25 * np.minimum(1, t * 60)
def clink():
    n = int(SR * 1.2); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in [(2140, 5, 1), (3370, 7, .6), (5120, 10, .35)])

# surf: a long opening wave, then one under every transition
put(surf(6.0, 0.55), 0.0, 1.0, -0.2); put(surf(4.0, 0.35), 2.2, 1.0, 0.3)
for tc in [TB, TC, TD, TD + BEER, TD + 2 * BEER, TE, TF, TG]:
    put(surf(1.9, 0.42), tc - 0.95, 1.0, rng.uniform(-0.4, 0.4))
put(surf(6.0, 0.4), TG + 1.0, 1.0, 0.0)

# opening: three slow plucked notes over the sunset
for t, m in [(1.0, 57), (2.25, 64), (3.5, 69), (4.375, 73)]: put(pluck(m, 2.4, 0.3), t, 0.5, 0.15)
put(pop(), TB + 0.1, 0.8)

# groove from the badge onward: A D E D, offbeat skank
CH = [(45, [57, 61, 64]), (50, [57, 62, 66]), (52, [56, 59, 64]), (50, [57, 62, 66])]
LEAD = [69, 73, 76, 73, 74, 78, 76, 74, 71, 76, 80, 76, 74, 73, 71, 69]
bar0 = TB; nb = int(round((TG + 2.5 - bar0) / BAR)); cache = {}
def pk(m, d, b):
    k = (m, d, b)
    if k not in cache: cache[k] = pluck(m, d, b)
    return cache[k]
for b in range(nb):
    t0 = bar0 + b * BAR; root, ch = CH[b % 4]; full = t0 >= TC and t0 < TG; last = t0 >= TG
    for q in range(4):
        tq = t0 + q * BEAT
        if not last:
            for j, m in enumerate(ch): put(pk(m + 12, 0.35, 0.7), tq + BEAT / 2 + j * 0.008, 0.26, -0.35)   # skank
            for e in range(2): put(shaker(0.5 if e == 0 else 1.0), tq + e * BEAT / 2, 0.10, 0.4)
        if full:
            if q in (0, 2): put(kick(), tq, 0.75)
            if q in (1, 3): put(rim(), tq, 0.22, 0.15)
    if full or last:
        put(bass(root - 12 + 12, BEAT * 1.4), t0, 0.42); 
        if not last: put(bass(root + 7, BEAT * 0.8), t0 + 2.5 * BEAT, 0.3); put(bass(root + 12, BEAT * 0.6), t0 + 3.5 * BEAT, 0.26)
    if full and b % 2 == 0:
        for k in range(4): put(pk(LEAD[(b * 2 + k) % 16] + 0, 1.0, 0.45), t0 + [0, 0.75, 1.5, 2.5][k] * BEAT, 0.32, 0.3)
# end: let an A chord ring, bottles clink
for j, m in enumerate([45, 57, 61, 64, 69]): put(pluck(m, 4.0, 0.4), TG + 0.25 + j * 0.03, 0.4, 0.0)
put(pop(), TG + 0.25, 0.6); put(clink(), TG + 1.3, 0.12, 0.2); put(clink() * 0.8, TG + 1.38, 0.1, -0.2)

# small room, fades, limiter
def room(x):
    y = x.copy()
    for d, g in [(0.031, .22), (0.047, .18), (0.071, .14), (0.113, .1), (0.173, .07)]:
        k = int(d * SR); y[k:] += lp(x, 3500)[:-k] * g
    return y
L, R = room(L), room(R)
t = np.arange(N) / SR; fade = np.clip(t / 0.4, 0, 1) * np.clip((TOTAL - t) / 2.2, 0, 1)
st = np.stack([L, R], 1) * fade[:, None]; st = np.tanh(st * 1.1) ; st *= 0.89 / np.abs(st).max()
wavfile.write('out/drift-sound.wav', SR, (st * 32767).astype(np.int16)); print('ok', np.abs(st).max())
