"""Natural-sounding ambience for the realistic version: surf, wind, tyres, freewheel and the story's effects.
All synthesized; tails wrap around so the 4 s loop is clean."""
import os, wave
import numpy as np

SR, DUR = 48000, 4.0
N = int(SR * DUR)
mix = np.zeros((N, 2))
rng = np.random.default_rng(11)

def add(t0, sig, gain=1.0, pan=0.0):
    idx = (int(t0 * SR) + np.arange(len(sig))) % N
    np.add.at(mix[:, 0], idx, sig * gain * np.sqrt((1 - pan) / 2))
    np.add.at(mix[:, 1], idx, sig * gain * np.sqrt((1 + pan) / 2))

def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a, decay):
    t = tt(d)
    return np.minimum(1, t / a) * np.exp(-t * decay) * np.minimum(1, (d - t) / .01)
def noise(d, lo, hi, tilt=0.0):
    n = int(d * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= ((f >= lo) & (f <= hi)) * np.maximum(f, 20) ** -tilt
    x = np.fft.irfft(spec, n)
    return x / np.abs(x).max()
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)

phase = np.arange(N) / N * 2 * np.pi        # slow swells that repeat with the loop
for pan, offset in ((-.8, 0), (.8, 2.1)):
    add(0, noise(DUR, 80, 2500, .6) * (.65 + .35 * np.sin(phase + offset)), .16, pan)   # surf
    add(0, noise(DUR, 150, 700, .3) * (.8 + .2 * np.sin(3 * phase + offset)), .07, pan) # wind
add(0, noise(DUR, 200, 1800, .5), .06)                                                  # tyres on asphalt
for i in range(72):                                                                     # freewheel
    add(i / 18, noise(.008, 2500, 9000) * env(.008, .0005, 500), .06 * rng.uniform(.7, 1), -.3)
for i in range(10):                                                                     # pedal strokes
    add(i * .4, noise(.16, 300, 1500) * np.sin(np.pi * tt(.16) / .16) ** 2, .05)

def gull(t0, f0, gain, pan):
    d = .32; t = tt(d); u = t / d
    f = f0 * (1 + .22 * np.sin(np.pi * u ** .6) - .12 * u) * (1 + .012 * np.sin(2 * np.pi * 38 * t))
    cry = sweep(f) + .5 * sweep(2 * f) + .2 * sweep(3 * f)
    add(t0, cry * np.sin(np.pi * u) ** 1.5, gain, pan)
gull(.20, 1250, .035, .6); gull(.55, 1180, .022, .7); gull(3.70, 1400, .02, -.6)

add(1.05, noise(.3, 700, 7000, .2) * env(.3, .004, 14), .22, .35)                       # fish thrashes out
for k in range(5):
    add(1.08 + .07 * k, noise(.03, 900, 5000) * env(.03, .001, 120), .12 / (1 + k * .3), .3)
add(2.20, noise(.06, 400, 6000) * env(.06, .0005, 70), .55, .2)                         # bill clacks shut
add(2.20, np.sin(2 * np.pi * 140 * tt(.12)) * env(.12, .001, 34), .4, .2)
for t0, f0 in [(2.56, 260), (2.74, 190)]:                                               # swallow
    u = tt(.14) / .14
    add(t0, (sweep(f0 * (1 - .5 * np.sin(np.pi * u))) + .25 * noise(.14, 100, 900)) * np.sin(np.pi * u) ** 1.5, .3, .1)
for k, t0 in enumerate((2.88, 2.99)):                                                   # low pelican grunt
    d = .09; t = tt(d); ph = 2 * np.pi * np.cumsum(np.full(len(t), 155 - 20 * k)) / SR
    grunt = sum(np.sin(h * ph) / h for h in range(1, 14)) * (1 + .7 * np.sin(2 * np.pi * 34 * t))
    add(t0, grunt * np.sin(np.pi * t / d), .09, .1)
for t0 in (3.1, 3.36):                                                                  # bicycle bell
    t = tt(1.2)
    bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
               [(2117, 1, 3.6), (2131, .6, 3.6), (3170, .45, 5.5), (5290, .22, 8), (7400, .1, 12)])
    add(t0, bell * np.minimum(1, t / .0015) * np.minimum(1, (1.2 - t) / .05), .1, .3)

mix = np.tanh(mix * 1.2)
mix *= .85 / np.abs(mix).max()
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soundtrack.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
