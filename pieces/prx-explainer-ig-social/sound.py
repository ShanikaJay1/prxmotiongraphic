"""Sound for the PRX explainer, social edit (5s, 120 bpm).

Synthesised like the other pieces (no samples, no licensing). This edit is
cut to a beat, so the bed is a light four-on-the-floor groove instead of a
pad. Every caption word gets a soft pop, the whip-pan gets a whoosh and the
cut into the end card gets an impact. Still no coins and no jingle: the end
card resolves on a warm chord stab.

Usage: python3 pieces/prx-explainer-ig-social/sound.py pieces/prx-explainer-ig-social/out/prx-explainer-ig-social-sound.wav
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(23)

# ---- timeline constants (mirror index.html) --------------------------------
BPM = 120
BEAT = 60 / BPM
EIGHTH = BEAT / 2
S1, S2, S3 = 0.0, 1.5, 3.2
TOTAL = 5.0
CAP1 = [S1 + i * EIGHTH for i in range(5)]
CAP2 = [S2 + 0.1 + i * EIGHTH for i in (0, 1, 2, 3, 4)]   # "On the" share one hit
CARD_SWEEP = S2 + 0.1 + 5 * EIGHTH - 0.05
CTA_IN = S3 + EIGHTH
CTA_PRESS = S3 + 2 * EIGHTH
GROOVE_END = S3 + 2 * BEAT        # the beat drops out for the still hold

N = int(TOTAL * SR)
bus_dry = np.zeros((N, 2))
bus_verb = np.zeros((N, 2))


# ---- helpers ---------------------------------------------------------------
def lp(x, hz, order=2):
    return sosfilt(butter(order, hz, 'low', fs=SR, output='sos'), x, axis=0)


def hp(x, hz, order=2):
    return sosfilt(butter(order, hz, 'high', fs=SR, output='sos'), x, axis=0)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)


def pan(mono, p):
    a = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], axis=1)


def place(bus, sig, at, gain=1.0):
    if sig.ndim == 1:
        sig = pan(sig, 0)
    i = int(at * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    bus[max(i, 0):j] += sig[max(0, -i):j - i] * gain


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_ad(n, attack, decay_tau):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay_tau)


# ---- instruments -------------------------------------------------------------
def kick(at, gain=0.6):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    # harmonics so it still reads on phone speakers
    s = (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * env_ad(n, 0.002, 0.16)
    s += lp(rng.standard_normal(n), 3000) * env_ad(n, 0.0005, 0.004) * 0.4
    place(bus_dry, s, at, gain)


def clap(at, gain=0.28):
    n = int(0.3 * SR)
    noise = bp(rng.standard_normal(n), 900, 5000)
    env = np.zeros(n)
    for k, d in enumerate((0.0, 0.009, 0.018)):
        env += env_ad(n, 0.0005, 0.006 if k < 2 else 0.07) * (np.arange(n) >= int(d * SR))
    s = noise * env
    place(bus_dry, pan(s, 0.05), at, gain)
    place(bus_verb, pan(s, 0), at, gain * 0.6)


def hat(at, gain=0.06, p=0.25):
    n = int(0.08 * SR)
    s = hp(rng.standard_normal(n), 7000) * env_ad(n, 0.0005, 0.012)
    place(bus_dry, pan(s, p), at, gain)


def word_pop(at, freq=900, gain=0.12, p=0.0):
    """Soft bubble pop for each caption word: a quick downward blip."""
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 0.6 * np.exp(-t / 0.01))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.001, 0.025)
    place(bus_dry, pan(s, p), at, gain)
    place(bus_verb, pan(s, p), at, gain * 0.3)


def whoosh(at, length=0.5, peak=0.55, lo=500, hi=9000, p_from=0.8, p_to=-0.8, gain=0.4):
    n = int(length * SR)
    t = np.arange(n) / n
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    chunks = 16
    for c in range(chunks):
        a, b = c * n // chunks, (c + 1) * n // chunks
        x = (c + 0.5) / chunks
        k = np.exp(-((x - peak) ** 2) / 0.04)
        out[a:b] = bp(noise[max(0, a - 2000):b], lo + (hi * 0.3 - lo) * k,
                      min(hi * (0.35 + 0.65 * k), SR / 2 - 100))[-(b - a):]
    env = np.where(t < peak, (t / peak) ** 2, np.exp(-(t - peak) / (1 - peak) * 4))
    sig = pan(out * env, np.linspace(p_from, p_to, n))
    place(bus_dry, sig, at - length * peak, gain)
    place(bus_verb, sig, at - length * peak, gain * 0.4)


def riser(start, end, gain=0.12):
    n = int((end - start) * SR)
    t = np.arange(n) / n
    noise = rng.standard_normal((n, 2))
    s = lp(noise, 600) * (1 - t[:, None]) + lp(noise, 8000) * t[:, None]
    place(bus_dry, s * (t ** 2.5)[:, None], start, gain)


def impact(at, gain=0.6):
    kick(at, gain)
    n = int(1.2 * SR)
    s = lp(rng.standard_normal((n, 2)), 2500) * env_ad(n, 0.001, 0.12)[:, None]
    place(bus_dry, s, at, gain * 0.35)
    place(bus_verb, s, at, gain * 0.5)


def stab(at, notes, gain=0.16, tau=0.9):
    """Warm chord stab: detuned saws, filtered, with a long tail."""
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for i, m in enumerate(notes):
        v = np.zeros(n)
        for d in (-0.06, 0.06):
            ph = 2 * np.pi * mtof(m) * 2 ** (d / 12) * t
            for k in range(1, 7):
                v += np.sin(k * ph) / k
        out += pan(v * env_ad(n, 0.004, tau), -0.4 + 0.8 * i / max(1, len(notes) - 1))
    out = lp(out, 2600)
    place(bus_dry, out, at, gain / len(notes))
    place(bus_verb, out, at, gain / len(notes) * 0.8)


def bell(at, m, gain=0.1, p=0.0, tau=1.0):
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * env_ad(n, 0.004, tau)
    s += 0.25 * np.sin(2 * np.pi * f * 2 * t) * env_ad(n, 0.003, tau * 0.4)
    place(bus_dry, pan(s, p), at, gain)
    place(bus_verb, pan(s, p), at, gain * 0.8)


# ---- the score ----------------------------------------------------------------
# Groove: kick on every beat, clap on 2 and 4, hats on the off-beats.
beat_i = 0
tt = 0.0
while tt < GROOVE_END - 1e-6:
    kick(tt, 0.5 if beat_i else 0.65)
    if beat_i % 2 == 1:
        clap(tt)
    hat(tt + EIGHTH, p=0.25 if beat_i % 2 else -0.25)
    tt += BEAT
    beat_i += 1

# Bass line under the groove: D, then G for the payoff (root notes, octave up
# harmonics so it is audible on phones).
for start, end, m in ((S1, S2, 38), (S2, S3, 43)):
    n = int((end - start) * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.clip(t / 0.01, 0, 1) * np.clip((end - start - t) / 0.03, 0, 1)
    pump = 0.35 + 0.65 * np.clip(((t % BEAT) / BEAT) * 3, 0, 1)    # sidechain-style pump
    place(bus_dry, s * pump, start, 0.16)

# Hook: every caption word pops, rising in pitch; "cashback" gets a bell
for i, a in enumerate(CAP1):
    word_pop(a, freq=700 + i * 90, p=-0.3 + i * 0.15)
bell(CAP1[4] + 0.04, 81, gain=0.08)

# Whip-pan into the payoff
whoosh(S2, length=0.45, peak=0.55, gain=0.45)

# Payoff: card pop, word pops, a shimmer on the light sweep
word_pop(S2 + 0.02, freq=520, gain=0.16)
for i, a in enumerate(CAP2):
    word_pop(a, freq=760 + i * 80, p=0.3 - i * 0.12)
for k, m in enumerate((86, 90, 93)):
    bell(CARD_SWEEP + 0.1 + k * 0.05, m, gain=0.035, p=-0.3 + k * 0.3, tau=0.5)

# Cut to the end card: riser, impact, warm D major stab
riser(S3 - 0.6, S3)
impact(S3)
stab(S3, [50, 54, 57, 62, 66], gain=0.6, tau=1.4)
word_pop(CTA_IN, freq=640, gain=0.14)
word_pop(CTA_PRESS, freq=480, gain=0.1)


# ---- mix ------------------------------------------------------------------------
def reverb_ir(seconds=1.4):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t / (seconds / 6.9))[:, None]
    ir = lp(ir, 7000)
    ir[: int(0.01 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0))


ir = reverb_ir()
wet = np.stack([fftconvolve(bus_verb[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = hp(bus_dry + wet * 0.5, 30, 2)

t = np.arange(N) / SR
mix *= np.clip((TOTAL - t) / 0.4, 0, 1)[:, None]
mix = np.tanh(mix * 1.6) / np.tanh(1.6)
mix *= 0.89 / np.max(np.abs(mix))

out = sys.argv[1] if len(sys.argv) > 1 else 'pieces/prx-explainer-ig-social/out/prx-explainer-ig-social-sound.wav'
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print('wrote', out)
