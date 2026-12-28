"""Extra instruments for episode 8: drill, acid, jackhammer, disco, cash register, snore, toothbrush (all synthesised, nothing sampled)"""
import numpy as np
import snd7_lib
def make(SR, rng, bp, nz, norm, T):
    G = snd7_lib.make(SR, rng, bp, nz, norm, T); note = G['note']; mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    def drill(d, load=(), f0=1500., f1=3300.):
        """dentist drill: turbine whine that runs up and drops when it bites. load: list of (time, amount)"""
        t = T(d); F = f0 + (f1 - f0) * (1 - np.exp(-t * 9)); L = np.zeros(len(t))
        for a, k in load: L += k * (t > a) * (1 - np.exp(-(t - a).clip(0) * 30)) * np.exp(-(t - a).clip(0) * 1.2)
        F = F * (1 - .30 * L) * (1 + .010 * np.sin(2 * np.pi * 27 * t) + .02 * L * np.sin(2 * np.pi * 61 * t)); ph = 2 * np.pi * np.cumsum(F) / SR; x = np.sin(ph) + .45 * np.sin(2 * ph) + .25 * np.sin(3 * ph) + .35 * np.sin(.5 * ph); x = norm(np.tanh(1.6 * x)) * .8 + .30 * norm(bp(nz(d), 3000, 9500)) + .8 * L.clip(0, 1) * norm(np.tanh(3 * bp(nz(d), 500, 4200)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 73 * t))))
        return norm(x) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06)
    def sizzle(d):
        t = T(d); x = bp(nz(d), 2600, 12000) * (.55 + .45 * np.interp(t, np.arange(0, d + .03, .017), rng.random(len(np.arange(0, d + .03, .017)))) ** 2); n = len(t)
        for _ in range(int(60 * d)): i = int(rng.integers(0, max(1, n - 900))); k = 800; u = np.arange(k) / SR; x[i:i + k] += rng.uniform(.3, 1.6) * np.sin(2 * np.pi * rng.uniform(500, 2400) * u * (1 + 9 * u)) * np.exp(-u * 260)
        return norm(x) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .12)
    def jack(d, f=24.):
        n = int(d * SR); x = np.zeros(n)
        for t0 in np.arange(0, d - .05, 1 / f): k = int(.05 * SR); u = np.arange(k) / SR; h = np.sin(2 * np.pi * (150 - 900 * u) * u) * np.exp(-u * 60) + .6 * bp(rng.normal(size=k), 900, 5200) * np.exp(-u * 110); i = int(t0 * SR); m = min(k, n - i); x[i:i + m] += h[:m] * rng.uniform(.8, 1.1)
        return norm(np.tanh(1.4 * x))
    def kaching():
        t = T(1.3); x = np.zeros(len(t))
        for d0, f in ((0, 2093), (.07, 2637), (.07, 3136), (.07, 4186)): i = int(d0 * SR); u = t[:len(t) - i]; x[i:] += np.sin(2 * np.pi * f * u) * np.exp(-u * 4.2) + .4 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 9)
        c = int(.05 * SR); x[:c] += 2.2 * bp(rng.normal(size=c), 1500, 7000) * np.exp(-np.arange(c) / SR * 90); return norm(x)
    def snore_(d_in=.75, d_out=.65):
        t = T(d_in); f = 62 + 26 * t / d_in; p = (np.cumsum(f * (1 + .05 * rng.normal(size=len(t)))) / SR) % 1; a = bp(np.where(p < .3, np.sin(np.pi * p / .3), -.2) * (1 + .6 * nz(d_in)), 90, 1900) * np.sin(np.pi * np.clip(t / d_in, 0, 1)) ** .6
        u = T(d_out); b = .16 * norm(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, d_out], [1900, 900])) / SR)) * np.sin(np.pi * u / d_out) + .5 * norm(bp(nz(d_out), 400, 2600)) * np.sin(np.pi * u / d_out) ** 1.5 * .5
        return np.r_[norm(a), np.zeros(int(.08 * SR)), b]
    def scrub(d, f=4.6):
        t = T(d); m = np.abs(np.sin(np.pi * f * t)) ** .7; return norm((bp(nz(d), 1500, 7500) + .5 * bp(nz(d), 300, 1100)) * m) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
    def zap(d=.5):
        t = T(d); x = np.sign(np.sin(2 * np.pi * np.cumsum(110 * (1 + .3 * np.sin(2 * np.pi * 47 * t))) / SR)) * (rng.random(len(t)) > .3) + 1.2 * bp(nz(d), 2500, 11000) * (np.interp(t, np.arange(0, d + .02, .009), rng.random(len(np.arange(0, d + .02, .009)))) > .45); return norm(np.tanh(1.5 * x)) * np.exp(-t * 2.2)
    def pluck(m, d=.2, a=.6): return note(mid(m), d, .002, 14., (1, a, .3, .15))
    def disco(d, bpm=126., t0=0.):
        """four on the floor, octave bass, open hats, strings: a happy little germ disco. runs from beat 0"""
        B = 60 / bpm; L = int((d + 1.5) * SR); st = np.zeros((L, 2)); R = (45, 45, 41, 43)
        def put(x, t, g, p=0.):
            i = int(t * SR); m = min(len(x), L - i)
            if m > 0: st[i:i + m, 0] += x[:m] * g * min(1, 1 - p); st[i:i + m, 1] += x[:m] * g * min(1, 1 + p)
        for b in range(int(d / B) + 1):
            t = b * B; u = T(.26); put(norm(np.sin(2 * np.pi * (48 * u + 9 * (1 - np.exp(-u * 34)))) * np.exp(-u * 11)), t, .85); r = R[(b // 4) % 4]
            for h in range(2): x = T(.15); saw = lambda f: 2 * ((f * x) % 1) - 1; put(norm(bp(saw(mid(r - 12 + 12 * h)) + .5 * saw(mid(r - 12 + 12 * h) * 1.005), 40, 1300)) * np.exp(-x * 11), t + h * B / 2, .36)
            hh = bp(rng.normal(size=int(.12 * SR)), 6500, 15000); hh = norm(hh * np.exp(-np.arange(len(hh)) / SR * 22)); put(hh, t + B / 2, .17, .25); b % 2 and put(norm(bp(rng.normal(size=int(.16 * SR)), 900, 7000) * np.exp(-np.arange(int(.16 * SR)) / SR * 20)), t, .30, -.1)
            for j, q in enumerate(((0, .75), (.5, 1.5))[b % 2]):
                if q < 1:
                    for m, p in ((12, -.5), (15, .1), (19, .5)): x = T(.13); s = sum(2 * ((mid(r + 12 + m) * (1 + e) * x) % 1) - 1 for e in (-.004, .004)); put(norm(bp(s, 300, 5200)) * np.exp(-x * 13), t + q * B, .085, p)
        x = st[:int(d * SR)]; return x / max(1e-9, np.abs(x).max())
    G.update(drill=drill, sizzle=sizzle, jack=jack, kaching=kaching, snore_=snore_, scrub=scrub, ezap=zap, pluck=pluck, disco=disco); return G
