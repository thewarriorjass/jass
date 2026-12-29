"""Soundtrack for "Inside the hottest pepper": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS, HUSH, LEN, A0, CUE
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
E_ = lambda n: ST[n] + LEN[n]; w0 = lambda k, d: EV.get(k, d); H_ = HIT


def rumble(d): return norm(bp(nz(d), 30, 160) + .3 * bp(nz(d), 160, 600))
def boing(d=.7, f=170): t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4))) / SR) * np.exp(-t * 5))
def rubber(d, a, b): t = T(d); return norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [a, b]) * (1 + .08 * np.sin(2 * np.pi * 21 * t))) / SR)), 200, 3200)) * np.sin(np.pi * t / d) ** .5
def sizzle(d, g=1.):
    """something hot on something wet: hiss and hundreds of tiny pops"""
    x = bp(nz(d), 3800, 13000) * .30 * np.interp(T(d), np.linspace(0, d, 40), rng.uniform(.5, 1, 40)); n = int(130 * d)
    for t0 in rng.uniform(0, max(.01, d - .02), n): i = int(t0 * SR); m = int(.006 * SR); k = min(m, len(x) - i); x[i:i + k] += rng.normal(0, 1, k) * np.exp(-np.arange(k) / (SR * rng.uniform(.0006, .002))) * rng.uniform(.3, 1.)
    return norm(bp(x, 900, 14000)) * g


def fire(d, lo=60, hi=5200):
    """roar with flutter plus crackles"""
    t = T(d); fl = np.interp(t, np.linspace(0, d, max(4, int(d * 17))), rng.uniform(.45, 1., max(4, int(d * 17)))); x = bp(nz(d), lo, 420) * 1.6 * fl + bp(nz(d), 420, hi) * .42 * fl ** 2 + .30 * bp(nz(d), 28, 90)
    for t0 in rng.uniform(0, max(.01, d - .05), int(22 * d)): c_ = crack(.05, 9000); i = int(t0 * SR); k = min(len(c_), len(x) - i); x[i:i + k] += c_[:k] * rng.uniform(.10, .55)
    return norm(x)


def ignite(d=1.1): t = T(d); return norm(bp(nz(d), 50, 900) * np.minimum(1, t / .09) * np.exp(-t * 2.6) + .5 * bp(nz(d), 900, 7000) * np.minimum(1, t / .05) * np.exp(-t * 5))
def siren(d, a=620, b=980, r=3.2): t = T(d); f = a + (b - a) * (.5 - .5 * np.cos(2 * np.pi * r * t)); ph = 2 * np.pi * np.cumsum(f) / SR; return norm(np.sin(ph) + .35 * np.sin(2 * ph) + .22 * np.sin(3 * ph))
def beep(f=1480, d=.09): t = T(d); return norm(np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2 * f * t) + .2 * np.sin(2 * np.pi * 3 * f * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .01)
def cutw(n, g=.30, d=.35, f1=6000): fx.add(whoosh(d, 300, f1, .85), ST[n] - d * .92, g, rng.uniform(-.3, .3))
def drops(a, b, n, g0=.06, g1=.18):
    for t0 in np.sort(rng.uniform(a, max(a + .01, b), n)): fx.add(wet(rng.uniform(.04, .12), rng.uniform(300, 900), rng.uniform(700, 2600)), t0, rng.uniform(g0, g1), rng.uniform(-.9, .9), WET)
def thunder(d=1.8): t = T(d); x = norm(bp(nz(d), 900, 11000) * np.exp(-t * 16)) * 1.2 + norm(bp(nz(d), 28, 260) * np.interp(t, np.linspace(0, d, 26), rng.uniform(.3, 1, 26)) * np.exp(-t * 1.5)); return norm(x)
def ding2(t0, g=.16):
    for k, f_ in enumerate((784, 988, 1175, 1568)): fx.add(ding(f_, .7), t0 + .07 * k, g, (-1) ** k * .3, HALL)
def hicsnd(): d = .20; t = T(d); f = np.interp(t, [0, .05, .11, .2], [300, 760, 900, 520]); ph = 2 * np.pi * np.cumsum(f) / SR; return norm((np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.minimum(1, t / .012) * np.exp(-np.maximum(t - .09, 0) * 60))


# ================= 1 open: a glowing drop, a giant face, the mouth opens
fx.add(boom(1.1, 92, 32), 0, .62); fx.add(sizzle(E_('open')), 0, .15, 0, ROOM); fx.add(whoosh(.4, 300, 6000, .8), 0, .30)
for h_, g_ in ((w0('hot1', 1.), .55), (w0('hot2', 1.4), .85)): fx.add(thump(170, 50, .24, 5, .6), h_, .70 * g_, 0, ROOM); fx.add(ignite(.7), h_, .42 * g_, .2, HALL); fx.add(shing(2500, .5), h_, .14 * g_, -.3, HALL)
g_ = H_['gape']; h = H_['chomp']; pump(.4, g_, .35, .6, .44, .34); fx.add(boom(1.6, 64, 26, 3.), g_, .85, rev=HALL); fx.add(squelch(.4), g_, .55, 0, WET); fx.add(air(h - g_ + .2, 120, 1800, lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .6), g_, .36, 0, HALL); fx.add(norm(riser(h - g_, 80, 1100)), g_, .24); pump(g_ + .1, h, .7, 1., .28, .15); fx.add(whoosh(.35, 300, 7000, .9), h - .25, .42); fx.add(boom(.8, 110, 38), h, .55)
# ================= 2 bite
q = ST['bite']; h = H_['crunch']; fx.add(boom(.9, 84, 30), q, .5); fx.add(seg(norm(bp(nz(h - q), 90, 800)), .04, .03), q, .20, 0, HALL); drops(q, h, 10); pump(q, h - .05, .8, 1., .26, .12); fx.add(norm(riser(max(.3, h - q), 90, 1400)), q, .26); fx.add(whoosh(.22, 500, 7000, .95), h - .22, .44)
hit(h, 1.2); [fx.add(chomp(), h + .03 * k, .85 - .2 * k, (-1) ** k * .2, ROOM) for k in range(3)]; fx.add(crack(.3, 9000), h, .75, 0, ROOM); fx.add(crack(.2, 6000), h + .05, .5, .3, ROOM); fx.add(splat(), h + .02, .7, rev=WET); drops(h, E_('bite'), 18, .1, .25); fx.add(sizzle(E_('bite') - h), h, .20); fx.add(whoosh(.5, 900, 300, .5), h + .12, .3)
# ================= 3 splat
q = ST['splat']; h = H_['land']; hit(h, 1.15); fx.add(splat(), h, .95, rev=WET); fx.add(squelch(.45), h, .7, 0, WET); drops(h, h + .8, 14, .06, .16); fx.add(sizzle(E_('splat') - h), h + .02, .17, 0, ROOM)
for k in range(3): fx.add(norm(sweep(.16, 240 + 60 * k, 170 + 50 * k, 1., (1, 2)) * np.exp(-T(.16) * 14)), h + .16 + .14 * k, .26 - .06 * k, 0, ROOM)
a = w0('alm', E_('splat') - .9)
for k in range(4): fx.add(beep(1180, .07), a + .02 + .17 * k, .13, (-1) ** k * .6, HALL)
fx.add(boom(.6, 90, 40), a, .4); cutw('key', .34)
# ================= 4 key: slides in... click
q = ST['key']; h = H_['key']; fx.add(seg(drone(h - q, (98, 146.8, 196.), 1100), .05, .03), q, .16, rev=HALL); fx.add(squelch(.3), h - .42, .4, 0, WET); fx.add(rubber(max(.3, h - q - .1), 60, 210), q + .06, .16, 0, ROOM); fx.add(norm(riser(h - q, 120, 1300)), q, .20); c = T(.08); clk = norm(bp(nz(.08), 1200, 9000) * np.exp(-c * 90) + 1.5 * np.sin(2 * np.pi * 190 * c) * np.exp(-c * 45)); fx.add(clk, h - .07, .7, 0, ROOM); fx.add(clk, h, 1., 0, ROOM); fx.add(metal(.9), h, .26, rev=HALL); hit(h, .75); fx.add(ding(1568, .5), h + .02, .18, .2, HALL)
# ================= 5 all alarms
q = ST['alarm']; h = H_['go']; d = E_('alarm') - h; hit(h, .85); fx.add(siren(d + LEN['nerve'] * .35, 620, 1000, 3.) * np.linspace(1, .25, int((d + LEN['nerve'] * .35) * SR)), h, .26, -.4, HALL); fx.add(siren(d, 830, 1240, 4.1), h, .15, .5, HALL)
for k, t0 in enumerate(np.arange(h, E_('alarm') - .05, .10)): fx.add(beep(1480 if k % 2 else 1180, .07), t0, .20, (-1) ** k * .8, ROOM)
fx.add(sizzle(d), h, .26); fx.add(whoosh(.5, 200, 7000, .9), ST['nerve'] - .42, .36)
# ================= 6 nerve: hot! hot! hot!
q = ST['nerve']; h = H_['zap']; fx.add(boom(1.2, 60, 28), q, .55); pump(q + .05, h, .7, 1., .30, .15); fx.add(norm(riser(h - q, 110, 1500)), q, .24); hit(h, 1.); fx.add(zap(.8), h, .5, 0, ROOM); fx.add(ignite(.9), h, .5, 0, HALL)
for j_, p0 in enumerate(H_['hots']): fx.add(boom(.7, 130, 40), p0, .75 + .14 * j_); fx.add(ignite(.7), p0, .48 + .14 * j_, (-1) ** j_ * .4, HALL); fx.add(zap(.3), p0, .24 + .06 * j_, (-1) ** j_ * -.5, ROOM); fx.add(taiko(1, True), p0, .55 + .1 * j_, rev=HALL); fx.add(norm(sweep(.4, 420 * 1.14 ** j_, 300 * 1.14 ** j_, 1., (1, 2, 3.02)) * np.exp(-T(.4) * 6)), p0, .13, 0, HALL)
fx.add(fire(E_('nerve') - H_['hots'][0]) * np.linspace(.3, 1, int((E_('nerve') - H_['hots'][0]) * SR)), H_['hots'][0], .30); cutw('race', .36, .45, 7000)
# ================= 7 race, brain, on fire
q = ST['race']; d = H_['arr'] - q; fx.add(wind(d, 350, 3600, .4), q, .36, rev=ROOM); fx.add(norm(sweep(d, 180, 1500, 1.2, (1, 2, 3))) * np.linspace(.2, 1, int(d * SR)), q, .16); fx.add(boom(.9, 120, 40), q, .5)
for k, t0 in enumerate(np.arange(q + .05, H_['arr'] - .1, .14)): fx.add(zap(.14), t0, .22, (-1) ** k * .7, ROOM); fx.add(whoosh(.16, 700, rng.uniform(4000, 9000), .5), t0, .20, (-1) ** k * -.8, ROOM); fx.add(ding(500 * 1.11 ** k, .10), t0, .07, 0, ROOM)
h = H_['arr']; hit(h, .9); fx.add(zap(.6), h, .36, 0, HALL); b = H_['burn']; fx.add(seg(drone(b - h, (82.4, 123.5, 164.8), 1200), .04, .05), h, .16, rev=HALL); [fx.add(ding(880 + 180 * (-1) ** k, .09), b - .50 + k * .08, .08, (-1) ** k * .4, ROOM) for k in range(5)]
fx.add(whoosh(.4, 120, 5000, .9), b - .34, .40); hit(b, 1.1); fx.add(ignite(1.3), b, 1., rev=HALL); d = E_('race') - b; fx.add(fire(d), b, .55, 0, ROOM); fx.add(siren(d, 520, 780, 2.4), b + .05, .12, .4, HALL); cutw('head')
# ================= 8 head: three, two, one: pressure cooker
q = ST['head']; d = HUSH - q; fx.add(boom(1.2, 60, 26, 3.), q, .6); fx.add(norm(riser(d, 90, 1700)), q, .34); t = T(d); f_ = np.interp(t, [0, d], [900, 2700]) * (1 + .012 * np.sin(2 * np.pi * 9 * t)); ket = norm(np.sin(2 * np.pi * np.cumsum(f_) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f_) / SR) + .5 * bp(nz(d), 2500, 9000)); fx.add(ket * np.linspace(0, 1, len(ket)) ** 1.6, q, .26, 0, HALL); fx.add(air(d, 600, 8000, lambda u: u ** 1.5), q, .26, 0, ROOM); fx.add(sizzle(d), q, .22); pump(q + .1, HUSH - .02, .7, 1., .30, .13)
for e_, g_ in (('n3', .6), ('n2', .75), ('n1', .95)): fx.add(taiko(1, True), w0(e_, q), g_ * .8, rev=HALL); fx.add(boom(.6, 90, 40), w0(e_, q), g_ * .6)
fx.add(thump(60, 38, .3, 5), HUSH + .10, .42)
# ================= 9 FIRE
h = H_['fire']; d = E_('fire') - h; hit(h, 1.5); fx.add(sub_drop(1.7), h, .85); fx.add(ignite(1.6), h, 1.2, rev=HALL, mix=.35); fx.add(crack(.6, 12000), h, .5, rev=HALL); fx.add(fire(d), h, .95, 0, ROOM); fx.add(fire(d, 200, 9000), h, .40, .5); fx.add(fire(d, 200, 9000), h, .40, -.5); fx.add(wind(d, 260, 2600, .4), h, .34, rev=HALL); fx.add(siren(d, 560, 900, 2.6) * np.exp(-T(d) * .8), h + .02, .12, 0, HALL)
for t0 in np.arange(h + .16, E_('fire') - .1, .19): fx.add(boom(.35, 92, 40), t0, .42 * np.exp(-(t0 - h) * .6)); fx.add(crack(.10, 9000), t0 + .05, .20, rng.uniform(-.8, .8), ROOM)
# ================= 10 calm: record scratch, a cricket, nothing burns
q = ST['calm']; t = T(.30); scr = norm(bp(nz(.30), 500, 5200) * (.35 + .65 * np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .12, .30], [38, 120, 14])) / SR))) * np.exp(-t * 5)); fx.add(scr, q - .03, .75, 0, ROOM); fx.add(thump(110, 50, .2, 4), q + .02, .5, 0, ROOM)
for t0 in np.arange(q + .42, E_('calm') - .3, .62):
    for j_ in range(3): fx.add(beep(4300, .028), t0 + j_ * .048, .045, .5, HALL, .5)
fx.add(air(.8, 300, 2400, lambda u: np.sin(np.pi * u)), q + .25, .13, 0, ROOM); fx.add(ding(1175, .6), w0('noth', q + .8), .13, 0, HALL); tr_ = w0('trick', q + 2.1); fx.add(boing(.6, 200), tr_, .34, 0, ROOM); fx.add(ding(1568, .7), tr_, .12, .2, HALL); cutw('sweat')
# ================= 11 sweat, tears, snot
q = ST['sweat']; fx.add(boom(.6, 90, 40), q, .35); a = w0('sweat', q + 1.); fx.add(thump(190, 70, .16, 5, .4), a, .7, 0, ROOM); drops(a - .1, a + .45, 26, .12, .30)
for k in range(5): fx.add(bubble(), a + .06 * k, .26, (-1) ** k * .5, WET)
b = w0('tears', H_['tears']); fx.add(thump(210, 80, .16, 5, .4), b, .75, 0, ROOM); fx.add(squirt(.45), b, .55, -.4, WET); fx.add(squirt(.45), b + .06, .5, .4, WET); c_ = w0('snot', H_['snot']); fx.add(thump(150, 44, .24, 5, .5), c_, .9, 0, ROOM); fx.add(squelch(.5), c_, .95, 0, WET); fx.add(slurp(.4), c_ + .05, .45, 0, WET); fx.add(norm(sweep(.5, 260, 90, 1., (1, 2, 3)) * np.exp(-T(.5) * 5)), c_, .26, 0, ROOM); fx.add(splat(), c_ + .28, .6, 0, WET); cutw('milk')
# ================= 12 not water: milk
q = ST['milk']; h = H_['slam']; a = w0('water', q + 1.); [fx.add(norm(sum(np.sign(np.sin(2 * np.pi * f_ * T(.2))) for f_ in (116.5, 123.5))) * np.minimum(1, (.2 - T(.2)) / .02), a + .12 + .24 * k, .15, 0, ROOM) for k in range(2)]; fx.add(whoosh(.3, 300, 7000, .95), h - .28, .46, .4); fx.add(norm(riser(max(.3, h - q), 120, 1200)), q, .16)
hit(h, 1.); fx.add(shing(2900, .8), h, .30, 0, HALL); fx.add(thump(320, 120, .14, 5, .4), h, .7, 0, ROOM); fx.add(splat(), h + .02, .9, rev=WET); fx.add(squirt(.6), h + .02, .4, -.3, WET); drops(h, E_('milk'), 22, .1, .26); ding2(h + .06, .15); cutw('wave')
# ================= 13 wave
q = ST['wave']; h = H_['wash']; d = LEN['wave']; fx.add(air(d + .1, 90, 2600, lambda u: np.minimum(1, u / .25) * np.minimum(1, (1 - u) / .15 + .05)), q, .36, 0, WET); fx.add(rumble(d), q, .38); fx.add(splat(), h - .10, .55, 0, WET); fx.add(sizzle(.5) * np.linspace(1, 0, int(.5 * SR)), h, .22, 0, ROOM); fx.add(norm(sweep(d - .1, 900, 260, .9, (1, 2))) * np.linspace(.6, .1, int((d - .1) * SR)), q + .05, .14, .3, HALL)
for t0 in np.sort(rng.uniform(q, E_('wave') - .1, 14)): fx.add(bubble(), t0, rng.uniform(.10, .28), rng.uniform(-.8, .8), WET)
cutw('champ')
# ================= 14 champion: crowd, then the thunderclap
q = ST['champ']; d = LEN['champ']
for k in range(130): t0 = q + rng.uniform(.03, d - .05); fx.add(norm(bp(nz(.03), 900, 5000) * np.exp(-T(.03) * 160)), t0, rng.uniform(.04, .13), rng.uniform(-1, 1), ROOM)
cr = sum(bp(nz(d), f_ * .85, f_ * 1.18) * np.interp(T(d), np.linspace(0, d, 12), rng.uniform(.4, 1, 12)) for f_ in (520, 760, 1150, 1700)); fx.add(seg(norm(cr), .1, .15), q, .24, 0, HALL); [fx.add(ding(f_, .5), q + .05 + .08 * k, .12, 0, HALL) for k, f_ in enumerate((523, 659, 784, 1047))]; ts = q + .22; fx.add(thump(170, 60, .16, 5, .5), ts, .7, 0, ROOM)
q = ST['thund']; h = H_['thun']; fx.add(boom(1.2, 56, 26, 3.), q, .55); fx.add(norm(riser(h - q, 60, 900)), q, .32); fx.add(wind(h - q, 200, 1200, .4), q, .26, rev=HALL); pump(q, h, .8, 1., .22, .12); hit(h, 1.45); fx.add(thunder(max(1.0, E_('thund') - h + .5)), h, 1.1, rev=HALL, mix=.35); fx.add(zap(.9), h, .55, 0, HALL); fx.add(zap(.4), h + .3, .3, -.5, ROOM); fx.add(sub_drop(1.2), h, .6)
cutw('next', .34)
# ================= 16 next: hiccup
q = ST['next']; h = H_['hic']; fx.add(boom(1.2, 80, 28), q, .55); d = H_['hic1'] - q; fx.add(air(d, 200, 1700, lambda u: .4 + .6 * np.sin(2 * np.pi * u * d * .55) ** 2), q, .20, 0, HALL); a = H_['hic1']; fx.add(slap(), a, .5, 0, ROOM) if 'slap' in globals() else None; fx.add(hicsnd(), a, .42, 0, HALL, .35); fx.add(thump(180, 60, .18, 5, .5), a, .6, 0, ROOM); fx.add(boing(.5, 240), a + .06, .22, .2, ROOM); drops(q, a, 8); fx.add(whoosh(.30, 300, 6500, .85), ST['sub'] - .26, .34)
if 'sub' in EV and EV['sub'] < h: s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); fx.add(norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)), s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
fx.add(air(.5, 300, 4200, lambda u: u ** 2), h - .5, .40, 0, HALL); hit(h, 1.25); fx.add(hicsnd(), h, .55, 0, HALL, .4); fx.add(splat(), h + .10, .5, 0, WET); fx.add(thump(260, 60, .3, 5, .5), h, .9, 0, ROOM); fx.add(boing(.8, 170), h + .05, .38, 0, HALL); fx.add(fire(.45), h + .03, .55, .2, ROOM); fx.add(norm(sweep(.10, 260, 60)) if 0 else thump(220, 70, .12, 4, .4), h, .5); drops(h, DUR - .15, 20, .1, .24)
fx.add(sizzle(LEN['loop']), ST['loop'], .15, 0, ROOM); fx.add(whoosh(.4, 300, 6500, .85), ST['loop'] - .30, .36)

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
def sting(t0, n, d=1., cut=5000, g=.36): mu.add(stab(n, d, cut), t0, g, rev=HALL)
# hook
g_ = H_['gape']; h = H_['chomp']; sting(0, (82.4, 164.8, 246.9, 329.6), .7, 5000, .30); groove(0, g_ - .04, 1.); arps(0, g_ - .06, .09); sting(w0('hot2', 1.4), (87.3, 174.6, 207.7, 261.6), .8, 5000, .28)
for t0, m_ in ((0., 1), (.45, 1.059)): sting(g_ + t0, (41.2 * m_, 61.7 * m_, 82.4 * m_, 123.5 * m_), 1.1, 1500, .44)
rise(g_ + .05, h - .02, (55., 58.3, 82.4), 1700, .24, 1.2, True, 4)
rise(ST['bite'], H_['crunch'] - .04, (61.7, 65.4, 92.5), 2100, .26, 1.2, True, 4); sting(H_['crunch'], (82.4, 87.3, 164.8, 174.6), 1.1, 5000, .40); groove(H_['crunch'], ST['splat'] - .02, 1.3, 49.)
sting(H_['land'], (98., 196., 233.1, 293.7), .9, 5000, .32); groove(H_['land'], ST['key'] - .02, 1.0, 43.7); a = w0('alm', ST['key'] - .9); arps(a, ST['key'] - .05, .10, 1.06)
rise(ST['key'], H_['key'] - .05, (73.4, 77.8, 110.), 1800, .20, 1.2, False); sting(H_['key'], (87.3, 174.6, 220., 261.6), .8, 5500, .34)
sting(H_['go'], (87.3, 174.6, 207.7, 261.6, 349.2), .9, 6000, .36); groove(H_['go'], ST['nerve'] - .02, 1.3, 43.7); arps(H_['go'], ST['nerve'] - .05, .13, 1.12)
groove(ST['nerve'], H_['zap'] - .05, .85, 49., half=True); rise(ST['nerve'], H_['zap'] - .04, (73.4, 77.8, 110.), 1900, .20, 1.2, False); sting(H_['zap'], (98., 196., 233.1, 293.7), .9, 6000, .34); groove(H_['zap'], ST['race'] - .02, 1.15, 49.)
for j_, p0 in enumerate(H_['hots']): sting(p0, tuple(x * 1.0595 ** j_ for x in (98., 196., 233.1, 293.7, 392.)), .5, 6500, .30 + .04 * j_)
groove(ST['race'], H_['arr'] - .04, 1.25, 49.); arps(ST['race'], H_['arr'] - .06, .15, 1.5); sting(H_['arr'], (110., 220., 277.2, 329.6), .9, 6000, .32); groove(H_['arr'], H_['burn'] - .30, .9, 55., half=True); rise(H_['arr'] + .2, H_['burn'] - .03, (55., 58.3, 82.4), 1700, .22, 1.2, True, 4); sting(H_['burn'], (82.4, 87.3, 164.8, 174.6, 329.6), 1.1, 6000, .42); groove(H_['burn'], ST['head'] - .02, 1.3, 41.2)
rise(ST['head'], HUSH - .01, (61.7, 65.4, 92.5, 130.8), 2600, .30, 1.3, True, 6)
# the fire
h = H_['fire']; groove(h, ST['calm'] - .02, 1.45, 41.2); sting(h, (82.4, 164.8, 246.9, 329.6, 493.9), 1.3, 6500, .46); mu.add(seg(drone(max(.3, ST['calm'] - h), (82.4, 87.3, 164.8, 329.6, 349.2), 3200, .3), .01, .02), h, .24, rev=HALL); arps(h + .1, ST['calm'] - .05, .12, 2.)
# calm: only a small plucked tune
pz = (392., 493.9, 587.3, 493.9)
q = ST['calm']
for k, t0 in enumerate(np.arange(q + .55, ST['sweat'] - .15, B)): mu.add(stab((pz[k % 4],), .16, 2600), t0, .15, (-1) ** k * .3, ROOM)
groove(ST['sweat'], ST['milk'] - .04, 1.05, 49.)
for k, e_ in enumerate(('sweat', 'tears', 'snot')): sting(w0(e_, ST['sweat'] + 1 + .5 * k), tuple(x * (1, 1.122, .944)[k] for x in (98., 196., 246.9, 293.7)), .5, 5000, .32)
groove(ST['milk'], w0('water', ST['milk'] + .9) - .02, .9, 49.); h = H_['slam']; sting(h, (98., 196., 246.9, 293.7, 392.), 1.1, 6000, .40); groove(h, ST['champ'] - .06, 1.1, 49.); arps(h, ST['champ'] - .1, .09, 1.19)
q = ST['champ']; fan = ((0, 261.6), (.14, 329.6), (.28, 392.), (.42, 523.3))
for dt, f_ in fan: mu.add(stab((f_, f_ * 1.5, f_ * 2), .22 if dt < .4 else .7, 4200), q + dt, .24, 0, HALL)
groove(q, ST['thund'] - .02, 1.05, 65.4); rise(ST['thund'], H_['thun'] - .04, (55., 58.3, 82.4), 1500, .28, 1.2, True, 4); sting(H_['thun'], (73.4, 77.8, 146.8, 155.6), 1.2, 4200, .46)
h = H_['hic']; groove(ST['next'], h - .30, 1.0); mu.add(seg(drone(LEN['next'] + LEN['sub'], (41.2, 61.7, 82.4), 800), .05, .15), ST['next'], .14); sting(H_['hic1'], (110., 220., 277.2, 329.6), .5, 5000, .28)
for k, t0 in enumerate(np.arange(ST['next'], h - .34, B)): mu.add(stab(Em(1 if k % 4 else 1.189)), t0, .17, (-1) ** k * .4, HALL)
sting(h, (82.4, 164.8, 246.9, 329.6), .8, 5500, .38); sting(ST['loop'], (82.4, 164.8, 246.9, 329.6), .45, 5000, .22)
# hard silence just before the fire: everything but one heartbeat stops
a, b = int(HUSH * SR), int((H_['fire'] - .005) * SR)
for tr, g in ((fx, .30), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.03 * SR)))[:, None]; tr.b[a:b] = w * e_
# and right after it: the record stops, the room is empty
a, b = int(ST['calm'] * SR), int((ST['calm'] + .5) * SR); w = mu.b[a:b]; mu.b[a:b] = w * np.exp(-np.arange(len(w)) / (.02 * SR))[:, None]
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
