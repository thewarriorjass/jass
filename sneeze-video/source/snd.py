"""Soundtrack for "Inside a sneeze": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS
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

# ================= 1 dive
fx.add(air(.7, 400, 9000, lambda u: np.exp(-u * 7)), 0, .30, rev=HALL, mix=.4); fx.add(boom(1.), 0, .45)
for t0, p in ((.12, -.6), (.75, .7), (1.35, -.5)): fx.add(whoosh(.55, 300, 3800, .5), t0, .17, p, ROOM)
fx.add(wind(2.6, 260, 2600), .3, .16); fx.add(riser(1.25, 90, 700), 1.68, .20); fx.add(whoosh(.8, 200, 5200, .8), S['hairs'] - .72, .42, rev=ROOM)
for t0 in (.09, 1.45): fx.add(ding(1500, .25), t0, .05, .2, ROOM)
# ================= 2 hairs: tight fly-bys
fx.add(boom(.8, 120, 38), S['hairs'], .55); fx.add(wind(2.2, 700, 1500, .5), S['hairs'], .16)
for k, t0 in enumerate(np.arange(S['hairs'] + .1, S['snot'] - .15, .155)): fx.add(whoosh(rng.uniform(.13, .24), 500, rng.uniform(3500, 8000), .5), t0, rng.uniform(.09, .20), (-1) ** k * rng.uniform(.4, .95), ROOM)
for w in ('left', 'right'):
    if w in EV: fx.add(whoosh(.42, 250, 5000, .45), EV[w] - .12, .40, -.8 if w == 'left' else .8, ROOM); fx.add(thump(140, 60, .2, 6), EV[w], .35)
fx.add(whoosh(.4, 300, 3000, .85), S['snot'] - .30, .30)
# ================= 3 snot
h = HIT['snot']; fx.add(splat(), h, .95, rev=WET, mix=.4); fx.add(boom(1.1, 110, 36), h, .60)
for t0 in h + .08 + np.sort(rng.exponential(.35, 26)):
    if t0 < S['nerve']: fx.add(bubble(), t0, rng.uniform(.08, .24), rng.uniform(-.8, .8), WET)
fx.add(creak(.8, 40, 90), h + .45, .14, .2, WET)
# ================= 4 nerve
q = S['nerve']; fx.add(whoosh(.35, 200, 1800, .4), q - .1, .22)
for t0 in np.arange(q + .20, HIT['spark'] - .03, .045): fx.add(wet(.05, rng.uniform(700, 1200), rng.uniform(1200, 2400)), t0, .12, rng.uniform(-.4, .4))
h = HIT['spark']; hit(h, .75); fx.add(zap(.7), h, .50, rev=ROOM); L = S['brain'] - h
for t0 in np.arange(h + .1, S['brain'], .13): fx.add(zap(rng.uniform(.08, .22)), t0, rng.uniform(.10, .24), rng.uniform(-.8, .8), ROOM)
fx.add(wind(L, 500, 4200, .4), h, .20); fx.add(norm(sweep(L, 160, 950, 1.2, (1, 2, 3))) * np.linspace(.2, 1, int(L * SR)), h, .13); fx.add(whoosh(.5, 400, 7000, .85), S['brain'] - .42, .36)
# ================= 5 brain alarm
h = HIT['brain']; hit(h, .95); fx.add(zap(.5), h, .34, rev=HALL); d = S['lungs'] - h; t = T(d); al = np.sign(np.sin(2 * np.pi * np.where((t * 6.5) % 1 < .5, 880, 660) * t)) * .5 + np.sin(2 * np.pi * np.where((t * 6.5) % 1 < .5, 880, 660) * t); fx.add(seg(norm(bp(al, 400, 4200)), .01, .05), h, .13, rev=HALL, mix=.35)
# ================= 6 lungs: huge inhale
q = S['lungs']; d = HIT['slam'] - q - .02; fx.add(air(d, 500, 6500, lambda u: (.25 + .75 * u) * np.minimum(1, (1 - u) / .02)), q, .26, rev=ROOM); fx.add(wind(d, 300, 2600, .5), q, .36, rev=ROOM); fx.add(boom(.7, 100, 40), q, .40)
for t0 in q + .1 + np.sort(rng.uniform(0, .8, 22)): fx.add(wet(rng.uniform(.06, .14), rng.uniform(120, 260), rng.uniform(300, 620)), t0, rng.uniform(.10, .22), rng.uniform(-.8, .8), WET)
fx.add(riser(d, 80, 520), q, .16)
# ================= 7 slam
h = HIT['slam']; hit(h, 1.15); fx.add(splat() * .6, h, .45, rev=WET); fx.add(metal(1.1), h, .16, rev=HALL)
# ================= 8 pressure
q = S['press']; e = S['hold']; d = e - q; t = T(d); u = t / d
fx.add(seg(norm(bp(nz(d), 35, 190)) * (u ** 1.3), .05, .01), q, .55); fx.add(norm(riser(d, 70, 1250)), q, .27)
for t0 in np.cumsum(np.interp(np.arange(24), [0, 23], [.34, .11])) + q:
    if t0 < e - .05: fx.add(heart(), t0, .85)
for t0, g in zip(np.linspace(q + .3, e - .25, 7), np.linspace(.12, .34, 7)): fx.add(creak(rng.uniform(.35, .6), 40, 170), t0, g, rng.uniform(-.5, .5), ROOM)
tick = ding(2300, .08)
for t0 in np.cumsum(np.interp(np.arange(40), [0, 39], [.17, .05])) + q:
    if t0 < e: fx.add(tick, t0, .05, -.5)
for k in ('aah1', 'aah2', 'aah3'): fx.add(taiko(1, True), S[k], .62, rev=ROOM); fx.add(whoosh(.3, 300, 3500, .3), S[k] - .05, .22)
fx.add(crack(.4, 12000), S['aah3'] + .58, .30, -.5, ROOM); fx.add(ding(3100, .4), S['aah3'] + .59, .10, -.5, ROOM)
# ================= 9 silence, then the sneeze
fx.add(thump(60, 38, .3, 5), S['hold'] + .13, .30); fx.add(ding(5200, .3) * .5, S['hold'] + .02, .03)
h = S['choo']; hit(h, 1.45); fx.add(sub_drop(1.5), h, .75); d = 1.9; fx.add(air(d, 250, 11000, lambda u: np.minimum(1, u / .004) * np.exp(-u * 4.2)), h, .85, rev=HALL, mix=.35); fx.add(crack(.6, 12000), h, .5, rev=HALL); fx.add(wind(1.0, 2600, 420, .5), h, .40)
for k in range(26): fx.add(whoosh(rng.uniform(.10, .2), 500, 7500, .5), h + rng.uniform(.03, .95), rng.uniform(.08, .22), rng.uniform(-1, 1), ROOM)
for k in range(20): fx.add(wet(rng.uniform(.05, .13), rng.uniform(250, 900), rng.uniform(500, 1900)), h + rng.uniform(.0, .9), rng.uniform(.10, .26), rng.uniform(-1, 1), WET)
# ================= 10 slow motion cloud
h = S['cloud']; hit(h, .85); fx.add(splat(), h, .50, rev=HALL); d = 3.2; t = T(d); shim = sum(np.sin(2 * np.pi * f * t + p) * (.5 + .5 * np.sin(2 * np.pi * r * t + p)) for f, p, r in zip((1318, 1568, 1976, 2637, 3136), rng.uniform(0, 6, 5), (.7, 1.1, .9, 1.4, 1.7))); fx.add(seg(norm(shim), .5, .6), h + .15, .045, rev=HALL, mix=.8)
for t0 in h + .25 + np.sort(rng.uniform(0, 2.8, 60)): fx.add(ding(rng.uniform(1400, 4200), .18), t0, rng.uniform(.012, .04), rng.uniform(-1, 1), HALL, .6)
fx.add(seg(norm(bp(nz(3.0), 60, 420)), .2, .5), h + .1, .12)
c0 = h + EV.get('feet0', .9)
for k in range(18): fx.add(tick, c0 + .95 * (k / 17) ** 1.5, .09, .2)
fx.add(ding(1760, .7), c0 + .96, .13, .2, HALL); fx.add(taiko(1), c0 + .96, .4)
fx.add(whoosh(.45, 300, 4000, .8), S['pinch'] - .34, .32)
# ================= 11 pinch and tear
q = S['pinch']; e = HIT['rip']; d = e - q; t = T(d); u = t / d; fx.add(thump(170, 60, .25, 5, .4), q + .12, .55); fx.add(wet(.16, 500, 200), q + .12, .3)
fx.add(seg(norm(bp(nz(d), 35, 200)) * u ** 1.4, .05, .008), q, .50); fx.add(norm(riser(d, 65, 900)), q, .24)
for t0 in np.cumsum(np.interp(np.arange(16), [0, 15], [.36, .15])) + q:
    if t0 < e - .06: fx.add(heart(), t0, .8)
for t0 in np.linspace(q + .5, e - .3, 5): fx.add(creak(.5, 45, 150), t0, .22, rng.uniform(-.5, .5), ROOM)
fx.add(whoosh(.35, 300, 3000, .8), S['tear'] - .28, .26)
hit(e, 1.05); d = .42; t = T(d); rp = bp(nz(d), 700, 8000) * (.35 + .65 * (np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [38, 120])) / SR) > 0)) * np.exp(-t * 3); fx.add(norm(rp), e - .02, .55, rev=ROOM); fx.add(air(1.7, 1200, 9000, lambda u: np.minimum(1, u / .01) * np.exp(-u * 2.8)), e, .32, .15, ROOM)
for t0 in e + np.sort(rng.exponential(.5, 34)):
    if t0 < S['pimple']: fx.add(bubble(), t0, rng.uniform(.06, .18), rng.uniform(-.8, .8), WET)
# ================= 12 teaser
q = S['pimple']; fx.add(whoosh(.7, 250, 5000, .4), q - .22, .40, rev=ROOM); fx.add(boom(1., 100, 36), q, .5); hb = 1 / 1.15 / 2
for k in range(12):
    t0 = q + hb * (k + .5)
    if t0 < DUR - .25: fx.add(heart(), t0, .55 + .03 * k)
fx.add(seg(creak(1.4, 40, 160) * np.linspace(.2, 1, int(1.4 * SR)), .1, .02), DUR - 1.55, .30, rev=WET); fx.add(norm(riser(1.5, 120, 1500)), DUR - 1.52, .26)
if 'sub' in EV:
    s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); clk = norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)); fx.add(clk, s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
pp = norm(wet(.10, 260, 1500) + 1.1 * bp(nz(.10), 900, 6000) * np.exp(-T(.10) * 45)); fx.add(pp, DUR - .115, .9)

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
mu.add(seg(drone(S['hairs'], (41.2, 61.7, 82.4), 700), .02, .05), 0, .16); groove(0, S['hairs'] - .30, .72, dens=2)
for k in range(5): mu.add(stab(Em()), k * B * 1.5, .15, rng.uniform(-.4, .4), HALL)
groove(S['hairs'], S['snot'] - .12, 1.0); mu.add(seg(drone(2.1, (41.2, 82.4, 123.5), 1100), .02, .05), S['hairs'], .13)
for k in range(8): mu.add(stab(Em(1 if k % 3 else 1.189)), S['hairs'] + k * B * .75, .14, (-1) ** k * .5, HALL)
groove(HIT['snot'], S['nerve'], .85, half=True); mu.add(seg(drone(1.5, (36.7, 55, 77.8), 500), .02, .1), HIT['snot'], .16)
mu.add(seg(drone(.9, (82.4, 87.3), 900), .1, .01), S['nerve'], .13)
groove(HIT['spark'], S['brain'], 1.05, 49.); arp = (329.6, 392, 493.9, 587.3, 659.3, 784, 987.8, 784)
for k, t0 in enumerate(np.arange(HIT['spark'], S['brain'] - .02, B / 4)): mu.add(stab((arp[k % 8],), .12, 6000), t0, .12, (-1) ** k * .6, HALL)
groove(HIT['brain'], S['lungs'], 1.1, 43.7); mu.add(stab((174.6, 207.7, 261.6, 349.2), .9, 4200), HIT['brain'], .30, rev=HALL)
mu.add(seg(drone(HIT['slam'] - S['lungs'], (55, 82.4, 110, 164.8), 1500) * np.linspace(.3, 1, int((HIT['slam'] - S['lungs']) * SR))[:, None], .05, .01), S['lungs'], .22)
mu.add(seg(drone(.8, (36.7, 38.9), 400), .01, .2), HIT['slam'], .22)
d = S['hold'] - S['press']; b_ = drone(d, (73.4, 77.8, 110, 116.5), 2600); b_ *= (np.linspace(.1, 1, len(b_)) ** 1.5)[:, None]; mu.add(seg(b_, .05, .008), S['press'], .27); q = S['press']; gap = B
while q < S['hold'] - .03: mu.add(taiko(1), q, .20 + .40 * (q - S['press']) / d, rng.uniform(-.4, .4), ROOM); mu.add(snare(), q, .05 + .22 * (q - S['press']) / d, .2, ROOM); gap = max(B / 6, gap * .90); q += gap
groove(S['choo'], S['cloud'] + .05, 1.35, 41.2); mu.add(stab((82.4, 164.8, 246.9, 329.6, 493.9), 1.2, 6000), S['choo'], .42, rev=HALL)
d = S['pinch'] - S['cloud']; pad = drone(d, (82.4, 123.5, 164.8, 246.9, 329.6), 2200, .2); mu.add(seg(pad, .25, .25), S['cloud'], .24, rev=HALL, mix=.4); groove(S['cloud'] + .25, S['pinch'] - .3, .55, half=True)
d = HIT['rip'] - S['pinch']; b_ = drone(d, (61.7, 65.4, 92.5), 1700); b_ *= (np.linspace(.2, 1, len(b_)) ** 1.4)[:, None]; mu.add(seg(b_, .05, .008), S['pinch'], .25); q = S['pinch']; gap = B
while q < HIT['rip'] - .05: mu.add(taiko(1), q, .18 + .32 * (q - S['pinch']) / d, rng.uniform(-.4, .4), ROOM); gap = max(B / 4, gap * .93); q += gap
mu.add(seg(drone(1.6, (36.7, 55, 58.3), 600), .01, .5), HIT['rip'], .24)
groove(S['pimple'], DUR - .55, .95); mu.add(seg(drone(3.6, (41.2, 61.7, 82.4), 800), .05, .2), S['pimple'], .14)
for k in range(9): mu.add(stab(Em(1 if k % 4 else 1.189)), S['pimple'] + k * B, .15, (-1) ** k * .4, HALL)
# hard silence just before the sneeze: everything except the single heartbeat stops
a, b = int((S['hold'] + .015) * SR), int(S['choo'] * SR)
for tr, g in ((fx, .32), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.035 * SR)))[:, None]; tr.b[a:b] = w * e_
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
