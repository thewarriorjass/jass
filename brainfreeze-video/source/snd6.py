"""Soundtrack for "Inside a brain freeze": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS, HUSH, LEN, A0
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


EV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'events.json')))
E_ = lambda n: ST[n] + LEN[n]


def shatter(d=1.2, n=70, lo=1500, hi=9000):
    """glass / ice breaking: a sharp crack and a rain of small bright pieces"""
    x = np.zeros(int(d * SR)); c_ = crack(.35, 14000); x[:len(c_)] += c_ * 1.1
    for _ in range(n): k = ice_tick(rng.uniform(lo, hi)); i = int(rng.exponential(d * .22) * SR); k = k[:max(0, len(x) - i)]; x[i:i + len(k)] += k * rng.uniform(.15, .6)
    return norm(x)


def ice_creak(d=.7):
    """ice under tension: sliding squeal plus small cracks"""
    t = T(d); f = np.interp(t, np.linspace(0, d, 9), rng.uniform(500, 1500, 9)); x = np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(t * 190)) * (np.interp(t, np.linspace(0, d, 24), rng.uniform(0, 1, 24)) > .45); return norm(bp(x, 400, 6000) + .5 * bp(nz(d), 2500, 9000) * (np.interp(t, np.linspace(0, d, 40), rng.uniform(0, 1, 40)) > .72))


def ticks(a, b, n, g0=.05, g1=.16, lo=2000, hi=6500):
    for t0 in np.sort(rng.uniform(a, max(a + .01, b), n)): fx.add(ice_tick(rng.uniform(lo, hi)), t0, rng.uniform(g0, g1), rng.uniform(-.9, .9), HALL, .5)


def slush(t0, g=.5, n=12, spread=.10):
    """wet crunchy ice"""
    for k in range(n): fx.add(chomp() if k % 3 == 0 else wet(rng.uniform(.04, .10), rng.uniform(500, 1200), rng.uniform(1200, 3000)), t0 + rng.exponential(spread), g * rng.uniform(.2, .55), rng.uniform(-.7, .7), ROOM)


def waves(d): t = T(d); return norm(bp(nz(d), 200, 2600) * (.45 + .55 * np.sin(2 * np.pi * t / 3.1 + .6) ** 2))


def scream_wind(d): return wind(d, 700, 4200, .28)


# ================= 1 open: drop into the slush, beach, the giant face, the straw
p_ = HIT['land']; h = HIT['stab']; rk = HIT['rack']; fx.add(whoosh(p_ + .02, 600, 7000, .9), 0, .26); fx.add(boom(.9, 110, 36), p_, .75); fx.add(thump(180, 60, .2, 5, .5), p_, .6, 0, ROOM); slush(p_, .8, 14); fx.add(shing(2900, .6), p_, .14, .2, HALL); ticks(p_, p_ + .7, 14); fx.add(seg(waves(E_('open')), .02, .2), 0, .10, .2)
pump(.55, rk - .1, .35, .55, .46, .36); fx.add(whoosh(.42, 160, 3000, .8), rk - .22, .40); fx.add(boom(1.7, 62, 26, 3.), rk + .10, .85, rev=HALL); fx.add(norm(sweep(1.2, 52, 40, 1., (1, 2, 3.02))) * np.exp(-T(1.2) * 1.4), rk + .1, .34)
pump(rk + .45, h - .05, .6, .95, .34, .16); fx.add(norm(riser(max(.4, h - rk - .5), 80, 1100)), rk + .45, .24); fx.add(whoosh(.30, 700, 9000, .95), h - .30, .50, .3)
for h_, g_ in ((EV.get('hook', 1.93), .45), (EV.get('hook2', 2.2), .75)): fx.add(thump(170, 52, .22, 5, .6), h_, .62 * g_, 0, ROOM); fx.add(shatter(.7, 34), h_, .34 * g_, .25, HALL); fx.add(shing(3300, .5), h_, .20 * g_, -.3, HALL)
h_ = EV.get('uh', 2.92); fx.add(whoosh(.34, 220, 3600, .8), h_ - .20, .34, -.2); fx.add(wet(.14, 400, 1500), h_, .40, 0, ROOM); fx.add(thump(140, 60, .18, 4, .5), h_, .30, 0, ROOM)
hit(h, 1.1); slush(h, 1.2, 26, .14); fx.add(splat(), h, .40, .2, WET); fx.add(norm(sweep(.35, 220, 120, 1., (1, 2, 3.1)) * np.exp(-T(.35) * 9)), h, .30, .3, ROOM); ticks(h, h + .5, 14); fx.add(norm(riser(ST['suck'] - h, 140, 1500)), h, .16)
# ================= 2 suck
q = ST['suck']; h = HIT['go']; d = E_('suck') - h; fx.add(wind(h - q + .1, 200, 1500, .5), q, .30, rev=ROOM); fx.add(slurp(d + .06), h, .72, 0, WET); fx.add(wind(d, 450, 4200, .45), h, .34, rev=ROOM); fx.add(boom(1., 130, 38), h, .7); fx.add(norm(sweep(d, 130, 880, 1.1, (1, 2, 3))) * np.linspace(.1, 1, int(d * SR)), h, .14)
for k, t0 in enumerate(np.arange(h + .10, E_('suck') - .10, .115)): fx.add(whoosh(rng.uniform(.12, .2), 500, rng.uniform(3500, 8500), .5), t0, rng.uniform(.10, .20), (-1) ** k * rng.uniform(.4, .95), ROOM); fx.add(wet(.05, 700, 1700), t0 + .03, .10, (-1) ** k * -.5, ROOM)
# ================= 3 mouth: open cave, then SMACK
q = ST['mouth']; h = HIT['smack']; fx.add(boom(1., 100, 34), q, .5); fx.add(air(.6, 300, 7000, lambda u: np.exp(-u * 6)), q, .34, rev=HALL, mix=.6); fx.add(whoosh(h - q, 250, 5200, .9), q, .36, 0, HALL); t = T(.09); clap = norm(bp(nz(.09), 500, 9000) * np.exp(-t * 60)); hit(h, 1.25); fx.add(clap, h, .75, rev=HALL, mix=.35); fx.add(splat(), h, .85, rev=WET); slush(h, 1.2, 26, .16)
for k in range(16): fx.add(wet(rng.uniform(.05, .13), rng.uniform(260, 800), rng.uniform(600, 2000)), h + rng.exponential(.25), rng.uniform(.10, .24), rng.uniform(-1, 1), WET)
ticks(h + .1, E_('mouth'), 24, .05, .16); fx.add(ice_creak(max(.3, E_('mouth') - h - .2)), h + .2, .16, 0, HALL)
# ================= 4 web of vessels, the cold comes
q = ST['web']; h = HIT['cold']; fx.add(squelch(.3), q, .5, 0, WET); fx.add(whoosh(.5, 180, 2600, .4), q, .30, 0, WET); fx.add(boom(1.1, 74, 30), q, .55); pump(q + .1, h, .6, .75, .36, .30); fx.add(seg(norm(bp(nz(h - q), 120, 900)), .1, .1), q, .14, 0, WET)
fx.add(shing(2100, 1.1), h, .20, -.3, HALL, .5); fx.add(shing(3100, 1.), h + .08, .14, .4, HALL, .5); fx.add(boom(1., 80, 30), h, .5); fx.add(scream_wind(E_('web') - h), h, .24, rev=HALL); fx.add(ice_creak(max(.3, E_('web') - h - .1)), h + .1, .26, .2, HALL); ticks(h, E_('web'), 46, .06, .20)
for t0 in np.arange(h + .1, E_('web') - .05, .055): fx.add(thump(300, 150, .05, 9), t0, .16, rng.uniform(-.5, .5), ROOM)     # shivering
# ================= 5 slam shut
q = ST['shut']; h = HIT['slam']; pump(q, h, .8, .9, .2, .16); fx.add(whoosh(h - q, 200, 3500, .9), q, .34); hit(h, 1.25); fx.add(metal(1.1), h, .20, rev=HALL); fx.add(thump(95, 32, .5, 4, .6), h, .9); fx.add(squelch(.35), h, .55, 0, WET); fx.add(shatter(.7, 24), h + .02, .24, rev=HALL); ticks(h, E_('shut'), 14)
# ================= 6 pressure... blown wide open
q = ST['blow']; h = HIT['blow']; d = h - q; fx.add(norm(riser(d, 60, 1250)), q, .36); fx.add(creak(d, 50, 230), q, .30, 0, ROOM); fx.add(ice_creak(d), q, .16, -.3, HALL); pump(q + .02, h, .7, 1., .30, .11)
for t0 in np.arange(q + .10, h - .15, .44): fx.add(norm(sweep(.22, 740, 740, 1., (1, 2, 3)) * np.exp(-T(.22) * 4)), t0, .12, 0, HALL)        # alarm
hit(h, 1.35); fx.add(sub_drop(1.4), h, .7); fx.add(splat(), h, .6, rev=WET); fx.add(shatter(.8, 36), h, .34, rev=HALL); d = E_('blow') - h; fx.add(air(d + .2, 160, 6500, lambda u: np.minimum(1, u / .03) * np.exp(-u * 1.6)), h, .55, rev=HALL); fx.add(seg(norm(bp(nz(d), 200, 1800)), .02, .1), h, .30, 0, WET)
for k, t0 in enumerate(np.arange(h + .1, E_('blow') - .1, .10)): fx.add(whoosh(rng.uniform(.12, .22), 200, rng.uniform(1800, 5000), .5), t0, rng.uniform(.12, .22), (-1) ** k * rng.uniform(.4, .95), ROOM)
# ================= 7 nerve
q = ST['nerve']; h = HIT['zap']; fx.add(boom(1.2, 60, 28), q, .5); fx.add(seg(drone(h - q, (98, 103.8, 146.8), 900), .05, .02), q, .14, rev=HALL); pump(q + .05, h, .7, 1., .34, .16); fx.add(norm(riser(h - q, 110, 1500)), q, .26); hit(h, 1.05); fx.add(zap(.9), h, .60, 0, ROOM); fx.add(zap(.6), h + .25, .40, -.5, ROOM); fx.add(zap(.5), h + .60, .34, .5, ROOM); fx.add(sweep(.7, 1800, 200, .5) * np.exp(-T(.7) * 5), h, .12, rev=HALL)
for j_, p0 in enumerate(EV.get('pain', [])): fx.add(boom(.7, 130, 40), p0, .7 + .12 * j_); fx.add(zap(.4), p0, .34 + .08 * j_, (-1) ** j_ * .5, ROOM); fx.add(taiko(1, True), p0, .55 + .1 * j_, rev=HALL); fx.add(norm(sweep(.4, 420 * 1.12 ** j_, 300 * 1.12 ** j_, 1., (1, 2, 3.02)) * np.exp(-T(.4) * 6)), p0, .13, 0, HALL)
d = E_('nerve') - h; t = T(d); fx.add(norm(np.sign(np.sin(2 * np.pi * (520 + 160 * np.sin(2 * np.pi * 6.5 * t)) * t)) * np.exp(-t * .8)), h, .045, 0, HALL); fx.add(whoosh(.5, 300, 7000, .9), ST['race'] - .42, .36)
# ================= 8 race
q = ST['race']; d = HIT['arr'] - q; fx.add(wind(d, 350, 3600, .4), q, .36, rev=ROOM); fx.add(norm(sweep(d, 180, 1500, 1.2, (1, 2, 3))) * np.linspace(.2, 1, int(d * SR)), q, .16); fx.add(boom(.9, 120, 40), q, .5)
for k, t0 in enumerate(np.arange(q + .05, HIT['arr'] - .1, .14)): fx.add(zap(.14), t0, .24, (-1) ** k * .7, ROOM); fx.add(whoosh(.16, 700, rng.uniform(4000, 9000), .5), t0, .20, (-1) ** k * -.8, ROOM); fx.add(ding(500 * 1.11 ** k, .10), t0, .07, 0, ROOM)
# ================= 9 brain: right spot... no, wrong spot
h = HIT['arr']; hit(h, .95); fx.add(zap(.7), h, .42, 0, HALL); fx.add(ding(1319, .5), h + .10, .16, .2, HALL); fx.add(seg(drone(HIT['wrong'] - h, (82.4, 123.5, 164.8), 1200), .04, .05), h, .14, rev=HALL); w = HIT['wrong']
for k in range(5): fx.add(ding(900 + 160 * (-1) ** k, .09), w - .42 + k * .075, .08, (-1) ** k * .4, ROOM)
hit(w, 1.0); t = T(.55); fx.add(norm(sum(np.sign(np.sin(2 * np.pi * f_ * t)) for f_ in (116.5, 123.5))) * np.minimum(1, (.55 - t) / .03), w, .17, rev=ROOM); fx.add(zap(.4), w + .02, .3, -.4, ROOM); fx.add(whoosh(.35, 300, 6000, .85), ST['head'] - .30, .30)
# ================= 10 head: ow ow ow
q = ST['head']; e = E_('head')
for k in range(9):
    t0 = q + (k / 2.2 + .5 / 2.2) - (A0['head'] / FPS) % (1 / 2.2)
    if q - .02 < t0 < e - .05: fx.add(heart(), t0 - .04, 1.); fx.add(boom(.5, 88, 40), t0, .62); fx.add(norm(sweep(.30, 330, 250, 1., (1, 2, 3.01)) * np.exp(-T(.3) * 7)), t0, .14, 0, HALL)
fx.add(ice_creak(e - q), q, .12, .3, HALL); fx.add(norm(riser(e - q, 90, 900)), q, .16); fx.add(boom(1., 84, 30), q, .5)
# ================= 11 wait for it: frost, one heartbeat, nothing
q = ST['wait']; d = HUSH - q; fx.add(boom(1.4, 56, 25, 3.), q, .7); fx.add(ice_creak(d), q, .22, -.3, HALL); ticks(q, HUSH, 18, .06, .18); pump(q + .1, HUSH, .55, .7, .42, .36); fx.add(scream_wind(d), q, .10, rev=HALL); fx.add(thump(60, 38, .3, 5), HUSH + .13, .40); fx.add(ice_tick(3600), HUSH + .27, .34, .2, HALL, .5)
# ================= 12 BRAIN FREEZE
h = HIT['frz']; hit(h, 1.5); fx.add(sub_drop(1.7), h, .85); fx.add(shatter(1.6, 150), h, .80, rev=HALL, mix=.4); fx.add(crack(.7, 13000), h, .6, rev=HALL); fx.add(air(1.7, 300, 12000, lambda u: np.minimum(1, u / .004) * np.exp(-u * 4)), h, .55, rev=HALL, mix=.35); d = E_('freeze') - h; fx.add(scream_wind(d), h, .42, rev=HALL); fx.add(metal(1.4), h, .16, rev=HALL); t = T(d); fx.add(norm(sum(np.sin(2 * np.pi * f_ * t * (1 + .004 * np.sin(2 * np.pi * 7 * t)) + f_) for f_ in (1760, 1864, 2637, 2794))) * np.exp(-t * 1.1), h, .10, rev=HALL, mix=.6)
for t0 in np.arange(h + .12, E_('freeze') - .1, .16): fx.add(boom(.35, 95, 42), t0, .42 * np.exp(-(t0 - h) * .7)); fx.add(crack(.12, 10000), t0 + .05, .14, rng.uniform(-.7, .7), ROOM)
ticks(h + .1, E_('freeze'), 90, .07, .22, 1600, 7500)
# ================= 13 fine: shell bursts, warm chord
q = ST['fine']; h = HIT['crack']; fx.add(ice_creak(max(.2, h - q)), q, .36, 0, HALL); fx.add(boom(.7, 90, 40), q, .4); hit(h, 1.0); fx.add(shatter(1.3, 110), h, .70, rev=HALL, mix=.4); d = E_('fine') - h; t = T(d); shim = sum(np.sin(2 * np.pi * f * t + p) * (.5 + .5 * np.sin(2 * np.pi * r * t + p)) for f, p, r in zip((1318, 1568, 1976, 2637, 3136), rng.uniform(0, 6, 5), (.7, 1.1, .9, 1.4, 1.7))); fx.add(seg(norm(shim), .1, .2), h + .1, .07, rev=HALL, mix=.8); ticks(h + .1, E_('fine'), 34, .03, .10)
h = HIT['bonk']; fx.add(whoosh(.36, 500, 5200, .85), h - .34, .34, -.4); fx.add(thump(300, 120, .16, 5, .4), h, .95, 0, ROOM); fx.add(boom(.5, 120, 48), h, .55); fx.add(norm(sweep(.42, 420, 150, .6, (1, 2)) * np.exp(-T(.42) * 7) * (1 + .5 * np.sin(2 * np.pi * 13 * T(.42)))), h + .02, .40, .1, ROOM); fx.add(crack(.2, 11000), h, .34, .2, ROOM); ticks(h, h + .4, 10)
for k, f_ in enumerate((784, 988, 1175, 1568)): fx.add(ding(f_, .8), h + .28 + .09 * k, .14, (-1) ** k * .3, HALL)
for t0 in (h + .22, h + .50): fx.add(norm(sweep(.24, 180, 420, .7, (1, 2)) * np.exp(-T(.24) * 7)), t0, .22, 0, ROOM)
fx.add(whoosh(.4, 300, 5000, .85), ST['tongue'] - .34, .3)
# ================= 14 tongue: giant wet rumble, squish
q = ST['tongue']; h = HIT['up']; d = h - q; fx.add(norm(sweep(d, 42, 95, 1., (1, 2, 3.02))) * np.linspace(.3, 1, int(d * SR)), q, .40); fx.add(norm(riser(d, 60, 700)), q, .20); fx.add(seg(norm(bp(nz(d), 100, 1100)), .05, .03), q, .26, 0, WET)
for t0 in np.arange(q + .05, h - .1, .16): fx.add(squelch(.25), t0, .30, rng.uniform(-.6, .6), WET)
hit(h, 1.05); fx.add(splat(), h, .80, rev=WET); fx.add(squelch(.5), h + .05, .7, 0, WET)
for k in range(12): fx.add(wet(rng.uniform(.05, .15), rng.uniform(220, 700), rng.uniform(500, 1600)), h + rng.exponential(.18), rng.uniform(.12, .26), rng.uniform(-1, 1), WET)
d = E_('tongue') - h; fx.add(seg(norm(bp(nz(d), 3000, 11000)), .1, .1), h + .02, .10, 0, HALL)
# ================= 15 melt: slow drips
q = ST['melt']; h = HIT['drop']; d = LEN['melt']; d_ = E_('melt') - h; fx.add(norm(sweep(d_, 1500, 330, .8, (1, 2))) * np.linspace(.35, 1, int(d_ * SR)), h, .22, 0, HALL); fx.add(wind(d_, 400, 3800, .5), h, .30); fx.add(splat(), E_('melt') - .03, .60, 0, WET); fx.add(thump(140, 48, .22, 4, .5), E_('melt') - .03, .55, 0, ROOM); fx.add(boom(1.3, 70, 28), q, .4); fx.add(air(d, 250, 2600, lambda u: .3 + .7 * np.sin(np.pi * u)), q, .10, rev=HALL)
for k, t0 in enumerate(np.arange(q + .2, h, .27)): fx.add(bubble(), t0, .34, (-1) ** k * .5, HALL, .5); fx.add(ding(1100 + 170 * (k % 4), .2), t0, .05, (-1) ** k * .4, HALL, .5)
fx.add(norm(sweep(.45, 1300, 320, .7, (1, 2)) * np.exp(-T(.45) * 3)), h, .16, 0, HALL); fx.add(bubble(), E_('melt') - .12, .6, 0, HALL, .5); fx.add(whoosh(.35, 300, 5000, .85), ST['cups'] - .30, .3)
# ================= 16 cups: gulped down, frozen
q = ST['cups']; h = HIT['gulp']; d = h - q - .10; fx.add(slurp(d), q + .08, .62, -.4, ROOM); fx.add(norm(sweep(d, 160, 1000, 1.1, (1, 2, 3))) * np.linspace(.1, 1, int(d * SR)), q + .08, .10, -.3); hit(h, .95); fx.add(shatter(1.1, 80), h, .60, -.3, HALL, .4); ticks(h, E_('cups'), 26, .05, .14); w = EV.get('twice', h + .5); fx.add(ding(1760, .8), w, .20, -.3, HALL); fx.add(ding(2217, .7), w + .07, .15, -.2, HALL); fx.add(taiko(1, True), w, .45, rev=HALL); fx.add(whoosh(.35, 300, 5000, .85), ST['sip'] - .30, .3)
# ================= 17 sip
q = ST['sip']; fx.add(seg(waves(LEN['sip']), .05, .1), q, .22, 0); w = EV.get('sip', q + .7); fx.add(slurp(.34) * np.linspace(1, .4, int(.34 * SR)), w - .02, .20, .1, ROOM)
for t0, f_ in zip((.05, .20, .35, .50), (784, 988, 1175, 1568)): fx.add(ding(f_, .6), q + t0, .08, .3, HALL)
fx.add(whoosh(.4, 200, 4000, .85), ST['next'] - .34, .32)
# ================= 18 next: gas bubble
q = ST['next']; h = HIT['pop']; fx.add(boom(1.2, 80, 28), q, .6); d = h - q
def toot(d, f0, f1): t = T(d); f = np.interp(t, [0, d * .3, d], [f0, f1, f0 * .8]) * (1 + .05 * np.sin(2 * np.pi * 27 * t)); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; return norm(bp(np.tanh(x * 2) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 31 * t))), 70, 1400)) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03)
w = EV.get('fart', q + 1.0); fx.add(toot(.42, 95, 150), w + .36, .80, 0, WET); fx.add(toot(.14, 130, 175), w + .80, .35, .3, WET)
for t0 in q + np.sort(rng.uniform(.05, d - .3, 40)): fx.add(bubble(), t0, rng.uniform(.08, .26), rng.uniform(-.8, .8), WET)
fx.add(creak(min(1.4, d - .2), 60, 260), h - min(1.4, d - .2), .30, 0, ROOM); fx.add(norm(riser(1.3, 110, 1500)), h - 1.32, .30); pump(q + .4, h - .05, .4, .95, .42, .16)
hit(h, .95); fx.add(crack(.3, 9000), h, .6, rev=ROOM); fx.add(shatter(.6, 40), h + .02, .4, rev=ROOM); fx.add(splat(), h, .45, rev=WET); ticks(h, DUR - .02, 20, .06, .18)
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


arp = (329.6, 392, 493.9, 587.3, 659.3, 784, 987.8, 784)
def arps(a, b, g=.10, m=1.):
    for k, t0 in enumerate(np.arange(a, b, B / 4)): mu.add(stab((arp[k % 8] * m,), .12, 6000), t0, g, (-1) ** k * .6, HALL)
Gm = (196., 246.9, 293.7)
# hook: bright and cheeky on the beach, dark when the face appears
h = HIT['stab']; rk = HIT['rack']; mu.add(stab((82.4, 164.8, 246.9, 329.6), .7, 5000), HIT['land'], .30, rev=HALL); groove(HIT['land'], rk - .06, .95); arps(HIT['land'], rk - .1, .09, 1.)
for t0, m_ in ((0., 1), (.80, 1.059), (1.6, 1.122)):
    if rk + t0 < h - .3: mu.add(stab((41.2 * m_, 61.7 * m_, 82.4 * m_, 123.5 * m_), 1.1, 1500), rk + .1 + t0, .44, rev=HALL)
rise(rk + .1, h - .04, (55., 58.3, 82.4), 1500, .22, 1.2, True, 4); mu.add(stab((87.3, 174.6, 207.7, 261.6), 1., 5000), h, .34, rev=HALL); rise(h + .08, ST['suck'] - .02, (61.7, 65.4, 92.5), 1900, .22, 1.1, False)
groove(ST['suck'], ST['mouth'] - .02, 1.2, 49.); arps(HIT['go'], ST['mouth'] - .08, .13, 1.19)
rise(ST['mouth'], HIT['smack'] - .04, (61.7, 65.4, 92.5), 1900, .22, 1.2, False); mu.add(stab((82.4, 87.3, 164.8, 174.6), 1.1, 5000), HIT['smack'], .38, rev=HALL); groove(HIT['smack'], ST['web'] - .02, 1.2, 41.2)
groove(ST['web'], HIT['cold'] - .05, .9, 43.7, half=True); mu.add(seg(drone(HIT['cold'] - ST['web'], (43.7, 65.4, 87.3), 900), .03, .05), ST['web'], .16); mu.add(seg(drone(ST['shut'] - HIT['cold'], (174.6, 185., 261.6, 277.2), 3800, .3), .02, .02), HIT['cold'], .16, rev=HALL); rise(HIT['cold'], HIT['slam'] - .05, (55., 58.3, 82.4), 1500, .20, 1.2, True, 4)
mu.add(stab((82.4, 87.3, 164.8, 174.6), 1.1, 4200), HIT['slam'], .38, rev=HALL); groove(HIT['slam'], ST['blow'] - .02, 1.1, 41.2, half=True); rise(ST['blow'], HIT['blow'] - .05, (61.7, 65.4, 92.5, 130.8), 2400, .28, 1.3, True, 6)
mu.add(stab((87.3, 174.6, 207.7, 261.6, 349.2), 1.1, 6000), HIT['blow'], .40, rev=HALL); groove(HIT['blow'], ST['nerve'] - .02, 1.3, 43.7); arps(HIT['blow'], ST['nerve'] - .1, .12, 1.06)
groove(ST['nerve'], HIT['zap'] - .06, .8, 49., half=True); rise(ST['nerve'], HIT['zap'] - .04, (73.4, 77.8, 110.), 1900, .22, 1.2, False); mu.add(stab((98., 196., 233.1, 293.7), 1., 6000), HIT['zap'], .38, rev=HALL); groove(HIT['zap'], ST['race'] - .02, 1.2, 49.)
groove(ST['race'], HIT['arr'] - .04, 1.25, 49.); arps(ST['race'], HIT['arr'] - .06, .15, 1.5)
mu.add(stab((110., 220., 277.2, 329.6), .9, 6000), HIT['arr'], .34, rev=HALL); groove(HIT['arr'], HIT['wrong'] - .05, 1.0, 55.); mu.add(stab((103.8, 110., 207.7, 220.), .9, 2600), HIT['wrong'], .40, rev=HALL); groove(HIT['wrong'], ST['head'] - .02, .95, 51.9, half=True)
groove(ST['head'], ST['wait'] - .04, 1.1, 36.7, half=True); rise(ST['head'], ST['wait'] - .02, (55., 58.3, 82.4), 1700, .24, 1.2, True, 6)
mu.add(seg(drone(max(.2, HUSH - ST['wait']), (36.7, 38.9, 55.), 700), .02, .08), ST['wait'], .24)
# the freeze
h = HIT['frz']; groove(h, ST['fine'] - .02, 1.4, 41.2); mu.add(stab((82.4, 164.8, 246.9, 329.6, 493.9), 1.3, 6500), h, .46, rev=HALL); mu.add(seg(drone(max(.3, ST['fine'] - h), (82.4, 87.3, 164.8, 329.6, 349.2), 3200, .3), .01, .05), h, .24, rev=HALL)
# relief
rise(ST['fine'], HIT['crack'] - .03, (61.7, 65.4, 92.5), 1700, .20, 1.1, False); h = HIT['crack']; mu.add(stab((98., 196., 246.9, 293.7, 392.), 1.2, 6000), h, .36, rev=HALL); groove(h, ST['tongue'] - .06, 1.0, 49.); mu.add(seg(drone(max(.3, ST['tongue'] - h), (98., 123.5, 146.8, 196.), 2000, .15), .02, .2), h, .16)
for k, t0 in enumerate(np.arange(h, ST['tongue'] - .2, B * .75)): mu.add(stab(Gm if k % 4 < 3 else tuple(f * 1.122 for f in Gm)), t0, .15, (-1) ** k * .5, HALL)
groove(ST['tongue'], HIT['up'] - .06, .95, 43.7, half=True); rise(ST['tongue'], HIT['up'] - .04, (55., 65.4, 82.4), 1500, .24, 1.2, True, 4); mu.add(stab((87.3, 174.6, 220., 261.6), 1., 5000), HIT['up'], .36, rev=HALL); groove(HIT['up'], ST['melt'] - .05, 1.1, 43.7)
d = LEN['melt']; mu.add(seg(drone(d, (82.4, 123.5, 164.8, 246.9, 329.6), 2200, .2), .06, .2), ST['melt'], .28, rev=HALL, mix=.4); arps(ST['melt'] + .1, ST['cups'] - .2, .045, 2.); groove(ST['melt'], ST['cups'] - .1, .55, half=True)
groove(ST['cups'], HIT['gulp'] - .05, 1.15, 49.); rise(ST['cups'] + .05, HIT['gulp'] - .04, (61.7, 65.4, 92.5), 1700, .20, 1.2, False); mu.add(stab((98., 196., 246.9, 293.7), .9, 5000), HIT['gulp'], .34, rev=HALL); groove(HIT['gulp'], ST['sip'] - .08, 1.1, 49.); arps(HIT['gulp'], ST['sip'] - .1, .08, 1.19)
groove(ST['sip'], ST['next'] - .08, .75, 49.)
for k, t0 in enumerate(np.arange(ST['sip'], ST['next'] - .1, B * .75)): mu.add(stab(Gm if k % 4 < 3 else tuple(f * 1.122 for f in Gm)), t0, .17, (-1) ** k * .5, HALL)
h = HIT['pop']; groove(ST['next'], h - .30, 1.0); mu.add(seg(drone(LEN['next'], (41.2, 61.7, 82.4), 800), .05, .15), ST['next'], .14)
for k, t0 in enumerate(np.arange(ST['next'], h - .35, B)): mu.add(stab(Em(1 if k % 4 else 1.189)), t0, .17, (-1) ** k * .4, HALL)
mu.add(stab((82.4, 164.8, 246.9), .6, 5000), h, .30, rev=HALL)
# hard silence just before the freeze: everything but one heartbeat and one crackle stops
a, b = int(HUSH * SR), int((HIT['frz'] - .005) * SR)
for tr, g in ((fx, .34), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.035 * SR)))[:, None]; tr.b[a:b] = w * e_
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
