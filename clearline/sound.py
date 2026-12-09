"""Procedural score for the Clearline Capital film: calm, warm, unhurried.
Everything is synthesised (no samples, nothing to license). Cue times mirror index.html.
Usage: python3 clearline/sound.py clearline/out/clearline-sound.wav
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
TOTAL = 36.0
T_FOG, T_CLEAR, T_LOGO, T_P1, T_P2, T_P3, T_PROOF, T_CLOSE = 0.6, 4.6, 9.8, 14.6, 18.2, 21.8, 25.4, 30.6
N = int(TOTAL * SR)
rng = np.random.default_rng(5)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))

def ax(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, hz, order=2): return sosfilt(butter(order, hz, kind, fs=SR, output='sos'), x, axis=0)
def note(n): return 440 * 2 ** ((n - 69) / 12)
def put(sig, at, gain=1.0, pan=0.0, send=0.5):
    i = int(at * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i] * gain; a = (pan + 1) * np.pi / 4
    st = np.stack([sig * np.cos(a), sig * np.sin(a)], axis=1) * 1.414
    dry[i:i + len(sig)] += st; wet[i:i + len(sig)] += st * send

def pad(notes, d, bright=900.0):
    """Slow, slightly detuned pad voice with a long fade in and out."""
    t = ax(d); x = np.zeros(len(t))
    for n in notes:
        f = note(n)
        for det in (0.997, 1.0, 1.004):
            ph = rng.uniform(0, 2 * np.pi)
            x += np.sin(2 * np.pi * f * det * t + ph) + 0.35 * np.sin(4 * np.pi * f * det * t + ph) + 0.12 * np.sin(6 * np.pi * f * det * t)
    env = np.minimum(1, t / 2.2) * np.minimum(1, (d - t) / 2.6)
    return filt(x, 'low', bright) * env / (3 * len(notes))
def keys(n, d=3.2, vel=1.0):
    """Soft felt-piano-like tone: a few decaying partials and a gentle attack."""
    t = ax(d); f = note(n)
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.1 + 0.9 * k)) for k, a in ((1, 1.0), (2, 0.42), (3, 0.16), (4, 0.06)))
    return x * np.minimum(1, t / 0.012) * vel
def air(d, lo=300, hi=2400):
    t = ax(d); return filt(rng.standard_normal(len(t)), 'band', [lo, hi]) * np.sin(np.pi * t / d) ** 2
def swell(n, d=3.0):
    t = ax(d); f = note(n); return np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / d) ** 2

# ---- harmony: D major, one chord per scene, moving slowly ---------------------
#            start      length  pad notes (midi)      low note
SCENES = [(0.0,        5.6,    [57, 62, 64],          38),    # fog: open, unresolved (Dsus2)
          (T_CLEAR-.4, 6.2,    [57, 62, 66, 69],      38),    # clarity: D major arrives
          (T_LOGO-.6,  5.8,    [59, 62, 66, 71],      35),    # logo: B minor 7, warm
          (T_P1-.6,    4.6,    [55, 59, 62, 66],      43),    # pillar 1: G maj7
          (T_P2-.6,    4.6,    [57, 61, 64, 69],      45),    # pillar 2: A
          (T_P3-.6,    4.8,    [59, 62, 66, 69],      47),    # pillar 3: B minor
          (T_PROOF-.6, 6.2,    [55, 59, 62, 66, 69],  43),    # proof: G maj9, lifted
          (T_CLOSE-.6, 6.0,    [57, 62, 66, 69, 74],  38)]    # close: D major, home
for k, (at, d, notes, low) in enumerate(SCENES):
    put(pad(notes, d, 700 if k == 0 else 1100), max(0, at), 0.5, 0.0, 0.7)
    put(pad([n + 12 for n in notes[1:3]], d, 1600), max(0, at), 0.10, 0.25 if k % 2 else -0.25, 0.9)
    put(swell(low, min(d, 5.0)), max(0, at), 0.32, 0, 0.1)

# ---- melody: sparse felt-piano notes, one small phrase per scene -----------------
PHRASES = [(T_FOG + 0.2,   [(0, 69), (1.5, 64)]),
           (T_CLEAR + 0.7, [(0, 74), (0.9, 78), (1.8, 81)]),              # rising, as the picture clears
           (T_LOGO + 0.9,  [(0, 78), (1.0, 74), (2.0, 71)]),
           (T_P1 + 0.3,    [(0, 71), (0.9, 74), (1.8, 78)]),
           (T_P2 + 0.3,    [(0, 73), (0.9, 76), (1.8, 81)]),
           (T_P3 + 0.3,    [(0, 74), (0.9, 78), (1.8, 83)]),
           (T_PROOF + 1.0, [(0, 74), (0.28, 78), (0.56, 81), (0.84, 86)]),   # one note per figure
           (T_CLOSE + 1.0, [(0, 74), (1.0, 78), (2.0, 81), (3.0, 86)])]
for at, ph in PHRASES:
    for k, (dt, n) in enumerate(ph): put(keys(n, 3.6, 0.9 - 0.08 * k), at + dt, 0.14, (-0.2, 0.15, -0.1, 0.2)[k % 4], 0.8)

# ---- gentle transitions: filtered air under each scene change ------------------
for T in (T_CLEAR + 0.6, T_LOGO, T_P1 - 0.2, T_P2 - 0.2, T_P3 - 0.2, T_PROOF, T_CLOSE):
    put(air(2.4), T - 1.2, 0.05, 0, 0.6)
put(air(4.6, 200, 900), 0.0, 0.07, 0, 0.4)                  # the fog itself: low, soft noise that lifts
put(keys(50, 5.0, 1.0), T_LOGO + 0.9, 0.16, 0, 0.7)         # low note as the mark rises
put(keys(50, 6.0, 1.0), T_CLOSE + 1.0, 0.18, 0, 0.7)

# ---- reverb: exponentially decaying noise as the room --------------------------
t = ax(3.2); ir = np.stack([rng.standard_normal(len(t)), rng.standard_normal(len(t))], axis=1) * np.exp(-t * 2.0)[:, None]
ir = filt(ir, 'low', 5200)
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], axis=1)
mix = dry + rev * 0.018
fade = np.ones(N); a = int(0.5 * SR); z = int(3.0 * SR)
fade[:a] = np.linspace(0, 1, a); fade[-z:] = np.linspace(1, 0, z) ** 1.6
mix = filt(mix, 'high', 28) * fade[:, None]
mix /= np.abs(mix).max() / 0.7
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'out/clearline-sound.wav', SR, (mix * 32767).astype(np.int16))
