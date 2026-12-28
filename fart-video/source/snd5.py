"""Soundtrack for "Inside a mosquito": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS, SIX, X3, EG, HUSH, LEN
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

def whine(d, f0, f1, g0, g1, pan0=0., pan1=0., t0=0., wob=22., rev=ROOM):
    """mosquito flying by: pitch and loudness move, panned"""
    b = buzz(d, 1., wob); t = T(d); u = t / d; fr = (f0 + (f1 - f0) * u) * (1 + .035 * np.sin(2 * np.pi * 5.3 * t) + .02 * np.sin(2 * np.pi * wob * t)); ph = np.cumsum(fr) / SR; x = norm(bp(sum(np.sin(2 * np.pi * ph * h + h) / h ** .9 for h in range(1, 9)), 350, 6000)); x *= np.interp(u, [0, 1], [g0, g1]) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .02); K = 6; n = len(x) // K
    for k in range(K): w = np.zeros(len(x)); a, b_ = k * n, min(len(x), (k + 1) * n + 400); w[a:b_] = 1; w[a:a + 400] = np.linspace(0, 1, len(w[a:a + 400])) if k else 1; w[(k + 1) * n:b_] = np.linspace(1, 0, max(0, b_ - (k + 1) * n)) if k < K - 1 else 1; y = (x * w)[a:b_]; fx.add(y, t0 + a / SR, 1., pan0 + (pan1 - pan0) * (k + .5) / K, rev)


def rip(d=.5, a=40, b=130): t = T(d); return norm(bp(nz(d), 700, 8000) * (.35 + .65 * (np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [a, b])) / SR) > 0)) * np.exp(-t * 4))


def shing(f=2400, d=.7): t = T(d); return norm(sum(np.sin(2 * np.pi * f * r_ * t + r_) * np.exp(-t * (5 + 3 * k)) for k, r_ in enumerate((1, 1.47, 2.09, 2.76, 3.9))) + .7 * bp(nz(d), 4000, 13000) * np.exp(-t * 30))


def slurp(d):
    """long wet suck: bubbly noise that climbs in pitch"""
    t = T(d); u = t / d; n = nz(d); gate = .45 + .55 * (np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, 1], [17, 38])) / SR + 1.5 * np.sin(t * 31)) > -.2); gate = bp(gate, None, 260); out = np.zeros_like(n); K = 12
    for k in range(K): c = 380 * (2600 / 380) ** (k / (K - 1)); out += bp(n, c * .72, c * 1.3) * np.exp(-((u - k / (K - 1)) / .13) ** 2)
    return norm(norm(out) * gate + .35 * norm(sweep(d, 160, 900, 1.3, (1, 2))) * gate)


def squirt(d=.45): t = T(d); return norm(wind(d, 1200, 5200, .5) * np.exp(-t * 3) + .6 * wet(d, 300, 1400))


def ice_tick(f=3000): t = T(.25); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 40) + .7 * np.sin(2 * np.pi * f * 1.63 * t) * np.exp(-t * 55) + .5 * bp(nz(.25), 5000, 14000) * np.exp(-t * 90))


E_ = lambda n: ST[n] + LEN[n]
# ================= 1 open: whine, heartbeat, the needle comes down, STAB
h = HIT['stab']; fx.add(boom(1.), 0, .45); fx.add(air(.6, 400, 9000, lambda u: np.exp(-u * 7)), 0, .22, rev=HALL, mix=.4); whine(h, 480, 640, .10, .24, -.5, .15, 0.); pump(.05, h, .55, .95, .42, .18); fx.add(riser(h - .1, 90, 1100), .1, .24); fx.add(whoosh(.3, 500, 8000, .9), h - .28, .34); p_ = HIT['perch']; fx.add(boom(.8, 110, 38), p_, .7); fx.add(thump(180, 60, .2, 5, .5), p_, .7, 0, ROOM); [fx.add(wet(.05, 900, 1700), p_ + a, .13, rng.uniform(-.6, .6), ROOM) for a in (0, .03, .06, .10)]; [fx.add(thump(260, 110, .09, 8), a, .30, .1, ROOM) for a in (.95, 1.18) if a < h - .3]
hit(h, 1.15); fx.add(shing(1900, .5), h - .02, .20, .2, ROOM); fx.add(splat(), h + .01, .45, rev=WET); fx.add(squelch(.35), h + .04, .45, 0, WET); q = h + .1; fx.add(norm(riser(ST['hunt'] - q, 70, 900)), q, .22)
for t0 in np.linspace(q + .15, ST['hunt'] - .25, 4): fx.add(squelch(.2), t0, .22, rng.uniform(-.6, .6), WET)
fx.add(whoosh(.4, 300, 6000, .9), ST['hunt'] - .36, .34)
# ================= 2 hunt: fly-by through the breath
q = ST['hunt']; h = HIT['land']; whine(h - q + .05, 760, 430, .20, .42, -.9, .5, q); fx.add(wind(h - q, 300, 1900, .5), q, .20, rev=ROOM); fx.add(air(1.0, 250, 1600, lambda u: np.sin(np.pi * u) ** 2), q + .05, .22)
for t0, p in ((q + .15, -.7), (q + .55, .7), (q + .9, -.4)): fx.add(whoosh(.35, 300, 5000, .5), t0, .20, p, ROOM)
fx.add(boom(.9, 100, 36), h, .6); fx.add(thump(170, 60, .22, 5, .5), h, .6, 0, ROOM)
for t0 in h + np.array([0, .03, .07, .10, .16, .19]): fx.add(wet(.05, 900, 1700), t0, .12, rng.uniform(-.6, .6), ROOM)
fx.add(whoosh(.35, 300, 6000, .85), ST['six'] - .30, .28)
# ================= 3 six needles: blades unfold
q = ST['six']; fx.add(boom(.8, 80, 34), q, .4); fx.add(creak(.45, 90, 260), q + .02, .28, 0, WET); fx.add(norm(wet(.40, 180, 700)), q + .02, .22, 0, WET)
for j, h in enumerate(SIX): fx.add(shing(1500 * 1.12 ** j, .55), h, .24 + .02 * j, (-1) ** j * .5, HALL); fx.add(thump(180 * 1.08 ** j, 70, .14, 6), h, .42, (-1) ** j * .3, ROOM); fx.add(whoosh(.10, 1500, 9000, .8), h - .08, .22, (-1) ** j * .6, ROOM)
fx.add(boom(1., 95, 32), SIX[-1], .6); fx.add(whoosh(.35, 300, 6000, .85), ST['saw'] - .30, .3)
# ================= 4 saws
q = HIT['cut']; e = E_('saw'); d = e - q; t = T(d); sw = norm(bp(nz(d), 900, 9000) * (.25 + .75 * np.abs(np.sin(2 * np.pi * 7.5 * t))) * (np.sin(2 * np.pi * 95 * t + 4 * np.sin(2 * np.pi * 7.5 * t)) > -.1)); fx.add(seg(sw, .01, .04), q, .42, rev=ROOM); fx.add(seg(norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(120 + 45 * np.sin(2 * np.pi * 7.5 * t)) / SR)), 90, 3200)), .01, .04), q, .20); fx.add(boom(.8, 90, 34), q, .5)
for t0 in np.arange(q, e - .08, 1 / 15): fx.add(crack(.08, 9000), t0, .10, rng.uniform(-.7, .7), ROOM)
fx.add(whoosh(.3, 300, 5000, .85), ST['bend'] - .26, .3)
# ================= 5 bending through the skin
q = ST['bend']; e = E_('bend'); fx.add(boom(.9, 80, 30), q, .45); fx.add(wind(e - q, 160, 800, .45), q, .22, rev=WET)
for t0, p in ((.18, -.6), (.42, -.3), (.64, .6), (.92, .4), (1.18, -.3)):
    if q + t0 < e - .1: fx.add(whoosh(.22, 200, 2600, .6), q + t0, .28, p, WET); fx.add(squelch(.22), q + t0 + .06, .30, p, WET); fx.add(creak(.3, 60, 190), q + t0, .18, p, ROOM)
pump(q, e, .5, .85, .34, .22)
for t0 in np.arange(q + .15, e - .1, .16): fx.add(ding(1500 + 900 * (t0 - q) / (e - q), .08), t0, .05, .2, ROOM)      # sonar ticks: closer and closer
# ================= 6 found you
q = ST['found']; h = HIT['burst']; fx.add(riser(h - q, 200, 1700), q, .28); hit(h, 1.10); fx.add(splat(), h, .55, rev=WET); fx.add(rip(.4), h - .01, .34, rev=ROOM); fx.add(metal(.8) * .7, h, .10, rev=HALL); pops(h + .05, E_('found'), 12, .06, .16)
# ================= 7 spit
q = ST['spit']; h = HIT['squirt']; fx.add(squirt(.55), h, .55, .1, WET); fx.add(squelch(.4), h, .60, 0, WET); fx.add(boom(.8, 90, 34), h, .45); fx.add(creak(.35, 70, 160), q + .05, .22, 0, ROOM)
for t0 in h + np.sort(rng.exponential(.35, 30)):
    if t0 < E_('spit'): fx.add(wet(rng.uniform(.04, .15), rng.uniform(250, 800), rng.uniform(500, 1700)), t0, rng.uniform(.07, .20), rng.uniform(-.8, .8), WET)
d = E_('spit') - h - .15; fx.add(seg(norm(bp(nz(d), 3500, 11000) * (rng.random(int(d * SR)) > .5)), .05, .2), h + .15, .07)      # fizz: the net dissolves
fx.add(norm(riser(.5, 120, 1500)), ST['suck'] - .50, .26)
# ================= 8 slurp
q = ST['suck']; d = LEN['suck']; fx.add(slurp(d + .10), q, .60, 0, WET); fx.add(wind(d, 500, 3600, .45), q, .30, rev=ROOM); fx.add(boom(.9, 120, 38), q, .5); fx.add(norm(sweep(d, 140, 720, 1.1, (1, 2, 3))) * np.linspace(.1, 1, int(d * SR)), q, .10)
for k, t0 in enumerate(np.arange(q + .08, E_('suck') - .12, .13)): fx.add(whoosh(rng.uniform(.12, .2), 500, rng.uniform(3500, 8000), .5), t0, rng.uniform(.08, .16), (-1) ** k * rng.uniform(.4, .95), ROOM)
# ================= 9 belly: splash down in a cave
q = ST['belly']; h = HIT['drop']; fx.add(norm(sweep(h - q, 900, 260, .8, (1, 2))), q, .08); fx.add(boom(1.4, 85, 28), h, .7); fx.add(splat(), h, .7, rev=HALL, mix=.5); fx.add(norm(bp(nz(.9), 250, 5200) * np.exp(-T(.9) * 5)), h, .36, rev=HALL, mix=.5); d = LEN['belly']; fx.add(seg(norm(bp(nz(d), 150, 1400)), .05, .1), q, .16, 0, HALL, .6)
pump(q + .05, E_('belly'), .7, .95, .36, .30); pops(h + .1, E_('belly'), 18, .08, .2)
# ================= 10 swell x1 x2 x3
q = ST['swell']; e = E_('swell'); fx.add(whoosh(.4, 200, 3000, .5), q - .1, .22)
for j, h in enumerate(X3): hit(h, .72 + .18 * j); fx.add(norm(sweep(.42, 170 * 1.22 ** j, 420 * 1.22 ** j, .7, (1, 2, 3.02)) * np.exp(-T(.42) * 3)), h, .24, 0, ROOM); fx.add(creak(.45, 50 * 1.2 ** j, 190 * 1.2 ** j), h + .05, .26 + .05 * j, rng.uniform(-.4, .4), ROOM); fx.add(squelch(.3), h, .4, 0, WET); fx.add(ding(880 * 2 ** (j / 3), .5), h + .02, .12, .2, HALL)
fx.add(norm(riser(e - q, 60, 760)), q, .20); pump(q, e, .6, .95, .32, .16)
# ================= 11 pee
q = ST['pee']; h = HIT['pee']; fx.add(creak(.35, 90, 320), q + .02, .22, 0, ROOM); fx.add(squirt(.5), h, .55, .3, ROOM); d = E_('pee') - h; fx.add(seg(norm(bp(nz(d), 2200, 9000)) * np.exp(-T(d) * 1.1), .01, .08), h, .26, .3, ROOM); fx.add(boom(.6, 100, 40), h, .4)
for t0 in h + np.sort(rng.uniform(0, d - .1, 22)): fx.add(wet(rng.uniform(.03, .08), rng.uniform(700, 1500), rng.uniform(1400, 3200)), t0, rng.uniform(.06, .18), rng.uniform(-.6, .9), ROOM)
fx.add(whoosh(.4, 300, 4000, .85), ST['shadow'] - .32, .28)
# ================= 12 shadow: low horn, wind, then nothing
q = ST['shadow']; d = HUSH - q; fx.add(boom(1.6, 58, 24, 3.), q + .12, .8); fx.add(norm(sweep(d, 46, 33, 1., (1, 2, 3.02))) * np.linspace(.4, 1, int(d * SR)), q, .30); fx.add(wind(d, 180, 900, .45), q, .22, rev=ROOM); fx.add(norm(riser(d, 80, 900)), q, .18); pump(q, HUSH, .6, 1., .34, .16); whine(d, 420, 520, .06, .12, .3, -.2, q)
fx.add(thump(60, 38, .3, 5), HUSH + .15, .34); fx.add(whoosh(.24, 200, 5000, .95), HIT['splat'] - .20, .16)
# ================= 13 SPLAT
h = HIT['splat']; t = T(.10); clap = norm(bp(nz(.10), 500, 9500) * np.exp(-t * 60)); hit(h, 1.40); fx.add(clap, h, .95, rev=HALL, mix=.35); fx.add(sub_drop(1.5), h, .75); fx.add(splat(), h + .01, .85, rev=WET); fx.add(air(1.4, 250, 11000, lambda u: np.minimum(1, u / .004) * np.exp(-u * 5)), h, .5, rev=HALL, mix=.35); fx.add(crack(.6, 12000), h, .5, rev=HALL)
for k in range(30): fx.add(wet(rng.uniform(.05, .15), rng.uniform(220, 800), rng.uniform(500, 1900)), h + rng.exponential(.22), rng.uniform(.10, .28), rng.uniform(-1, 1), WET)
# ================= 14 freedom
h = ST['free']; fx.add(boom(1.4, 80, 28), h, .55); d = LEN['free']; t = T(d); shim = sum(np.sin(2 * np.pi * f * t + p) * (.5 + .5 * np.sin(2 * np.pi * r * t + p)) for f, p, r in zip((1318, 1568, 1976, 2637, 3136), rng.uniform(0, 6, 5), (.7, 1.1, .9, 1.4, 1.7))); fx.add(seg(norm(shim), .1, .2), h + .05, .05, rev=HALL, mix=.8); fx.add(air(d, 300, 5000, lambda u: .4 + .6 * np.sin(np.pi * u)), h, .16, rev=HALL)
for t0 in h + .1 + np.sort(rng.uniform(0, d - .3, 26)): fx.add(ding(rng.uniform(1400, 4200), .18), t0, rng.uniform(.012, .04), rng.uniform(-1, 1), HALL, .6)
fx.add(whoosh(.4, 300, 5000, .85), ST['eggs'] - .34, .32)
# ================= 15 eggs: two hundred plops that race away
q, e = EG; fx.add(splat() * .6, q, .4, rev=WET); fx.add(boom(.8, 85, 34), q, .45)
for k in range(64): u = k / 63; t0 = q + (e - q) * u ** .52; fx.add(norm(wet(.07, 340 * 1.8 ** u, 1000 * 1.8 ** u)), t0, .30 - .16 * u, rng.uniform(-.8, .8), WET); fx.add(ding(700 * 2.6 ** u, .07), t0, .05, rng.uniform(-.5, .5), ROOM)
d = E_('eggs') - ST['eggs']; fx.add(seg(norm(bp(nz(d), 200, 1500) * (.6 + .4 * np.sin(T(d) * 7))), .1, .1), ST['eggs'], .11, 0, HALL); fx.add(boom(1., 100, 34), e, .65); fx.add(taiko(1, True), e, .5, rev=HALL); fx.add(ding(1760, .8), e, .15, .2, HALL); fx.add(ding(2217, .7), e + .07, .11, -.2, HALL); fx.add(whoosh(.4, 300, 5000, .85), ST['itch'] - .34, .3)
# ================= 16 the spit, then the attack
q = ST['itch']; d = LEN['itch']; fx.add(boom(1.3, 62, 26), q, .55); fx.add(seg(drone(d, (55, 58.3, 82.4), 500), .02, .05), q, .12); pops(q + .05, E_('itch'), 14, .10, .24)
for t0 in (q + .2, q + .7, q + 1.15): fx.add(squelch(.35), t0, .28, rng.uniform(-.4, .4), WET)
fx.add(whoosh(.35, 300, 5000, .85), ST['attack'] - .3, .3); q = ST['attack']; h = HIT['pop']
for k, t0 in enumerate(np.arange(q + .02, h - .05, .12)): fx.add(chomp(), t0, .30, (-1) ** k * .5, ROOM); fx.add(thump(120, 46, .16, 6), t0, .40, (-1) ** k * .3, ROOM)
hit(h, 1.0); fx.add(splat(), h, .55, rev=WET); fx.add(zap(.55), h + .12, .40, .3, ROOM); fx.add(zap(.35), h + .45, .24, -.3, ROOM); fx.add(shing(2600, .5), h, .12, .3, HALL)
# ================= 17 the bump swells
q = ST['bump']; h = HIT['bump']; fx.add(norm(sweep(.5, 90, 330, .7, (1, 2, 3.02)) * np.exp(-T(.5) * 2)), h, .32, 0, ROOM); fx.add(boom(.9, 85, 32), h, .6); fx.add(creak(.5, 60, 210), h + .05, .28, 0, ROOM); pump(h + .2, E_('bump'), .7, .9, .26, .2)
# ================= 18 scratch: nails on skin
q = ST['scratch']; h = HIT['scr']; fx.add(whoosh(h - q, 120, 2600, .85), q, .34, .4, ROOM); fx.add(norm(riser(h - q, 90, 800)), q, .20); hit(h, .62)
for t0, d_ in ((0., .20), (.20, .13), (.34, .16)): t = T(d_); fx.add(norm(bp(nz(d_), 900, 9000) * (np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d_], [150, 95])) / SR) > -.1) * np.sin(np.pi * np.clip(t / d_, 0, 1)) ** .5), h + t0, .50, .3 - 1.4 * t0, ROOM)
for k, t0 in enumerate(h + .1 + np.sort(rng.uniform(0, max(.2, E_('scratch') - h - .2), 24))): fx.add(wet(.07, rng.uniform(500, 900), rng.uniform(1200, 2400)), t0, rng.uniform(.08, .20), rng.uniform(-.8, .8), ROOM)
fx.add(whoosh(.35, 300, 5000, .85), ST['ice'] - .3, .3)
# ================= 19 ice
q = ST['ice']; h = HIT['ice']; fx.add(whoosh(h - q, 300, 6000, .9), q, .30, 0, ROOM); hit(h, .95); fx.add(crack(.5, 13000), h, .5, rev=HALL)
for t0 in h + np.sort(rng.exponential(.28, 46)):
    if t0 < E_('ice'): fx.add(ice_tick(rng.uniform(2200, 6500)), t0, rng.uniform(.05, .20), rng.uniform(-.9, .9), HALL, .5)
d = E_('ice') - h - .05; fx.add(seg(norm(bp(nz(d), 3000, 12000)) * np.exp(-T(d) * 1.2), .02, .1), h + .05, .16, 0, HALL)
for t0, f_ in zip((.3, .42, .54, .70), (1047, 1319, 1568, 2093)): fx.add(ding(f_, .6), h + t0, .07, .3, HALL)
fx.add(whoosh(.4, 300, 5000, .85), ST['next'] - .34, .32)
# ================= 20 brain freeze
q = ST['next']; h = HIT['frz']; fx.add(boom(1.2, 90, 30), h, .65); fx.add(taiko(1, True), h, .5, rev=HALL); fx.add(zap(.4), q + .02, .24, -.3, ROOM); fx.add(wind(LEN['next'] - .1, 500, 2600, .3), q, .14, rev=HALL); pump(h + .3, DUR - .2, .5, .95, .40, .22)
for t0 in h + np.sort(rng.uniform(.05, 1.9, 60)): fx.add(ice_tick(rng.uniform(1800, 6000)), t0, rng.uniform(.04, .15), rng.uniform(-.9, .9), HALL, .5)
for t0 in (h + .9, h + 1.7, h + 2.3):
    if t0 < DUR - .4: fx.add(zap(.3), t0, .20, rng.uniform(-.6, .6), ROOM)
fx.add(norm(riser(1.3, 120, 1600)), DUR - 1.32, .28)
for k, t0 in enumerate(np.linspace(DUR - .75, DUR - .05, 26)): fx.add(ice_tick(rng.uniform(2500, 7500)), t0, .10 + .008 * k, rng.uniform(-.9, .9), ROOM)
whine(.55, 380, 520, .02, .16, .4, -.4, DUR - .56)
if 'sub' in EV:
    s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); clk = norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)); fx.add(clk, s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)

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


# hook
h = HIT['stab']; mu.add(seg(drone(h, (41.2, 61.7, 82.4), 900), .02, .03), 0, .16); groove(0, h - .10, .85)
for k in range(int(h / (B * 1.5)) + 1):
    if k * B * 1.5 < h - .2: mu.add(stab(Em()), k * B * 1.5, .15, rng.uniform(-.4, .4), HALL)
mu.add(stab((82.4, 87.3, 164.8, 174.6), .9, 3000), h, .32, rev=HALL); rise(h + .1, ST['hunt'] - .04, (55., 58.3, 82.4), 1500, .20, 1.2, True, 4)
arp = (329.6, 392, 493.9, 587.3, 659.3, 784, 987.8, 784)
def arps(a, b, g=.10, m=1.):
    for k, t0 in enumerate(np.arange(a, b, B / 4)): mu.add(stab((arp[k % 8] * m,), .12, 6000), t0, g, (-1) ** k * .6, HALL)
groove(ST['hunt'], ST['six'] - .10, 1.05); arps(ST['hunt'], ST['six'] - .15)
groove(ST['six'], ST['saw'] - .02, .85, 49., half=True)
for j, h in enumerate(SIX): mu.add(stab((196 * 2 ** (j / 12), 294 * 2 ** (j / 12)), .18, 3200), h, .18, (-1) ** j * .4, ROOM)
groove(ST['saw'], ST['bend'] - .05, 1.15, 49.); mu.add(stab((98., 146.8, 196., 207.7), .8, 4200), ST['saw'], .26, rev=HALL)
groove(ST['bend'], ST['found'] - .02, 1.0, 43.7); arps(ST['bend'], ST['found'] - .1, .08, 1.06); rise(ST['found'], HIT['burst'] - .04, (61.7, 65.4, 92.5), 1900, .24, 1.2, False)
mu.add(stab((87.3, 174.6, 207.7, 261.6), 1., 5000), HIT['burst'], .34, rev=HALL); groove(HIT['burst'], HIT['squirt'] - .08, 1.1, 43.7)
groove(HIT['squirt'], ST['suck'] - .05, .95, 43.7, half=True); mu.add(seg(drone(ST['suck'] - ST['spit'], (43.7, 65.4, 87.3), 700), .02, .05), ST['spit'], .16)
groove(ST['suck'], ST['belly'] - .02, 1.2, 49.); arps(ST['suck'], ST['belly'] - .1, .12, 1.19)
mu.add(seg(drone(LEN['belly'], (41.2, 61.7, 82.4, 123.5), 1100), .03, .1), ST['belly'], .20, rev=HALL, mix=.4); groove(HIT['drop'], ST['swell'] - .05, .9, 41.2, half=True)
for a, b, n_ in zip([ST['swell']] + X3[:-1], X3, ((55., 58.3, 82.4), (61.7, 65.4, 92.5), (69.3, 73.4, 103.8))): rise(a + .02, b - .03, n_, 1900, .20, 1.2, True, 4)
for j, h in enumerate(X3): mu.add(stab(tuple(f * 1.122 ** j for f in (82.4, 164.8, 196., 246.9)), .6, 4200), h, .28 + .04 * j, rev=HALL); mu.add(kick(), h, .7)
groove(X3[2], ST['pee'] - .05, 1.2, 49.); groove(ST['pee'], ST['shadow'] - .15, 1.0, 49.)
for k, t0 in enumerate(np.arange(ST['pee'], ST['shadow'] - .2, B * .75)): mu.add(stab((196., 246.9, 293.7) if k % 2 == 0 else (220., 277.2, 329.6), .2, 5000), t0, .15, (-1) ** k * .5, ROOM)
# shadow: big low brass
for t0, m_ in ((.10, 1), (.62, 1.059), (1.0, 1.122)):
    if ST['shadow'] + t0 < HUSH - .1: mu.add(stab((41.2 * m_, 61.7 * m_, 82.4 * m_, 123.5 * m_), 1.1, 1500), ST['shadow'] + t0, .46, rev=HALL)
rise(ST['shadow'] + .2, HUSH, (41.2, 43.7, 61.7), 1000, .18, 1., False)
# splat and freedom
h = HIT['splat']; groove(h, ST['free'] + .02, 1.35, 41.2); mu.add(stab((82.4, 164.8, 246.9, 329.6, 493.9), 1.2, 6000), h, .42, rev=HALL)
d = LEN['free']; mu.add(seg(drone(d, (82.4, 123.5, 164.8, 246.9, 329.6), 2400, .2), .06, .2), ST['free'], .24, rev=HALL, mix=.4); groove(ST['free'] + .02, ST['eggs'] - .10, .8, half=True)
groove(ST['eggs'], ST['itch'] - .10, 1.1, 49.); arps(ST['eggs'], EG[1], .10, 1.19); mu.add(stab((98., 196., 246.9, 293.7), .9, 5000), EG[1], .30, rev=HALL)
mu.add(seg(drone(LEN['itch'], (36.7, 55, 58.3), 700), .01, .1), ST['itch'], .24); groove(ST['itch'], ST['attack'] - .05, .85, 36.7, half=True)
groove(ST['attack'], HIT['pop'] - .06, 1.15, 43.7); mu.add(stab((87.3, 174.6, 207.7, 261.6), 1., 5000), HIT['pop'], .34, rev=HALL); groove(HIT['pop'], ST['bump'], 1.2, 43.7)
groove(ST['bump'], ST['scratch'] - .02, 1., 43.7); rise(ST['scratch'], HIT['scr'] - .04, (61.7, 65.4, 92.5), 1700, .24, 1.2, True, 4); mu.add(stab((73.4, 87.3, 110), 1., 2200), HIT['scr'], .30, rev=HALL); groove(HIT['scr'], ST['ice'] - .1, 1.1, 36.7)
# ice: relief, major
Gm = (196., 246.9, 293.7); groove(HIT['ice'], ST['next'] - .10, .95, 49.); mu.add(seg(drone(max(.3, ST['next'] - HIT['ice']), (98., 123.5, 146.8, 196.), 1800, .15), .02, .2), HIT['ice'], .16)
for k, t0 in enumerate(np.arange(HIT['ice'], ST['next'] - .2, B * .75)): mu.add(stab(Gm if k % 4 < 3 else tuple(f * 1.122 for f in Gm)), t0, .15, (-1) ** k * .5, HALL)
groove(HIT['frz'], DUR - .35, .95); mu.add(seg(drone(LEN['next'], (41.2, 61.7, 82.4), 800), .05, .15), ST['next'], .14); arps(HIT['frz'], DUR - .8, .06, 2.)
for k, t0 in enumerate(np.arange(HIT['frz'], DUR - .4, B)): mu.add(stab(Em(1 if k % 4 else 1.189)), t0, .15, (-1) ** k * .4, HALL)
# hard silence just before the hand lands: everything but one heartbeat stops
a, b = int(HUSH * SR), int((HIT['splat'] - .005) * SR)
for tr, g in ((fx, .34), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.035 * SR)))[:, None]; tr.b[a:b] = w * e_
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
