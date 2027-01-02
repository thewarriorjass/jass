"""Original score + sound design for TIDEBREAK, synthesised from nothing. 120 BPM, D minor.
usage: python3 audio.py out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; DUR = 58.0; N = int(SR * DUR); rng = np.random.default_rng(7)
music = np.zeros((N, 2)); fx = np.zeros((N, 2)); drums = np.zeros((N, 2)); send = np.zeros((N, 2))
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
def put(bus, t, x, g=1., pan=0., rev=0.):
    i = int(t * SR)
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n <= 0: return
    bus[i:i+n] += x[:n] * g
    if rev: send[i:i+n] += x[:n] * g * rev
def env(n, a=.005, r=.05):
    e = np.ones(n); A = min(n, int(a * SR)); R = min(n, int(r * SR)); e[:A] *= np.linspace(0, 1, A); e[n-R:] *= np.linspace(1, 0, R); return e
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, k=1.): t = T(d); u = (t / d) ** k; return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** u) / SR)
def varlp(x, f0, f1, steps=24, kind='low'):
    out = np.zeros_like(x); n = len(x); w = n // steps + 1
    for i in range(steps + 1):  # crossfaded bank of static filters
        c = i * n / steps; f = f0 * (f1 / f0) ** (i / steps); m = np.clip(1 - np.abs(np.arange(n) - c) / (n / steps), 0, 1)
        a, b = max(0, int(c - w) - 2000), min(n, int(c + w) + 1); 
        if b > a: out[a:b] += filt(x[a:b], kind, min(f, 20000)) * m[a:b]
    return out
# ---------- instruments
def saw(f, d, det=.006, v=5):
    t = T(d); o = np.zeros((len(t), 2))
    for i in range(v):
        k = (i - (v - 1) / 2) / max(1, v - 1) * 2; ph = rng.random(); s = 2 * ((t * f * (1 + det * k) + ph) % 1) - 1; p = (k * .8 + 1) * np.pi / 4; o[:, 0] += s * np.cos(p); o[:, 1] += s * np.sin(p)
    return o / v
def brass(f, d, cut=1400, a=.06, r=.25): x = saw(f, d, .005, 6) + .5 * saw(f / 2, d, .004, 3); return filt(x, 'low', cut) * env(len(x), a, r)[:, None]
def choir(f, d, a=.5, r=.8):
    t = T(d); o = np.zeros((len(t), 2))
    for i in range(6):
        vib = 1 + .004 * np.sin(2 * np.pi * (4.6 + .3 * i) * t + i); ph = 2 * np.pi * np.cumsum(f * (1 + .003 * (i - 2.5)) * vib) / SR; s = sum(np.sin(ph * k) * np.exp(-((k * f - 620) / 420) ** 2) + .55 * np.sin(ph * k) * np.exp(-((k * f - 1150) / 300) ** 2) + .18 * np.sin(ph * k) / k for k in range(1, 9)); o[:, i % 2] += s
    return o / 4 * env(len(t), a, r)[:, None]
def bell(f, d=2.5, b=3.01): t = T(d); return (np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 5) * np.sin(2 * np.pi * f * b * t)) * np.exp(-t * 2.4) + .3 * np.sin(2 * np.pi * f * 2.005 * t) * np.exp(-t * 4)) * env(len(t), .003, .1)
def taiko(f=62, d=.9, g=1.): t = T(d); b = np.sin(2 * np.pi * (f * t + 34 * (1 - np.exp(-t * 26)) / 26 * 2)) * np.exp(-t * 6.5); k = filt(noise(d), 'low', 1700) * np.exp(-t * 55) * .9; return np.tanh((b + k) * 1.6) * g
def rim(d=.12): t = T(d); return filt(noise(d), 'band', [1600, 5200]) * np.exp(-t * 60) * 1.2 + np.sin(2 * np.pi * 860 * t) * np.exp(-t * 90) * .4
def hat(d=.06): t = T(d); return filt(noise(d), 'high', 7500) * np.exp(-t * 90)
def bass(f, d): x = saw(f, d, .003, 3) + .6 * np.sin(2 * np.pi * f * T(d))[:, None]; return np.tanh(filt(x, 'low', 620) * 1.8) * env(len(x), .004, .03)[:, None]
# ---------- sound design
def punch(s=1.): d = .55; t = T(d); th = np.sin(2 * np.pi * (48 * t + 120 * (1 - np.exp(-t * 32)) / 32)) * np.exp(-t * 9); cr = filt(noise(d), 'band', [500, 4200]) * np.exp(-t * 34); sl = filt(noise(d), 'high', 3000) * np.exp(-t * 80) * .6; return np.tanh((th * 1.5 + cr * 1.1 + sl) * 1.5 * s)
def boom(s=1., d=2.6, f=34): t = T(d); return np.tanh((np.sin(2 * np.pi * (f * t + 90 * (1 - np.exp(-t * 9)) / 9)) * np.exp(-t * 2.1) * 1.6 + varlp(noise(d), 2600, 90) * np.exp(-t * 2.3) * 1.5) * s)
def splash(s=1., d=1.5): t = T(d); return varlp(noise(d), 6500, 700) * (np.exp(-t * 3.1) * (1 - np.exp(-t * 60))) * .9 * s + np.sin(2 * np.pi * (60 * t + 60 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 7) * .8 * s
def whoosh(d=.4, f0=400, f1=3200, pk=.6): n = int(d * SR); u = np.arange(n) / n; e = np.where(u < pk, (u / pk) ** 2, ((1 - u) / (1 - pk)) ** 1.5); x = noise(d); return (varlp(x, f0, f1) - varlp(x, f0 * .35, f1 * .35)) * e * 1.5
def drop(f=900, d=.35): t = T(d); return np.sin(2 * np.pi * (f * t + 500 * t * t)) * np.exp(-t * 17)
def riser(d, f0=90, f1=900): n = int(d * SR); u = np.arange(n) / n; x = filt(saw(f0, d, .01, 5)[:, 0] * 0 + varlp(noise(d), 300, 9000), 'high', 200) * u ** 2.4; return x * .8 + sweep(f0, f1, d, 1.6) * u ** 2 * .22
NOTE = lambda s: 440 * 2 ** ((({'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[s[0]] + (1 if '#' in s else -1 if 'b' in s else 0)) + 12 * (int(s[-1]) + 1) - 69) / 12)
# ======================= SCORE
def pad(t, d, ns, g=.1, a=.8, r=1.2):
    for n in ns: put(music, t, choir(NOTE(n), d, a, r), g, rev=.6)
pad(0, 6, ['D3', 'A3'], .085, 1.5, 1); put(music, 0, filt(saw(NOTE('D2'), 6, .004, 5), 'low', 260) * env(int(6 * SR), 1.5, .8)[:, None], .26); put(music, 2.0, bell(NOTE('A4')), .10, -.3, .8); put(music, 2.55, bell(NOTE('D5')), .12, .3, .8)
for t in (3.2, 3.72, 4.2): put(drums, t, taiko(48, 1.1), .5, rev=.3)
def groove(t0, t1, roots, heavy=1., six=True):
    b = t0; i = 0
    while b < t1 - .01:
        r = NOTE(roots[int((b - t0) / 2) % len(roots)]); s = i % 16
        if s in (0, 3, 6, 10, 12): put(drums, b, taiko(58 if s else 50), (.8 if s == 0 else .5) * heavy, [-.3, .3][i % 2], .16)
        if s in (4, 12): put(drums, b, rim(), .42 * heavy, .2, .25); put(drums, b, filt(noise(.22), 'band', [900, 6000]) * np.exp(-T(.22) * 20), .34 * heavy, rev=.2)
        if six: put(drums, b, hat(), (.16 if s % 4 == 2 else .07) * heavy, .35)
        put(music, b, bass(r * (2 if s in (6, 14) else 1), .115), .30 * heavy); b += .125; i += 1
def stab(t, ns, d=.45, g=.2, cut=1900):
    for n in ns: put(music, t, brass(NOTE(n), d, cut, .008, .2), g, rev=.3)
stab(6, ['D2', 'D3', 'A3', 'D4'], .5, .2); groove(6.5, 9.5, ['D2', 'F2'])
for t, n in ((6.5, 'D4'), (7, 'F4'), (7.5, 'E4'), (8, 'A4'), (8.5, 'G4'), (9, 'F4')): stab(t, [n, 'D3'], .3, .12, 1500)
for t, c in ((9.5, ['D3', 'A3', 'D4']), (10, ['F3', 'C4', 'F4']), (10.5, ['G3', 'D4', 'G4']), (11, ['A3', 'E4', 'A4', 'C#4'])): stab(t, c, .42, .17, 2400); put(drums, t, taiko(44, 1.2), .9, rev=.3); [put(drums, t + k * .125, taiko(70, .4), .34, (-1) ** k * .5) for k in (1, 2, 3) if t < 11]
n = int(1.45 * SR); tr = .55 + .45 * np.sign(np.sin(2 * np.pi * 14 * T(1.45))); [put(music, 11.05, filt(saw(NOTE(x), 1.45, .008), 'low', 2600) * (tr * np.linspace(.2, 1, n))[:, None], .11, rev=.3) for x in ('A3', 'Bb3', 'E4')]
stab(12.5, ['D2', 'Ab3', 'D4'], .35, .2); stab(13, ['C#2', 'G3', 'C#4'], .6, .24); pad(14.6, 2.6, ['D3', 'Eb3'], .05, .8, .5); put(music, 14.7, filt(saw(NOTE('D1') * 2, 2.5, .004), 'low', 220) * env(int(2.5 * SR), .5, .3)[:, None], .32)
groove(17, 21, ['D2', 'Bb1'], 1.05); mel = ['D4', 'F4', 'A4', 'G4', 'F4', 'E4', 'F4', 'C4', 'D4', 'F4', 'Bb4', 'A4', 'G4', 'F4', 'E4', 'C#4']
for i, m in enumerate(mel): put(music, 17 + i * .25, filt(saw(NOTE(m), .24, .006), 'low', 3200) * env(int(.24 * SR), .006, .08)[:, None], .13, rev=.3)
for i in range(32): put(drums, 17 + i * .125, taiko(74, .3), .22 * (1 + (i % 4 == 0)), (-1) ** i * .55)
stab(21, ['D2', 'D3', 'A3', 'F4', 'D4'], .9, .22, 2600); put(music, 21.1, brass(NOTE('D2'), 1.3, 500, .3, .1), .2); stab(22.5, ['Eb2', 'Bb3', 'Eb4'], .8, .22)
pad(22.9, 4.2, ['D3', 'F3', 'A3', 'D4'], .07, 1.6, .5); put(music, 23, filt(saw(NOTE('D2'), 4, .005), 'low', 300) * np.linspace(.2, 1, int(4 * SR))[:, None], .34)
for i in range(6): put(drums, 23 + i * .5, taiko(46, 1), .22 + .07 * i, rev=.3)
stab(25.2, ['D2', 'Ab3'], .6, .2); stab(26, ['D2', 'A3', 'D4', 'F4'], 1., .24, 3000)
ar = ['D3', 'A3', 'D4', 'F4', 'E4', 'D4', 'A3', 'F3']; rt = ['D2', 'D2', 'Bb1', 'A1']
for i in range(31): b = 27 + i * .125; put(music, b, filt(saw(NOTE(ar[i % 8]), .12, .005), 'low', 900 + 110 * i) * env(int(.12 * SR), .004, .04)[:, None], .09 + .0032 * i, rev=.3)
for i in range(8): put(drums, 27 + i * .5, taiko(46, 1), .4 + .06 * i, rev=.25); put(music, 27 + i * .5, bass(NOTE(rt[i // 2]), .42), .24) if i < 8 else 0
pad(28.9, 2.0, ['A3', 'C#4', 'E4'], .075, 1.4, .06); put(music, 28.9, riser(2.02), .5, rev=.1)
def epic(t0, chords, L=1.5, g=1., choirg=.06, lead=None):
    for i, c in enumerate(chords):
        t = t0 + i * L
        for q in c: put(music, t, brass(NOTE(q), L, 1700, .03, .12), .125 * g, rev=.25); 
        for q in c[1:]: put(music, t, choir(NOTE(q) * 2, L, .12, .2), choirg * g, rev=.5)
        for k, h in ((0, 1.), (.375, .5), (.75, .8), (1.125, .5), (1.25, .55), (1.375, .6)):
            if k < L: put(drums, t + k, taiko(46 if h > .7 else 64, 1.1), h * .85 * g, rev=.28)
        put(drums, t + .75, filt(noise(.5), 'band', [500, 7000]) * np.exp(-T(.5) * 9), .42 * g, rev=.35)
        for k in range(int(L / .125)): put(music, t + k * .125, bass(NOTE(c[0]), .11), .26 * g)
    for t, m, d in lead or []: put(music, t, filt(saw(NOTE(m), d, .007, 7), 'low', 3600) * env(int(d * SR), .03, .12)[:, None], .17 * g, rev=.45)
epic(31, [['D2', 'D3', 'F3', 'A3'], ['Bb1', 'D3', 'F3', 'Bb3'], ['G1', 'D3', 'G3', 'Bb3'], ['A1', 'C#3', 'E3', 'A3']], 1.625, .95, lead=[(31, 'A4', .75), (31.75, 'D5', .8), (32.625, 'C5', .5), (33.125, 'Bb4', 1), (34.25, 'G4', .75), (35, 'Bb4', .8), (35.875, 'A4', 1.5)])
for t in (37.55, 37.95 - .15): put(drums, t, taiko(40, .8), .6)
for t, b in ((38, 'A4'), (38.5, 'D5'), (39.0, 'F5')): put(music, t, bell(NOTE(b), 3, 2.0), .3, rev=.9); put(music, t, bell(NOTE(b) / 2, 3, 2.0), .22, rev=.6)
pad(38, 1.5, ['A3', 'D4', 'F4'], .08, .5, .05); put(music, 38.2, riser(1.3, 120, 1400), .55)
epic(39.5, [['D2', 'D3', 'A3', 'D4', 'F4'], ['Bb1', 'F3', 'Bb3', 'D4'], ['C2', 'G3', 'C4', 'E4']], 1., 1.12, .085, [(39.5, 'D5', .5), (40, 'F5', .5), (40.5, 'Bb5', .75), (41.25, 'A5', .25), (41.5, 'G5', .5)])
pad(43.4, 4.6, ['D3', 'A3', 'D4'], .05, 2, 2)
for c, t, d in ((['Bb2', 'F3', 'D4'], 47, 3.0), (['C3', 'G3', 'E4'], 50, 2.6), (['D3', 'A3', 'F#4'], 52.6, 5.3)): pad(t, d + .5, c, .07, .9, 1.4); put(music, t, filt(saw(NOTE(c[0]) / 2, d, .004), 'low', 240) * env(int(d * SR), .6, .8)[:, None], .16)
for t, m in ((47.3, 'D5'), (47.8, 'F5'), (48.3, 'Bb4'), (49.3, 'A4'), (50.05, 'G4'), (50.55, 'C5'), (51.05, 'E5'), (52.6, 'F#5'), (53.1, 'D5'), (54.1, 'A4'), (54.6, 'D5'), (55.1, 'A5')): put(music, t, bell(NOTE(m), 3.2, 2.0), .15, rng.uniform(-.4, .4), .9)
# ======================= EFFECTS
put(fx, 1.0, drop(760), .6, .1, .9); put(fx, 1.14, drop(1250, .22), .22, .2, .9); put(fx, 3.72, whoosh(.5, 200, 1500), .5); put(fx, 4.3, riser(.72), .5)
wind = filt(rng.standard_normal((N, 2)), 'band', [180, 900]); put(fx, 0, wind * (.5 + .5 * np.sin(np.arange(N) / SR * .7))[:, None], .022)
put(fx, 5.0, splash(1.), .7, -.4); put(fx, 5.03, splash(1.), .7, .4); [put(fx, 5.1 + i * .125, splash(.5, .4), .5, (-1) ** i * .5) for i in range(7)]; put(fx, 5.35, whoosh(.66, 300, 4200, .93), 1.)
for t, s, p in ((6.0, 1.4, 0), (6.77, .7, .2), (7.5, 1.2, .1), (7.76, .8, -.1), (8.02, 1., 0), (8.52, 1.1, -.2), (9.5, 1.1, .3), (10., 1.1, -.3), (10.5, 1.1, .3), (11., 1.3, 0), (12.5, 1.1, 0), (13.03, 1.4, 0), (21., 1.6, 0)): put(fx, t, punch(s), .85, p, .22); put(fx, t - .14, whoosh(.17, 700, 5000, .85), .45, p)
for t, s in ((6., .9), (11., .6), (13.03, .8), (21., 1.), (22.5, 1.), (25.2, 1.), (26., 1.15), (31., 1.), (31.43, 1.25), (39.5, 1.3), (41.28, 1.)): put(fx, t, boom(s), .8, rev=.25)
for t, p in ((9.33, -.5), (9.73, .5), (10.23, -.5), (10.73, .5)): put(fx, t, whoosh(.24, 900, 7000, .8), .6, p, .2)
put(fx, 11.05, (filt(noise(1.4), 'band', [2000, 7000]) * (rng.random(int(1.4 * SR)) > .992) * 3), .5); put(fx, 13.05, whoosh(.42, 5000, 500, .9), 1.1)
for t, s in ((13.46, 1.6), (13.85, .9), (14.2, .8), (14.96, .7), (9.18, .5), (22.1, .8), (46.5, 1.5)): put(fx, t, splash(s, 1.4 + .6 * s), .8, rng.uniform(-.3, .3), .25)
put(fx, 14.5, boom(1.2), .9, rev=.3); [put(fx, 14.5 + rng.random() ** 1.6 * 1.3, filt(punch(.5), 'low', 900 + 2200 * rng.random()), .5 * rng.random(), rng.uniform(-.8, .8), .2) for _ in range(22)]; [put(fx, 14.95 + i * .11, splash(.35, .6), .5, rng.uniform(-.7, .7)) for i in range(9)]
for i in range(12):
    f = NOTE('A4') * 2 ** ([0, 3, 7, 10][i % 4] / 12 + (i // 4) * .5); put(fx, 15.72 + i * .1, bell(f, .9, 5.4), .16, -.7 + i * .127, .6)
    t0 = 17.06 + i * .262; put(fx, t0 + .1, whoosh(.34, 4500, 900, .9), .5, rng.uniform(-.7, .7)); put(fx, t0 + .42, boom(.8, 1.1, 52), .62, rng.uniform(-.6, .6), .15); put(fx, t0 + .42, splash(.7, .8), .4, rng.uniform(-.6, .6))
[put(fx, 17.15 + i * .137, splash(.3, .22), .5, (-1) ** i * .25) for i in range(23)]; put(fx, 20.56, whoosh(.45, 300, 5200, .92), 1.1); put(fx, 21.1, sweep(300, 1500, 1.3) * np.linspace(.5, 0, int(1.3 * SR)), .12)
for i in range(46): put(fx, 23.2 + rng.random() * 7.4, drop(rng.uniform(800, 2400), .2), .07 + .06 * rng.random(), rng.uniform(-.9, .9), .8)
def rumble(d, f=(28, 140)): return filt(noise(d), 'band', list(f))
put(fx, 23.6, rumble(3.4)[:, None] * np.linspace(0, 1, int(3.4 * SR))[:, None] * np.ones((1, 2)), 1.0)
def zap(d, rate=22): x = np.zeros(int(d * SR)); [x.__setitem__(slice(k, k + 900), rng.standard_normal(len(x[k:k+900])) * np.exp(-np.arange(len(x[k:k+900])) / 180) * rng.random()) for k in rng.integers(0, len(x), int(rate * d))]; return filt(x, 'high', 1400)
put(fx, 24.9, zap(2.2), .5, .2, .2); put(fx, 27.5, zap(3.4, 16), .38, .3, .2)
t = T(3.4); put(fx, 27.5, (np.sin(2 * np.pi * np.cumsum(220 * 2 ** (t / 3.4 * 1.5)) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(331 * 2 ** (t / 3.4 * 1.5)) / SR)) * (t / 3.4) ** 1.5 * (.7 + .3 * np.sin(2 * np.pi * (4 + 5 * t) * t)) * env(len(t), .1, .02), .13, rev=.3)
# the two streams: a watery roar on the left, a crackling lance on the right, pushed hard at the surge
d = 12.4; t = T(d); w = filt(noise(d), 'band', [250, 2600]) * (.75 + .25 * np.sin(2 * np.pi * 9 * t)) ; e = filt(np.sign(np.sin(2 * np.pi * 73 * t + 3 * np.sin(2 * np.pi * 31 * t))) + .7 * noise(d), 'band', [90, 3000]); g1 = np.interp(t, [0, .05, 5, 6.45, 6.5, 7, 8.4, 8.5, 10.3, 11.1, 12.4], [0, 1, .9, .7, .08, .2, .6, 1.6, 1.8, 1.3, 0]); g2 = np.interp(t, [0, .05, 5, 6.45, 6.5, 7, 8.4, 8.5, 10., 10.3, 12.4], [0, .8, 1., 1.1, .1, .4, .8, .9, .6, 0, 0])
put(fx, 31, w * g1, .30, -.35, .12); put(fx, 31, e * g2, .15, .4, .1); put(fx, 31, rumble(d, (26, 95)) * np.maximum(g1, g2), 1.1); put(fx, 31.3, zap(10, 18) * np.interp(T(10), [0, 6.1, 6.2, 6.7, 8, 10], [1, 1, .1, .2, 1, 1]), .42, 0, .2)
put(fx, 41.3, sweep(180, 1900, .86, 1.4) * np.linspace(.1, 1, int(.86 * SR)) ** 2, .16); put(fx, 42.3, boom(1.8, 6.5, 27), 1.35, rev=.5); put(fx, 42.3, boom(1.4, 3, 41), .8, -.5, .3); put(fx, 42.34, varlp(noise(5), 7000, 120) * np.exp(-T(5) * .85), .55, .4, .4); put(fx, 43.6, whoosh(2.4, 200, 1300, .45), .6, rev=.2)
put(fx, 45.3, sweep(1700, 420, 1.2) * np.linspace(0, 1, int(1.2 * SR)) ** 2, .10, rev=.3)
t = T(DUR - 45.6); r = filt(rng.standard_normal((len(t), 2)), 'band', [900, 9000]); put(fx, 45.6, r * np.interp(t, [0, 1.2, 5.9, 8, 12.4], [0, 1, 1, .12, .0])[:, None], .05); [put(fx, 46 + rng.random() ** .8 * 9, drop(rng.uniform(900, 2600), .16), .05, rng.uniform(-.9, .9), .6) for _ in range(90)]
for i in range(8): put(fx, 48.95 + i * .275, splash(.16, .3), .5, (-1) ** i * .1, .3)
put(fx, 52.62, bell(NOTE('D5'), 3.5, 2.0), .22, 0, 1.); put(fx, 52.62, boom(.35, 1.6, 40), .4)
# ======================= MIX
ir = rng.standard_normal((int(2.8 * SR), 2)) * np.exp(-T(2.8) * 2.3)[:, None]; ir = filt(filt(ir, 'low', 5200), 'high', 180); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
tt = np.arange(N) / SR; duck = np.ones(N)
for h, a in ((6, .6), (11, .4), (13.03, .5), (14.5, .5), (21, .5), (22.5, .5), (26, .4), (31, .4), (31.43, .4), (39.5, .35), (42.3, .9)): m = tt >= h; duck[m] *= 1 - a * np.exp(-(tt[m] - h) * 5)
hush = np.interp(tt, [0, 30.9, 30.93, 30.995, 31, 37.48, 37.54, 37.95, 38, 42.08, 42.14, 42.295, 42.3, 58], [1, 1, .05, .05, 1, 1, .3, .3, 1, 1, .02, .02, 1, 1])
mix = (music * .95 * duck[:, None] + drums * .78 + fx * .74 + wet * .42) * hush[:, None]; mix = filt(mix, 'high', 24); lo = np.abs(mix).max(1)
blk = 480; pk = np.maximum.reduceat(lo, np.arange(0, N, blk)); pk = np.array([pk[max(0, i-3):i+4].max() for i in range(len(pk))]); g = np.minimum(1, .95 / np.maximum(pk, 1e-6)) ** .72; g = np.convolve(np.pad(g, 6, 'edge'), np.ones(13) / 13, 'valid'); mix *= np.interp(np.arange(N), np.arange(len(g)) * blk, g)[:, None]
mix = np.tanh(mix * 1.15) ; mix *= np.interp(tt, [0, .05, 56.6, 57.9, 58], [0, 1, 1, 0, 0])[:, None]; mix *= .93 / np.abs(mix).max(); wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
seg = [(a, a + 2) for a in range(0, 58, 2)]; print(' '.join(f"{a}:{20*np.log10(np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean())+1e-9):.0f}" for a, b in seg))
