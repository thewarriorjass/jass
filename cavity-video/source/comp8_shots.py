# ------------------------------------------------------------------ overlays
def level(t):
    """how deep the hole is, 0..1"""
    h = HIT; P = [(h['melt'], .0), (h['melt'] + .3, .10), (T('dig') - .01, .16), (T('dig') + .15, .24), (T('house') - .02, .34), (h['pool'], .42), (h['disco'], .50), (h['down'] - .02, .54), (h['down'] + .8, .74), (h['see'] - .1, .80), (h['see'] + .2, .90), (T('boop') + .1, .92), (h['boop'], .97), (h['boop'] + .05, 1.)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


KICK = ('melt', 'bed', 'pool', 'disco', 'see', 'boop', 'b2')
def draw_tank(img, t, i):
    a0, a1 = HIT['melt'] + .06, T('evict') - .01
    if not a0 <= t < a1 or T('scream') <= t < T('d1') or HUSH <= t < T('scream') or T('house') <= t < HIT['down'] - .05 or T('feel') <= t < T('dig'): return
    s = t - a0; v = level(t); hot = float(ss(HIT['down'], HIT['see'] + .2, t)) * (t < T('scream')); q = rng(i, 3); k = max([np.exp(-(t - HIT[x]) * 8) for x in KICK if t >= HIT[x]] + [np.exp(-(t - T('dig')) * 6) * (t >= T('dig'))], default=0.); z = t > HIT['boop'] and t < T('scream'); fx_ = float(ss(HIT['b2'] - .02, HIT['b2'] + .30, t)) if t >= T('d2') else 0.
    g = tank(v, t, k + .8 * z, hot, fx_); sc = 1.28 * hud.pop(s, .2, .3) * (1 + .22 * k); j = 3 * hot + 9 * k + 26 * z; hud.paste(img, g, 165 + q.normal(0, j), (1190 if t < T('d1') else 1250) + q.normal(0, j), sc, 1., q.normal(0, hot * 1. + 2 * k + 5 * z) - 5)


#=====
CAPS_Y = dict(open=385, big=330, grin=330, candy=300, eat=330, poop=215, melt=330, feel=300, dig=330, house=300, nerve=330, boop=330, scream=300, lord=300, drill=330, city=330, brush=330, gold=300, snore=330)
def CAPY(t): return CAPS_Y.get(shot(min(int(t * FPS + 1e-6), NF - 1))[0], 330)
def hp(d, f, dflt=(540, 960, 160, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X and X[int(np.clip(f, 0, len(X) - 1))] else dflt
GR = {'open': dict(sat=1.16, con=.30), 'big': dict(sat=1.16, con=.30), 'eat': dict(sat=1.16, con=.32), 'poop': dict(sat=1.16, con=.32), 'melt': dict(sat=1.16, con=.32), 'dig': dict(sat=1.18, con=.34), 'house': dict(sat=1.18, con=.34), 'nerve': dict(sat=1.12, con=.32), 'boop': dict(sat=1.10, con=.32), 'scream': dict(sat=1.12, con=.32), 'city': dict(sat=1.20, con=.34)}

HIL = dict(open=2.3, big=2.2, loop=2.3, evict=1.35, eat=1.3, poop=1.3, melt=1.7, d1=1.35, d2=1.35, d3=1.35, brush=1.5, drill=1.5)

def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k; L_ = K / FPS
    img = src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .22; wp = (0, 0); X = hp(d, f)

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    def buzz_(a): nonlocal dx, dy, r; dx += a * np.sin(t * 97); dy += a * np.cos(t * 83); r += .045 * a * np.sin(t * 61)
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]; dec = lambda h, w: np.exp(-max(aft(h), 0) * w) * (aft(h) >= 0)
    if n == 'open': g_ = t - w0('germ', .6); e_ = np.exp(-max(g_, 0) * 7) * (g_ >= 0); z = 1.04 + .05 * e_ + .15 * dec('sold', 6.5); hit(w0('germ', .6), 26, 8); hit(HIT['sold'], 105, 6); buzz_(1); ub = .22 * np.exp(-k / 4) + .14 * dec('sold', 7) + out_(end, .26); ca = 1.5 + 8 * dec('sold', 6) + 4 * np.exp(-k / 3)
    elif n == 'big':
        a = aft('slide'); z = 1.04 + .10 * dec('slide', 7); hit(HIT['slide'], 60, 7); buzz_(5 * (a < 0) + 1); ub = .20 * np.exp(-k / 2.5) + .05 * (a < 0) + out_(end, .30); ca = 2 + 4 * dec('slide', 6)
        for e in ('big', 'white'): g_ = t - w0(e, 99); z += .06 * np.exp(-max(g_, 0) * 8) * (g_ >= 0); hit(w0(e, 99), 34, 8)
    elif n == 'grin': g_ = q; ub = .30 * np.exp(-k / 5) + out_(end, .22, 4); z = 1.05 + .08 * np.exp(-max(t - w0('gma', 99), 0) * 7) * (t >= w0('gma', 99)); hit(w0('gma', T('grin') + .5), 50, 7); buzz_(1.5); ca = 2 + 4 * np.exp(-q * 5)
    elif n == 'candy': a = aft('bite'); z = 1.04 + .17 * dec('bite', 6.5); hit(HIT['bite'], 120, 5.5); buzz_(1 + 6 * (a > 0)); ub = .22 * np.exp(-k / 2.5) + .16 * dec('bite', 6) + .10 * float(ss(-.2, 0, a)) * (a < 0) + out_(end, .30); ca = 1.5 + 9 * dec('bite', 5); fl = .14 * dec('bite', 13); flc = (1, .5, .6)
    elif n == 'eat': a = aft('eat'); hit(HIT['eat'], 70, 6.5); buzz_(2 + 5 * (a > 0)); z = 1.05 + .11 * dec('eat', 7); ub = .24 * np.exp(-k / 2.5) + out_(end, .26); ca = 2 + 6 * dec('eat', 5)
    elif n == 'poop': a = aft('plop'); z = 1.04 + .10 * dec('plop', 6); hit(HIT['plop'], 60, 7); buzz_(.5 + 3 * float(ss(-.6, 0, a)) * (a < 0)); ub = .20 * np.exp(-k / 2.5) + .08 * dec('plop', 8) + out_(end, .24); ca = 1 + 5 * dec('plop', 5); fl = .10 * dec('plop', 10); flc = (.6, 1, .1)
    elif n == 'melt': a = aft('melt'); z = 1.05 + .11 * dec('melt', 6); hit(HIT['melt'], 70, 6); buzz_(2 + 4 * (a > 0)); u = float(ss(L_ - .45, L_, q)); ub = .22 * np.exp(-k / 2.5) + .22 * u; ca = 2 + 5 * dec('melt', 5) + 5 * u; cx, cy = 560, 1000
    elif n == 'feel': z = 1.04; ub = .20 * np.exp(-k / 2.5) + out_(end, .26); buzz_(1); ca = 1; hit(w0('nothing', T('feel') + 1.4), 22, 9)
    elif n == 'dig': buzz_(13); z = 1.08 + .10 * np.exp(-q * 8); hit(T('dig') + .02, 70, 5); ub = .22 * np.exp(-k / 2.5) + out_(end, .34); ca = 3.5
    elif n == 'house':
        z = 1.04; ub = .24 * np.exp(-k / 2.5) + out_(end, .30); ca = 1.5; buzz_(1)
        for h in ('bed', 'pool', 'disco'): z += .07 * dec(h, 8); hit(HIT[h] + .02, 44, 8); ca += 4 * dec(h, 7); h != 'bed' and (ub := ub + .14 * np.exp(-abs(aft(h) + .10) * 16))
        hit(HIT['splash'], 40, 8); u = float(ss(.0, .25, aft('down')) * ss(1.2, .5, aft('down'))); ub += .16 * u + .10 * np.exp(-abs(aft('wide') - .08) * 12); ca += 3 * u
    elif n == 'nerve': a = aft('see'); z = 1.05 + .10 * dec('see', 6); hit(HIT['see'], 50, 7); ub = .20 * np.exp(-k / 2.5); buzz_(1 + 2 * (a > 0)); ca = 1.5 + 4 * dec('see', 5)
    elif n == 'boop':
        a = aft('boop')
        if a < 0: z = 1.04 + .05 * q / max(.1, HIT['boop'] - T('boop')); ub = .05 * np.exp(-k / 2); ca = .4
        else: z = 1.09 + .12 * dec('boop', 6); hit(HIT['boop'] + .001, 64, 5.); buzz_(9); ub = .02 + .10 * dec('boop', 9) + out_(end, .30, 3); ca = 9; fl = .0; flc = (1, .9, .45)
    elif n == 'scream': a = aft('scr'); z = 1.08 + .14 * dec('scr', 5); hit(HIT['scr'], 70, 4.); buzz_(9 * float(ss(-.01, .05, a)) * np.exp(-max(a, 0) * .25)); ub = .10 * np.exp(-k / 2) + .05 * (a > 0) + .22 * dec('scr', 6) + out_(end, .12, 3); ca = 2 + 9 * dec('scr', 1.6) * (a > 0) + 2 * (a > 0); cy = 1050
    elif n == 'lord': a, b = aft('rise'), aft('say'); z = 1.04 + .10 * dec('rise', 5); hit(HIT['rise'] + .1, 80, 4.5); buzz_(.6 + 4 * dec('rise', 2)); ub = .10 * np.exp(-k / 2.5) + .12 * dec('rise', 6) + out_(end, .30); ca = 1 + 5 * dec('rise', 4)
    elif n == 'drill': a = aft('touch'); z = 1.06 + .16 * dec('touch', 6); hit(HIT['touch'], 120, 4.5); buzz_(6 + 8 * (a > 0)); ub = .24 * np.exp(-k / 2.5) + .045 + .14 * dec('touch', 6) + out_(end, .30); ca = 3 + 7 * dec('touch', 4); hit(w0('run', 99), 60, 6)
    elif n in ('d1', 'd2', 'd3'): h = 'b' + n[1]; a = aft(h); z = 1.05 + .14 * dec(h, 7); hit(HIT[h], 84 if n == 'd1' else 52, 7); buzz_((9 if n == 'd1' else 2) * (a > 0)); ub = .22 * np.exp(-k / 2.5) + .10 * dec(h, 8) + out_(end, .22, 3); ca = 1.5 + 6 * dec(h, 6); fl = (.16 if n == 'd3' else .06) * dec(h, 9); flc = (.35, .65, 1)
    elif n == 'evict': z = 1.04; ub = .16 * np.exp(-k / 2.5) + out_(end, .24, 4); ca = .8
    elif n == 'city':
        ub = .30 * np.exp(-k / 5) + .03 + out_(end, .26); z = 1.05; buzz_(1.5); ca = 2
        for e in ('n2', 'pick'): g_ = t - w0(e, 99); z += .10 * np.exp(-max(g_, 0) * 7) * (g_ >= 0); hit(w0(e, 99), 56, 7)
    elif n == 'brush': a = aft('wave'); z = 1.06 + .14 * dec('wave', 5); hit(HIT['wave'], 55, 5.); buzz_(6 + 8 * (a > 0)); ub = .24 * np.exp(-k / 2.5) + .03 + .14 * dec('wave', 5) + out_(end, .34); ca = 2.5 + 6 * dec('wave', 4)
    elif n == 'gold': a = aft('ting'); z = 1.04 + .10 * dec('ting', 7); hit(HIT['ting'], 30, 8); buzz_(.6); ub = .22 * np.exp(-k / 2.5) + .10 * dec('ting', 8) + out_(end, .24); ca = 1 + 4 * dec('ting', 6)
    elif n == 'snore': u = float(ss(-.05, .6, aft('dive'))); z = 1.04; ub = .16 * np.exp(-k / 2.5) + .28 * u; buzz_(.6 + 4 * u); ca = 1 + 5 * u; cy = 1100
    elif n == 'loop': ub = .34 * (1 - k / K); z = 1.04 + .06 * (1 - k / K); ca = 4 * (1 - k / K) + 4
    g_ = HIL.get(n, 0)      # brings the soft shapes in white teeth back: a steeper curve for the bright tones only
    if g_: L = (img * np.array([.30, .59, .11], np.float32)).sum(-1, keepdims=True); u_ = np.clip((L - .55) / .45, 0, 1); img = img * ((np.minimum(L, .55) + .45 * .93 * u_ ** g_) / np.maximum(L, 1e-3))
    img = grade(img, **GR.get(n, dict(sat=1.14, con=.32)))
    if n == 'boop' and t >= HIT['boop']: L = img.max(-1, keepdims=True); img = img * (.80 * L / (L + .28) * 1.28 / np.maximum(L, 1e-3))
    if n == 'boop':
        if t < HIT['boop']: u = float(ss(0, .2, q)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .80) * .86, u); img = vig(img, (0, 0, .02), .62 * u, .42)
        else: lines(img, 7, 60, (1, .95, .7), .22, 540, 1000, 260)
    if n == 'nerve': img = vig(img, (.05, 0, .06), .35, .46)
    if n == 'candy' and on('bite'): lines(img, i, 44, (1, .8, .85), .45 * dec('bite', 3.4), 540, 1010, 330)
    if n == 'open' and on('sold'): lines(img, i, 44, (1, .95, .7), .42 * dec('sold', 3.4), 540, 760, 360)
    if n == 'scream' and on('scr'): lines(img, i // 6, 60, (1, .92, .80), .22 * float(np.exp(-max(aft('scr'), 0) * .5)), 540, 1040, 420)
    if n == 'house' and aft('down') > 0: lines(img, i, 40, (1, .7, .75), .36 * float(ss(0, .2, aft('down')) * ss(1.1, .6, aft('down'))), 540, 960, 380)
    if n == 'drill': lines(img, i, 44, (.9, .97, 1), .16 + .34 * dec('touch', 3), 540, 900, 380)
    if n == 'lord' and on('rise'): lines(img, i, 40, (1, 1, 1), .34 * dec('rise', 3), 540, 900, 420)
    if n == 'd3' and on('b3'): img = img + (np.exp(-(((XX - 610) / 520) ** 2 + ((YY - 900) / 640) ** 2)) * .30 * float(np.exp(-aft('b3') * 1.2)))[..., None] * np.array([.10, .35, 1.], np.float32)
    if n == 'scream' and on('scr'): img = vig(img, (.95, .05, .02), .20, .5)
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    z = max(z, 1.02 + 1.2 * (abs(dx) / W) + 1.2 * (abs(dy) / H) + abs(r) * .03)
    img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    if n == 'drill' and aft('touch') > .10: a = aft('touch') - .10; img = lens(img, splat_map(41, 7, 26, 74, 3), (.75, .95, 1.), .16, min(1, .4 + a * 8) * float(ss(2.4, 1.6, a)), 90 * a * a + 26 * a, .12)
    if n == 'poop' and aft('plop') > .08: a = aft('plop') - .08; img = lens(img, splat_map(31, 5, 26, 70, 3), (.55, 1., .10), .30, min(1, .4 + a * 8) * float(ss(1.5, .9, a)), 110 * a * a + 30 * a, .12)
    if n == 'brush' and aft('wave') > .25: a = aft('wave') - .25; img = lens(img, splat_map(51, 14, 40, 120, 3), (.95, 1., 1.), .55, min(1, .3 + a * 6), 60 * a * a + 26 * a, .12)
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.2))
    img = finish(img, i, .75, top=top, bl=.40)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


out_ = lambda end, a, m=5: a * max(0, 1 - end / m) ** 2
w0 = lambda e, d: EV.get(e, d)
#=====
def stamp(img, s, x, y, t, t0, col, size=200, rot=-10):
    """rubber stamp with a frame"""
    if t < t0: return
    u = min(1, (t - t0) / .10); g = T_((s,), size, .10, col); hud.paste(img, g, x, y, 1 + 1.6 * (1 - u) ** 2, min(1, .3 + u), rot)


def star(img, x, y, s, a, rot=0.):
    """a sparkle: four long thin rays and a soft core"""
    X_, Y_ = XX - x, YY - y; c, s_ = np.cos(rot), np.sin(rot); u, v = X_ * c + Y_ * s_, -X_ * s_ + Y_ * c; m = np.exp(-np.abs(u) / (.30 * s)) * np.exp(-(v / (.018 * s)) ** 2) + np.exp(-np.abs(v) / (.30 * s)) * np.exp(-(u / (.018 * s)) ** 2) + .8 * np.exp(-(u * u + v * v) / (.07 * s) ** 2) + .22 * np.exp(-(u * u + v * v) / (.30 * s) ** 2); img += (np.clip(m, 0, 1.6) * a)[..., None] * np.array([1., .97, .85], np.float32)


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2]); f = shot(i)[2]; aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); L_ = K / FPS; GRN, RED, YEL, PNK, WHT, CYA, GLD = (150, 255, 60), (255, 60, 40), (255, 214, 10), (255, 120, 190), (255, 255, 255), (90, 225, 255), (255, 190, 30); jw = lambda e, a=12: a * np.exp(-max(t - w0(e, 99), 0) * 5)
    draw_tank(img, t, i)
    if t < T('big') - .001: hud.badge(img, t)
    if n == 'open':
        you(img, X[0], X[1], X[2], q, .08, HIT['sold'] - .12, -1, 1, by_=1290); g_ = w0('germ', .7); word(img, 'A GERM!', 300, 540, 1560, t, g_, w0('cong', g_ + .9) - .03, -6, GRN, jw('germ', 14) + 2, i, .10); word(img, 'KA-CHING!', 236, 540, 1570, t, HIT['sold'] + .32, w0('house', 99) - .42, 6, (120, 235, 60), 14 * np.exp(-max(aft('sold') - .32, 0) * 4) + 2, i, .10); word(img, 'NEW HOUSE!', 204, 550, 1590, t, w0('house', 99), 99, -5, YEL, jw('house') + 2, i, .10)
    if n == 'big':
        word(img, 'BIG!', 430, 540, 1540, t, w0('big', T('big') + .1), w0('white', 99) - .03, -7, YEL, jw('big', 16) + 2, i, .09); word(img, 'WHITE!', 330, 540, 1560, t, w0('white', 99), 99, 5, WHT, jw('white', 14) + 2, i, .09)
        a = t - w0('white', 99)
        if a > 0: [star(img, x, y, 420 * s, float(np.clip(1 - abs(a - d - .16) / .18, 0, 1)) * 1.1, .2 + a) for x, y, s, d in ((300, 620, 1.1, 0), (760, 860, .8, .14), (420, 1080, .7, .28), (800, 480, .9, .36))]
    if n == 'grin': word(img, 'GRANDMA!', 238, 540, 1590, t, w0('gma', T('grin') + .3), 99, -6, PNK, jw('gma', 16) + 2, i, .10)
    if n == 'candy': word(img, 'CRUNCH!', 300, 560, 1560, t, HIT['bite'], 99, -7, RED, jit('bite', 20) + 3, i, .09)
    if n == 'eat':
        for j in range(4): tt = HIT['eat'] + .30 * j; x_, y_, r_ = ((310, 1500, -10), (770, 1590, 7), (380, 1650, -5), (720, 1470, 9))[j]; word(img, 'NOM!', 190, x_, y_, t, tt, tt + .62, r_, (YEL, PNK, GRN, CYA)[j], 0, i, .07)
    if n == 'poop': word(img, 'plop.', 130, 700, 1560, t, HIT['plop'] + .02, min(w0('acid', 99), HIT['plop'] + .8) - .03, 6, GRN, 0, i, .06); word(img, 'ACID!', 360, 540, 1560, t, w0('acid', 99), w0('excuse', 99) - .05, -7, GRN, jw('acid', 16) + 3, i, .10); word(img, 'EXCUSE ME!', 215, 545, 1590, t, w0('excuse', 99), 99, 4, WHT, 2, i, .10)
    if n == 'melt': word(img, 'TSSSSS!', 300, 560, 1560, t, HIT['melt'], 99, -6, GRN, jit('melt', 14) + 6, i, .10)
    if n == 'feel': word(img, 'NOTHING.', 240, 540, 1600, t, w0('nothing', 99), 99, 0, WHT, 0, i, .10)
    if n == 'dig': word(img, 'DIG!!!', 380, 560, 1540, t, w0('dig', T('dig') + .1), 99, -7, YEL, 14, i, .08)
    if n == 'house':
        word(img, 'BEDROOM!', 260, 540, 1600, t, w0('bed', HIT['bed'] + .1), HIT['pool'] - .02, -5, (255, 170, 90), jit('bed') + 1, i, .09); word(img, 'POOL!', 370, 540, 1570, t, w0('pool', HIT['pool'] + .1), HIT['disco'] - .02, 6, GRN, jw('pool') + 1, i, .09); word(img, 'DISCO!', 340, 540, 1580, t, w0('disco', HIT['disco'] + .1), HIT['wide'] - .02, -6, PNK, jw('disco') + 1, i, .09)
        if HIT['wide'] <= t < HIT['down']: a = t - HIT['wide']; word(img, 'PARTY!', 330, 540, 1600, t, w0('party', HIT['wide'] + .15), HIT['down'] - .02, 7 * np.sin(a * 7), (YEL, PNK, CYA, GRN)[int(a * 4) % 4], 3, i, .10)
        word(img, 'DEEPER...', 235, 560, 1620, t, w0('deep', HIT['down'] + .4), 99, -4, RED, 2, i, .12)
    if n == 'nerve': word(img, 'THE NERVE', 245, 545, 1610, t, w0('nerve', HIT['see']), 99, -4, GLD, jw('nerve', 12) + 2, i, .10)
    if n == 'boop':
        word(img, 'boop.', 110, 640, 1500, t, w0('boopw', HIT['boop'] - .35), HIT['boop'] - .02, 6, WHT, 0, i, .05)
        if t >= HIT['boop']: word(img, 'ZAP!!!', 400, 545, 1540, t, HIT['boop'], 99, -9, YEL, 26, i, .06)
    if n == 'scream' and t >= HIT['scr']: word(img, 'AAAAAAH!', 262, 545, 1600, t, HIT['scr'], 99, -5, (255, 236, 60), 18 * np.exp(-max(aft('scr'), 0) * .8) + 8, i, .08)
    if n == 'lord':
        word(img, 'UH OH.', 260, 540, 1600, t, w0('uh', T('lord') + .1), HIT['rise'] - .10, -4, WHT, 1, i, .09); word(img, 'THE LANDLORD!', 172, 545, 1610, t, w0('lord', HIT['rise'] + .1), HIT['say'] - .05, -5, RED, jw('lord', 14) + 2, i, .10); word(img, 'OPEN WIDE!', 222, 545, 1610, t, w0('open', HIT['say']), 99, 4, CYA, 1, i, .10)
    if n == 'drill': word(img, 'DRILL!', 350, 550, 1560, t, w0('drill', T('drill') + .1), w0('four', 99) - .03, -7, WHT, 10, i, .08); word(img, '400,000', 255, 545, 1478, t, w0('four', 99), w0('run', 99) - .03, -4, CYA, jw('four', 12) + 5, i, .10); word(img, 'SPINS A MINUTE', 146, 545, 1712, t, w0('four', 99) + .35, w0('run', 99) - .03, -4, WHT, 3, i, .10); word(img, 'RUN!!!', 390, 545, 1560, t, w0('run', 99), 99, -8, RED, 20, i, .07)
    if n in ('d1', 'd2', 'd3'): stamp(img, dict(d1='DRILLED.', d2='FILLED.', d3='SEALED.')[n], 565, 1590, t, w0(n, HIT['b' + n[1]]), dict(d1=YEL, d2=WHT, d3=CYA)[n], 268, dict(d1=-6, d2=5, d3=-6)[n])
    if n == 'd3' and t > HIT['b3'] + .45: a = t - HIT['b3'] - .45; star(img, 660, 800, 620, float(np.clip(1 - abs(a - .16) / .2, 0, 1)) * 1.2, a * 1.4)
    if n == 'city': word(img, '2 BILLION!', 228, 540, 1640, t, w0('n2', 99), w0('pick', 99) - .04, -5, YEL, jw('n2', 14) + 2, i, .10); word(img, 'PICK ONE!', 236, 540, 1640, t, w0('pick', 99), 99, 5, GRN, jw('pick', 16) + 2, i, .09)
    if n == 'brush': word(img, 'TOOTHBRUSH!', 196, 545, 1600, t, w0('tb', T('brush') + .6), HIT['wave'] - .02, -5, CYA, 8, i, .10); word(img, 'FWOOSH!', 262, 545, 1560, t, HIT['wave'], 99, -8, WHT, jit('wave', 18) + 5, i, .08)
    if n == 'gold':
        M_ = hp('c2_gold', f, (600, 1010, 80, 10)); a = aft('ting')
        if a >= 0: star(img, M_[0], M_[1], 760, float(np.clip(1 - abs(a - .14) / .24, 0, 1)) * 1.3, a * 1.2); word(img, 'ting!', 170, 760, 1560, t, HIT['ting'] + .02, 99, 7, GLD, 1, i, .07)
    if n == 'snore':
        word(img, 'A SNORE!', 270, 545, 1590, t, w0('snore', T('snore') + 1.3), w0('sub', 99) - .08, -5, CYA, jw('snore', 10) + 1, i, .10)
        for j in range(9):
            tt = T('snore') + .12 + j * .40; a = t - tt
            if 0 < a < 1.7 and t < HIT['dive']: hud.paste(img, T_(('Z',), 210, .10, (170, 215, 255)), 750 + 42 * np.sin(a * 2.6 + j) + 135 * a, 900 - 380 * a, .28 + .50 * a, float(min(1, a * 6) * ss(1.7, 1.15, a)), 16 * np.sin(a * 3 + j))
        t >= w0('sub', 99) and pill(img, t, w0('sub', 99))
    captions(img, t)
