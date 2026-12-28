"""Soundtrack for "Inside a fart": all effects and music are synthesised here -> aud/fx.wav, aud/mu.wav"""
import sys, os, re, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tl import ST, HIT, DUR, SHOTS, FPS, HUSH, LEN, A0, PUSH, HCUT, TOOTS, CUE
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
import snd7_lib; G = snd7_lib.make(SR, rng, bp, nz, norm, T); lips, pip, small, braap, flap, gurgle, muzak, note = [G[k] for k in ('lips', 'pip', 'small', 'braap', 'flap', 'gurgle', 'muzak', 'note')]
E_ = lambda n: ST[n] + LEN[n]; w0 = lambda k, d: EV.get(k, d)
LIFTS = ('lift', 'full', 'breath', 'hold', 'pip', 'boom', 'after', 'who', 'fact')
def rumble(d): return norm(bp(nz(d), 30, 160) + .3 * bp(nz(d), 160, 600))
def lift_ding(): t = T(1.6); return norm(np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 3.2) + .45 * np.sin(2 * np.pi * 2637 * t) * np.exp(-t * 5) + .25 * np.sin(2 * np.pi * 3951 * t) * np.exp(-t * 9))
def doors_(d=.7): t = T(d); return norm(bp(nz(d), 180, 2400) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6 + .5 * np.sin(2 * np.pi * 62 * t) * np.sin(np.pi * t / d))
def shoes(): return norm(sweep(.12, rng.uniform(1500, 2300), rng.uniform(2400, 3300), 1., (1, 2, 3)) * np.sin(np.pi * T(.12) / .12))
def boing(d=.7, f=170): t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4))) / SR) * np.exp(-t * 5))
def rubber(d, a, b): t = T(d); return norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [a, b]) * (1 + .08 * np.sin(2 * np.pi * 21 * t))) / SR)), 200, 3200)) * np.sin(np.pi * t / d) ** .5
def bubbles(a, b, n, g0=.06, g1=.2):
    for t0 in rng.uniform(a, max(a + .01, b), n): fx.add(bubble(), t0, rng.uniform(g0, g1), rng.uniform(-.8, .8), WET)

# ================= 1 open: out of the cloud, a proud bubble... one tiny toot
q = ST['open']; fx.add(whoosh(.5, 5000, 300, .5), 0, .30, 0, HALL); fx.add(boom(1., 95, 34), HIT['land'], .6); fx.add(squelch(.35), HIT['land'], .4, 0, WET); fx.add(rumble(LEN['open']), 0, .10); bubbles(.1, E_('open'), 22); fx.add(gurgle(.9), .9, .22, -.3, WET)
f_ = w0('fart', .8); fx.add(boom(.9, 110, 34), f_, .85); fx.add(taiko(1, True), f_, .6, rev=HALL); fx.add(small(.16), HIT['tiny'], .62, .1, ROOM); fx.add(wet(.10, 500, 1300), HIT['tiny'] + .14, .16, .2, ROOM)
fx.add(whoosh(.35, 300, 6000, .85), ST['lift'] - .32, .30)
# ================= 2 lift: DING, doors, four looks
q = ST['lift']; fx.add(lift_ding(), max(q + .02, HIT['opn'] - .22), .50, .1, HALL, .25); fx.add(doors_(.62), HIT['opn'], .40, 0, ROOM); fx.add(thump(110, 60, .12, 6), HIT['opn'] + .56, .5, 0, ROOM)
for j, p_ in enumerate(PUSH[:4]): fx.add(whoosh(.22, 400, 7000, .9), p_ - .18, .32, (-1) ** j * .5); fx.add(thump(150, 52, .20, 5, .5), p_, .75, 0, ROOM); fx.add(rubber(.09, 900 + 180 * j, 1300 + 200 * j), p_ + .05, .06, (-1) ** j * .3, ROOM)
fx.add(ding(2637, .5), PUSH[3] + .08, .12, .4, HALL); fx.add(whoosh(.4, 300, 5000, .85), ST['beans'] - .34, .32)
# ================= 3 beans: one spotlight, one bean, then an avalanche
q = ST['beans']; h = HIT['bland']; fx.add(whoosh(max(.12, h - q), 2400, 300, .8), q, .24); hit(h, .95); fx.add(thump(420, 180, .10, 9, .4), h, .5, 0, ROOM); fx.add(thump(300, 140, .09, 9, .4), h + .16, .28, .1, ROOM); av = HIT['aval']
for k in range(90): t0 = av + rng.uniform(-.05, max(.2, E_('beans') - av)); fx.add(thump(rng.uniform(220, 620), rng.uniform(110, 260), .07, 8, .5), t0, rng.uniform(.10, .36), rng.uniform(-.9, .9), ROOM)
fx.add(rumble(max(.3, E_('beans') - av + .1)), av, .40)
# ================= 4 bugs: munch munch ... BURP
q = ST['bugs']; h = HIT['burp']; fx.add(boom(.8, 90, 36), q, .5); fx.add(squelch(.3), q, .4, 0, WET)
for k, t0 in enumerate(np.arange(q + .12, h - .35, .155)): fx.add(chomp(), t0, .42, (-1) ** k * .45, ROOM); fx.add(wet(.05, 500, 1500), t0 + .06, .14, (-1) ** k * -.4, ROOM)
fx.add(norm(sweep(.42, 120, 330, .8, (1, 2, 3))) * np.linspace(.2, 1, int(.42 * SR)), h - .42, .20); fx.add(gurgle(.45), h - .45, .4, 0, WET)
bu = lips(.66, [(0, 92), (.12, 128), (.55, 104), (1, 62)], (13, 18), .28, .3, .10, (420, 900, 1900)); hit(h, .85); fx.add(bu, h, 1.05, 0, ROOM); fx.add(bu * .8, h + .012, .4, -.4, HALL); bubbles(h + .1, E_('bugs'), 34, .10, .26)
fx.add(whoosh(.35, 300, 5000, .85), ST['evil'] - .3, .3)
# ================= 5 ninety-nine nice ones and an evil one
q = ST['evil']; h = HIT['evil']; bubbles(q, h - .2, 26, .06, .16)
for k, t0 in enumerate(np.arange(q + .10, w0('n1', h - .7) - .1, .17)): fx.add(ding((784, 988, 1175, 1568, 1319, 1976)[k % 6], .35), t0, .05, (-1) ** k * .5, HALL)
fx.add(norm(riser(.55, 90, 900)), h - .56, .26); hit(h, 1.2); fx.add(metal(1.), h, .18, rev=HALL); d = E_('evil') - h; t = T(d); fx.add(norm(bp(np.tanh(3 * np.sin(2 * np.pi * 43.7 * t + 3 * np.sin(2 * np.pi * 5.3 * t))), 30, 900) + .4 * bp(nz(d), 100, 700)) * np.minimum(1, t / .03), h, .36, rev=HALL); fx.add(shing(1900, .9), h, .16, .3, HALL)
fx.add(whoosh(.35, 300, 5000, .85), ST['ride'] - .3, .3)
# ================= 6 ride: squeeze, whoosh, HALT, scan, pass
q = ST['ride']; h = HIT['go']; c_ = HIT['chk']; o_ = HIT['ok']; fx.add(gurgle(max(.3, h - q)), q, .55, 0, WET); fx.add(creak(max(.3, h - q), 50, 190), q, .30, 0, WET); fx.add(norm(riser(max(.3, h - q), 70, 1000)), q, .22); hit(h, .9); fx.add(squelch(.4), h, .8, 0, WET); fx.add(rubber(.18, 240, 900), h, .16, 0, ROOM)
d = c_ - h; fx.add(wind(d, 350, 3800, .42), h, .40, rev=ROOM); fx.add(norm(sweep(d, 150, 1100, 1.1, (1, 2, 3))) * np.linspace(.2, 1, int(d * SR)), h, .11)
for k, t0 in enumerate(np.arange(h + .12, c_ - .15, .17)): fx.add(whoosh(rng.uniform(.13, .22), 400, rng.uniform(3000, 8000), .5), t0, rng.uniform(.14, .26), (-1) ** k * rng.uniform(.4, .95), ROOM); fx.add(squelch(.16), t0 + .04, .20, (-1) ** k * -.5, WET)
hit(c_, .9); fx.add(rubber(.42, 1500, 420), c_ - .10, .20, 0, ROOM); fx.add(boing(.6), c_ + .05, .30, 0, ROOM)
for t0 in np.arange(c_ + .16, o_ - .45, .50): fx.add(norm(np.sign(np.sin(2 * np.pi * 880 * T(.10))) + .4 * np.sin(2 * np.pi * 1760 * T(.10))), t0, .05, -.2, ROOM); fx.add(norm(np.sign(np.sin(2 * np.pi * 660 * T(.10)))), t0 + .13, .05, .2, ROOM)
for t0 in np.arange(c_ + .1, o_ - .1, .7137): fx.add(norm(sweep(.6, 420, 980, 1., (1, 2))) * np.sin(np.pi * T(.6) / .6), t0, .05, 0, HALL)
for k, f_ in enumerate((1047, 1319, 1568, 2093)): fx.add(ding(f_, .8), o_ + .055 * k, .20, (-1) ** k * .3, HALL)
fx.add(thump(180, 70, .16, 6, .6), o_, .8, 0, ROOM); fx.add(whoosh(max(.3, E_('ride') - o_ - .2), 300, 6000, .9), o_ + .2, .36)
# ================= 7 full lift... CLENCH
q = ST['full']; h = HIT['cln']; fx.add(whoosh(.3, 300, 5000, .85), q - .24, .26)
for t0 in (q + .12, q + .34, q + .62, q + .88): t0 < h - .2 and fx.add(shoes(), t0, .10, rng.uniform(-.7, .7), ROOM)
fx.add(norm(riser(max(.3, h - q - .1), 80, 1200)), q + .1, .20); hit(h, 1.); fx.add(rubber(.30, 260, 1100), h - .02, .34, 0, ROOM); fx.add(creak(max(.3, E_('full') - h), 90, 330), h + .05, .30, .2, ROOM); fx.add(shing(2200, .5), h, .10, 0, HALL)
# ================= 8 the exit slams shut
q = ST['clench']; h = HIT['slam']; d = h - q; fx.add(wind(d, 400, 3600, .42), q, .40, rev=ROOM); fx.add(norm(sweep(d, 220, 900, 1.2, (1, 2, 3))) * np.linspace(.2, 1, int(d * SR)), q, .12); hit(h, 1.15); fx.add(metal(.9), h, .14, rev=HALL); fx.add(thump(95, 34, .5, 4, .6), h, .9); fx.add(squelch(.35), h, .6, 0, WET); fx.add(boing(.9, 150), h + .04, .50, 0, ROOM); fx.add(rubber(max(.2, E_('clench') - h - .15), 330, 420), h + .15, .12, .2, ROOM)
# ================= 9 sneaking into the blood (tiptoe)
q = ST['blood']; fx.add(whoosh(.35, 300, 4000, .8), q - .22, .30); fx.add(boom(.8, 80, 34), q, .5); fx.add(seg(norm(bp(nz(LEN['blood']), 120, 900)), .1, .1), q, .16, 0, WET); bubbles(q, E_('blood'), 18)
for t0 in np.arange(q + .1, E_('blood') - .1, .62): fx.add(heart(), t0, .55)
# ================= 10 green breath
q = ST['breath']; h = HIT['puf']; fx.add(rubber(max(.15, h - q - .05), 300, 460), q, .09, 0, ROOM); d = E_('breath') - h; fx.add(air(d, 500, 6500, lambda u: np.minimum(1, u / .06) * np.exp(-u * 2.2)), h, .40, -.2, ROOM); fx.add(lips(.34, [(0, 210), (1, 150)], (30, 38), .8, .5, .1, (700, 1500, 2600)), h, .32, -.1, ROOM); fx.add(wind(d, 1800, 500, .5), h, .18, -.4, ROOM)
# ================= 11 hold it... hold it...
q = ST['hold']; e = HUSH; cuts = [q] + HCUT
for j, p_ in enumerate(cuts): fx.add(whoosh(.18, 300, 5000, .9), p_ - .12, .22); hit(p_, .45 + .15 * j); fx.add(rubber(max(.2, (cuts + [e])[j + 1] - p_ - .04), 200 + 90 * j, 300 + 160 * j), p_ + .02, .10 + .04 * j, (-1) ** j * .3, ROOM); fx.add(creak(max(.2, (cuts + [e])[j + 1] - p_ - .04), 80 + 40 * j, 220 + 90 * j), p_, .22, 0, ROOM)
pump(q + .05, e - .05, .7, 1.05, .36, .13); fx.add(norm(riser(e - q, 90, 1900)), q, .40)
# ================= 12 nothing. really nothing. pip.
h = HIT['pip']; fx.add(pip(.15), h, .50, .05, ROOM); fx.add(ding(3136, .25), h + .9, .0)
s_ = T(max(.3, HIT['bst'] - HUSH)); fx.add(norm(np.sin(2 * np.pi * 120 * s_) + .4 * np.sin(2 * np.pi * 240 * s_)) * .5, HUSH + .02, .012)       # the hum of the lift
if E_('pip') - h > 1.3: fx.add(shoes(), h + .85, .05, -.4, ROOM); fx.add(shoes(), h + 1.15, .05, .4, ROOM)
# ================= 13 BRAAAAP
h = HIT['bst']; d = max(1.5, E_('boom') - h - .12); br = braap(d); fx.add(br, h, 1.0, 0, ROOM); fx.add(br, h + .018, .40, -.5, HALL, .4); fx.add(np.interp(np.arange(len(br)) * .985, np.arange(len(br)), br), h + .011, .36, .5, ROOM); hit(HIT['blast'], 1.1); fx.add(sub_drop(1.5), h, .7); fx.add(air(d, 140, 6000, lambda u: np.minimum(1, u / .03) * np.exp(-u * 1.6)), h + .05, .40, 0, HALL)
for t0 in np.arange(h + .15, h + d - .3, .11): fx.add(thump(110, 55, .08, 6, .6), t0, .34 * np.exp(-(t0 - h) * .8), rng.uniform(-.4, .4), ROOM)
for k in range(5): fx.add(metal(.35), HIT['blast'] + .12 + .2 * k, .06, rng.uniform(-.7, .7), ROOM)
# ================= 14 after: silence, the sign gives up
q = ST['after']; h = HIT['fall']; fx.add(ding(1318.5, .9), q + .10, .20, .3, HALL); fx.add(ding(1046.5, 1.2), q + .30, .20, .3, HALL); fx.add(air(.8, 400, 4000, lambda u: np.exp(-u * 4)), q, .08, 0, HALL); fx.add(creak(.35, 300, 520), h - .32, .20, .2, ROOM); fx.add(metal(.25), h, .10, .2, ROOM); c_ = w0('clonk', h + .95)
for k, (dt, g_) in enumerate(((0, 1.), (.13, .5), (.22, .28), (.28, .15))): fx.add(metal(.5), c_ + dt, .20 * g_, .1, ROOM); fx.add(thump(260, 120, .08, 8, .5), c_ + dt, .6 * g_, .1, ROOM)
if E_('after') - c_ > .8: t = T(.5); fx.add(lips(.12, [(0, 170), (1, 230)], (34, 40), .3, .7), c_ + .62, .16, -.3, ROOM)
# ================= 15 the loose balloon neck, flap by flap
q = ST['flap']; FH = float(CUE['FHZ']); fx.add(whoosh(.3, 300, 5000, .85), q - .24, .26); fx.add(squelch(.2), q, .3, 0, ROOM)
for j in range(int((LEN['flap'] - .25) * FH) + 1):
    t0 = q + .25 + (j + .15) / FH
    if t0 < E_('flap') - .05: tt = T(.2); fx.add(norm(np.sin(2 * np.pi * (105 - 170 * tt) * tt) * np.exp(-tt * 20) + .5 * bp(nz(.2), 300, 2600) * np.exp(-tt * 34)), t0, .95, (-1) ** j * .15, ROOM); fx.add(rubber(.10, 300, 180), t0 + .03, .08, 0, ROOM)
# ================= 16 who was it?
q = ST['who']; h = HIT['look']; fx.add(thump(80, 40, .3, 4), q + .02, .4, 0, ROOM)
for j, dt in enumerate((0, .26, .52)): fx.add(whoosh(.16, 500, 4200, .8), h + dt + .02, .28, (-.6, .5, -.3)[j], ROOM); fx.add(shoes(), h + dt + .16, .07, (-.5, .5, 0)[j], ROOM)
fx.add(whoosh(.25, 400, 6000, .9), HIT['oops'] - .42, .28); fx.add(small(.30), HIT['oops'] + .02, .70, .1, ROOM); fx.add(ding(2093, .7), HIT['oops'] + .10, .14, .3, HALL)
# ================= 17 everybody does it: toots in tune with the lift music
for j, (p_, f_) in enumerate(zip(TOOTS[:4], (130.8, 164.8, 196.0, 261.6))): fx.add(lips(.24, [(0, f_), (.2, f_), (1, f_)], (60, 70), .22, .6, .02, (300, 700, 1300)), p_, .60, (-.4, .4, -.3, .3)[j], ROOM)
p_ = TOOTS[4] + .47; b_ = lips(.58, [(0, 140), (.1, 104), (.6, 92), (1, 131)], (19, 26), .35, .35, .10); fx.add(b_, p_, .95, .15, ROOM); fx.add(boom(.7, 110, 36), p_, .6); fx.add(metal(.3), p_ + .05, .06, 0, ROOM)
h = HIT['dshut']; fx.add(lift_ding(), h - .15, .34, 0, HALL, .25); fx.add(doors_(.6), h, .36, 0, ROOM); fx.add(thump(110, 58, .12, 6), h + .55, .6, 0, ROOM)
# ================= 18 next trip
q = ST['next']; fx.add(whoosh(.35, 300, 5000, .85), q - .28, .3); c_ = w0('cav', q + 1.4); hit(c_, .8); d = max(.4, E_('next') - c_ - .6); t = T(d); fx.add(norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .25, d], [500, 3300, 3700]) * (1 + .01 * np.sin(2 * np.pi * 31 * t))) / SR)), 900, 9000)) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .2), c_ + .05, .035, .3, ROOM)
if 'sub' in EV: s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); clk = norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)); fx.add(clk, s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
fx.add(lips(.72, [(0, 118), (.3, 96), (.75, 120), (1, 178)], (20, 28), .35, .4), DUR - .82, .95, 0, ROOM); fx.add(whoosh(.7, 200, 3500, .9), DUR - .72, .30)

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


# two worlds: drums and brass inside the body, polite elevator music outside. The cut between them is half of the joke.
def pizz(m, d=.22): f = 440 * 2 ** ((m - 69) / 12); return note(f, d, .002, 16., (1, .5, .25, .12))
def tuba(m, d=.26): f = 440 * 2 ** ((m - 69) / 12); t = T(d); return norm(bp(np.tanh(2.2 * (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .3 * np.sin(6 * np.pi * f * t))), 40, 900)) * np.minimum(1, t / .012) * np.exp(-t * 5) * np.minimum(1, (d - t) / .03)
def sneak(a, b, g=.5, bt=.30, root=45):
    """tiptoe tune: tuba and plucked strings"""
    P = (0, 7, 3, 7, 0, 7, 6, 5); Q = ((12, 15, 19), (12, 15, 19), (11, 14, 20), (12, 15, 19))
    for k, t0 in enumerate(np.arange(a, b - .06, bt)):
        mu.add(tuba(root + P[k % 8]), t0, .62 * g, 0, ROOM)
        for m in Q[(k // 2) % 4]: mu.add(pizz(root + 12 + m), t0 + bt / 2, .26 * g, .3, ROOM)
        if k % 4 == 3:
            for j, m in enumerate((24, 27, 30)): mu.add(pizz(root + 12 + m, .14), t0 + bt * (.5 + j / 6), .22 * g, -.4, ROOM)
mz0 = {}; clock = 0.
def lift_music(a, b, g, bend=None, thin=0.):
    """the same tune goes on every time we are back in the lift"""
    global clock
    d = b - a; x = muzak(d, clock); clock += d; f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    if bend is not None: t = np.arange(len(x)) / SR; r_ = np.interp(t, [0, d], bend) * (1 + .012 * np.sin(2 * np.pi * 1.7 * t)); p = np.cumsum(r_); p = p / p[-1] * min(p[-1], len(x) - 2); x = np.stack([np.interp(p, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    x = np.stack([bp(x[:, c], 210 + 260 * thin, 5200 - 2200 * thin) for c in (0, 1)], 1); mu.add(x, a, g * .72, 0, ROOM, .10)
# 1 inside: one low chord for the reveal, then nothing under "sorry"
f_ = w0('fart', .8); rise(0.02, f_ - .02, (55., 82.4, 110.), 1400, .26, 1.1, True, 3); mu.add(stab((43.7, 87.3, 130.8, 174.6), 1.3, 3400), f_, .5, rev=HALL, mix=.4)
# 2 lift music
lift_music(ST['lift'], E_('lift'), .62)
for j, p_ in enumerate(PUSH[:4]): mu.add(stab((65.4, 98., 130.8 * 1.0595 ** j), .30, 2600), p_, .20, rev=ROOM)
# 3 beans: a film trailer for one bean
q = ST['beans']; h = HIT['bland']; mu.add(stab((36.7, 73.4, 110., 146.8), 1.4, 4200), h, .52, rev=HALL, mix=.45); mu.add(seg(drone(E_('beans') - q, (36.7, 73.4, 110.), 800), .05, .08), q, .22, rev=HALL); mu.add(taiko(1, True), h, .5, rev=HALL)
for j, t0 in enumerate((HIT['aval'], HIT['aval'] + .2, HIT['aval'] + .4, HIT['aval'] + .5, HIT['aval'] + .6)): t0 < E_('beans') - .05 and mu.add(taiko(1, True), t0, .34 + .05 * j, rev=HALL)
# 4 bugs: happy plucked munching, 5 sweet then evil
q = ST['bugs']; h = HIT['burp']; sneak(q + .02, h - .40, .75, .31, 48); groove(h + .02, E_('bugs') - .04, .9, 43.7)
q = ST['evil']; h = HIT['evil']; n1 = w0('n1', h - .8)
for k, t0 in enumerate(np.arange(q + .02, n1 - .05, .1425)): mu.add(note((523.3, 659.3, 784., 1046.5, 784., 659.3)[k % 6], .3, .003, 8., (1, .1, .22)), t0, .20, (-1) ** k * .4, HALL)
mu.add(stab((41.2, 43.7, 82.4, 87.3, 164.8, 174.6), 1.5, 4600), h, .55, rev=HALL, mix=.45); mu.add(seg(drone(E_('evil') - h, (41.2, 58.3, 82.4), 1000), .02, .06), h, .26, rev=HALL)
# 6 ride: full speed; the check: ticking; pass: tadaa
q = ST['ride']; h = HIT['go']; c_ = HIT['chk']; o_ = HIT['ok']; rise(q, h - .03, (55., 82.4), 1700, .22, 1.3, True, 3); groove(h, c_ - .06, 1.25, 41.2)
mu.add(stab((38.9, 77.8, 116.5, 155.6), .8, 3000), c_, .42, rev=HALL)
for k, t0 in enumerate(np.arange(c_ + .30, o_ - .10, .30)): mu.add(pizz(45 + (0, 1)[k % 2], .16), t0, .42, 0, ROOM); mu.add(hat(), t0 + .15, .10, .3)
mu.add(stab((65.4, 130.8, 164.8, 196., 261.6, 329.6), .8, 5000), o_, .40, rev=HALL); groove(o_ + .1, E_('ride') - .04, 1.1, 43.7)
# 7 full, 8 slam, 9 sneaking, 10 breath
q = ST['full']; h = HIT['cln']; lift_music(q, h - .03, .62); mu.add(stab((49., 98., 146.8, 155.6), .8, 3600), h, .46, rev=HALL); mu.add(seg(drone(max(.2, E_('full') - h - .05), (98., 103.8, 155.6), 1200), .02, .03), h, .15, rev=HALL)
q = ST['clench']; h = HIT['slam']; groove(q, h - .05, 1.2, 43.7); mu.add(stab((41.2, 82.4, 123.5), 1., 3000), h, .45, rev=HALL)
sneak(ST['blood'] + .02, E_('blood') - .03, .95, .30, 45)
lift_music(ST['breath'], E_('breath'), .56)
# 11 hold: strings climb and climb
q = ST['hold']; d = HUSH - q
for j, (f0, f1) in enumerate(((110, 220), (116.5, 233), (164.8, 330))): t = T(d); mu.add(norm(bp(2 * ((np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR + j * .3) % 1) - 1, 120, 2600)) * (.25 + .75 * (t / d) ** 1.4) * (.75 + .25 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [8, 15])) / SR)), q, .16, (j - 1) * .5, HALL)
for t0 in np.arange(q, HUSH - .05, .2): mu.add(kick(), t0, .34 + .3 * (t0 - q) / d)
# 12 silence. 13 the big one: no music, it needs none
# 14 after: the lift music comes back broken, slow and sad
lift_music(ST['after'] + 2.0, E_('after'), .34, (.62, .80), .7)
# 15 flap: tuba solo with the flaps
FH = float(CUE['FHZ'])
for j in range(int((LEN['flap'] - .25) * FH)): mu.add(tuba((36, 43, 39, 43, 36, 43, 42, 41, 36, 31, 36)[j % 11], .22), ST['flap'] + .25 + (j + .15) / FH, .60, 0, ROOM); mu.add(pizz((60, 63, 67)[j % 3], .15), ST['flap'] + .25 + (j + .65) / FH, .22, .3, ROOM)
# 16 who: murder mystery
q = ST['who']; h = HIT['look']; mu.add(seg(drone(HIT['oops'] - .3 - q, (55., 58.3, 87.3), 700), .06, .08), q, .22, rev=HALL)
for j, t0 in enumerate((h, h + .26, h + .52)): mu.add(stab(((55., 110., 130.8), (52., 104., 130.8), (49., 98., 138.6))[j], .5 if j < 2 else 1., 3200), t0, .38 + .06 * j, rev=HALL)
lift_music(HIT['oops'] + .05, E_('who'), .52)
# 17 everybody: the full happy band
lift_music(ST['fact'], E_('fact'), .72)
for t0 in np.arange(ST['fact'], HIT['dshut'], 60 / 126 * 2): mu.add(kick(), t0, .22); mu.add(snare(), t0 + 60 / 126, .12, .1, ROOM)
# 18 next
q = ST['next']; c_ = w0('cav', q + 1.4); rise(q + .05, c_ - .03, (49., 73.4, 98.), 1600, .24, 1.2, True, 3); mu.add(stab((43.7, 87.3, 103.8, 174.6), 1.2, 4200), c_, .50, rev=HALL, mix=.4); groove(c_ + .15, DUR - .85, .95, 43.7)

# hard silence: did it stay in? everything but the hum and the pip stops
a, b = int(HUSH * SR), int((HIT['bst'] - .004) * SR); w = mu.b[a:b]; mu.b[a:b] = w * np.exp(-np.arange(len(w)) / (.03 * SR))[:, None]
w = fx.b[a:b]; dry = Track(); dry.add(pip(.15), HIT['pip'], .55, .05, ROOM); hum = norm(np.sin(2 * np.pi * 120 * T(max(.3, (b - a) / SR)))) * .010; dry.add(hum, HUSH, 1.); fx.b[a:b] = w * np.exp(-np.arange(len(w)) / (.05 * SR))[:, None] + dry.b[a:b]
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
