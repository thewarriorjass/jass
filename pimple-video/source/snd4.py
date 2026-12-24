"""Soundtrack for "Inside a pimple": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS, TK, POUNCE
lib = open(f'{HERE}/../audio.py').read().split('fx,mu=Track(),Track()')[0]; lib = re.sub(r'DUR=[\d.]+', f'DUR={DUR}', lib, count=1)
exec(lib)          # synth library from the first video (thump, taiko, whoosh, wet, heart, metal, drone, halls ...)
from scipy.signal import lfilter
EV = json.load(open(f'{HERE}/events.json')) if os.path.exists(f'{HERE}/events.json') else {}
fx, mu = Track(), Track(); S = ST


def sweep(d, f0, f1, curve=1., harm=(1,), det=0.):
    t = T(d) / d; f = f0 * (f1 / f0) ** (t ** curve); ph = 2 * np.pi * np.cumsum(f) / SR; return sum(np.sin(ph * h * (1 + det * (k % 2)) + k) / (h ** .8) for k, h in enumerate(harm))


def boom(d=1.6, f0=95, f1=30, drive=2.2): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 9); return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) * drive) * np.minimum(1, t / .003)


def crack(d=.5, hi=9000): t = T(d); return norm(bp(nz(d), 900, hi) * np.exp(-t * 26) + .6 * bp(nz(d), 200, 900) * np.exp(-t * 14))


def zap(d=.5):
    t = T(d); g = (np.interp(t, np.linspace(0, d, int(d * 90)), rng.uniform(0, 1, int(d * 90))) > .45).astype(float); g = bp(g, None, 900); s = 2 * ((t * 110 + .3 * np.sin(t * 700)) % 1) - 1; return norm((bp(nz(d), 1800, 11000) * 1.3 + bp(np.tanh(s * 3), 700, 6000)) * g * np.exp(-t * 2.4 / d))


def air(d, lo, hi, shape): n = nz(d); return norm(bp(n, lo, hi)) * shape(T(d) / d)


def wind(d, f0, f1, q=.35):
    """resonant wind: noise through a moving band"""
    t = T(d); n = nz(d); out = np.zeros_like(n); K = 14
    for k in range(K): c = f0 * (f1 / f0) ** (k / (K - 1)); w = np.exp(-((t / d - k / (K - 1)) / .14) ** 2); out += bp(n, c * (1 - q), c * (1 + q)) * w
    return norm(out)


def sub_drop(d=1.2): return norm(sweep(d, 130, 28, .5)) * np.exp(-T(d) * 1.8)


def splat():
    d = .7; x = np.zeros(int(d * SR)); a = thump(150, 45, .35, 4, .6); x[:len(a)] += a
    for k in range(16): w = wet(rng.uniform(.05, .18), rng.uniform(180, 700), rng.uniform(300, 1500), rng.uniform(.3, 1)); i = int(rng.exponential(.09) * SR); w = w[:max(0, len(x) - i)]; x[i:i + len(w)] += w * .7
    return norm(np.tanh(norm(x + 1.2 * bp(np.r_[nz(.25), np.zeros(len(x) - int(.25 * SR))], 300, 4500) * np.exp(-T(d) * 20)) * 2.2))


def riser(d, f0=110, f1=880): t = T(d) / d; x = sweep(d, f0, f1, 1.6, (1, 1.5, 2, 3), .004) * .5 + bp(nz(d), 1500, 9000) * .5 * t ** 2; return norm(x * t ** 1.8)


def ding(f=1200, d=.5): t = T(d); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14))


hit = lambda t, g=1.: (fx.add(taiko(1, True), t, .80 * g, rev=HALL, mix=.4), fx.add(boom(), t, .60 * g), fx.add(crack(), t, .22 * g, rev=ROOM))

def squelch(d=.35): return norm(wet(d, rng.uniform(90, 220), rng.uniform(380, 900), rng.uniform(.3, 1)))


def chomp():
    d = .16; t = T(d); return norm(bp(nz(d), 700, 6500) * np.exp(-t * 34) + .8 * np.sin(2 * np.pi * np.cumsum(260 - 900 * t) / SR) * np.exp(-t * 24))


def buzz(d, f=430, wob=22.):
    """mosquito whine: thin saw with flutter"""
    t = T(d); fr = f * (1 + .035 * np.sin(2 * np.pi * 5.3 * t) + .02 * np.sin(2 * np.pi * wob * t)); ph = np.cumsum(fr) / SR; x = sum(np.sin(2 * np.pi * ph * h + h) / h ** .9 for h in range(1, 9)); return norm(bp(x, 350, 6000))


def pops(a, b, n, g0, g1, wetrev=True):
    for t0 in np.sort(rng.uniform(a, b, n)): fx.add(bubble(), t0, rng.uniform(g0, g1), rng.uniform(-.8, .8), WET if wetrev else ROOM)


def pump(q, e, g0, g1, slow=.40, fast=.12, n=30):
    for t0 in np.cumsum(np.interp(np.arange(n), [0, n - 1], [slow, fast])) + q:
        if t0 < e - .05: fx.add(heart(), t0, g0 + (g1 - g0) * (t0 - q) / (e - q))


tick = ding(2300, .08)
# ================= 1 open: race over the skin, pimple throbs
fx.add(air(.7, 400, 9000, lambda u: np.exp(-u * 7)), 0, .30, rev=HALL, mix=.4); fx.add(boom(1.), 0, .5); fx.add(wind(2.9, 260, 2600), .1, .16)
for t0, p in ((.10, -.6), (.62, .7), (1.2, -.5), (1.75, .6)): fx.add(whoosh(.5, 300, 3800, .5), t0, .16, p, ROOM)
pump(.05, S['rew'], .55, .95, .45, .20); fx.add(riser(2.0, 80, 900), S['rew'] - 2.02, .24)
for t0 in (.6, 1.4, 2.1): fx.add(creak(.7, 40, 150), t0, .16 + .05 * t0, .3, WET)
# ================= 2 rewind: tape squeal
q = S['rew']; d = S['ride'] - q; t = T(d); u = t / d
fx.add(norm(sweep(d, 500, 3600, .7, (1, 2.02, 3.1)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))) * np.minimum(1, (1 - u) / .08), q, .20, rev=ROOM); fx.add(norm(bp(nz(d), 900, 9000) * (np.sin(2 * np.pi * 24 * t) > -.2)), q, .20); fx.add(crack(.2), q, .30); fx.add(whoosh(.45, 300, 6000, .9), S['ride'] - .42, .36)
for t0 in np.arange(q, S['ride'] - .05, d / 5): fx.add(whoosh(.15, 800, 7000, .5), t0, .22, rng.uniform(-.8, .8), ROOM)
# ================= 3 ride
q = S['ride']; d = S['jam'] - q; fx.add(boom(.9, 120, 38), q, .55); fx.add(wind(d + .2, 500, 2400, .45), q, .22, rev=ROOM)
for k, t0 in enumerate(np.arange(q + .1, S['jam'] - .15, .17)): fx.add(whoosh(rng.uniform(.13, .24), 500, rng.uniform(3500, 8000), .5), t0, rng.uniform(.08, .18), (-1) ** k * rng.uniform(.4, .95), ROOM)
pops(q + .1, S['jam'], 16, .06, .16); fx.add(norm(sweep(d, 150, 620, 1.1, (1, 2, 3))) * np.linspace(.1, 1, int(d * SR)), q, .09)
# ================= 4 slam
q = S['jam']; h = HIT['slam']; fx.add(riser(h - q, 200, 1500), q, .24); hit(h, 1.15); fx.add(squelch(.3), h, .5, rev=WET); fx.add(metal(1.0), h, .14, rev=HALL)
for t0 in h + np.sort(rng.exponential(.18, 16)):
    if t0 < S['germs'] - .1: fx.add(crack(.12, 6000), t0, rng.uniform(.03, .12), rng.uniform(-.7, .7), ROOM)
fx.add(creak(.7, 35, 90), h + .35, .24, 0, HALL)
# ================= 5 germs
q = S['germs']; fx.add(whoosh(.4, 200, 1800, .4), q - .12, .25); fx.add(boom(.8, 80, 34), q, .35)
for j, h in enumerate(TK): fx.add(norm(wet(.13, 260 * 1.10 ** j, 760 * 1.10 ** j) + .7 * thump(200 * 1.08 ** j, 70, .13, 6)), h, .34 + .02 * j, (-1) ** j * .4, WET); fx.add(ding(523 * 2 ** (j / 6), .16), h, .05, 0, ROOM)
for t0 in np.sort(rng.uniform(q + .3, S['alarm'], 44)): fx.add(wet(rng.uniform(.03, .07), rng.uniform(500, 1200), rng.uniform(900, 2400)), t0, rng.uniform(.03, .10), rng.uniform(-.9, .9), ROOM)
for k, t0 in enumerate(np.arange(POUNCE, S['alarm'] - .08, .105)): fx.add(chomp(), t0, .34, (-1) ** k * .45, ROOM)
# ================= 6 alarm
h = HIT['wave']; hit(h, .85); d = S['breach'] - h; t = T(d); w_ = np.where((t * 5.5) % 1 < .5, 880, 660); al = np.sign(np.sin(2 * np.pi * w_ * t)) * .5 + np.sin(2 * np.pi * w_ * t); fx.add(seg(norm(bp(al, 400, 4200)), .01, .05), h, .13, rev=HALL, mix=.35); fx.add(wind(d, 300, 2800, .5), h, .24, rev=ROOM); fx.add(whoosh(.45, 300, 6000, .85), S['breach'] - .38, .30)
# ================= 7 breach
q = S['breach']; h = HIT['crash']
for t0 in np.arange(q + .04, h - .05, .13): fx.add(thump(90, 40, .16, 6), t0, .55, 0, ROOM)
hit(h, 1.2); fx.add(splat(), h, .55, rev=WET); d = .5; t = T(d); rp = norm(bp(nz(d), 700, 8000) * (.35 + .65 * (np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [40, 130])) / SR) > 0)) * np.exp(-t * 4)); fx.add(rp, h, .34, rev=ROOM)
for t0 in h + np.sort(rng.uniform(.05, S['pus'] - h, 26)): fx.add(squelch(rng.uniform(.08, .2)), t0, rng.uniform(.08, .24), rng.uniform(-.9, .9), WET)
# ================= 8 pus + time-lapse: pressure
q = S['pus']; e = S['finger']; d = e - q; t = T(d); u = t / d; fx.add(splat() * .6, q, .45, rev=WET); fx.add(seg(norm(bp(nz(d), 35, 190)) * (u ** 1.2), .05, .05), q, .42); fx.add(norm(riser(d, 60, 760)), q, .25); pump(q, e, .6, .95, .34, .17)
for t0 in np.sort(rng.uniform(q, S['swell'], 46)): fx.add(squelch(rng.uniform(.06, .22)), t0, rng.uniform(.06, .20), rng.uniform(-.9, .9), WET)
for t0, g in zip(np.linspace(q + .4, e - .4, 6), np.linspace(.12, .30, 6)): fx.add(creak(rng.uniform(.4, .6), 40, 160), t0, g, rng.uniform(-.5, .5), ROOM)
fx.add(boom(.7, 100, 36), S['swell'], .5)
for k, t0 in enumerate(np.arange(S['swell'], S['finger'] - .1, .31)): fx.add(whoosh(.24, 400, 3500, .5), t0, .18, (-1) ** k * .7, ROOM)
# ================= 9 fingers
q = S['finger']; d = S['squeeze'] - q; fx.add(whoosh(.5, 120, 2600, .5), q - .15, .40, rev=ROOM); fx.add(boom(1.6, 62, 24, 3.), q + .05, .75); fx.add(norm(sweep(d, 48, 34, 1., (1, 2, 3.02))) * np.linspace(.4, 1, int(d * SR)), q, .28); fx.add(norm(riser(d, 90, 700)), q, .18)
for t0 in (q + .55, q + 1.05): fx.add(boom(.9, 70, 28, 3.), t0, .45)
pump(q, S['squeeze'], .6, .9, .36, .22)
# ================= 10 squeeze, hold
q = S['squeeze']; e = S['hold']; d = e - q; t = T(d); u = t / d; fx.add(thump(170, 60, .25, 5, .4), q, .6); fx.add(squelch(.3), q, .5, 0, WET); fx.add(seg(norm(bp(nz(d), 35, 200)) * u ** 1.1, .05, .008), q, .6); fx.add(norm(riser(d, 90, 1400)), q, .30); pump(q, e, .8, 1., .22, .10, 40)
for t0, g in zip(np.linspace(q + .15, e - .3, 6), np.linspace(.18, .38, 6)): fx.add(creak(rng.uniform(.3, .5), 45, 190), t0, g, rng.uniform(-.5, .5), ROOM)
for t0 in np.cumsum(np.interp(np.arange(40), [0, 39], [.13, .04])) + q:
    if t0 < e: fx.add(tick, t0, .05, -.5)
fx.add(crack(.4, 12000), e - .25, .30, -.5, ROOM); fx.add(ding(3100, .4), e - .24, .10, -.5, ROOM)
fx.add(thump(60, 38, .3, 5), e + .13, .30); fx.add(ding(5200, .3) * .5, e + .02, .03)
# ================= 11 POP
h = S['pop']; t = T(.09); cork = np.zeros(int(.5 * SR)); c1 = np.sin(2 * np.pi * np.cumsum(420 + 1500 * (t / .09) ** 1.5) / SR) * np.exp(-t * 22); cork[:len(c1)] += c1 * 1.4; hit(h, 1.40); fx.add(norm(cork), h, .75, rev=ROOM); fx.add(sub_drop(1.5), h, .75); fx.add(splat(), h + .01, .75, rev=WET); fx.add(air(1.7, 250, 11000, lambda u: np.minimum(1, u / .004) * np.exp(-u * 4.5)), h, .60, rev=HALL, mix=.35); fx.add(crack(.6, 12000), h, .5, rev=HALL)
for k in range(30): fx.add(wet(rng.uniform(.05, .15), rng.uniform(220, 800), rng.uniform(500, 1900)), h + rng.exponential(.25), rng.uniform(.10, .28), rng.uniform(-1, 1), WET)
# ================= 12 freedom, slow motion
h = S['free']; hit(h, .75); d = S['below'] - h; t = T(d); shim = sum(np.sin(2 * np.pi * f * t + p) * (.5 + .5 * np.sin(2 * np.pi * r * t + p)) for f, p, r in zip((1318, 1568, 1976, 2637, 3136), rng.uniform(0, 6, 5), (.7, 1.1, .9, 1.4, 1.7))); fx.add(seg(norm(shim), .3, .4), h + .1, .045, rev=HALL, mix=.8)
for t0 in h + .2 + np.sort(rng.uniform(0, d - .5, 50)): fx.add(ding(rng.uniform(1400, 4200), .18), t0, rng.uniform(.012, .04), rng.uniform(-1, 1), HALL, .6)
fx.add(seg(norm(bp(nz(d), 60, 420)), .2, .4), h + .05, .12); pops(h + .3, S['below'] - .2, 14, .04, .10)
c0 = h + EV.get('pct0', 1.5)
for k in range(16): fx.add(tick, c0 + .80 * (k / 15) ** 1.5, .09, .2)
fx.add(ding(1760, .7), c0 + .81, .13, .2, HALL); fx.add(taiko(1), c0 + .81, .4); fx.add(whoosh(.45, 300, 4000, .8), S['below'] - .34, .34)
# ================= 13 below: the wall gives way
q = S['below']; h = HIT['rip']; d = h - q; t = T(d); u = t / d; fx.add(seg(norm(bp(nz(d), 35, 200)) * u ** 1.3, .05, .008), q, .50); fx.add(norm(riser(d, 60, 800)), q, .24); pump(q, h, .7, .95, .28, .17)
for t0 in np.linspace(q + .2, h - .3, 4): fx.add(creak(.45, 40, 130), t0, .24, rng.uniform(-.5, .5), ROOM)
hit(h, 1.05); fx.add(rp, h - .02, .45, rev=ROOM); fx.add(splat(), h + .02, .55, rev=WET); fx.add(norm(sweep(.9, 260, 48, .6, (1, 2))) * np.exp(-T(.9) * 2.5), h, .30)
for t0 in h + np.sort(rng.exponential(.4, 28)):
    if t0 < S['scar']: fx.add(squelch(rng.uniform(.08, .25)), t0, rng.uniform(.08, .22), rng.uniform(-.8, .8), WET)
# ================= 14 scar
q = S['scar']; fx.add(boom(1.4, 60, 26), q, .6); fx.add(metal(1.3) * .7, q, .10, rev=HALL); fx.add(ding(330, 1.2), q + .02, .16, 0, HALL); fx.add(wind(1.2, 500, 200, .4), q, .16)
if 'forever' in EV: fx.add(taiko(1, True), EV['forever'], .6, rev=HALL, mix=.5)
fx.add(whoosh(.4, 300, 4000, .8), S['patch'] - .30, .32)
# ================= 15 patch
q = S['patch']; h = HIT['slap']; t = T(.12); hit(h, .75); fx.add(norm(bp(nz(.12), 500, 9000) * np.exp(-t * 55)), h, .8, rev=ROOM); fx.add(squelch(.25), h + .02, .5, 0, WET); d = S['next'] - h - .5; t = T(d); gl = norm(sweep(d, 130, 330, 1., (1, 2, 3)) * (.5 + .5 * np.sin(2 * np.pi * (5 + 2.5 * t / d) * t))); fx.add(seg(gl, .05, .1), h + .45, .13, 0, WET)
for t0 in np.arange(h + .5, S['next'] - .15, .12): fx.add(bubble(), t0, rng.uniform(.10, .22), rng.uniform(-.6, .6), WET)
for t0, f_ in zip((.5, .62, .74, .9), (1047, 1319, 1568, 2093)): fx.add(ding(f_, .6), h + t0 + .3, .07, .3, HALL)
fx.add(whoosh(.45, 300, 5000, .8), S['next'] - .38, .32)
# ================= 16 mosquito
q = S['next']; h = HIT['land']; d = h - q; b_ = buzz(d + .06, 520); fx.add(b_ * np.linspace(.35, 1, len(b_)) , q, .30, .3, ROOM); fx.add(boom(1., 90, 32), h, .7); fx.add(taiko(1, True), h, .5, rev=HALL); fx.add(seg(buzz(.45, 470) * np.linspace(1, 0, int(.45 * SR)), .01, .1), h, .15, .2, ROOM); pump(h + .3, DUR - .2, .5, .95, .40, .22)
for t0 in np.linspace(h + .25, h + 1.1, 5): fx.add(wet(.05, 900, 1700), t0, .10, rng.uniform(-.5, .5), ROOM)
b_ = buzz(1.15, 480, 27); fx.add(b_ * np.linspace(.12, 1, len(b_)) ** 1.4, DUR - 1.16, .32, -.2, ROOM); fx.add(norm(riser(1.5, 120, 1500)), DUR - 1.52, .28)
if 'sub' in EV:
    s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); clk = norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)); fx.add(clk, s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
pp = norm(wet(.10, 260, 1500) + 1.1 * bp(nz(.10), 900, 6000) * np.exp(-T(.10) * 45)); fx.add(pp, DUR - .115, .8)

# ================= music: 150 bpm trailer-electro, locked to the big hits
BPM = 150.; B = 60 / BPM


def kick(): return np.tanh(thump(150, 44, .28, 5, .25) * 2.)


def snare(): t = T(.22); return norm(bp(nz(.22), 900, 9000) * np.exp(-t * 20) + .7 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26))


def hat(o=0): d = .16 if o else .05; return bp(nz(d), 6500, 14000) * np.exp(-T(d) * (18 if o else 70))


def bass(f, d, cut=900): t = T(d); x = sum(2 * ((t * f * k_ + p) % 1) - 1 for k_, p in ((1, 0), (1.006, .3), (.5, .1))); x = bp(np.tanh(x * 1.2), 32, cut); return norm(x) * np.minimum(1, t / .004) * np.exp(-t * 3.2 / d * .6) * np.minimum(1, (d - t) / .01)


def stab(notes, d=.35, cut=3200): t = T(d); x = sum(2 * ((t * f + rng.random()) % 1) - 1 for f in notes for _ in (0, 1)); return norm(bp(x, 160, cut)) * np.exp(-t * 7)


def groove(a, b, level=1., root=41.2, half=False, dens=2):
    """drum and bass loop between two cuts, starting on the first cut"""
    k = 0; t0 = a; pat = (1, 1, 1.189, 1, 1, 1.335, 1.189, .891)
    while t0 < b - .04:
        s = k % 16
        if s in ((0, 6, 10) if not half else (0,)): mu.add(kick(), t0, .62 * level)
        if s in ((4, 12) if not half else (8,)): mu.add(snare(), t0, .30 * level, rev=ROOM)
        if dens > 1: mu.add(hat(s % 4 == 2), t0, .11 * level * (1 if s % 2 == 0 else .6), .25)
        if s % 2 == 0: mu.add(bass(root * pat[(k // 2) % 8], min(B / 2 * .95, b - t0)), t0, .30 * level)
        k += 1; t0 = a + k * B / 4


Em = lambda m=1: tuple(f * m for f in (164.8, 196., 246.9))


def rise(a, b, notes, cut, g, p=1.5, hits=True, mn=6):
    d = b - a; b_ = drone(d, notes, cut); b_ *= (np.linspace(.12, 1, len(b_)) ** p)[:, None]; mu.add(seg(b_, .05, .008), a, g); q = a; gap = B
    while hits and q < b - .04: mu.add(taiko(1), q, .20 + .38 * (q - a) / d, rng.uniform(-.4, .4), ROOM); mu.add(snare(), q, .04 + .20 * (q - a) / d, .2, ROOM); gap = max(B / mn, gap * .90); q += gap


# open
mu.add(seg(drone(S['rew'], (41.2, 61.7, 82.4), 900), .02, .03), 0, .16); groove(0, S['rew'] - .25, .85)
for k in range(int(S['rew'] / (B * 1.5))): mu.add(stab(Em()), k * B * 1.5, .15, rng.uniform(-.4, .4), HALL)
# ride (tape stop during the rewind = no music)
groove(S['ride'], HIT['slam'] - .12, 1.05); arp = (329.6, 392, 493.9, 587.3, 659.3, 784, 987.8, 784)
for k, t0 in enumerate(np.arange(S['ride'], HIT['slam'] - .3, B / 4)): mu.add(stab((arp[k % 8],), .12, 6000), t0, .10, (-1) ** k * .6, HALL)
mu.add(seg(drone(.9, (36.7, 38.9), 400), .01, .3), HIT['slam'], .24)
# germs: sneaky half time, then attack
groove(S['germs'], POUNCE - .05, .80, 49., half=True); mu.add(seg(drone(S['alarm'] - S['germs'], (49., 73.4, 103.8), 600), .02, .05), S['germs'], .16)
for j, h in enumerate(TK): mu.add(stab((196 * 2 ** (j / 12), 294 * 2 ** (j / 12)), .16, 3000), h, .16, (-1) ** j * .4, ROOM)
groove(POUNCE, S['alarm'], 1.1, 49.)
groove(S['alarm'], HIT['crash'] - .10, 1.1, 43.7); mu.add(stab((174.6, 207.7, 261.6, 349.2), .9, 4200), HIT['wave'], .30, rev=HALL)
groove(HIT['crash'], S['pus'], 1.25, 43.7); mu.add(stab((87.3, 174.6, 207.7, 261.6), 1., 5000), HIT['crash'], .34, rev=HALL)
rise(S['pus'], S['finger'] - .05, (55., 58.3, 82.4, 87.3), 1700, .25, 1.2)
# fingers: big low brass
for t0, m_ in ((0, 1), (.55, 1.059), (1.05, 1.122)):
    if S['finger'] + t0 < S['squeeze'] - .1: mu.add(stab((41.2 * m_, 61.7 * m_, 82.4 * m_, 123.5 * m_), 1.1, 1500), S['finger'] + t0, .46, rev=HALL)
rise(S['finger'] + .3, S['squeeze'], (41.2, 43.7, 61.7), 900, .16, 1., False)
rise(S['squeeze'], S['hold'], (73.4, 77.8, 110, 116.5), 2800, .28, 1.3)
# pop and freedom
groove(S['pop'], S['free'] + .02, 1.35, 41.2); mu.add(stab((82.4, 164.8, 246.9, 329.6, 493.9), 1.2, 6000), S['pop'], .42, rev=HALL)
d = S['below'] - S['free']; mu.add(seg(drone(d, (82.4, 123.5, 164.8, 246.9, 329.6), 2400, .2), .10, .2), S['free'], .24, rev=HALL, mix=.4); groove(S['free'] + .02, S['below'] - .25, .75, half=True)
rise(S['below'], HIT['rip'] - .04, (61.7, 65.4, 92.5), 1700, .25, 1.2, True, 4); mu.add(seg(drone(S['patch'] - HIT['rip'], (36.7, 55, 58.3), 700), .01, .3), HIT['rip'], .24); groove(HIT['rip'], S['scar'] - .05, 1., 36.7, half=True)
mu.add(stab((73.4, 87.3, 110), 1.2, 1800), S['scar'], .30, rev=HALL)
# patch: relief, major
Gm = (196., 246.9, 293.7); groove(HIT['slap'], S['next'] - .25, .95, 49.); mu.add(seg(drone(S['next'] - HIT['slap'], (98., 123.5, 146.8, 196.), 1800, .15), .02, .2), HIT['slap'], .15)
for k, t0 in enumerate(np.arange(HIT['slap'], S['next'] - .3, B * .75)): mu.add(stab(Gm if k % 4 < 3 else tuple(f * 1.122 for f in Gm)), t0, .15, (-1) ** k * .5, HALL)
groove(HIT['land'], DUR - .5, .95); mu.add(seg(drone(DUR - S['next'], (41.2, 61.7, 82.4), 800), .05, .15), S['next'], .14)
for k, t0 in enumerate(np.arange(HIT['land'], DUR - .4, B)): mu.add(stab(Em(1 if k % 4 else 1.189)), t0, .15, (-1) ** k * .4, HALL)
# hard silence just before the pop: everything except the single heartbeat stops
a, b = int((S['hold'] + .015) * SR), int(S['pop'] * SR)
for tr, g in ((fx, .32), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.035 * SR)))[:, None]; tr.b[a:b] = w * e_
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
