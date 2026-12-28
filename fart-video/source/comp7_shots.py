# ------------------------------------------------------------------ overlays
def level(t):
    """the fart-o-meter, 0..1"""
    h = HIT; P = [(h['burp'], .0), (h['burp'] + .2, .12), (h['evil'], .14), (h['evil'] + .2, .22), (h['go'], .24), (h['go'] + .25, .36), (h['ok'], .40), (h['ok'] + .2, .48), (h['cln'], .50), (h['cln'] + .15, .62), (h['slam'], .64), (h['slam'] + .15, .74), (T('blood'), .75), (T('breath'), .72), (h['puf'], .72), (h['puf'] + .5, .66), (T('hold'), .70), (HCUT[0], .80), (HCUT[1], .88), (HCUT[2], .95), (HUSH, 1.)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


KICK = ('burp', 'evil', 'go', 'ok', 'cln', 'slam')
def draw_tank(img, t, i):
    a0, a1 = HIT['burp'] + .12, HIT['blast'] + .35
    if not a0 <= t < a1 or HUSH <= t < HIT['blast']: return
    s = t - a0; v = level(t); hot = float(ss(.75, 1.0, v)); q = rng(i, 3); k = max([np.exp(-(t - HIT[x]) * 8) for x in KICK if t >= HIT[x]] + [np.exp(-(t - x) * 8) for x in HCUT if t >= x], default=0.); e = t - HIT['blast']; g = tank(v, t, k, hot, min(1, max(0, e) * 30)); sc = hud.pop(s, .2, .3) * (1 + .20 * k); j = 5 * hot + 10 * k; x, y, r = 122 + q.normal(0, j), 1165 + q.normal(0, j), q.normal(0, hot * 1.2 + 2 * k)
    if e > 0: x -= 900 * e; y += -2600 * e + 5000 * e * e; r -= 900 * e; sc *= 1 + 1.2 * e; p_ = (g.shape[0] - g.shape[1]) // 2; g = np.pad(g, ((0, 0), (p_, p_), (0, 0)))
    hud.paste(img, g, x, y, sc, 1., r)


#=====
LIFT = ('lift', 'full', 'breath', 'hold', 'pip', 'boom', 'after', 'who', 'fact')
def CAPY(t):
    n = shot(min(int(t * FPS + 1e-6), NF - 1))[0]; return {'open': 385, 'lift': 245, 'full': 245, 'hold': 245, 'pip': 245, 'boom': 245, 'after': 245, 'who': 245, 'fact': 245, 'breath': 300, 'next': 350, 'flap': 350}.get(n, 330)
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X else dflt
DFL = json.load(open(f'{HERE}/deflick.json'))['g6'] if os.path.exists(f'{HERE}/deflick.json') else None
GR = {'open': dict(sat=1.16, con=.34), 'beans': dict(sat=1.20, con=.32), 'bugs': dict(sat=1.16, con=.32), 'evil': dict(sat=1.12, con=.34), 'ride': dict(sat=1.16, con=.36), 'clench': dict(sat=1.16, con=.36), 'burst': dict(sat=1.16, con=.34), 'blood': dict(sat=1.12, con=.32), 'flap': dict(sat=1.14, con=.32), 'next': dict(sat=1.16, con=.34)}
def puffs(img, t, L, seed=2, **kw):
    """L: list of (x, y, r) in screen pixels with strength; one cloud map from many puffs"""
    d = np.zeros((smoke.h, smoke.w), np.float32)
    for x, y, r, a in L:
        if a > .02 and r > 4: d = 1 - (1 - d) * (1 - a * np.clip(blob(x / 8, y / 8, r / 8), 0, 1))
    return cloud(img, t, d, seed=seed, **kw)


def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k; L_ = K / FPS
    img = src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .22; wp = (0, 0); X = hp(d, f)

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    def buzz_(a): nonlocal dx, dy, r; dx += a * np.sin(t * 97); dy += a * np.cos(t * 83); r += .045 * a * np.sin(t * 61)
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]; dec = lambda h, w: np.exp(-max(aft(h), 0) * w) * (aft(h) >= 0)
    inn = lambda a, m=4: a * max(0, 1 - k / m) ** 2; out = lambda a, m=4: a * max(0, 1 - end / m) ** 2
    if n == 'open':
        a = aft('tiny'); fw = t - EV.get('fart', .8); e_ = np.exp(-max(fw, 0) * 7) * (fw >= 0); z = 1.05 + .06 * dec('land', 7) + .13 * e_ + .03 * dec('tiny', 9); hit(HIT['land'], 40, 8); hit(EV.get('fart', .8), 64, 7); hit(HIT['tiny'], 14, 12); buzz_(1); ub = .20 * np.exp(-k / 4) + .10 * e_ + out(.30, 5); ca = 1.5 + 6 * e_ + 4 * dec('land', 7) + out(5)
    elif n == 'lift':
        ub = .22 * np.exp(-k / 2.5) + out(.26, 5); z = 1.03; hit(HIT['opn'] + .5, 20, 9); ca = 1
        for j, p_ in enumerate(PUSH[:4]): e_ = np.exp(-max(t - p_, 0) * 9) * (t >= p_); z += .09 * e_; hit(p_, 40, 9); ca += 5 * e_; ub += .16 * np.exp(-abs(t - p_ + .06) * 30)
        cy = 860
    elif n == 'beans': a = aft('bland'); z = 1.04 + .12 * dec('bland', 7) + .07 * dec('aval', 7); hit(HIT['bland'], 90, 6.5); hit(HIT['aval'], 46, 5); buzz_(1 + 6 * on('aval')); ub = .20 * np.exp(-k / 2.5) + .10 * dec('bland', 8) + out(.30, 5); ca = 1.5 + 6 * dec('bland', 6); fl = .10 * dec('bland', 14); flc = (1, .8, .6)
    elif n == 'bugs': a = aft('burp'); g_ = float(ss(-.6, 0, a)) * (a < 0); buzz_(1 + 6 * g_ + 5 * dec('burp', 3)); z = 1.04 + .05 * g_ + .16 * dec('burp', 6); hit(HIT['burp'], 105, 5.5); ub = .22 * np.exp(-k / 2.5) + .16 * dec('burp', 6) + out(.30, 5); ca = 1.5 + 8 * dec('burp', 5); fl = .16 * dec('burp', 12); flc = (.7, 1, .4); cy = 1000
    elif n == 'evil': a = aft('evil'); z = 1.04 + .15 * dec('evil', 6.5); hit(HIT['evil'], 110, 5); buzz_(1 + 4 * (a > 0)); ub = .22 * np.exp(-k / 2.5) + .18 * float(ss(-.16, 0, a)) * (a < 0) + .16 * dec('evil', 6) + out(.30, 5); ca = 1.5 + 10 * dec('evil', 5) + 2 * (a > 0); fl = .16 * dec('evil', 12); flc = (1, .2, .15)
    elif n == 'ride':
        a, b, c_ = aft('go'), aft('chk'), aft('ok'); g = float(ss(0, .25, a) * ss(0, -.3, b)); buzz_(1 + 6 * g + 5 * dec('ok', 4)); ub = .20 * np.exp(-k / 2.5) + .085 * g + .16 * dec('go', 5) + .10 * dec('chk', 7) + (.05 + .12 * float(ss(.2, .8, c_))) * (c_ > .15) + out(.30, 5); z = 1.05 + .10 * dec('go', 6) + .12 * dec('chk', 7) + .10 * dec('ok', 7); hit(HIT['go'], 70, 6); hit(HIT['chk'], 84, 6.5); hit(HIT['ok'], 60, 7); ca = 1.5 + 4 * g + 7 * dec('chk', 6) + 5 * dec('ok', 6); cx, cy = np.clip(X[0], 300, 780), np.clip(X[1], 600, 1300)
        if on('ok'): fl = .16 * dec('ok', 10); flc = (.4, 1, .4)
    elif n == 'full': a = aft('cln'); g_ = float(ss(-.9, 0, a)) * (a < 0); buzz_(1 + 5 * g_ + 7 * (a >= 0)); z = 1.04 + .05 * g_ + .16 * dec('cln', 7); hit(HIT['cln'], 100, 6); ub = .20 * np.exp(-k / 2.5) + .12 * dec('cln', 8) + out(.26, 4); ca = 1 + 8 * dec('cln', 6)
    elif n == 'clench': a = aft('slam'); z = 1.05 + .17 * dec('slam', 6.5); hit(HIT['slam'], 120, 5.5); buzz_(2 + 5 * (a > 0)); ub = .20 * np.exp(-k / 2.5) + .06 * (a < 0) + .14 * dec('slam', 7) + out(.26, 4); ca = 2 + 9 * dec('slam', 6); fl = .14 * dec('slam', 14); flc = (1, .6, .5)
    elif n == 'blood': ub = .26 * np.exp(-k / 3) + .035 + out(.28, 5); buzz_(3); z = 1.06; ca = 3; r += 1.2 * np.sin(q * 5)
    elif n == 'breath': a = aft('puf'); z = 1.05 + .06 * dec('puf', 6); hit(HIT['puf'], 26, 8); buzz_(2 * (a < 0) + .5); ub = .22 * np.exp(-k / 2.5) + out(.20, 4); ca = 1 + 3 * dec('puf', 5)
    elif n == 'hold':
        c_ = sum(t >= x for x in HCUT); T0 = ([T('hold')] + HCUT)[c_]; u = t - T0; pw = (1, 1.4, 1.9, 2.4)[c_]; z = 1.05 + .10 * np.exp(-u * 8) + .05 * u; hit(T0, 40 * pw, 7); buzz_(3 * pw); ub = .20 * np.exp(-u * FPS / 2.5) + .02 * c_; ca = 1.5 + 2 * c_ + 5 * np.exp(-u * 7)
    elif n == 'pip': z = 1.05 + .035 * q; ub = .06 * np.exp(-k / 2); ca = .5; hit(HIT['pip'], 7, 14)
    elif n == 'burst': a = aft('bst'); ub = .08 + .26 * float(ss(0, .15, a)) + out(.4, 4); buzz_(8 + 16 * (a > 0)); z = 1.08; ca = 5; hit(HIT['bst'], 60, 5); fl = .10 * float(ss(.12, .32, a)); flc = (.55, 1, .25)
    elif n == 'boom': a = aft('blast'); hit(HIT['blast'], 150, 3.2); buzz_(4 + 22 * np.exp(-max(a, 0) * 1.7)); z = 1.09 + .20 * dec('blast', 5); ub = .02 + .30 * dec('blast', 5) + .10 * (a < 0); ca = 3 + 12 * dec('blast', 2.4); fl = .10 * dec('blast', 9); flc = (.55, 1, .25); cy = 1250
    elif n == 'after': a = aft('fall'); z = 1.04; ca = .6; hit(EV.get('clonk', HIT['fall'] + .95), 46, 8); ub = out(.10, 3)
    elif n == 'flap': z = 1.04; ub = .20 * np.exp(-k / 2.5) + out(.20, 4); buzz_(2); ca = 1.2
    elif n == 'who': a, b = aft('look'), aft('oops'); z = 1.04 + .06 * dec('look', 7) + .09 * dec('oops', 7); ca = .8 + 4 * dec('look', 7) + 5 * dec('oops', 6); ub = .18 * np.exp(-k / 2.5) + .16 * np.exp(-abs(b + .26) * 14) + out(.18, 4); hit(HIT['oops'], 34, 8); hit(HIT['look'], 30, 9)
    elif n == 'fact':
        z = 1.04; ca = .8; ub = .18 * np.exp(-k / 2.5) + out(.12, 3)
        for j, p_ in enumerate(TOOTS): e_ = np.exp(-max(t - p_, 0) * 9) * (t >= p_); z += (.035 if j < 4 else .10) * e_; hit(p_, 18 if j < 4 else 80, 8); ca += 3 * e_
    elif n == 'next': a = aft('dive'); u = float(ss(-.4, .8, a)); ub = .24 * np.exp(-k / 2.5) + .12 * u; z = 1.05; buzz_(1 + 3 * u); ca = 1.2 + 3 * u; hit(T('next') + .02, 30, 7)
    if n == 'next': img = img * (.80 + .16 * float(ss(-.3, .3, aft('dive'))))
    if n in ('after', 'who', 'fact'): img = np.clip(img, 0, 1) ** .84
    G_ = dict(GR.get(n, dict(sat=1.15, con=.32)))
    if n == 'ride' and DFL: w_ = float(ss(-.35, -.05, aft('go')) * ss(.35, -.05, aft('chk'))); img = img * (1 - w_ + w_ * DFL['g'][min(f, len(DFL['g']) - 1)] ** .4545); G_['sat'] -= .05 * w_; G_['con'] -= .08 * w_
    img = grade(img, **G_)
    if n == 'ride':   # flash safety: no swings of pure red while the folds rush past
        w_ = float(ss(-.45, -.15, aft('go')) * ss(.45, .10, aft('chk')))
        if w_ > 0: L = np.clip(img, 0, 1); L = np.where(L <= .04045, L / 12.92, ((L + .055) / 1.055) ** 2.4); e_ = np.maximum(0, L[..., 0] - L[..., 1] - L[..., 2]); d_ = (e_ - .36 * (1 - np.exp(-e_ / .36))) * w_; L = np.clip(L + d_[..., None] * np.array([-.30, -.02, .72], np.float32), 0, 1); img = np.where(L <= .0031308, L * 12.92, 1.055 * np.maximum(L, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
    if n == 'pip': u = float(ss(0, .25, q)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .62) * .80, u); img = vig(img, (0, 0, .02), .62 * u, .42)
    if n == 'hold': img = vig(img, (.95, .03, .02), (.10 + .12 * sum(t >= x for x in HCUT)) * (.72 + .28 * np.sin(t * 13)), .46)
    # light drawn into the scene
    if n == 'bugs' and on('burp'): lines(img, i, 40, (.75, 1., .45), .42 * dec('burp', 3.4), 540, 1000, 330)
    if n == 'ride': lines(img, i, 40, (1, .9, .8), .36 * float(ss(0, .2, aft('go')) * ss(0, -.25, aft('chk'))), cx, cy, 380)
    if n == 'clench' and on('slam'): lines(img, i, 40, (1, .85, .7), .42 * dec('slam', 3.4), 540, 960, 330)
    if n == 'full' and on('cln'): lines(img, i, 40, (1, 1, 1), .40 * dec('cln', 3.6), 540, 940, 420)
    if n == 'burst': lines(img, i, 60, (.8, 1., .5), .5 * float(ss(-.05, .1, aft('bst'))), 540, 960, 240)
    if n == 'ride' and on('chk') and not on('ok'):          # the scanner: a red line sweeps up and down over the bubble
        e_ = aft('chk'); y0 = X[1] + X[2] * 1.05 * np.sin(e_ * 4.4 - 1.57); m = np.exp(-((YY - y0) / 7) ** 2) * .95 + np.exp(-((YY - y0) / 46) ** 2) * .30; m = m * ss(X[2] * 2.3, X[2] * 1.6, np.abs(XX - X[0])); img = img + m[..., None] * np.array([1., .10, .06], np.float32)
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1 if k < 6 else -1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03)
    # gas
    if n == 'lift' and t < HIT['opn'] + .1: pass
    if n == 'breath' and on('puf'):
        a = aft('puf'); M_ = hp('g2_mouth', f, (420, 1180, 90, 10)); img = puffs(img, t, [(M_[0] - 760 * (1 - np.exp(-(a - .13 * j) * 1.5)) * (.75 + .07 * j), M_[1] - 45 + (100 - 45 * j) * (1 - np.exp(-(a - .13 * j) * 1.6)) - 60 * (a - .13 * j) ** 2, 55 + 420 * (1 - np.exp(-(a - .13 * j) * 1.9)), .80 * np.exp(-(a - .13 * j) * .5) * min(1, (a - .13 * j) * 12)) for j in range(7) if a > .13 * j], rise=10, top=.9)
    if n == 'pip' and on('pip'): a = aft('pip'); img = puffs(img, t, [(560, 1640 - 120 * a, 40 + 130 * a, .75 * np.exp(-a * 1.8) * min(1, a * 10))], top=.7)
    if n == 'boom':
        a = max(aft('blast'), 0); R_ = 205 + 75 * (1 - np.exp(-a * 9)); b_ = np.clip(blob(67, 215, R_), 0, 1) * np.exp(-max(a - .16, 0) * 2.9); lo = np.clip((smoke.yy - (150 - 6 * a)) / 90, 0, 1) * (.95 - .10 * a) * min(1, .55 + a * 6); sd = np.clip((np.abs(smoke.xx - 67) - 38) / 30, 0, 1) * .55 * np.exp(-max(a - .3, 0) * 1.5) * min(1, a * 5); img = cloud(img, t, np.maximum(np.maximum(b_, lo), sd).astype(np.float32), rise=70, grow=.9 * (1 - np.exp(-a * 3)), cy=215)
    if n in ('after', 'who', 'fact'):
        g_ = {'after': .86 - .06 * q, 'who': .66 - .05 * q, 'fact': .44}[n]; y_ = {'after': 162, 'who': 176, 'fact': 188}[n]
        if n == 'who' and t > HIT['oops'] - .3: y_ += 26 * float(ss(-.3, 0, aft('oops')))
        img = cloud(img, t, np.clip((smoke.yy - y_) / 70, 0, 1) * g_, rise=12, top=.92)
    if n == 'who' and on('oops'): a = aft('oops') - .10; a > 0 and (img := puffs(img, t, [(560 + 40 * a, 1760 - 160 * a, 90 + 360 * a, .9 * np.exp(-a * 1.2) * min(1, a * 9))], seed=3))
    if n == 'fact':
        L2 = []
        for j, p_ in enumerate(TOOTS):
            a = t - p_ - .47 * (j == 4); F_ = hp('g2_' + ('teen', 'curl', 'boss', 'gran', 'gran')[j % 5], f, (540, 900, 150, 10)); b_ = 1 + 1.3 * (j == 4)
            if 0 < a < 1.6: L2.append((F_[0] + (-60 if F_[0] < 540 else 60) * a, min(F_[1] + 620, 1640) - 90 * a, (70 + 260 * (1 - np.exp(-a * 3))) * b_, .92 * np.exp(-a * 1.7) * min(1, a * 14)))
        if L2: img = puffs(img, t, L2, seed=3)
    if n == 'flap':
        P_ = []; FH = float(CUE['FHZ']); a = q - .25
        for j in range(int(max(a, 0) * FH) + 1):
            e_ = a - (j + .25) / FH
            if 0 < e_ < 1.1: Y_ = hp('g8', f - int(e_ * FPS), (330, 1250, 120, 10)); v_ = np.array([Y_[0] - 700, Y_[1] - 700.]); v_ /= np.linalg.norm(v_) + 1e-6; P_.append((Y_[0] + v_[0] * 700 * (1 - np.exp(-e_ * 2.4)), Y_[1] + v_[1] * 700 * (1 - np.exp(-e_ * 2.4)), 70 + 330 * (1 - np.exp(-e_ * 2.6)), .95 * np.exp(-e_ * 1.9) * min(1, e_ * 12)))
        if P_: img = puffs(img, t, P_, rise=14, top=.9)
    if n == 'burst' and aft('bst') > 0: a = aft('bst'); img = cloud(img, t, np.clip(1.1 - np.hypot(smoke.xx - 67, smoke.yy - 120) / (12 + 420 * a), 0, 1) ** .8, grow=2 * a, rise=10, top=.8 - .25 * min(1, a * 5))
    if n == 'open' and t < .75: R_ = -45 + 330 * float(ss(-.04, .62, t)); img = cloud(img, t, np.clip((np.hypot((smoke.xx - 67) * 1.25, smoke.yy - 124) - R_) / 45, 0, 1), grow=1.5 * t, cy=124, rise=18)
    if n == 'next' and t > DUR - .85: a = t - (DUR - .85); u = min(1., a / .80); img = cloud(img, t - DUR, np.clip((smoke.yy - (262 - 330 * u ** 1.25)) / 70, 0, 1), rise=18)
    img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    if n == 'bugs' and aft('burp') > .05: a = aft('burp') - .05; img = lens(img, splat_map(31, 7, 30, 84, 3), (.55, 1., .15), .30, min(1, .4 + a * 8) * float(ss(1.7, 1.0, a)), 110 * a * a + 30 * a, .12)
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.2))
    img = finish(img, i, .75, top=top, bl=.40)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


#=====
def stamp(img, s, x, y, t, t0, col, size=200, rot=-10):
    """rubber stamp with a frame"""
    if t < t0: return
    u = min(1, (t - t0) / .10); g = T_((s,), size, .10, col); hud.paste(img, g, x, y, 1 + 1.6 * (1 - u) ** 2, min(1, .3 + u), rot)


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2]); f = shot(i)[2]; aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); L_ = K / FPS; GRN, RED, YEL, PNK, WHT = (150, 255, 60), (255, 60, 40), (255, 214, 10), (255, 120, 190), (255, 255, 255); w0 = lambda e, d: EV.get(e, d)
    draw_tank(img, t, i)
    if t < T('lift') - .001: hud.badge(img, t)
    if n == 'open':
        you(img, X[0], X[1], X[2], q, .10, HIT['tiny'] - .05, -1, 1, by_=1345 - 760 * float(ss(w0('fart', .8) - .06, w0('fart', .8) + .10, t))); fw = w0('fart', .8); word(img, 'FART', 390, 540, 1560, t, fw, HIT['tiny'] + .02, -7, GRN, 14 * np.exp(-max(t - fw, 0) * 5) + 2, i, .10); word(img, 'poot.', 105, 760, 1500, t, HIT['tiny'] + .03, w0('sorry', 9) - .03, 6, WHT, 2, i, .06); word(img, 'SORRY.', 190, 540, 1590, t, w0('sorry', 99), 99, 0, WHT, 0, i, .10)
    if n == 'lift':
        for j, (nm, s_, c_) in enumerate((('teen', 'HIM?', YEL), ('boss', 'HIM?', (255, 150, 40)), ('curl', 'HER?', PNK), ('gran', 'GRANDMA?', GRN))):
            p0, p1 = PUSH[j] - .04, PUSH[j + 1] - .05
            word(img, s_, 330 if j < 3 else 235, 540, 1540, t, p0, p1, (-7, 7, -7, 5)[j], c_, 3, i, .08)
    if n == 'beans': word(img, 'BEANS', 380, 540, 1530, t, w0('beans', HIT['bland']), 99, -6, RED, 14 * np.exp(-max(t - w0('beans', HIT['bland']), 0) * 5), i, .10)
    if n == 'bugs': word(img, 'BUUURP!', 285, 560, 1560, t, HIT['burp'], HIT['burp'] + 1.15, -7, GRN, jit('burp', 16) + 3, i, .10)
    if n == 'evil':
        nn = w0('n99', T('evil') + .5); word(img, '99%', 380, 540, 1540, t, nn, w0('n1', HIT['evil'] - .6) - .02, -5, GRN, 2, i, .10); word(img, '1%', 420, 540, 1540, t, w0('n1', HIT['evil'] - .6), HIT['evil'] - .01, 4, YEL, 3, i, .10); word(img, 'EVIL!', 380, 560, 1560, t, HIT['evil'], 99, -7, RED, jit('evil', 18) + 4, i, .10)
    if n == 'ride':
        word(img, 'WHOOSH!', 255, 560, 1560, t, HIT['go'] + .02, HIT['go'] + 1.3, -7, YEL, 8, i, .10); you(img, X[0], X[1], X[2], q, .05, HIT['go'] - T('ride') - .1, -1, 1)
        hk = HIT['chk']; word(img, 'STOP!', 340, 540, 1560, t, w0('halt', hk), w0('halt', hk) + .75, -6, RED, 14 * np.exp(-max(t - w0('halt', hk), 0) * 5), i, .10); u_ = (t - hk) * 1.6 % 1
        if w0('halt', hk) + .8 <= t < HIT['ok'] - .02: word(img, 'SCANNING' + '.' * (1 + int((t - hk) * 4) % 3), 130, 540, 1600, t, w0('halt', hk) + .8, 99, 0, (255, 110, 90), 0, i, .08)
        stamp(img, 'GAS: OK!', 610, 1560, t, HIT['ok'], GRN, 250, -9)
    if n == 'full': word(img, 'CLENCH!', 295, 560, 1560, t, HIT['cln'], 99, -6, YEL, jit('cln', 16) + 5, i, .10)
    if n == 'clench': word(img, 'BONK!', 340, 570, 1530, t, HIT['slam'], 99, -8, RED, jit('slam', 18) + 2, i, .10)
    if n == 'blood': word(img, 'SNEAKY...', 215, 560, 1580, t, w0('sneak', T('blood') + .6), 99, -5, GRN, 1, i, .12)
    if n == 'breath': word(img, 'EWWW!', 320, 600, 1590, t, w0('eww', HIT['puf'] + .5), 99, -7, GRN, 4, i, .10)
    if n == 'hold':
        S_ = [('HOLD IT', 210, YEL), ('HOLD IT!', 250, (255, 140, 30)), ('HOLD IT!!', 290, RED), ('HOLD IIIT!!!', 235, RED)]; c_ = sum(t >= x for x in HCUT); T0 = ([T('hold') + .02] + HCUT)[c_]; s_, z_, cl = S_[c_]; word(img, s_, z_, 560, 1590, t, T0, 99, (-5, 5, -6, 0)[c_], cl, 3 + 3 * c_, i, .09)
    if n == 'pip': word(img, 'pip.', 84, 620, 1590, t, HIT['pip'] + .02, HIT['pip'] + 1.1, 5, WHT, 0, i, .05)
    if n in ('burst', 'boom'):
        a = t - HIT['bst']; 
        if a >= 0: s_ = 'BRAAAAAP!'; word(img, s_, 238 if n == 'boom' else 200, 550, 1540, t, HIT['bst'], 99, -8, YEL if int(a * 6) % 2 and False else (255, 236, 60), 22 * np.exp(-max(aft('blast'), 0) * 1.6) + 6, i, .10)
    if n == 'after': pass
    if n == 'flap':
        FH = float(CUE['FHZ']); a = q - .25
        for j in range(int(max(a, 0) * FH) + 1):
            tt = T('flap') + .25 + (j + .15) / FH; x_, y_, r_ = ((300, 1540, -10), (760, 1440, 8), (540, 1640, -4))[j % 3]; word(img, 'FLAP', 170, x_, y_, t, tt, tt + .50, r_, (YEL, PNK, GRN)[j % 3], 0, i, .07)
    if n == 'who':
        word(img, 'WHO DID IT?', 215, 540, 1580, t, w0('who', T('who') + .4), HIT['oops'] - .32, -5, YEL, 2, i, .10); G_ = hp('g2_gran', f, (540, 900, 200, 10)); word(img, 'OOPS!', 260, 560, 1600, t, HIT['oops'] + .02, w0('gma', 99) - .02, -6, PNK, jit('oops', 10), i, .10); word(img, 'GRANDMA?!', 212, 545, 1600, t, w0('gma', 99), 99, -6, RED, 16 * np.exp(-max(t - w0('gma', 99), 0) * 5) + 3, i, .10)
    if n == 'fact':
        c_ = sum(t >= x for x in TOOTS); v = (1, 7, 13, 19, 25)[min(c_, 4)] if t < w0('thirty', TOOTS[4]) else 30
        if t >= w0('n25', 99) and v < 25: v = 25
        l_ = [x for x in TOOTS if x <= t] + ([w0('thirty', 99)] if t >= w0('thirty', 99) else []); e_ = np.exp(-(t - max(l_)) * 8) if l_ else 0; hud.paste(img, T_((str(v),), 330, .12, RED if v == 30 else GRN if v == 25 else WHT), 540, 1530, (1 + .28 * e_) * hud.pop(q, .15, .3) if q > .02 else .01, 1., -4); hud.paste(img, T_(('A DAY',) if v < 30 else ('AND COUNTING',), 105, .12, YEL), 540, 1742, hud.pop(q, .15, .3) if q > .02 else .01, 1., -4)
    if n == 'next': word(img, 'A CAVITY!', 250, 560, 1560, t, w0('cav', T('next') + 1.4), w0('sub', 99) - .1, -6, YEL, 12 * np.exp(-max(t - w0('cav', 9), 0) * 5), i, .10); t >= w0('sub', 99) and pill(img, t, w0('sub', 99))
    captions(img, t)
