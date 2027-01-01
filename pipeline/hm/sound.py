"""Sound for the regular shorts (approved by Bronsin Jan 1, 2027): voice + a soft bed far below it + a few natural noises.
NEVER add dings, chimes, beeps, blips, whooshes, ticking or melodies: Bronsin rejected them. Every effect here starts from noise, not from a note.

scenes.py: SFX() returns [(seconds, name)] or [(seconds, name, loudness)], loudness 1.0 = normal. Names: see FX.
"""
import json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter
from . import core
SR = 48000
VOICE, BED_DB = .135, -23             # music sits 23 dB under the voice


def nz(r, d): return r.standard_normal(int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
    return sosfilt(butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), x)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def _grains(r, d, rate, lo, hi, dec, shape=None, jitter=.3):
    """many tiny noise clicks: friction, rattles, crackle"""
    x = np.zeros(int(d * SR)); p = 0.0
    while p < d - .03:
        q = p / d; g = nz(r, .03) * np.exp(-tt(.03) / dec); i = int(p * SR); g = g[:len(x) - i]; x[i:i + len(g)] += g * r.uniform(.4, 1) * (shape(q) if shape else 1); p += r.uniform(1 - jitter, 1 + jitter) / (rate(q) if callable(rate) else rate)
    return nrm(filt(x, lo, hi))
swell = lambda q: np.sin(np.pi * min(1, q * 1.03)) ** .7


def thud(r): t = tt(.28); return nrm(filt(nz(r, .28), hi=170, o=3) * np.exp(-t / .055) * 3 + filt(nz(r, .28), 350, 1100) * np.exp(-t / .014) * .5)
def tap(r): t = tt(.10); return nrm(filt(nz(r, .10), 500, 2600) * np.exp(-t / .007))
def latch(r): x = np.zeros(int(.2 * SR)); a = tap(r); i = int(.055 * SR); x[:len(a)] += a * .6; x[i:i + len(a)] += nrm(filt(nz(r, .10), 300, 1700) * np.exp(-tt(.10) / .010)); return nrm(x)
def snap(r): t = tt(.12); return nrm(filt(nz(r, .12), 1200, 6000) * np.exp(-t / .004) + .5 * filt(nz(r, .12), 250, 900) * np.exp(-t / .012))
def creak(r): return _grains(r, .55, lambda q: 38 + 55 * q, 420, 1900, .0028, swell)
def squeak(r): return _grains(r, .34, lambda q: 90 + 120 * q, 900, 3200, .0015, swell)
def scrape(r): return _grains(r, .5, 260, 700, 4200, .003, swell, .8)
def slide(r): t = tt(.5); return nrm(filt(nz(r, .5), 180, 900) * np.sin(np.pi * t / .5) ** 1.5)
def rustle(r): return _grains(r, .38, 48, 2200, 6500, .004, None, .9)
def rattle(r): return _grains(r, .6, 30, 900, 5000, .006, swell, .7)
def paper(r): return _grains(r, .5, 120, 1800, 8000, .005, swell, .9)
def crackle(r): return _grains(r, 1.6, 26, 1500, 7000, .0015, lambda q: 1 - .6 * q, .95)
def pop(r): t = tt(.20); return nrm(nrm(filt(nz(r, .20), 330, 820) * np.exp(-t / .016)) + .75 * nrm(filt(nz(r, .20), hi=210) * np.exp(-t / .030)) + .45 * nrm(filt(nz(r, .20), 1500, 5000) * np.exp(-t / .003)))
def fizz(r):
    d = 2.4; t = tt(d); k = np.zeros(len(t)); n = int(d * 420); i = (r.beta(1, 2.4, n) * (len(t) - 200)).astype(int); k[i] = r.uniform(.3, 1, n) * r.choice([-1, 1], n)
    return nrm((filt(nz(r, d), 4200, 12000) * .12 + filt(k, 2500, 9000) * 2.2) * np.clip(t / .05, 0, 1) * np.exp(-t / .8) * np.clip((d - t) / .3, 0, 1))
def air(r): t = tt(.9); return nrm(filt(nz(r, .9), 900, 5200) * np.clip(t / .04, 0, 1) * np.exp(-t / .25))                     # a puff of air or steam
def wind(r): t = tt(1.8); return nrm(filt(nz(r, 1.8), 200, 900) * np.sin(np.pi * t / 1.8) ** 1.3 * (1 + .4 * np.sin(2 * np.pi * 1.7 * t)))
def water(r): t = tt(1.4); x = _grains(r, 1.4, 75, 350, 2600, .007, swell, .9); return nrm(x + .35 * nrm(filt(nz(r, 1.4), 500, 3500) * np.sin(np.pi * t / 1.4)))
def splash(r): t = tt(.7); return nrm(filt(nz(r, .7), 600, 6000) * np.clip(t / .012, 0, 1) * np.exp(-t / .13) + .5 * _grains(r, .7, 60, 500, 3000, .006, lambda q: 1 - q, .9))
def bubbles(r): return _grains(r, 1.2, 15, 250, 900, .010, swell, .9)
def motor(r): t = tt(1.4); return nrm(filt(nz(r, 1.4), 90, 520) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * t / 1.4) ** .6)
def rumble(r): t = tt(1.1); return nrm(filt(nz(r, 1.1), 40, 190) * np.sin(np.pi * t / 1.1) ** .8)
# name -> (sound, normal loudness)
FX = {"thud": (thud, .30), "tap": (tap, .12), "latch": (latch, .16), "snap": (snap, .20), "creak": (creak, .12), "squeak": (squeak, .07), "scrape": (scrape, .08), "slide": (slide, .07), "rustle": (rustle, .07), "rattle": (rattle, .08),
      "paper": (paper, .08), "crackle": (crackle, .09), "pop": (pop, .48), "fizz": (fizz, .085), "air": (air, .09), "wind": (wind, .07), "water": (water, .10), "splash": (splash, .16), "bubbles": (bubbles, .09), "motor": (motor, .07), "rumble": (rumble, .16)}

PROG = [(0, 7, 16, 23), (-3, 7, 12, 16), (5, 12, 16, 21), (-5, 7, 14, 21)]
def bed(total, seed):
    """Slow, warm chords that wrap round at the end of the loop. The key changes with the episode number."""
    N = int((total + 8) * SR); x = np.zeros((N, 2)); key = 48 + (seed * 3) % 7; n = max(4, round(total / 4.4)); d = total / n
    for i in range(n):
        t = np.arange(int((d + 2.4) * SR)) / SR; env = np.clip(t / 1.4, 0, 1) ** 1.5 * np.clip((d + 2.4 - t) / 2.4, 0, 1) ** 1.5; j = int(i * d * SR)
        for q, s in enumerate(PROG[i % 4]):
            f = mtof(key + s)
            for c, det in ((0, -.7), (1, .7)): ph = 2 * np.pi * (f + det * .35) * t; x[j:j + len(t), c] += env * (np.sin(ph) + .18 * np.sin(2 * ph)) * (.5, .34, .26, .16)[q]
        for q, b in enumerate((0, 2)):
            t = np.arange(int(2.6 * SR)) / SR; f = mtof(key + 12 + PROG[i % 4][(i + 2 * q + 1) % 4]); y = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-t / .3)) * np.exp(-t / .75) * np.clip(t / .025, 0, 1); k = j + int(b * d / 4 * SR); p = .4 + .2 * q
            x[k:k + len(t), 0] += y * .30 * (1 - p); x[k:k + len(t), 1] += y * .30 * p
    M = int(total * SR); x[:N - M] += x[M:]; x = sosfilt(butter(2, 1500, "low", fs=SR, output="sos"), x[:M], axis=0); return x / np.sqrt((x ** 2).mean())
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def make(ep, cues=(), seed=0):
    total = core.TOTAL; M = int(total * SR); v, vs = sf.read(f"{ep}/voice.wav"); v = np.interp(np.arange(M) / SR, np.arange(len(v)) / vs, v, right=0)
    act = np.abs(lfilter([.002], [1, -.998], np.abs(v))) > .02; v = v * VOICE / np.sqrt((v[act] ** 2).mean()); r = np.random.default_rng(seed + 1); fx = np.zeros((M + SR * 4, 2)); n = 0
    for cue in cues:
        t, name, g = (*cue, 1.0)[:3]
        if name not in FX: raise SystemExit(f"Unknown sound '{name}'. Use one of: {', '.join(FX)}. No chimes or beeps.")
        if 0 <= t < total: f, g0 = FX[name]; x = f(r); i = int(t * SR); p = r.uniform(-.2, .2); fx[i:i + len(x), 0] += x * g0 * g * (1 - p); fx[i:i + len(x), 1] += x * g0 * g * (1 + p); n += 1
    if n > 10: print(f"WARNING: {n} sound effects is a lot. Keep only the ones the viewer can see happening (about 4-8).")
    b = bed(total, seed) * VOICE * 10 ** (BED_DB / 20); out = v[:, None] + b + fx[:M]; out *= .84 / np.abs(out).max(); sf.write(f"{ep}/mix.wav", out.astype(np.float32), SR)
    print(f"sound: {n} natural effects, music {20 * np.log10(np.sqrt((v[act] ** 2).mean()) / np.sqrt((b[act] ** 2).mean())):.0f} dB under the voice")
