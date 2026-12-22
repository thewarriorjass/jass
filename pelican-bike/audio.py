"""Synthesizes the 4 s looping soundtrack (no samples). Tails wrap around, so it loops cleanly."""
import os, wave
import numpy as np

SR, DUR = 48000, 4.0
N = int(SR * DUR)
mix = np.zeros((N, 2))
rng = np.random.default_rng(7)

def add(t0, sig, gain=1.0, pan=0.0):
    idx = (int(t0 * SR) + np.arange(len(sig))) % N
    np.add.at(mix[:, 0], idx, sig * gain * np.sqrt((1 - pan) / 2))
    np.add.at(mix[:, 1], idx, sig * gain * np.sqrt((1 + pan) / 2))

def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=.005, decay=6.0):
    t = tt(d)
    return np.minimum(1, t / a) * np.exp(-t * decay) * np.minimum(1, (d - t) / .01)
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def noise(d, lo, hi):
    n = int(d * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    x = np.fft.irfft(spec, n)
    return x / np.abs(x).max()
def hz(m): return 440 * 2 ** ((m - 69) / 12)

def pluck(m, d=1.2):                      # Karplus-Strong ukulele
    p = int(SR / hz(m)); n = int(d * SR)
    y = np.zeros(n)
    y[:p] = np.convolve(rng.uniform(-1, 1, p), np.ones(4) / 4, 'same')
    for i in range(p + 1, n):
        y[i] = .996 * .5 * (y[i - p] + y[i - p - 1])
    return y * np.minimum(1, (d - tt(d)) / .1)

# music: 120 bpm, two bars (C - Am / F - G)
for i, chord in enumerate([[60, 64, 67, 72], [57, 60, 64, 69], [57, 60, 65, 69], [59, 62, 67, 71]]):
    for off, vel in [(0, .11), (.5, .07), (.75, .05)]:
        for k, m in enumerate(chord):
            add(i + off + k * .012, pluck(m), vel, -.3)
    for j, m in enumerate([chord[0] - 24, chord[2] - 24]):
        d = .42
        add(i + j * .5, np.sin(2 * np.pi * hz(m) * tt(d)) * env(d, .008, 5), .22)
melody = [(0, 76), (.25, 79), (.5, 81), (.75, 79), (2.5, 77), (2.75, 81), (3.0, 79), (3.5, 74), (3.75, 72)]
for t0, m in melody:
    d = .34; t = tt(d)
    whistle = sweep(hz(m) * (1 + .006 * np.sin(2 * np.pi * 6 * t))) * env(d, .025, 4)
    add(t0, whistle, .09, .25)
for i in range(16):                       # shaker
    add(i * .25, noise(.08, 5000, 12000) * env(.08, .012, 50), .05 if i % 2 else .025, .4)

# road, wind and freewheel
wind = noise(DUR, 120, 900) * (.75 + .25 * np.sin(2 * np.pi * np.arange(N) / N * 3))
add(0, wind, .035)
for i in range(48):
    add(i / 12, noise(.012, 2500, 8000) * env(.012, .001, 300), .045, -.45)

# fish makes a break for it
t = tt(.4)
add(1.05, noise(.25, 900, 6000) * env(.25, .004, 16), .22, .35)              # splash
add(1.05, sweep(190 + 260 * t / .4 + 90 * np.sin(2 * np.pi * 17 * t)) * env(.4, .005, 6), .2, .35)   # boing
t = tt(.8)
add(1.3, sweep(1500 - 900 * t / .8) * np.sin(np.pi * t / .8) ** .6, .075, .2)    # falling whistle

# chomp, gulp
add(2.2, noise(.07, 300, 5000) * env(.07, .001, 55), .5, .2)
add(2.2, np.sin(2 * np.pi * 110 * tt(.15)) * env(.15, .001, 28), .5, .2)
for t0, f0 in [(2.55, 330), (2.73, 250)]:
    t = tt(.16)
    add(t0, sweep(f0 * (1 - .55 * np.sin(np.pi * t / .16))) * np.sin(np.pi * t / .16), .36, .1)

# happy honk
t = tt(.22)
phase = 2 * np.pi * np.cumsum(430 - 120 * t / .22) / SR
honk = sum(np.sin(k * phase) / k for k in range(1, 12)) * (1 + .5 * np.sin(2 * np.pi * 55 * t))
add(2.86, honk * np.sin(np.pi * t / .22) ** .5, .075, .1)

# ding ding
for t0 in (3.1, 3.36):
    t = tt(1.1)
    bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(2093, 1, 4), (3140, .5, 6), (5230, .25, 9)])
    add(t0, bell * np.minimum(1, t / .002) * np.minimum(1, (1.1 - t) / .05), .14, .3)

mix = np.tanh(mix * 1.25)
mix *= .89 / np.abs(mix).max()
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soundtrack.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
