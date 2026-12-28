"""Soundtrack for "Inside a cavity": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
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
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snd8_lib; G = snd8_lib.make(SR, rng, bp, nz, norm, T); globals().update({k: G[k] for k in ('small', 'gurgle', 'muzak', 'note', 'drill', 'sizzle', 'jack', 'kaching', 'snore_', 'scrub', 'ezap', 'pluck', 'disco', 'pip')})
E_ = lambda n: ST[n] + LEN[n]; w0 = lambda k, d: EV.get(k, d); H_ = HIT
def rumble(d): return norm(bp(nz(d), 30, 160) + .3 * bp(nz(d), 160, 600))
def boing(d=.7, f=170): t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4))) / SR) * np.exp(-t * 5))
def rubber(d, a, b): t = T(d); return norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [a, b]) * (1 + .08 * np.sin(2 * np.pi * 21 * t))) / SR)), 200, 3200)) * np.sin(np.pi * t / d) ** .5
def step(): return norm(sweep(.07, rng.uniform(500, 800), rng.uniform(900, 1300), 1., (1, 2)) * np.exp(-T(.07) * 40))
def bubbles(a, b, n, g0=.06, g1=.2):
    for t0 in rng.uniform(a, max(a + .01, b), n): fx.add(bubble(), t0, rng.uniform(g0, g1), rng.uniform(-.8, .8), WET)
def clicks(a, b, n, lo=900, hi=5200, g0=.05, g1=.2, rev=ROOM):
    for t0 in rng.uniform(a, max(a + .01, b), n): d = .04; fx.add(norm(bp(rng.normal(size=int(d * SR)), lo, hi) * np.exp(-T(d)[:int(d * SR)] * 110)), t0, rng.uniform(g0, g1), rng.uniform(-.9, .9), rev)
def cutw(n, g=.30, d=.35, f1=6000): fx.add(whoosh(d, 300, f1, .85), ST[n] - d * .92, g, rng.uniform(-.3, .3))

# ================= 1 open: the germ lands, bang, SOLD! ka-ching, confetti
fx.add(whoosh(.45, 5000, 300, .5), 0, .34, 0, HALL); fx.add(boom(1., 95, 34), .02, .6); fx.add(squelch(.3), .10, .4, 0, WET); fx.add(boing(.5, 210), .12, .22, 0, ROOM); fx.add(ding(1568, .6), w0('cong', 1.3) - .02, .14, .3, HALL)
h = H_['sold']; hit(h, 1.); fx.add(thump(150, 48, .24, 6, .6), h, .9, 0, ROOM); fx.add(kaching(), h + .10, .42, .1, HALL, .25); fx.add(norm(riser(.4, 200, 1100)), h - .40, .16)
for j in range(16): fx.add(whoosh(.09, 1500, 7000, .9), h + .1 + .06 * j, .05, rng.uniform(-.9, .9), ROOM)
# ================= 2 big, white: slide down the tooth
cutw('big'); q = ST['big']; s_ = H_['slide']; d = s_ - q; fx.add(rubber(max(.2, d), 900, 330), q, .13, 0, ROOM); fx.add(wind(max(.2, d), 700, 3400, .45), q, .28); fx.add(thump(120, 50, .2, 5, .5), w0('big', q + .1), .7, 0, ROOM); fx.add(boing(.6), s_, .32, 0, ROOM); fx.add(squelch(.3), s_, .55, 0, WET)
for k, f_ in enumerate((2093, 2637, 3136, 4186, 5274)): fx.add(ding(f_, .8), w0('white', q + .7) + .055 * k, .12, (-1) ** k * .5, HALL)
# ================= 3 grandma!
q = ST['grin']; cutw('grin', .36); fx.add(whoosh(.55, 5200, 260, .4), q, .40, 0, HALL); fx.add(boom(1., 90, 34), w0('gma', q + .3), .7); fx.add(shing(2600, .6), w0('gma', q + .3) + .12, .12, .3, HALL)
# ================= 4 candy: CRUNCH
cutw('candy'); h = H_['bite']; fx.add(whoosh(.45, 400, 4200, .85), h - .46, .30, .4); hit(h, 1.05); fx.add(crack(.5, 9000), h, .85, 0, ROOM); fx.add(crack(.3, 6000), h + .05, .45, -.3, ROOM); fx.add(chomp(), h, .9, 0, ROOM); clicks(h + .02, E_('candy') + .05, 46, 1800, 9000, .06, .26)
for t0 in np.arange(h + .22, E_('candy') - .05, .17): fx.add(chomp(), t0, .42, rng.uniform(-.2, .2), ROOM); fx.add(crack(.14, 7000), t0 + .02, .22, 0, ROOM)
# ================= 5 the crew eats
cutw('eat'); h = H_['eat']; fx.add(boom(.8, 90, 36), h, .6); clicks(ST['eat'], E_('eat'), 40, 1800, 9000, .04, .16)
for k, t0 in enumerate(np.arange(h, E_('eat') - .06, .118)): fx.add(chomp(), t0, .46, (-1) ** k * .5, ROOM); fx.add(wet(.05, 500, 1500), t0 + .05, .14, (-1) ** k * -.4, ROOM); k % 3 == 0 and fx.add(crack(.12, 8000), t0, .22, rng.uniform(-.7, .7), ROOM)
# ================= 6 the toilet: strain... plop. acid
q = ST['poop']; cutw('poop', .24); h = H_['plop']; fx.add(gurgle(.7), q + .15, .30, 0, WET); fx.add(creak(max(.25, h - q - .5), 60, 200), q + .4, .20, 0, ROOM); fx.add(rubber(.40, 180, 520), h - .46, .14, 0, ROOM); t = T(.3); plop = norm(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .07, .3], [210, 640, 1150])) / SR) * np.exp(-t * 17)); fx.add(plop, h, .85, 0, HALL, .35); fx.add(wet(.22, 300, 1400), h + .02, .40, 0, HALL); fx.add(bubble(), h + .28, .35, .2, HALL)
fx.add(sizzle(1.), w0('acid', h + .6), .20, 0, ROOM); fx.add(boom(.8, 100, 34), w0('acid', h + .6), .55); fx.add(rubber(.10, 900, 1300), w0('excuse', h + 1.4) - .05, .05, .3, ROOM)
# ================= 7 acid eats the tooth
q = ST['melt']; cutw('melt'); h = H_['melt']; bubbles(q, E_('melt'), 60, .08, .24); hit(h, .8); fx.add(sizzle(E_('melt') - h + .1), h, .34, 0, ROOM); fx.add(creak(.8, 40, 130), h + .15, .34, -.2, WET); fx.add(rumble(E_('melt') - h), h, .35); fx.add(wind(.6, 300, 3800, .5), E_('melt') - .45, .20)
# ================= 8 she feels nothing: munch munch, bird song
q = ST['feel']; cutw('feel', .22)
for t0 in np.arange(q + .08, E_('feel') - .1, .42): fx.add(chomp(), t0, .24, 0, ROOM); fx.add(crack(.1, 6000), t0 + .02, .10, 0, ROOM)
fx.add(ding(2093, .8), w0('nothing', q + 1.4) + .30, .10, .3, HALL)
# ================= 9 dig
q = ST['dig']; cutw('dig', .34); fx.add(jack(LEN['dig']), q, .85, 0, ROOM); fx.add(rumble(LEN['dig']), q, .4); clicks(q, E_('dig'), 40, 700, 6000, .08, .30)
# ================= 10 the house
q = ST['house']; cutw('house', .34)
for k, h in enumerate(('bed', 'pool', 'disco')): t0 = H_[h] + .02; fx.add(boom(.7, 100, 36), t0, .55); k and fx.add(whoosh(.26, 400, 7000, .9), t0 - .22, .34, (-1) ** k * .4)
for t0 in np.arange(H_['bed'] + .12, H_['pool'] - .1, .39): fx.add(boing(.35, 240), t0, .26, -.2, ROOM)
h = H_['splash']; fx.add(whoosh(.35, 3000, 500, .4), h - .38, .18, .3); fx.add(splat(), h, .60, .1, WET); fx.add(air(.8, 500, 7000, lambda u: np.exp(-u * 5)), h, .34, .1, HALL); bubbles(h, h + 1., 26, .08, .22)
fx.add(whoosh(.4, 5200, 300, .5), H_['wide'] - .06, .38, 0, HALL); d_ = H_['down']; fx.add(whoosh(.7, 2600, 200, .5), d_ - .05, .45, 0, HALL); fx.add(sub_drop(1.2), d_, .5); fx.add(norm(sweep(.8, 900, 130, .7, (1, 2, 3))), d_, .12, 0, HALL)
# ================= 11 nerve
q = ST['nerve']; h = H_['see']
for k, t0 in enumerate(np.arange(q + .10, h - .02, .16)): fx.add(step(), t0, .16, (-1) ** k * .4, ROOM)
fx.add(boom(1.6, 70, 30), h, .8, 0, HALL); fx.add(shing(1400, 1.2), h, .16, .2, HALL)
hum_ = lambda d: (lambda t: norm(np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 110 * t) + .18 * bp(np.sign(np.sin(2 * np.pi * 55 * t)), 400, 2600) * (.6 + .4 * np.sin(2 * np.pi * 1.03 * t))))(T(d)); fx.add(hum_(E_('nerve') - h), h, .13)
# ================= 12 quiet (rewritten at the end) 13 ZAP
h = H_['boop']; hit(h, 1.3); fx.add(ezap(E_('boop') - h + .25), h, .95, 0, ROOM); fx.add(ezap(.4), h + .02, .5, .6, ROOM); fx.add(boom(1.6, 120, 28), h, 1.); fx.add(metal(.6), h, .22, 0, HALL); fx.add(crack(.5, 12000), h, .6, -.3, HALL)
# ================= 14 the scream
q = ST['scream']; h = H_['scr']; hit(h, 1.05); fx.add(sub_drop(1.3), h, .6); fx.add(crack(.35, 9000), h + .10, .3, .3, ROOM); fx.add(ezap(.9), h, .20, -.3, HALL); d = max(.4, E_('scream') - h); t = T(d); fx.add(norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(2350 + 180 * np.sin(2 * np.pi * 6.5 * t)) / SR)), 1500, 9000)) * np.exp(-t * .8), h, .035, 0, HALL)
# ================= 15 the landlord
q = ST['lord']; h = H_['rise']; fx.add(ding(1046, .7), q + .10, .10, .3, HALL); fx.add(rumble(LEN['lord']), q, .16); fx.add(wind(max(.2, h - q), 200, 1500, .5), q, .18)
for t0 in np.arange(h - .55, h - .05, .24): fx.add(boom(.5, 70, 30), t0, .55)
hit(h + .10, 1.); fx.add(metal(1.), h + .1, .20, 0, HALL); fx.add(shing(2100, .9), h + .30, .18, .5, HALL); s_ = H_['say']; fx.add(drill(.55, (), 1400, 3300), max(h + .35, s_ - .62), .11, .5, ROOM); fx.add(drill(.40, (), 1500, 3400), E_('lord') - .42, .16, .5, ROOM)
# ================= 16 the drill
q = ST['drill']; h = H_['touch']; cutw('drill', .36); d = LEN['drill']; fx.add(drill(d, ((h - q, 1.),)), q, .36, 0, ROOM); hit(h, 1.2); fx.add(metal(1.), h, .26, 0, HALL); fx.add(rumble(d), q, .55); fx.add(air(d, 1500, 9000, lambda u: np.minimum(1, u / .1) * .8), h, .22, .2, ROOM); clicks(h, E_('drill'), 90, 700, 6000, .08, .34)
for k, t0 in enumerate(np.arange(q + .04, E_('drill') - .05, .109)): fx.add(wet(.05, 300, 1200), t0, .18, (-1) ** k * .5, ROOM)
# ================= 17 drilled, filled, sealed
q = ST['d1']; h = H_['b1']; cutw('d1', .3); fx.add(drill(LEN['d1'], ((h - q, 1.2),)), q, .22, .2, ROOM); hit(h, .6); clicks(h, E_('d1'), 40, 700, 6000, .08, .3); fx.add(jack(.3, 40), h, .25, 0, ROOM)
q = ST['d2']; h = H_['b2']; hit(h, .6); fx.add(wet(.45, 160, 700), h, .8, 0, ROOM); fx.add(rubber(.40, 160, 420), h, .16, 0, ROOM); fx.add(squelch(.3), h + .25, .4, 0, ROOM)
q = ST['d3']; h = H_['b3']; hit(h, .6); t = T(.5); fx.add(norm(sweep(.5, 300, 1500, .6, (1, 2, 3))) * np.sin(np.pi * t[:len(t)] / .5) ** .5, h, .16, 0, HALL)
for k, f_ in enumerate((2093, 2637, 3136, 4186)): fx.add(ding(f_, .9), h + .52 + .05 * k, .20, (-1) ** k * .4, HALL)
# ================= 18 evicted: rain and thunder
q = ST['evict']; d = LEN['evict']; cutw('evict', .2); fx.add(seg(norm(bp(nz(d + .1), 900, 9000) + .5 * bp(nz(d + .1), 200, 900)), .06, .10), q, .17, 0, HALL); fx.add(boom(1.8, 60, 26) + 0, q + .05, .7, .2, HALL); clicks(q, E_('evict'), 50, 1500, 7000, .03, .10, HALL)
# ================= 19 the city
q = ST['city']; cutw('city', .40, .5); d = LEN['city']; fx.add(wind(d, 400, 1800, .5), q, .20); b_ = w0('n2', q + 1.); fx.add(boom(1., 95, 34), b_, .8); fx.add(taiko(1, True), b_, .5, 0, HALL); p_ = w0('pick', E_('city') - .8); hit(p_, .7); fx.add(kaching(), p_ + .10, .22, .2, HALL, .25)
for k, t0 in enumerate(np.arange(q + .25, E_('city') - .2, .31)): fx.add(ding((1568, 1976, 2349, 2637)[k % 4], .3), t0, .035, (-1) ** k * .7, HALL); fx.add(whoosh(.2, 400, 3000, .5), t0, .10, (-1) ** k * .9, ROOM)
# ================= 20 the toothbrush
q = ST['brush']; h = H_['wave']; cutw('brush', .36); d = LEN['brush']; fx.add(scrub(d), q, .50, 0, ROOM); fx.add(rumble(d), q, .5); hit(h, 1.05); fx.add(air(E_('brush') - h + .1, 300, 7000, lambda u: np.minimum(1, u / .12)), h - .04, .50, 0, HALL); bubbles(h, E_('brush'), 60, .10, .30); fx.add(splat(), h + .05, .5, 0, WET)
for k, t0 in enumerate(np.arange(q + .04, h, .109)): fx.add(wet(.05, 300, 1200), t0, .16, (-1) ** k * .5, ROOM)
# ================= 21 the gold tooth
q = ST['gold']; cutw('gold', .3); h = H_['ting']; t = T(1.6); fx.add(norm(sum(np.sin(2 * np.pi * 3520 * r_ * t) * np.exp(-t * (3 + 2 * k)) / (1 + k) for k, r_ in enumerate((1, 1.5, 2.76)))), h, .34, .2, HALL, .4); clicks(q + .1, q + .5, 8, 2000, 8000, .04, .12)
# ================= 22 snore, subscribe, dive in
q = ST['snore']; k = 0; t0 = q + .06
while t0 < H_['dive'] - .5: fx.add(snore_(.72, .55), t0, .30 if k else .42, 0, ROOM); t0 += 1.6; k += 1
fx.add(boing(.4, 330), w0('snore', q + 1.6), .12, .3, ROOM)
if 'sub' in EV: s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); clk = norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)); fx.add(clk, s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
h = H_['dive']; d = max(.5, DUR - h); fx.add(snore_(d, .1), h - .05, .75, 0, HALL); fx.add(wind(d, 200, 4200, .5), h, .45, 0, HALL); fx.add(norm(riser(d, 80, 900)), h, .16)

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


# music: cheerful house-hunting tune, a real little disco inside the tooth, tiptoe strings for the nerve, horror brass for the dentist, sad tuba in the rain
def pizz(m, d=.22): return pluck(m, d, .5)
def tuba(m, d=.26): f = 440 * 2 ** ((m - 69) / 12); t = T(d); return norm(bp(np.tanh(2.2 * (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .3 * np.sin(6 * np.pi * f * t))), 40, 900)) * np.minimum(1, t / .012) * np.exp(-t * 5) * np.minimum(1, (d - t) / .03)
def sneak(a, b, g=.5, bt=.30, root=45):
    """tiptoe tune: tuba and plucked strings"""
    P = (0, 7, 3, 7, 0, 7, 6, 5); Q = ((12, 15, 19), (12, 15, 19), (11, 14, 20), (12, 15, 19))
    for k, t0 in enumerate(np.arange(a, b - .06, bt)):
        mu.add(tuba(root + P[k % 8]), t0, .62 * g, 0, ROOM)
        for m in Q[(k // 2) % 4]: mu.add(pizz(root + 12 + m), t0 + bt / 2, .26 * g, .3, ROOM)
        if k % 4 == 3:
            for j, m in enumerate((24, 27, 30)): mu.add(pizz(root + 12 + m, .14), t0 + bt * (.5 + j / 6), .22 * g, -.4, ROOM)
clock = 0.
def tune(a, b, g, bpm=138., thin=0., clk=None):
    """the house-hunting tune; goes on every time it returns"""
    global clock
    d = b - a; x = muzak(d, clock if clk is None else clk, bpm); clock += d; f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; x = np.stack([bp(x[:, c], 90 + 260 * thin, 7500 - 3200 * thin) for c in (0, 1)], 1); mu.add(x, a, g * .72, 0, ROOM, .10)
def disc(a, b, g, lo=30, hi=12000, bend=None):
    x = disco(b - a, 126.); x = np.stack([bp(x[:, c], lo, hi) for c in (0, 1)], 1)
    if bend is not None: n = len(x); p = np.cumsum(np.interp(np.arange(n) / n, [0, 1], bend)); p = np.clip(p, 0, n - 2); x = np.stack([np.interp(p, np.arange(n), x[:, c]) for c in (0, 1)], 1)
    f = int(.008 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; mu.add(x, a, g, 0, ROOM, .06)
def horror(t0, d, g=.5): mu.add(stab((41.2, 43.7, 82.4, 87.3, 164.8, 174.6), 1.4, 4600), t0, g, rev=HALL, mix=.45); mu.add(seg(drone(max(.3, d), (41.2, 58.3, 82.4), 1000), .02, .06), t0, g * .5, rev=HALL)
# 1-3 house hunting
sd = H_['sold']; tune(.03, sd - .03, .62); mu.add(stab((65.4, 130.8, 164.8, 196., 261.6, 329.6), .8, 5000), sd, .46, rev=HALL); tune(sd + .10, w0('gma', ST['grin'] + .3) - .02, .72)
for t0 in np.arange(ST['big'], w0('gma', ST['grin'] + .3) - .1, 60 / 138): mu.add(kick(), t0, .26); mu.add(hat(), t0 + 30 / 138, .08, .2)
g_ = w0('gma', ST['grin'] + .3); mu.add(stab((38.9, 77.8, 116.5, 155.6), 1., 3400), g_, .46, rev=HALL, mix=.4)
# 4-5 candy and lunch
q = ST['candy']; h = H_['bite']; rise(q, h - .03, (55., 82.4, 110.), 1600, .24, 1.3, True, 3); groove(h, E_('candy') - .02, 1.1, 43.7); groove(ST['eat'], E_('eat') - .03, 1.15, 43.7)
# 6 toilet: polite waiting room music
q = ST['poop']; h = H_['plop']; tune(q + .02, h - .10, .50, 118., .5); a_ = w0('acid', h + .6); mu.add(stab((43.7, 87.3, 130.8, 174.6), .8, 3600), a_, .42, rev=HALL); tune(w0('excuse', a_ + .8), E_('poop'), .46, 118., .5)
# 7 melt, 8 nothing
q = ST['melt']; h = H_['melt']; mu.add(seg(drone(LEN['melt'], (41.2, 61.7, 82.4), 900), .05, .05), q, .30, rev=HALL); mu.add(stab((41.2, 82.4, 98., 123.5), 1.2, 3600), h, .44, rev=HALL); groove(h + .02, E_('melt') - .04, .8, 41.2, True)
tune(ST['feel'], E_('feel'), .56, 118., .35)
# 9 dig, 10 the disco
groove(ST['dig'], E_('dig') - .02, 1.2, 43.7)
q = ST['house']; dn = H_['down']; disc(q, H_['disco'], .46, 30, 900); disc(H_['disco'], dn, .92); disc(dn, E_('house'), .60, 30, 420, (1., .45))
mu.add(seg(drone(E_('house') - dn, (36.7, 55., 73.4), 600), .2, .02), dn, .26, rev=HALL)
# 11 nerve
q = ST['nerve']; h = H_['see']; sneak(q + .02, h - .04, .8, .31, 45); mu.add(stab((36.7, 73.4, 110., 146.8, 174.6), 1.6, 4200), h, .50, rev=HALL, mix=.45); mu.add(seg(drone(E_('nerve') - h, (36.7, 73.4, 110.), 900), .02, .04), h, .22, rev=HALL)
# 14 scream: brass falls down the stairs
h = H_['scr']; horror(h, E_('scream') - h, .52)
for t0 in np.arange(h + .1, E_('scream') - .05, .12): mu.add(taiko(1), t0, .34, rng.uniform(-.5, .5), ROOM)
# 15 landlord
q = ST['lord']; h = H_['rise']; mu.add(seg(drone(LEN['lord'], (41.2, 43.7, 61.7), 700), .05, .05), q, .22, rev=HALL); horror(h + .10, H_['say'] - h - .1, .54); s_ = H_['say']
for k, t0 in enumerate(np.arange(s_, E_('lord') - .05, .25)): mu.add(tuba((29, 30)[k % 2], .24), t0, .40 + .05 * k, 0, ROOM); mu.add(kick(), t0, .30)
# 16 drill 17 fixed
groove(ST['drill'], E_('drill') - .02, 1.3, 41.2); mu.add(stab((41.2, 82.4, 123.5, 164.8), 1., 4200), H_['touch'], .46, rev=HALL)
for n_, r_ in (('d1', 98.), ('d2', 116.5), ('d3', 130.8)): h = H_['b' + n_[1]]; mu.add(stab((r_ / 2, r_, r_ * 1.5, r_ * 2), .7, 4200), h, .33, rev=HALL); mu.add(taiko(1, True), h, .34, 0, HALL)
mu.add(stab((65.4, 130.8, 164.8, 196., 261.6, 329.6), 1.1, 5200), H_['b3'] + .52, .36, rev=HALL)
# 18 rain: a sad tuba and a lonely piano
q = ST['evict']
for k, (m, l) in enumerate(((57, .55), (56, .55), (55, .55), (54, 1.1))): t0 = q + .06 + .50 * k; mu.add(tuba(m - 24, l + .2), t0, .55, 0, HALL); [mu.add(note(440 * 2 ** ((x_ - 69) / 12), .9, .004, 2.6, (1, .3, .1)), t0 + .02, .13, p_, HALL) for x_, p_ in ((m, -.2), (m + 3, .1), (m + 7, .3))]
# 19 city: the tune is back, faster 20 brush 21 gold
q = ST['city']; tune(q, E_('city'), .72, 150.); p_ = w0('pick', E_('city') - .8); mu.add(stab((65.4, 130.8, 164.8, 196., 261.6), .7, 5000), p_, .42, rev=HALL)
for k, t0 in enumerate(np.arange(q, E_('city') - .05, .4)): mu.add(kick(), t0, .34); mu.add(hat(), t0 + .2, .10, .2); k % 2 and mu.add(snare(), t0, .16, 0, ROOM)
groove(ST['brush'], E_('brush') - .02, 1.35, 41.2); horror(H_['wave'], E_('brush') - H_['wave'], .40)
q = ST['gold']; sneak(q + .02, H_['ting'] - .05, .8, .30, 48); mu.add(stab((65.4, 130.8, 196., 261.6, 329.6, 392.), 1., 5600), H_['ting'], .26, rev=HALL)
# 22 snore: a lullaby, broken by the dive
q = ST['snore']; LU = (76, 79, 84, 83, 79, 76, 77, 74, 72, 76, 79, 84, 86, 83, 79)
for k, t0 in enumerate(np.arange(q + .05, H_['dive'] - .1, .27)): mu.add(note(440 * 2 ** ((LU[k % 15] - 69) / 12), .8, .003, 4., (1, .1, .25)), t0, .17, (-1) ** k * .3, HALL); k % 4 == 0 and mu.add(note(440 * 2 ** (((48, 53, 55, 48)[(k // 4) % 4] - 69) / 12), 1.1, .01, 2.4, (1, .4, .15)), t0, .30, 0, ROOM)
rise(H_['dive'], DUR - .03, (49., 73.4, 98.), 1900, .30, 1.3, True, 4)

BOOPV = .34
# hard silence: nobody touch the nerve. Only the hum, a heartbeat, one stretched finger... boop
a, b = int(HUSH * SR), int((H_['boop'] - .004) * SR); w = mu.b[a:b]; mu.b[a:b] = w * np.exp(-np.arange(len(w)) / (.05 * SR))[:, None]
w = fx.b[a:b]; dry = Track(); L = H_['boop'] - HUSH; dry.add(hum_(max(.3, L)), HUSH, .045)
for k, t0 in enumerate(np.arange(HUSH + .35, H_['boop'] - .55, .78)): dry.add(heart(), t0, .34 + .05 * k)
dry.add(rubber(.5, 420, 900), H_['boop'] - .72, .035, .1, ROOM); bw = w0('boopw', H_['boop'] - .32); t = T(.22); f0 = np.interp(t, [0, .05, .14, .22], [250, 430, 410, 330]); ph = 2 * np.pi * np.cumsum(f0) / SR
# a soft toy-like "boop": all made here, no voice, so nobody can mishear it as a rude word
oo = sum(np.sin(k * ph) / k ** 1.6 * (1 / (1 + ((k * f0 - 330) / 160) ** 2) + .32 / (1 + ((k * f0 - 800) / 140) ** 2) + .03) for k in range(1, 9)); oo = norm(oo * np.clip(t / .012, 0, 1) * np.clip((.215 - t) / .05, 0, 1) ** .7)
dry.add(norm(np.sin(2 * np.pi * 150 * t) * np.exp(-t * 60)), bw, .16, .1, ROOM); dry.add(oo, bw + .008, BOOPV, .1, ROOM); u = T(.05); dry.add(norm(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, .05], [900, 300])) / SR) * np.exp(-u * 90)), bw + .225, .14, .1, ROOM)
fx.b[a:b] = w * np.exp(-np.arange(len(w)) / (.05 * SR))[:, None] + dry.b[a:b]
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
