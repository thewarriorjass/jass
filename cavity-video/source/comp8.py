"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0, CUE, BASE
import smoke
from smoke import cloud, blob
from tank8 import tank
from functools import lru_cache
TR = json.load(open(f'{HERE}/track8.json')) if os.path.exists(f'{HERE}/track8.json') else {}
CAPS = json.load(open(f'{HERE}/caps.json')) if os.path.exists(f'{HERE}/caps.json') else []
rng = lambda *k: np.random.default_rng([int(abs(x)) for x in k])
T = lambda n: HUSH if n == 'hush' else ST[n]


# ------------------------------------------------------------------ source frames
@lru_cache(4)
def src(d, f):
    p = f'{HERE}/fin/{d}/{f:04d}.png'
    if not os.path.exists(p):
        c = sorted(glob.glob(f'{HERE}/fin/{d}/[0-9]*.png')) + sorted(glob.glob(f'{HERE}/an/{d}/[0-9]*.png'))
        if not c: return np.zeros((H, W, 3), np.float32) + .2
        p = min(c, key=lambda q: abs(int(q[-8:-4]) - f))
    a = cv2.imread(p)[..., ::-1].astype(np.float32) / 255
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return np.clip(a + .60 * (a - cv2.GaussianBlur(a, (0, 0), 1.7)), 0, 1)


def grade(a, sat=1.16, con=.28, lift=0., tint=(1, 1, 1)):
    L = (a * np.array([.30, .59, .11], np.float32)).sum(-1, keepdims=True); a = L + (a - L) * sat; a = np.clip(a, 0, 1); a = a * (1 - con) + (a * a * (3 - 2 * a)) * con; return (a + lift) * np.array(tint, np.float32)


# ------------------------------------------------------------------ camera-style effects
def warp(img, z=1., dx=0., dy=0., rot=0., cx=540, cy=960):
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def zoomblur(img, amt, cx=540, cy=900, n=9, keep=.0):
    if amt < .004: return img
    s = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA); o = np.zeros_like(s)
    for k in range(n): M = cv2.getRotationMatrix2D((cx / 2, cy / 2), 0, 1 + amt * k / (n - 1)); o += cv2.warpAffine(s, M, (W // 2, H // 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    o = cv2.resize(o / n, (W, H), interpolation=cv2.INTER_LINEAR); m = np.clip(np.hypot(XX - cx, YY - cy) / 420, 0, 1)[..., None] * (1 - keep) + keep; k = min(1, amt * 9) * m; return img * (1 - k) + o * k


def whip(img, dx, dy=0.):
    L = int(np.hypot(dx, dy));
    if L < 6: return img
    s = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA); L //= 2; k = np.zeros((L | 1, L | 1), np.float32); c = L // 2; a = np.arctan2(dy, dx); cv2.line(k, (int(c - c * np.cos(a)), int(c - c * np.sin(a))), (int(c + c * np.cos(a)), int(c + c * np.sin(a))), 1, 1); k /= k.sum(); return cv2.resize(cv2.filter2D(s, -1, k, borderType=cv2.BORDER_REFLECT), (W, H), interpolation=cv2.INTER_LINEAR)


def chroma(img, k):
    if k < .5: return img
    r = cv2.warpAffine(img[..., 0], cv2.getRotationMatrix2D((540, 960), 0, 1 + k / 540), (W, H), borderMode=cv2.BORDER_REFLECT); b = cv2.warpAffine(img[..., 2], cv2.getRotationMatrix2D((540, 960), 0, 1 - k / 700), (W, H), borderMode=cv2.BORDER_REFLECT); return np.stack([r, img[..., 1], b], -1)


def shake(t, t0, a, d=8.):
    if t < t0: return 0, 0, 0
    e = a * np.exp(-(t - t0) * d); q = t - t0; return e * np.sin(q * 97 + 1), e * np.cos(q * 83), e * .035 * np.sin(q * 71)


# ------------------------------------------------------------------ drawn light
def lines(img, i, n, col, a, cx=540, cy=900, r0=330, w=2.2, L=(200, 620)):
    """streaks rushing out from a vanishing point"""
    if a <= .01: return
    q = rng(i, 77); m = np.zeros((H // 2, W // 2), np.float32)
    for _ in range(n): th = q.uniform(0, 6.283); r = q.uniform(r0, 1250); l = q.uniform(*L) * r / 800; c, s = np.cos(th), np.sin(th); cv2.line(m, (int((cx + c * r) / 2), int((cy + s * r) / 2)), (int((cx + c * (r + l)) / 2), int((cy + s * (r + l)) / 2)), float(q.uniform(.3, 1)), max(1, int(w * q.uniform(.4, 1.3) * r / 900)), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.1); img += cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.array(col, np.float32) * a


def bolt(m, q, p, e, w, depth=0):
    n = 9; P = np.linspace(0, 1, n)[:, None] * (np.array(e) - p) + p; L = np.linalg.norm(np.array(e) - p); d = np.array([-(e[1] - p[1]), e[0] - p[0]]) / (L + 1e-6); P[1:-1] += d * (q.normal(0, L * .085, n - 2))[:, None]
    for a, b in zip(P, P[1:]):
        cv2.line(m, (int(a[0] / 2), int(a[1] / 2)), (int(b[0] / 2), int(b[1] / 2)), 1., max(1, int(w)), cv2.LINE_AA)
        if depth < 2 and q.random() < .30: v = b - a; an = np.arctan2(v[1], v[0]) + q.choice([-1, 1]) * q.uniform(.4, 1.); bolt(m, q, b, b + np.array([np.cos(an), np.sin(an)]) * L * q.uniform(.22, .5), w * .5, depth + 1)


def lightning(img, i, src_, n, a, reach=(500, 1000), col=(.25, .62, 1.), w=5):
    if a <= .01: return
    q = rng(i // 2, 5); m = np.zeros((H // 2, W // 2), np.float32); p = np.array(src_, float)
    for _ in range(n): th = q.uniform(0, 6.283); bolt(m, q, p, p + np.array([np.cos(th), np.sin(th)]) * q.uniform(*reach), w)
    g = cv2.GaussianBlur(m, (0, 0), 5) * 1.5 + cv2.GaussianBlur(m, (0, 0), 22) * 2.4; g = cv2.resize(g, (W, H)); c = cv2.resize(cv2.GaussianBlur(m, (0, 0), .8), (W, H)); img += g[..., None] * np.array(col, np.float32) * a + c[..., None] * np.array([.85, .95, 1.], np.float32) * a


@lru_cache(4)
def splat_map(seed, n, rmin, rmax, blobby):
    """height map of liquid stuck on the lens"""
    q = np.random.default_rng(seed); h = np.zeros((H // 2, W // 2), np.float32); yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    for _ in range(n):
        th, r = q.uniform(0, 6.283), q.uniform(.30, 1.15); x, y = W / 4 + np.cos(th) * r * W * .30, H / 4 + 20 + np.sin(th) * r * H * .27; R = q.uniform(rmin, rmax) / 2
        for k in range(blobby): a, b = q.normal(0, R * .55, 2); e = R * q.uniform(.35, 1.) if k else R; d = ((xx - x - a) ** 2 + (yy - y - b) ** 2) / (e * e); h += np.exp(-d * 1.6) * (1 if k == 0 else .8)
    return h


def lens(img, h, tint, body, k, slide=0., dk=1.):
    """refract the picture through liquid on the lens; k = strength 0..1"""
    if k <= .01: return img
    if slide: h = cv2.warpAffine(h, np.float32([[1, 0, 0], [0, 1, slide / 2]]), (W // 2, H // 2), borderMode=cv2.BORDER_REPLICATE);
    g = cv2.GaussianBlur(h, (0, 0), 2.5); m = np.clip((g - (1.02 - .62 * k)) / .16, 0, 1); m = m * m * (3 - 2 * m); p = np.sqrt(np.clip((g - (1.02 - .62 * k)), 0, 2)); gx, gy = cv2.Sobel(p, cv2.CV_32F, 1, 0, ksize=5) * .05, cv2.Sobel(p, cv2.CV_32F, 0, 1, ksize=5) * .05
    up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); m, gx, gy = up(m), up(gx), up(gy); o = cv2.remap(img, np.clip(XX - gx * 620, 0, W - 1), np.clip(YY - gy * 620, 0, H - 1), cv2.INTER_LINEAR); t = np.array(tint, np.float32)
    o = o * (1 - body) * (.35 + .65 * t) + t * body * (.72 + .5 * np.clip(-gy * 5, -.8, 1))[..., None]; sp = np.clip((-gx * .5 - gy * .85) * 3.1 - .55, 0, 1) ** 2; dark = np.clip((gy * .9 + gx * .3) * 2.2, 0, .55) * dk; o = o * (1 - dark[..., None]) + sp[..., None] * .95; M = m[..., None]; return img * (1 - M) + o * M


def vig(img, col, a, r=.62):
    if a <= .01: return img
    d = np.sqrt(((XX - 540) / 760) ** 2 + ((YY - 960) / 1240) ** 2); m = (ss(r, 1.25, d) * a)[..., None]; return img * (1 - m) + np.array(col, np.float32) * m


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


@lru_cache(32)
def T_(lines, size, stroke=.13, fill=None): return hud.text(lines, size, stroke=stroke, fill=fill)


def word(img, s, size, cx, cy, t, t0, t1=99, rot=0, fill=None, jit=0., i=0, d=.12):
    if t0 <= t < t1: u = min((t - t0) / d, 1); q = rng(i, 11); hud.paste(img, T_((s,), size, .13, fill), cx + q.normal(0, jit), cy + q.normal(0, jit), (1 + 1.1 * (1 - u) ** 2) * (1 + .05 * np.exp(-(t - t0) * 9)), min(1, .35 + u) * min(1, max(0, (t1 - t) / .06)), rot)


def arrow(img, x0, y0, x1, y1, col=(1., .84, .04), w=20, op=1.):
    """fat outlined arrow"""
    S = 2; m = [np.zeros((H // S, W // S), np.uint8) for _ in range(2)]; a = np.arctan2(y1 - y0, x1 - x0); hd = 62
    for k, (ex, M) in enumerate(((12, m[0]), (0, m[1]))):
        tip = np.array([x1, y1], float); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); b = tip - d * hd; cv2.line(M, tuple(((np.array([x0, y0]) - d * ex * .4) / S).astype(int)), tuple(((b + d * 6) / S).astype(int)), 255, int((w + ex * 2) / S), cv2.LINE_AA); P = np.array([tip + d * ex * 1.5, b + n * (44 + ex * 1.2) - d * ex * .8, b - n * (44 + ex * 1.2) - d * ex * .8]); cv2.fillPoly(M, [(P / S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    o, f = [cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255 * op for x in m]; img *= 1 - o; img += .03 * o; img *= 1 - f; img += np.array(col, np.float32) * f


def pill(img, t, t0):
    """subscribe button: pops in, gets pressed, turns grey with a ringing bell"""
    if t < t0 or t > T('loop') - .02: return
    pr = t0 + .62; on = t >= pr + .05; S = 2; w, h = 620, 158; k = hud.pop(t - t0, .2, .32) * (1 - .09 * float(ss(pr - .07, pr, t) * (1 - ss(pr + .06, pr + .20, t)))); im = np.zeros((h + 80, w + 80, 4), np.float32); from PIL import Image, ImageDraw
    m = Image.new('L', (w * S, h * S)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * S - 1, h * S - 1], 44 * S, fill=255); m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; M = np.pad(m, 40); sh = cv2.GaussianBlur(np.roll(M, 12, 0), (0, 0), 13) * .7; g = np.linspace(1.18, .80, h)[:, None, None]; c = (np.array([.30, .31, .33]) if on else np.array([.93, .04, .06])) * g; c = np.clip(c + .22 * np.exp(-((np.linspace(0, 1, h) - .16) / .10) ** 2)[:, None, None], 0, 1); C = np.pad(np.broadcast_to(c, (h, w, 3)), ((40, 40), (40, 40), (0, 0)))
    im[..., 3] = sh * (1 - M) + M; im[..., :3] = C * M[..., None]; tx = T_(('SUBSCRIBED' if on else 'SUBSCRIBE',), 88 if on else 96, .0); hud.paste(im[..., :3], tx, w / 2 + 40, h / 2 + 36); hud.paste(img, im, 540, 1500, k)
    e = t - pr
    if 0 < e < .5: r = 180 + 1300 * e; d = np.abs(np.hypot((XX - 540) * .62, YY - 1500) - r * .55); img += (np.clip(1 - d / (16 - 20 * e), 0, 1) * (1 - e / .5) * .7)[..., None]
    fx, fy = 700, kf(t, (t0 + .15, 2030), (pr - .02, 1590), (pr + .08, 1598), (pr + .5, 1710), (pr + .9, 2090)); cursor(img, fx, fy, 1 - .1 * float(ss(pr - .06, pr, t) * (1 - ss(pr + .08, pr + .2, t))))


@lru_cache(1)
def _cur():
    from PIL import Image, ImageDraw
    S = 4; P = [(0, 0), (0, 118), (28, 92), (48, 138), (70, 128), (50, 84), (88, 82)]; im = Image.new('L', (150 * S, 190 * S)); a = Image.new('L', im.size); Q = [((x + 24) * S, (y + 20) * S) for x, y in P]; d = ImageDraw.Draw(im); d.line(Q + Q[:2], fill=255, width=13 * S, joint='curve'); d.polygon(Q, fill=255); ImageDraw.Draw(a).polygon(Q, fill=255); o, f = [np.asarray(x.resize((150, 190), Image.LANCZOS), np.float32) / 255 for x in (im, a)]; r = np.zeros((190, 150, 4), np.float32); r[..., 3] = np.maximum(o, cv2.GaussianBlur(np.roll(o, 8, 0), (0, 0), 6) * .6); r[..., :3] = f[..., None] + .02 * (o - f)[..., None]; return r


def cursor(img, x, y, s): hud.paste(img, _cur(), x + 45, y + 70, s * 1.15)


def captions(img, t):
    for a, b, L, g0 in CAPS:
        if a <= t < b - 1e-6:
            L = tuple(L); n = max(len(l.replace('*', '')) for l in L); size = 118 if n <= 14 else 104 if n <= 17 else 92; r = T_(L, size, .125); hud.paste(img, r, 540, CAPY(t) + (30 if len(L) > 1 else 0), (hud.pop(t - g0, .12, .30) if g0 > .05 else 1.) * (1 + .055 * np.exp(-(t - a) * 13)), 1, 0)


# ------------------------------------------------------------------ the shots
EV = json.load(open(f'{HERE}/events.json')) if os.path.exists(f'{HERE}/events.json') else {}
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
def you(img, x, y, R, q, a, b, side=-1, dy=1, size=120, by_=None):
    """yellow YOU label with an arrow that follows the cell"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); bx, by = np.clip(x + side * 330, 150, 930), (np.clip(y + dy * (R + 170), 300, 1700) if by_ is None else by_); bo = 10 * np.sin(q * 14); th = np.arctan2(y - by, x - bx); ex, ey = x - np.cos(th) * (R * .95 + 22 + bo), y - np.sin(th) * (R * .95 + 22 + bo); arrow(img, bx + 120 * np.cos(th) + 10, by + 95 * np.sin(th), ex, ey, op=op); hud.paste(img, T_(('YOU',), size, .13, (255, 214, 10)), bx, by + 15, hud.pop(q - a, .18, .3), op, -5)


def tag(img, s, x, y, bx, by, q, a, b, col, size=84, rot=-4):
    """coloured label with an arrow to a point"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); th = np.arctan2(y - by, x - bx); bo = 10 * np.sin(q * 14); arrow(img, bx + 130 * np.cos(th), by + 95 * np.sin(th), x - np.cos(th) * bo, y - np.sin(th) * bo, tuple(c / 255 for c in col), op=op); hud.paste(img, T_((s,), size, .13, col), bx, by + 12, hud.pop(q - a, .18, .3), op, rot)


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
if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
