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


def hop(t0, g=1., p=0.): fx.add(hicsnd(), t0, .50 * g, p, ROOM); fx.add(thump(220, 60, .2, 5, .5), t0, .8 * g, 0, ROOM); fx.add(boing(.5, 210), t0 + .05, .28 * g, -p, ROOM)
def fizz(d, g=1.): return sizzle(d) * .8 * g
def gulp(): d = .16; t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .06, .16], [170, 420, 210])) / SR) * np.sin(np.pi * t / d) ** .7 + .25 * bp(nz(d), 300, 1400) * np.sin(np.pi * t / d))
def clang(): return norm(metal(1.6)[:int(1.5 * SR)] + 1.2 * np.pad(thump(130, 40, .4, 4, .4), (0, int(1.5 * SR)))[:int(1.5 * SR)])
def flap(t0, n, dt0=.03, g=.3):
    q = t0
    for k in range(n): c_ = T(.04); fx.add(norm(bp(nz(.04), 700, 6500) * np.exp(-c_ * 110)), q, g * rng.uniform(.5, 1), rng.uniform(-.8, .8), ROOM); q += dt0 * rng.uniform(.4, 1.6)
def bell(t0, g=.3): fx.add(ding(1976, .9), t0, g, -.4, HALL); fx.add(ding(2637, .7), t0 + .05, g * .6, -.4, HALL)
def moo(d=1.2): t = T(d); f = np.interp(t, [0, .3, d], [120, 165, 105]); p = 2 * np.pi * np.cumsum(f) / SR; return norm(bp(sum(np.sin(k * p) / k for k in range(1, 14)), 180, 1500) * np.sin(np.pi * t / d) ** .5)
def oink(d=.22): t = T(d); f = np.interp(t, [0, .1, d], [240, 330, 180]); p = 2 * np.pi * np.cumsum(f * (1 + .10 * np.sin(2 * np.pi * 34 * t))) / SR; return norm(bp(np.sign(np.sin(p)) + .8 * nz(d), 350, 2600) * np.sin(np.pi * t / d) ** .5)
def yawnsnd(d): t = T(d); f = np.interp(t, [0, d * .35, d], [190, 330, 120]); p = 2 * np.pi * np.cumsum(f * (1 + .008 * np.sin(2 * np.pi * 5 * t))) / SR; v = sum(np.sin(k * p) / k ** 1.1 for k in range(1, 18)); return norm(bp(v, 500, 1200) + .6 * bp(v, 90, 400) + .10 * bp(nz(d), 600, 4000)) * np.sin(np.pi * t / d) ** .6


# ================= 1 open: air, a giant face, HIC
h = H_['hic0']; e = E_('open'); fx.add(boom(1.1, 92, 32), 0, .62); fx.add(whoosh(.4, 300, 6000, .8), 0, .30); fx.add(wind(e, 300, 2600, .4), 0, .22, rev=HALL); fx.add(ding(1318, .7), .10, .12, .3, HALL); fx.add(ding(1760, .7), .22, .10, -.3, HALL)
fx.add(air(.5, 200, 3600, lambda u: u ** 1.6), h - .52, .42, 0, HALL); fx.add(norm(riser(max(.4, h - .9), 90, 1300)), .9, .22); pump(.5, h - .1, .6, 1., .30, .14); hit(h, 1.3); hop(h, 1.1); fx.add(boing(.9, 150), h + .04, .36, 0, HALL); fx.add(whoosh(.5, 5000, 400, .4), h + .05, .3)
hop(H_['cold'], .9); hit(H_['cold'], .9); fx.add(boing(.6, 180), H_['cold'] + .03, .3, 0, ROOM); fx.add(whoosh(.35, 5000, 500, .3), H_['cold'] + .03, .35)
fx.add(gulp(), ST['belly'] - .12, .7, 0, WET); fx.add(bp(nz(.7), 250, 2200) * np.sin(np.pi * T(.7) / .7) ** 2 * .8, ST['belly'] - .35, .5, 0, WET)
for t0 in ST['belly'] + rng.uniform(-.25, .35, 16): fx.add(bubble(), t0, rng.uniform(.2, .45), rng.uniform(-.8, .8), WET)
# ================= 2 soda
q = ST['soda']; h = H_['fast']; e = E_('soda'); fx.add(boom(.8, 88, 34), q, .5); fx.add(fizz(e - q), q, .15, 0, ROOM); fx.add(ding(2349, .5), q + .06, .16, .3, HALL); hit(h, .7)
for k, t0 in enumerate(np.arange(h, e - .08, .147)): fx.add(gulp(), t0, .40, (-1) ** k * .2, ROOM); fx.add(bubble(), t0 + .06, .18, (-1) ** k * .6, WET)
fx.add(norm(riser(e - h, 140, 1500)), h, .08); cutw('belly')
# ================= 3 belly: balloon rubber, then the bump
q = ST['belly']; h = H_['bump']; b = w0('ball', h - .8); fx.add(boom(.9, 80, 30), q, .5); fx.add(rubber(max(.4, h - q - .1), 55, 240), q + .05, .24, 0, ROOM); fx.add(squirt(.6), b - .1, .30, 0, WET); fx.add(fizz(E_('belly') - q), q, .22); drops(q, h, 14)
for t0 in np.sort(rng.uniform(q, h, 16)): fx.add(bubble(), t0, rng.uniform(.12, .30), rng.uniform(-.8, .8), WET)
fx.add(norm(riser(h - q, 80, 1000)), q, .20); hit(h, 1.1); fx.add(boing(.8, 120), h, .5, 0, ROOM); fx.add(thump(120, 40, .35, 4, .3), h, 1., 0, ROOM); fx.add(boom(.8, 60, 28), w0('mus', h + .5), .55, rev=HALL)
# ================= 4 zap, yank
q = ST['zap']; h = H_['zap']; y = H_['yank']; hit(h, .95); fx.add(zap(1.), h, .62, 0, ROOM); fx.add(crack(.3, 11000), h, .5, 0, HALL)
for k, t0 in enumerate(np.arange(h + .30, y - .1, .19)): fx.add(zap(.18), t0, .24, (-1) ** k * .7, ROOM); fx.add(thump(140, 60, .10, 4), t0, .35)
fx.add(norm(riser(max(.3, y - h), 100, 1500)), h, .22); hit(y, 1.25); fx.add(whoosh(.45, 6000, 150, .3), y, .5); fx.add(rubber(.4, 300, 50), y, .40, 0, ROOM); fx.add(norm(sweep(.45, 700, 60, 1., (1, 2, 3))), y, .30, 0, HALL); fx.add(whoosh(.45, 200, 7000, .9), ST['suck'] - .42, .4)
# ================= 5 suck, 6 gate
q = ST['suck']; h = H_['slam']; d = h - q; fx.add(wind(d, 300, 4200, .5), q, .52, rev=ROOM); fx.add(air(d, 200, 6000, lambda u: .4 + .6 * u ** 1.5), q, .40, 0, HALL); fx.add(norm(sweep(d, 160, 1300, 1.3, (1, 2, 3))) * np.linspace(.2, 1, int(d * SR)), q, .14); fx.add(boom(.9, 120, 40), q, .5)
for k, t0 in enumerate(np.arange(q + .1, ST['gate'] - .05, .16)): fx.add(whoosh(.18, 700, rng.uniform(4000, 9000), .5), t0, .22, (-1) ** k * .8, ROOM)
g = ST['gate']; [fx.add(siren(.18, 760, 980, 5.), t0, .13, .4, HALL) for t0 in np.arange(g + .08, h - .25, .30)]; fx.add(rubber(max(.3, h - g - .2), 40, 90), g + .1, .22, 0, ROOM); fx.add(shing(1500, .5), h - .30, .26, 0, HALL)
hit(h, 1.45); fx.add(clang(), h, .95, 0, HALL); fx.add(metal(1.5), h, .50, rev=HALL, mix=.4); fx.add(sub_drop(1.1), h, .6); hop(w0('thehic', h + .9), .9); bell(h + .12, .22); cutw('cards')
# ================= 7 cards, 8 cake
q = ST['cards']; h = H_['cards']; fx.add(boom(.5, 92, 40), q, .35); fx.add(ding(1568, .3), q + .05, .10, .3, ROOM); hop(h, 1.); hit(h, .8); flap(h + .06, 26, .024, .55); bell(h, .22); cutw('cake')
q = ST['cake']; h = H_['cake']; fx.add(boom(.5, 92, 40), q, .35); [fx.add(ding(f_, .3), q + .02 + .09 * k, .13, 0, ROOM) for k, f_ in enumerate((784, 784, 880))]; hop(h, 1.); hit(h, 1.); fx.add(splat(), h + .06, 1., 0, WET); fx.add(squelch(.4), h + .07, .8, 0, WET); drops(h + .1, E_('cake'), 14, .08, .22); bell(h, .22); cutw('hold')
# ================= 9 hold your breath
q = ST['hold']; d = HUSH - q; fx.add(air(.5, 200, 4200, lambda u: u ** 1.4), w0('quick', q) + .25, .30, 0, HALL); fx.add(boom(1.2, 60, 26, 3.), q, .55); fx.add(norm(riser(d, 80, 1700)), q, .34); fx.add(rubber(d - .5, 50, 260), q + .5, .17, 0, ROOM); pump(q + .1, HUSH - .02, .7, 1., .34, .13); fx.add(rumble(d) * np.linspace(0, 1, int(d * SR)) ** 1.5, q, .30)
t = T(d); f_ = np.interp(t, [0, d], [700, 2500]) * (1 + .012 * np.sin(2 * np.pi * 9 * t)); ket = norm(np.sin(2 * np.pi * np.cumsum(f_) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f_) / SR) + .4 * bp(nz(d), 2500, 9000)); fx.add(ket * np.linspace(0, 1, len(ket)) ** 2, q, .20, 0, HALL)
for e_, g_ in (('n3', .6), ('n2', .75), ('n1', .95)): fx.add(taiko(1, True), w0(e_, q), g_ * .8, rev=HALL); fx.add(boom(.6, 90, 40), w0(e_, q), g_ * .6)
fx.add(thump(60, 38, .3, 5), HUSH + .10, .42)
# ================= 10 the biggest hiccup of all: a whole city jumps
h = H_['boom']; d = E_('boom') - h; hit(h, 1.6); fx.add(sub_drop(1.9), h, 1.); fx.add(hicsnd(), h, .8, 0, HALL, .5); fx.add(boom(1.8, 74, 24, 2.4), h, 1.1, rev=HALL); fx.add(crack(.6, 12000), h, .5, rev=HALL); fx.add(rumble(d), h, .70); fx.add(wind(d, 260, 3600, .4), h, .40, rev=HALL); fx.add(boing(1.3, 95), h + .05, .5, 0, HALL)
for t0 in np.sort(h + .1 + rng.uniform(0, d - .3, 30)): fx.add(crack(rng.uniform(.05, .16), 9000), t0, rng.uniform(.08, .30), rng.uniform(-.9, .9), ROOM)
for t0 in (h + .25, h + .62, h + .98, h + 1.4): c_ = T(.22); fx.add(norm(sum(np.sign(np.sin(2 * np.pi * f_ * c_)) for f_ in (415, 523))) * np.minimum(1, (.22 - c_) / .02) * np.minimum(1, c_ / .01), t0, .07, rng.uniform(-.8, .8), HALL, .4)
fx.add(norm(sweep(d - .2, 300, 1500, .8, (1, 2))) * np.linspace(.6, .1, int((d - .2) * SR)), h + .15, .12, 0, HALL)
# ================= 11 calm: everything falls back, crickets, one last house
q = ST['why']; h = H_['hat']
for k, t0 in enumerate(np.sort(q + rng.uniform(0, .5, 9))): fx.add(thump(rng.uniform(90, 160), 45, .16, 4, .3), t0, rng.uniform(.25, .5), rng.uniform(-.8, .8), ROOM)
for t0 in np.arange(q + .62, E_('why') - .3, .66):
    for j_ in range(3): fx.add(beep(4300, .028), t0 + j_ * .048, .045, .5, HALL, .5)
fx.add(norm(sweep(.55, 1500, 420, 1., (1, 2)) * np.linspace(.2, 1, int(.55 * SR))), h - .56, .16, 0, HALL); hit(h, .55); fx.add(thump(180, 55, .3, 5, .4), h, 1., 0, ROOM); fx.add(boing(.7, 190), h + .03, .40, 0, ROOM); [fx.add(ding(f_, .25), h + .14 + .11 * k, .10, .3, ROOM) for k, f_ in enumerate((1568, 1319))]; cutw('tip')
def qpop(f): t = T(.13); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * t / .13)) / SR) * np.minimum(1, t / .003) * np.exp(-t * 26))
for j_, f_ in enumerate((330, 370, 415, 466, 523, 587, 659)): fx.add(qpop(f_), w0('nob', 99) + .08 + .125 * j_, .20, (.6, -.6, .5, -.5, .6, -.3, .3, -.7, .7)[j_], ROOM)
# ================= 12 ice water
q = ST['tip']; h = H_['ice']; fx.add(whoosh(.3, 300, 7000, .95), h - .28, .46, .4); fx.add(norm(riser(max(.3, h - q), 120, 1200)), q, .16); fx.add(fizz(max(.3, h - q)), q, .25); hit(h, 1.); fx.add(shing(2900, .8), h, .30, 0, HALL); fx.add(thump(320, 120, .14, 5, .4), h, .7, 0, ROOM); fx.add(splat(), h + .02, .9, rev=WET); fx.add(squirt(.6), h + .02, .4, -.3, WET); drops(h, E_('tip'), 22, .1, .26); [fx.add(ding(rng.uniform(2200, 4200), .16), h + .05 + .05 * k, .16, rng.uniform(-.7, .7), ROOM) for k in range(9)]; ding2(h + .06, .13)
# ================= 13 the gate opens
q = ST['free']; h = H_['opens']; e = E_('free'); fx.add(boom(.8, 80, 32), q, .45); fx.add(air(.8, 300, 1800, lambda u: np.sin(np.pi * u)), q + .1, .24, 0, HALL); fx.add(rubber(.5, 80, 38), h - .05, .28, 0, ROOM); fx.add(metal(.9), h, .30, rev=HALL); hit(h, .6); ding2(h + .05, .20); fx.add(wind(e - h, 400, 5200, .5), h, .46, rev=HALL); fx.add(norm(sweep(e - h, 260, 1500, 1.2, (1, 2))) * np.linspace(.2, .8, int((e - h) * SR)), h, .14, 0, HALL); cutw('man', .40, .4, 8000)
# ================= 14 the man with 68 years of hiccups
q = ST['man']; e = E_('man'); fx.add(boom(.6, 90, 40), q, .4); fx.add(moo(), q + .02, .20, .7, HALL); [fx.add(norm(sweep(.07, 3000, rng.uniform(3600, 4600), 1., (1,))), q + .05 + .13 * k, .06, -.6, HALL) for k in range(4)]
for k, h in enumerate(H_['hops']):
    if h < e - .05: hop(h, .62 + .05 * k, (-1) ** k * .25); fx.add(oink(), h + .13, .20, .55, ROOM); fx.add(ding(880 * 1.06 ** k, .2), h, .14, -.5, ROOM)
c0 = H_['hops'][0]; [fx.add(norm(bp(nz(.012), 1800, 8000)), t0, .16, -.5, ROOM) for t0 in np.arange(c0, H_['hops'][-1], .045)]; bell(H_['hops'][-1], .3); cutw('doc')
# ================= 15 doctor
q = ST['doc']; h = H_['doc']; fx.add(boom(.5, 92, 40), q, .3); [fx.add(ding(f_, .2), t0, .13, 0, ROOM) for t0, f_ in ((q + .2, 784), (w0('two', q + .75), 988))]; pump(q + .1, h - .1, .6, .9, .34, .24); fx.add(whoosh(.3, 300, 7000, .95), h - .28, .45); hit(h, .8); fx.add(metal(.8), h, .34, rev=HALL); pump(h + .15, E_('doc'), 1., 1., .30, .24); cutw('next')
hop(H_['dhic'], 1.05); hit(H_['dhic'], 1.0); bell(H_['dhic'] + .05, .2); fx.add(metal(.6), H_['dhic'] + .06, .3, rev=HALL)
fx.add(hicsnd(), H_['ghop'], .34, .1, ROOM); fx.add(boing(.4, 260), H_['ghop'] + .02, .24, 0, ROOM); fx.add(thump(300, 110, .10, 5, .4), H_['ghop'] + .28, .4, 0, ROOM)
# ================= 16 the yawn, 17 subscribe, hic, 18 loop
q = ST['next']; a = H_['yawn']; h = H_['hic']; fx.add(boom(1.1, 80, 28), q, .5); [fx.add(ding(f_, .8), q + .1 + .16 * k, .10, (-1) ** k * .5, HALL) for k, f_ in enumerate((1047, 1319, 1568, 2093))]; fx.add(yawnsnd(.95), a + .42, .24, 0, HALL, .4); fx.add(air(max(.6, ST['sub'] - a), 200, 3000, lambda u: u), a - .10, .20, 0, HALL); fx.add(whoosh(.30, 300, 6500, .85), ST['sub'] - .26, .34)
if 'sub' in EV and EV['sub'] < h: s0 = EV['sub']; fx.add(wet(.10, 420, 900), s0, .35); c = T(.06); fx.add(norm(bp(nz(.06), 1500, 8000) * np.exp(-c * 120) + 1.3 * np.sin(2 * np.pi * 230 * c) * np.exp(-c * 70)), s0 + .62, .75, rev=ROOM); fx.add(ding(2093, 1.1), s0 + .68, .20, .3, HALL); fx.add(ding(2637, 1.), s0 + .80, .16, -.3, HALL)
fx.add(air(.5, 300, 4200, lambda u: u ** 2), h - .5, .40, 0, HALL); hit(h, 1.25); hop(h, 1.1); fx.add(boing(.8, 170), h + .05, .34, 0, HALL); fx.add(wind(LEN['loop'], 300, 2600, .4), ST['loop'], .22, rev=HALL); fx.add(whoosh(.4, 300, 6500, .85), ST['loop'] - .30, .36)

#=====
arp = (329.6, 392, 493.9, 587.3, 659.3, 784, 987.8, 784)
def arps(a, b, g=.10, m=1.):
    for k, t0 in enumerate(np.arange(a, b, B / 4)): mu.add(stab((arp[k % 8] * m,), .12, 6000), t0, g, (-1) ** k * .6, HALL)
def sting(t0, n, d=1., cut=5000, g=.36): mu.add(stab(n, d, cut), t0, g, rev=HALL)
def oom(a, b, root=98., g=.22):
    """bouncy tuba and chord, for the farm"""
    for k, t0 in enumerate(np.arange(a, b - .05, B)): mu.add(bass(root * (1, .749)[k % 2], .24, 700), t0, g * 1.5); mu.add(stab((root * 2, root * 2.52, root * 3), .12, 3600), t0 + B / 2, g, (-1) ** k * .4, ROOM)
h = H_['hic0']; sting(H_['cold'], (82.4, 164.8, 246.9, 329.6), .7, 5000, .30); groove(0, h - .30, 1.); arps(0, h - .30, .09); rise(h - .7, h - .03, (61.7, 65.4, 92.5), 2100, .22, 1.2, True, 4); sting(h, (98., 196., 246.9, 293.7, 392.), .9, 6000, .42); groove(h, ST['soda'] - .02, 1.2, 49.)
h = H_['fast']; groove(ST['soda'], h - .02, .85, 55.); sting(h, (110., 220., 277.2, 329.6), .7, 4000, .18); groove(h, ST['belly'] - .02, .95, 55.); arps(h, ST['belly'] - .05, .06, 1.122)
h = H_['bump']; groove(ST['belly'], h - .05, 1., 49.); rise(w0('ball', h - .8), h - .04, (73.4, 77.8, 110.), 1900, .22, 1.2, True, 4); sting(h, (98., 196., 233.1, 293.7), .9, 5500, .38); groove(h, ST['zap'] - .02, 1.1, 49.)
h = H_['zap']; y = H_['yank']; sting(h, (87.3, 174.6, 207.7, 261.6, 349.2), .8, 6000, .38); groove(h, y - .05, 1.25, 43.7); arps(h, y - .1, .13, 1.06); rise(h + .2, y - .04, (55., 58.3, 82.4), 1900, .22, 1.2, True, 5); sting(y, (82.4, 87.3, 164.8, 174.6), 1.1, 6000, .42); groove(y, ST['suck'] - .02, 1.2, 41.2)
h = H_['slam']; groove(ST['suck'], ST['gate'] - .02, 1.35, 49.); arps(ST['suck'], ST['gate'] - .04, .15, 1.5); rise(ST['gate'], h - .04, (61.7, 65.4, 92.5, 130.8), 2500, .30, 1.2, True, 6); sting(h, (82.4, 87.3, 164.8, 174.6, 329.6), 1.2, 6000, .46); a = w0('thehic', h + .9); groove(a, ST['cards'] - .02, 1.1, 49.); sting(a, (98., 196., 246.9, 293.7), .5, 5500, .32)
for n_, m_ in (('cards', 1.), ('cake', 1.0595)): h = H_[n_]; e = E_(n_); groove(ST[n_], h - .03, .9, 49. * m_); sting(h, tuple(x * m_ for x in (98., 196., 246.9, 293.7, 392.)), .7, 6000, .38); groove(h, e - .02, 1.2, 49. * m_)
rise(ST['hold'], HUSH - .01, (61.7, 65.4, 92.5, 130.8), 2700, .32, 1.3, True, 6)
h = H_['boom']; groove(h, ST['why'] - .02, 1.5, 41.2); sting(h, (82.4, 164.8, 246.9, 329.6, 493.9), 1.4, 6500, .50); mu.add(seg(drone(max(.3, ST['why'] - h), (82.4, 123.5, 164.8, 329.6, 415.3), 3200, .3), .01, .02), h, .24, rev=HALL); arps(h + .1, ST['why'] - .05, .13, 2.)
pz = (392., 493.9, 587.3, 493.9); q = ST['why']
for k, t0 in enumerate(np.arange(q + .60, E_('why') - .1, B)): mu.add(stab((pz[k % 4],), .16, 2600), t0, .15, (-1) ** k * .3, ROOM)
h = H_['ice']; groove(ST['tip'], h - .03, .95, 49.); sting(h, (98., 196., 246.9, 293.7, 392.), 1.1, 6000, .40); groove(h, ST['free'] - .04, 1.1, 49.); arps(h, ST['free'] - .1, .09, 1.19)
h = H_['opens']; mu.add(seg(drone(h - ST['free'] + .05, (98., 146.8, 196.), 1200), .05, .05), ST['free'], .20, rev=HALL); sting(h, (130.8, 261.6, 329.6, 392., 523.3), 1.2, 6500, .42); groove(h, ST['man'] - .03, 1.25, 65.4); arps(h, ST['man'] - .05, .13, 1.588)
oom(ST['man'], ST['doc'] - .02); [mu.add(hat(0), t0, .12, .3) for t0 in np.arange(ST['man'], ST['doc'] - .05, B / 2)]
h = H_['doc']; groove(ST['doc'], h - .03, .85, 49., half=True); sting(h, (110., 220., 277.2, 329.6), .9, 5500, .34); groove(h, ST['next'] - .03, 1., 55.)
h = H_['hic']; groove(ST['next'], h - .30, 1.); mu.add(seg(drone(LEN['next'] + LEN['sub'], (41.2, 61.7, 82.4), 800), .05, .15), ST['next'], .14); sting(H_['yawn'], (110., 220., 277.2, 329.6, 415.3), 1.2, 3600, .28)
for k, t0 in enumerate(np.arange(ST['next'], h - .34, B)): mu.add(stab(Em(1 if k % 4 else 1.189)), t0, .17, (-1) ** k * .4, HALL)
sting(h, (82.4, 164.8, 246.9, 329.6), .8, 5500, .38); sting(ST['loop'], (82.4, 164.8, 246.9, 329.6), .45, 5000, .22)
# hard silence just before the big one: everything but one heartbeat stops
a, b = int(HUSH * SR), int((H_['boom'] - .005) * SR)
for tr, g in ((fx, .30), (mu, .0)): w = tr.b[a:b]; e_ = np.maximum(g, np.exp(-np.arange(len(w)) / (.03 * SR)))[:, None]; tr.b[a:b] = w * e_
# and after it the music stops, only things falling down
a, b = int(ST['why'] * SR), int((ST['why'] + .5) * SR); w = mu.b[a:b]; mu.b[a:b] = w * np.exp(-np.arange(len(w)) / (.02 * SR))[:, None]
os.makedirs(f'{HERE}/aud', exist_ok=True)
for n_, tr in (('fx', fx), ('mu', mu)): sf.write(f'{HERE}/aud/{n_}.wav', tr.b[:N], SR, subtype='FLOAT'); print(n_, 'peak', np.abs(tr.b[:N]).max().round(2), 'rms', np.sqrt((tr.b[:N] ** 2).mean()).round(3))
