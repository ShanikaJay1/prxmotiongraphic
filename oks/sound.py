"""Procedural soundtrack for the OKS launch film (no samples, nothing to license).
Cue times mirror the constants at the top of index.html.
Usage: python3 oks/sound.py oks/out/oks-sound.wav
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
TOTAL, BEAT = 24.0, 0.5
TB, TC, TD, TE, TF1, TF2, TF3, TG = 2.5, 5.0, 9.0, 13.0, 16.5, 17.5, 18.5, 19.5
N = int(TOTAL * SR)
rng = np.random.default_rng(11)
mix = np.zeros((N, 2))
duck = np.ones(N)                      # sidechain envelope driven by the kick

def ax(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, hz, order=2): return sosfilt(butter(order, hz, kind, fs=SR, output='sos'), x)
def put(sig, at, gain=1.0, pan=0.0, bus=mix):
    i = int(at * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i] * gain
    a = (pan + 1) * np.pi / 4
    bus[i:i + len(sig), 0] += sig * np.cos(a) * 1.414
    bus[i:i + len(sig), 1] += sig * np.sin(a) * 1.414

def kick(g=1.0):
    t = ax(0.4); f = 46 + 130 * np.exp(-t * 34)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g + filt(rng.standard_normal(len(t)), 'high', 3000) * np.exp(-t * 300) * 0.25
def clap():
    t = ax(0.3); n = filt(rng.standard_normal(len(t)), 'band', [900, 3800])
    env = sum(np.exp(-np.clip(t - d, 0, None) * 38) * (t >= d) for d in (0, 0.011, 0.023)) / 3
    return n * env
def hat(d=0.05):
    t = ax(d * 4); return filt(rng.standard_normal(len(t)), 'high', 7500) * np.exp(-t / d)
def whoosh(d=0.6, lo=500, hi=6000):
    t = ax(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t)); step = 1024
    for i in range(0, len(t), step):                       # swept band-pass in blocks
        p = i / len(t); fc = lo * (hi / lo) ** np.sin(np.pi * p)
        out[i:i + step] = filt(n, 'band', [fc * 0.6, min(fc * 1.6, 20000)])[i:i + step]
    return out * np.sin(np.pi * np.arange(len(t)) / len(t)) ** 2
def impact(g=1.0):
    t = ax(1.8); f = 38 + 70 * np.exp(-t * 14)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    crash = filt(rng.standard_normal(len(t)), 'high', 2500) * np.exp(-t * 5) * 0.22
    return np.tanh((boom + crash) * 1.6) * g
def pop(f=900):
    t = ax(0.12); return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.8 * np.exp(-t * 60))) / SR) * np.exp(-t * 40)
def tick():
    t = ax(0.05); return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120)
def saw(f, d, cutoff):
    t = ax(d); x = sum(2 * ((f * dt * t) % 1) - 1 for dt in (0.994, 1.0, 1.007)) / 3
    return filt(x, 'low', cutoff, 4)
def note(n): return 440 * 2 ** ((n - 69) / 12)

# ---- intro (0 to TB): drone, ticks on each headline line, riser -------------
t = ax(TB); drone = np.sin(2 * np.pi * note(29) * t) * 0.5 * np.minimum(1, t / 0.4)
put(drone, 0, 0.5)
for at in (0.25, 0.5, 0.95): put(tick(), at, 0.25); put(kick(0.6), at, 0.45)
riser = whoosh(1.6, 300, 9000) * np.linspace(0, 1, int(1.6 * SR)) ** 2
put(riser, TB - 1.6 * 0.62, 0.55)

# ---- groove (TB to TF1): four on the floor, offbeat hats, claps, bass, stabs --
music = np.zeros((N, 2))
bass_line = [29, 29, 29, 32, 29, 29, 27, 24]               # F minor, per beat
chords = [[53, 56, 60], [53, 56, 60], [49, 53, 56], [51, 55, 58]]  # Fm Fm Db Eb, per bar
b = 0
at = TB
while at < TF1 - 1e-6:
    put(kick(), at, 0.95)
    i = int(at * SR); e = ax(0.3); duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], 1 - 0.75 * np.exp(-e * 14))
    put(hat(), at + BEAT / 2, 0.16, 0.2)
    if b >= 5: put(hat(0.02), at + BEAT / 4, 0.07, -0.3); put(hat(0.02), at + 3 * BEAT / 4, 0.07, -0.3)
    if b % 2 == 1: put(clap(), at, 0.42)
    f = note(bass_line[b % 8])
    for k in (0, 1):                                        # two eighth notes of bass per beat
        tt = ax(0.22); s = saw(f, 0.22, 420) * np.exp(-tt * 5) + np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4)
        put(s, at + k * BEAT / 2, 0.38, bus=music)
    if b % 4 == 0:
        ch = chords[(b // 4) % 4]; tt = ax(1.7)
        stab = sum(saw(note(n), 1.7, 1800 if b < 8 else 2600) for n in ch) * np.exp(-tt * 2.2) * np.minimum(1, tt / 0.01)
        put(stab, at, 0.2, -0.15, bus=music); put(stab, at + 0.75, 0.09, 0.3, bus=music)
    b += 1; at += BEAT
mix += music * duck[:, None]

# ---- cues ------------------------------------------------------------------
put(impact(), TB, 0.9)                                      # logo lands (the drop)
put(whoosh(0.5), TC - 0.42, 0.4, -0.2)
for T in (TD, TE): put(whoosh(0.8, 400, 7000), T - 0.4, 0.45)
for T in (TC, TD, TE):                                      # tags / odds chips pop in
    for k, f in enumerate((820, 980, 1230)): put(pop(f), T + 1.0 + 0.5 * k, 0.22, (-0.5, 0.5, -0.4)[k])
t = ax(1.4); put(np.sin(2 * np.pi * np.cumsum(700 + 900 * t / 1.4) / SR) * 0.5 * (np.sin(2 * np.pi * 22 * t) > 0) * np.exp(-t * 1.2), TE + 1.5, 0.07)  # points counter
for k, T in enumerate((TF1, TF2, TF3)):                     # three slams, drums drop out
    put(impact(), T, 0.8); put(clap(), T, 0.5); put(hat(), T + 0.5, 0.2); put(kick(0.8), T + 0.75, 0.6)
put(whoosh(0.5, 300, 8000), TG - 0.42, 0.5)
put(impact(), TG, 1.0)                                      # end card
tt = ax(4.4); end = sum(saw(note(n), 4.4, 2200) for n in (41, 53, 56, 60, 65)) * np.exp(-tt * 0.9) * np.minimum(1, tt / 0.02)
put(end, TG, 0.16)
put(pop(1230), TG + 1.0, 0.25)                              # button

fade = np.ones(N); k = int(0.8 * SR); fade[-k:] = np.linspace(1, 0, k) ** 2
mix = np.tanh(mix * 0.9) * fade[:, None]
mix /= np.abs(mix).max() / 0.89
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'out/oks-sound.wav', SR, (mix * 32767).astype(np.int16))
