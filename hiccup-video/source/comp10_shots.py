@lru_cache(1)
def hazemap():
    from scipy.ndimage import gaussian_filter
    q = np.random.default_rng(8); f = lambda k: gaussian_filter(q.normal(size=(480, 270)), k, mode='wrap').astype(np.float32); a, b = f(9), f(4.5); return a / a.std() + .5 * b / b.std()
def haze(img, k, t):
    """hot air shimmers: the picture wobbles in rising waves, k pixels"""
    if k < .5: return img
    m = hazemap(); a = np.roll(m, -int(t * 520) % 480, 0); b = np.roll(m[::-1], -int(t * 380 + 100) % 480, 0); up = lambda x: cv2.resize(cv2.GaussianBlur(x, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_LINEAR); return cv2.remap(img, np.clip(XX + up(a) * k, 0, W - 1), np.clip(YY + up(b) * k * .7, 0, H - 1), cv2.INTER_LINEAR)


# ------------------------------------------------------------------ overlays
HICS = sorted([(HIT['slam'], 1), (HIT['cards'], 2), (HIT['cake'], 3), (HIT['boom'], 4)])
def draw_count(img, t, i):
    """the hiccup counter: comes in with the slam, gets kicked at every hiccup, flies off with the big one; back for the man with 68 years of them"""
    a0, a1 = HIT['slam'] - .02, HIT['boom'] + .55; m0, m1 = T('man') + .10, T('doc') - .02; q = rng(i, 3)
    if m0 <= t < m1:
        s = t - m0; hp_ = [x for x in HIT['hops'] if x <= t]; k = np.exp(-(t - hp_[-1]) * 8) if hp_ else 0.; u = float(np.clip((t - HIT['hops'][0]) / max(.1, HIT['hops'][-1] - HIT['hops'][0]), 0, 1)); v = 5 + 9994 * u ** 1.6 if u > 0 else 4; g = counter(v, t, k, float(0 < u < 1)); hud.paste(img, g, 205 + q.normal(0, 7 * u + 6 * k), 1190 + q.normal(0, 7 * u + 6 * k), .98 * hud.pop(s, .2, .3) * (1 + .12 * k), 1., q.normal(0, 2 * u + 2 * k)); return
    if not a0 <= t < a1 or HUSH <= t < HIT['boom']: return
    v = 0.; k = 0.
    for x, n_ in HICS:
        if t >= x: v = n_ - 1 + float(ss(0, .12, t - x)); k = np.exp(-(t - x) * 7)
    e = t - HIT['boom']; x, y, r, sc = 205 + q.normal(0, 10 * k), 1190 + q.normal(0, 10 * k), q.normal(0, 3 * k), .98 * hud.pop(t - a0, .16, .3) * (1 + .22 * k)
    if e > .10: e -= .10; x -= 1500 * e; y += -2700 * e + 5200 * e * e; r -= 900 * e; sc *= 1 + 1.4 * e
    hud.paste(img, counter(v, t, k), x, y, sc, 1., r)


#=====
CAPS_Y = dict(open=425, hold=300, boom=300, tip=300, man=300, why=1190)
def CAPY(t): return CAPS_Y.get(shot(min(int(t * FPS + 1e-6), NF - 1))[0], 330)
@lru_cache(1)
def sodatex():
    from scipy.ndimage import gaussian_filter
    q = np.random.default_rng(3); h, w = 1200, 540; m = np.zeros((h, w), np.float32)
    for _ in range(420):
        x, y, rr = q.uniform(0, w), q.uniform(0, h), float(np.exp(q.normal(1.9, .7))); g = q.uniform(.35, 1.)
        for oy in (-h, 0, h): cv2.circle(m, (int(x), int(y + oy)), int(rr), float(g * .45), -1, cv2.LINE_AA); cv2.circle(m, (int(x), int(y + oy)), int(rr), float(g), 1, cv2.LINE_AA); cv2.circle(m, (int(x - rr * .35), int(y + oy - rr * .35)), max(1, int(rr * .22)), 1., -1, cv2.LINE_AA)
    n = gaussian_filter(q.normal(size=(h, w)), 60, mode='wrap'); return m, (n / n.std()).astype(np.float32)
def dive(img, u, hole, i):
    """the camera goes through the green soda. hole False: green grows from the middle (u 0..1); True: green opens from the middle"""
    m, n = sodatex(); s = i * 46 % 1200; m = cv2.resize(np.roll(m, -s, 0)[:960], (W, H), interpolation=cv2.INTER_LINEAR); n = cv2.resize(np.roll(n, -s // 2, 0)[:960], (W, H), interpolation=cv2.INTER_LINEAR)
    d = np.hypot(XX - 540, (YY - 960) * .72) / 900 + .07 * n; a = ss(u * 1.45 - .16, u * 1.45, d); a = a if hole else 1 - a; a = a[..., None].astype(np.float32); edge = np.exp(-((d - u * 1.45 + .08) / .05) ** 2)[..., None]
    g = np.array((.10, .60, .04), np.float32) * (1 + .22 * n[..., None]) + np.array((.55, .95, .35), np.float32) * m[..., None] * .55; return np.clip(img * (1 - a) + g * a + edge * np.array((.35, .8, .15), np.float32) * .5 * (0 < u < 1), 0, 1.2)
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X and X[int(np.clip(f, 0, len(X) - 1))] else dflt


GR = {'open': dict(sat=1.16, con=.30), 'belly': dict(sat=1.14, con=.30), 'zap': dict(sat=1.16, con=.32), 'boom': dict(sat=1.18, con=.32), 'tip': dict(sat=1.10, con=.32), 'man': dict(sat=1.16, con=.32), 'doc': dict(sat=1.18, con=.34), 'suck': dict(sat=1.14, con=.28), 'free': dict(sat=1.16, con=.30)}
w0 = lambda e, d=99: EV.get(e, d)
SIDE = lru_cache(None)(lambda n: (lambda i: (lambda s_: 1 if hp(s_[1], s_[2] + 8)[0] < 540 else -1)(shot(i)))(int(T(n) * FPS + 2)))      # a label stays on one side for the whole shot


def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k; L_ = K / FPS
    img = src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .24; wp = (0, 0); X = hp(d, f); hz = 0.; fh = 0.; fa = 1.

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    def buzz_(a): nonlocal dx, dy, r; dx += a * np.sin(t * 97); dy += a * np.cos(t * 83); r += .045 * a * np.sin(t * 61)
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]; dec = lambda h, w: np.exp(-max(aft(h), 0) * w) * (aft(h) >= 0); dw = lambda e, w: np.exp(-max(t - w0(e), 0) * w) * (t >= w0(e))
    inn = lambda a, m=4: a * max(0, 1 - k / m) ** 2; out = lambda a, m=4: a * max(0, 1 - end / m) ** 2
    if n == 'open': a = aft('hic0'); u = float(ss(-.5, 0, a)) * (a < 0); buzz_(1 + 5 * u); hit(HIT['cold'], 95, 7); hit(HIT['hic0'], 150, 5); z = 1.04 + .05 * u + .12 * dec('cold', 7) + .20 * dec('hic0', 6); ub = .04 * u + .13 * dec('cold', 8) + .28 * dec('hic0', 6) + out(.34, 5); ca = 1 + 3 * u + 6 * dec('cold', 6) + 9 * dec('hic0', 5); top = .16; fl = .03 * dec('hic0', 14); hit(w0('air', .8), 22, 8)
    elif n == 'soda': a = aft('fast'); wp = (inn(900), 0); buzz_(1 + 4 * (a > 0)); hit(HIT['fast'], 70, 6); z = 1.04 + .12 * dec('fast', 6); ca = 1.5 + 6 * dec('fast', 5); ub = .10 * dec('fast', 7) + out(.12, 9); z += .10 * float(ss(-9, 0, -end))
    elif n == 'belly': a = aft('bump'); ub = .16 * np.exp(-k / 5) + .16 * dec('bump', 6); z0_ = .14 * np.exp(-k / 4) + out(.24, 4); buzz_(1.5); hit(w0('ball'), 40, 7); hit(HIT['bump'], 120, 5); z = 1.04 + z0_ + .06 * dw('ball', 6) + .16 * dec('bump', 6); ca = 1.5 + 8 * dec('bump', 5)
    elif n == 'zap': a = aft('zap'); ub = .20 * np.exp(-k / 2.5) + .16 * dec('yank', 6) + out(.34, 5); hit(HIT['zap'], 100, 5); hit(HIT['yank'], 150, 5); buzz_(2 + 8 * dec('zap', 1.)); z = 1.05 + .10 * dec('zap', 6) + .18 * dec('yank', 6); ca = 2 + 8 * dec('zap', 4) + 9 * dec('yank', 5); fl = .16 * dec('zap', 13); flc = (1, .85, .35)
    elif n == 'suck': ub = .26 * np.exp(-k / 3) + .09 + .10 * dw('whoa', 5); buzz_(6); z = 1.07 + .05 * dw('whoa', 6); ca = 4 + 3 * dw('whoa', 5); r += 2.0 * np.sin(q * 6); hit(w0('whoa'), 50, 6)
    elif n == 'gate': a = aft('slam'); u = float(ss(-.8, 0, a)) * (a < 0); ub = .22 * np.exp(-k / 2.5) + .06 * u + .26 * dec('slam', 6) + out(.24, 4); buzz_(2 + 5 * u); hit(HIT['slam'], 165, 4.8); z = 1.10 + .03 * u + .22 * dec('slam', 6); fl = .14 * dec('slam', 14); ca = 2 + 11 * dec('slam', 5); hit(w0('thehic'), 34, 8); z += .06 * dw('thehic', 8)
    elif n == 'cards': wp = (inn(900), 0); hit(HIT['cards'], 110, 5.5); z = 1.04 + .15 * dec('cards', 6); ub = .14 * dec('cards', 6) + out(.24, 4); ca = 1 + 8 * dec('cards', 5); buzz_(1)
    elif n == 'cake': wp = (0, inn(900)); hit(HIT['cake'], 120, 5.5); z = 1.04 + .16 * dec('cake', 6); ub = .14 * dec('cake', 6) + out(.24, 4); ca = 1 + 8 * dec('cake', 5); buzz_(1)
    elif n == 'hold':
        z = 1.03 + .02 * q; ca = 1.5; ub = .24 * np.exp(-k / 3); buzz_(1 + 6 * float(ss(0, L_, q)) * (t < HUSH))
        for e_ in ('n3', 'n2', 'n1'): z += .05 * dw(e_, 7); hit(w0(e_), 34, 8); ca += 3 * dw(e_, 6)
        if t >= HUSH: z += .07 * float(ss(HUSH, HIT['boom'], t))
    elif n == 'boom': a = aft('boom'); hit(HIT['boom'], 165, 3.6); buzz_(2 + 20 * np.exp(-a * 2.6)); fl = .55 * dec('boom', 12); flc = (1, .86, .95); ub = .01 + .34 * np.exp(-a * 5.5) + out(.10, 3); z = 1.05 + .20 * dec('boom', 5); ca = 2 + 13 * dec('boom', 2.8); cx, cy = 540, 760
    elif n == 'why': u = t - w0('nob'); z = 1.03 + .012 * q + (.12 * float(ss(0, 1.35, u)) if u > 0 else 0); r += 2.2 * np.sin(u * 5.2) * float(ss(0, .3, u)); z += sum(.018 * np.exp(-(t - x_) * 9) for x_ in QT() if t >= x_); ca = .6; ub = .05 * np.exp(-k / 2) + .10 * dw('nob', 7) + out(.24); hit(HIT['hat'], 90, 7); hit(w0('nob'), 60, 7); z += .10 * dec('hat', 8); ca += 4 * dec('hat', 7)
    elif n == 'tip': wp = (inn(900), 0) if k < 8 else (0, 0); hit(HIT['ice'], 120, 5.5); hit(HIT['ghop'], 45, 8); z = 1.05 + .05 * dec('ghop', 8) + .16 * dec('ice', 6.5); ca = 1.2 + 8 * dec('ice', 6); ub = .12 * dec('ice', 7) + out(.30); cy = 1000; hit(w0('prom'), 26, 8)
    elif n == 'free': a = aft('opens'); buzz_(2 + 4 * (a > 0)); ub = .20 * np.exp(-k / 2.5) + .12 * dec('opens', 6) + .07 * (a > .2) + out(.34, 6); hit(HIT['opens'], 70, 6); z = 1.05 + .10 * dec('opens', 6); ca = 2 + 5 * dec('opens', 6); r += 1.4 * np.sin(q * 6) * (a > 0)
    elif n == 'man':
        wp = (0, inn(700)); z = 1.04; ca = 1.; buzz_(1); ub = out(.26)
        for x_ in HIT['hops']:
            if t >= x_: e_ = np.exp(-(t - x_) * 7); hit(x_, 40, 7); z += .05 * e_; ca += 3 * e_
    elif n == 'doc': a = aft('doc'); wp = (inn(800), 0); hit(HIT['doc'], 110, 6); hit(HIT['dhic'], 130, 5.5); z = 1.03 + .12 * dec('doc', 6.5) + .16 * dec('dhic', 6); ub = .14 * dec('doc', 7) + .12 * dec('dhic', 7) + out(.24); ca = 1 + 7 * dec('doc', 6) + 8 * dec('dhic', 5); buzz_(1)
    elif n == 'next': a = aft('yawn'); ub = .24 * np.exp(-k / 2.5) + .07 * float(ss(-.3, .5, a)) + out(.10, 3); z = 1.04 + .06 * float(ss(-.2, .7, a)); buzz_(1 + 3 * float(ss(-.2, .4, a))); ca = 2 + 2 * float(ss(-.2, .5, a)); cy = 1050
    elif n == 'sub':
        a = aft('hic'); u = float(ss(-.4, 0, a)) * (a < 0); ub = .22 * np.exp(-k / 2.5) + .30 * dec('hic', 6) + out(.34, 5); buzz_(1 + 4 * u + 6 * dec('hic', 3)); z = 1.03 + .04 * u + .18 * dec('hic', 6); hit(HIT['hic'], 140, 5); ca = 2 + 10 * dec('hic', 5)
        img = vig(img, (.10, .0, .10), .45, .55)
    elif n == 'loop': ub = .30 * np.exp(-k / 3); z = 1.04; ca = 1
    img = grade(img, **GR.get(n, dict(sat=1.14, con=.30)))
    if t >= HUSH and n == 'hold': u = float(ss(HUSH, HUSH + .10, t)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .55) * .55, u); img = vig(img, (.02, 0, 0), .8 * u, .38)
    # light drawn into the scene
    for nm_, h_, c_, k_ in (('open', 'cold', (.8, 1, 1), .35), ('open', 'hic0', (.8, 1, 1), .45), ('doc', 'dhic', (.8, 1, 1), .45), ('soda', 'fast', (.75, 1, .4), .36), ('belly', 'bump', (1, .75, .7), .45), ('zap', 'zap', (1, .9, .5), .36), ('zap', 'yank', (1, .7, .6), .5), ('gate', 'slam', (1, .95, .85), .5), ('cards', 'cards', (1, 1, .9), .4), ('cake', 'cake', (1, .95, 1), .4), ('tip', 'ice', (.8, 1, 1), .45), ('free', 'opens', (1, .95, .7), .4), ('doc', 'doc', (.8, 1, 1), .4), ('sub', 'hic', (1, .9, .8), .5)):
        if n == nm_ and on(h_): lines(img, i, 46, c_, k_ * dec(h_, 3), 540, 900, 310)
    if n == 'zap' and on('zap'): lightning(img, i, (540, 1000), 3, .30 * np.exp(-aft('zap') * 1.7), (420, 950), (1., .80, .25), 5)
    if n == 'suck': lines(img, i, 30, (.8, .95, 1), .24, 540, 940, 390)
    if n == 'hold': img = vig(img, (.55, .0, .10), .30 * float(ss(0, L_, q)) * (t < HUSH), .55)
    if n == 'boom': lines(img, i, 80, (1, .85, .95), .50 * dec('boom', 2.6), cx, cy, 330, 3., (300, 900))
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if n == 'soda' and end < 7: img = dive(img, ((7 - end) / 7) ** 1.3, False, i)
    if n == 'belly' and k < 9: img = dive(img, ((k + .3) / 9) ** 1.2, True, i)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    # cream and cold water on the lens
    if n == 'cake' and aft('cake') > .05: a = aft('cake') - .05; img = lens(img, splat_map(12, 6, 30, 74, 3), (1., .30, .58), .78, min(1, .4 + a * 8), 150 * a * a + 30 * a, .10)
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.6))
    img = finish(img, i, .75, top=top, bl=.36)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


#=====
def stamp(img, s, x, y, t, t0, col, size=200, rot=-10):
    if t < t0: return
    u = min(1, (t - t0) / .10); hud.paste(img, T_((s,), size, .10, col), x, y, 1 + 1.6 * (1 - u) ** 2, min(1, .3 + u), rot)


QT = lambda: [EV.get('nob', 99) + .08 + .125 * j for j in range(7)]
QP = [(935, 640, 380, 12), (150, 985, 400, -14), (900, 235, 300, 16), (165, 300, 340, -12), (965, 1060, 330, 20), (350, 160, 230, -20), (720, 150, 220, 10)]
def qmarks(img, t):
    """question marks pop out from behind the head, one after the other, and keep wobbling and drifting outward"""
    col = [(255, 214, 10), (60, 225, 255), (255, 70, 150), (150, 255, 60), (255, 130, 20), (255, 255, 255), (60, 225, 255), (255, 214, 10), (255, 70, 150)]
    for j, (x, y, sz, ro) in enumerate(QP):
        e = t - QT()[j]
        if e < 0: continue
        u = min(1, e / .16); u = 1 - (1 - u) ** 3; X, Y = 540 + (x - 540) * (u + .05 * e), 640 + (y - 640) * (u + .05 * e); hud.paste(img, T_(('?',), sz, .13, col[j]), X, Y + 14 * np.sin(e * 9 + j), max(.05, u) * (1 + .35 * np.exp(-e * 8) * np.cos(e * 26)), min(1, e / .05 + .3), ro + 13 * np.sin(e * 8 + j * 1.7))


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2]); aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); jw = lambda e, a=12: a * np.exp(-max(t - w0(e), 0) * 5); L_ = K / FPS; GRN, RED, YEL, ORA, CYA, WHT, BLU = (150, 255, 60), (255, 52, 30), (255, 214, 10), (255, 130, 20), (130, 230, 255), (255, 255, 255), (70, 180, 255)
    draw_count(img, t, i)
    if t < T('soda') - .02: hud.badge(img, t)
    if n == 'open': word(img, 'HIC!', 380, 540, 1580, t, HIT['cold'], w0('air', .9) - .42, -8, YEL, jit('cold', 24) + 2, i, .05); you(img, X[0], X[1], X[2], q, w0('air', .9) - T('open') - .40, HIT['hic0'] - T('open') - .06, -1, 1, by_=1500); word(img, 'HIC!', 460, 540, 1655, t, HIT['hic0'], 99, -8, YEL, jit('hic0', 24) + 3, i, .08)
    if n == 'soda': t < w0('way', HIT['fast']) and you(img, X[0], X[1], X[2], q, .10, 9, 1, 1); word(img, 'TOO FAST!', 262, 540, 1610, t, max(HIT['fast'], w0('way')) + .02, 99, -5, GRN, jit('fast', 12) + 4, i, .10)
    if n == 'belly': tag(img, 'STOMACH', 560, 1190, 360, 1560, q, w0('ball') - T('belly') - .45, HIT['bump'] - T('belly') - .05, (255, 130, 190), 130); word(img, 'BUMP!', 330, 540, 1600, t, HIT['bump'], w0('mus') - .04, -7, YEL, jit('bump', 18), i, .09); tag(img, 'GIANT MUSCLE', 600, 760, 560, 1600, q, w0('mus') - T('belly') - .02, 99, RED, 150)
    if n == 'zap': word(img, 'ZAP!', 420, 540, 1590, t, HIT['zap'], w0('craz') + .30, -8, YEL, jit('zap', 22) + 5, i, .09); word(img, 'YANK!', 390, 540, 1590, t, HIT['yank'], 99, 5, RED, jit('yank', 22) + 2, i, .09)
    if n == 'suck': you(img, X[0], X[1], X[2], q, .10, w0('whoa') - T('suck') - .03, 1, 1); word(img, 'WHOOOA!', 280, 540, 1600, t, w0('whoa'), 99, -6, CYA, 10, i, .10)
    if n == 'gate': word(img, 'SLAM!', 390, 540, 1590, t, HIT['slam'], w0('thehic') - .04, -6, YEL, jit('slam', 24), i, .08); word(img, '= HIC!', 390, 560, 1590, t, w0('thehic') - .02, 99, 5, CYA, jw('thehic', 14), i, .09)
    if n == 'cards': word(img, 'HIC!', 400, 600, 1620, t, HIT['cards'], 99, -7, YEL, jit('cards', 18), i, .09)
    if n == 'cake': word(img, 'HIC!', 470, 600, 1620, t, HIT['cake'], 99, 6, RED, jit('cake', 20), i, .09)
    if n == 'hold' and t < HUSH + .02:
        W3 = [w0('n3', T('hold') + .02), w0('n2', T('hold') + .6), w0('n1', T('hold') + 1.2), 99]
        for j_, dg in enumerate('321'):
            if W3[j_] <= t < W3[j_ + 1]: q_ = t - W3[j_]; hud.paste(img, T_((dg,), 560, .08, (YEL, ORA, RED)[j_]), 640, 1530, (1 + 1.0 * max(0, 1 - q_ / .10) ** 2) * (1 + .10 * q_), min(1, .3 + q_ / .06), (-5, 4, -3)[j_])
    if n == 'boom': word(img, 'HIC!', 560, 560, 1600, t, HIT['boom'], 99, -7, YEL, jit('boom', 28) + 4, i, .10)
    if n == 'why': qmarks(img, t)
    if n == 'why': word(img, 'NOBODY', 270, 540, 1470, t, w0('nob'), 99, -4, WHT, jw('nob', 10), i, .10); word(img, 'KNOWS!', 300, 540, 1745, t, w0('nob') + .26, 99, -4, YEL, 1, i, .10)
    if n == 'tip': word(img, 'HIC!', 300, 540, 1610, t, HIT['ghop'], w0('ice') - .45, 6, GRN, jit('ghop', 12), i, .08); word(img, 'ICE WATER!', 212, 540, 1610, t, HIT['ice'], w0('prom') - .04, -6, CYA, jit('ice', 16) + 1, i, .09); word(img, 'NO PROMISES!', 180, 540, 1610, t, w0('prom'), 99, 4, YEL, jw('prom', 8), i, .10)
    if n == 'free': you(img, X[0], X[1], X[2], q, HIT['opens'] - T('free') + .10, w0('free') - T('free') + .25, SIDE('free'), 1); word(img, 'BYE BYE!', 290, 540, 1600, t, w0('bye'), 99, -5, YEL, 5, i, .10)
    if n == 'man':
        H0, H1 = HIT['hops'][0], HIT['hops'][-1]; u = float(np.clip((t - H0) / max(.1, H1 - H0), 0, 1)); stamp(img, 'TRUE STORY', 560, 1440, t, T('man') + .20, YEL, 130, 5); word(img, str(int(round(1922 + 68 * u))), 330, 520, 1690, t, T('man') + .12, 99, -4, WHT if u < 1 else RED, 5 * (0 < u < 1), i, .10)
    if n == 'doc':
        word(img, 'DAY 1', 300, 540, 1600, t, T('doc') + .20, w0('two', T('doc') + .75), -5, YEL, 2, i, .10); word(img, 'DAY 2', 340, 540, 1600, t, w0('two', T('doc') + .75), HIT['doc'] - .02, 5, ORA, 3, i, .10); word(img, 'DOCTOR!', 300, 520, 1630, t, HIT['doc'], 99, -5, RED, jit('doc', 14), i, .09) if t < HIT['dhic'] else word(img, 'HIC!', 460, 540, 1580, t, HIT['dhic'], 99, 7, YEL, jit('dhic', 24) + 2, i, .08)
    if n == 'next': word(img, 'A YAWN!', 330, 545, 1600, t, HIT['yawn'] - .02, 99, -5, YEL, jit('yawn', 8) + 1, i, .12)
    if n == 'sub': t < HIT['hic'] and t >= w0('sub') and pill(img, t, w0('sub')); word(img, 'HIC!', 440, 560, 1580, t, HIT['hic'], 99, -8, YEL, jit('hic', 24) + 3, i, .08)
    captions(img, t)
