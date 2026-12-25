"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, SIX, X3, EG, HUSH, LEN, shot, NF, FPS, DUR, VO, A0
from tank import tank
from functools import lru_cache
TR = json.load(open(f'{HERE}/track5.json')) if os.path.exists(f'{HERE}/track5.json') else {}
CAPS = json.load(open(f'{HERE}/caps.json')) if os.path.exists(f'{HERE}/caps.json') else []
rng = lambda *k: np.random.default_rng([int(abs(x)) for x in k])
T = lambda n: HUSH if n == 'hush' else ST[n]


# ------------------------------------------------------------------ source frames
@lru_cache(4)
def src(d, f):
    p = f'{HERE}/fin/{d}/{f:04d}.png'
    if not os.path.exists(p):
        c = sorted(glob.glob(f'{HERE}/fin/{d}/[0-9]*.png')) or sorted(glob.glob(f'{HERE}/an/{d}/[0-9]*.png'))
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
    """how full she is, 0..3 times her weight"""
    P = [(T('suck'), .0), (T('belly'), .18), (T('swell'), .30), (X3[0], .30), (X3[0] + .16, 1.0), (X3[1], 1.02), (X3[1] + .16, 2.0), (X3[2], 2.03), (X3[2] + .18, 3.0), (T('splat'), 3.0)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


def draw_tank(img, t, i):
    a0, a1 = T('suck') + .10, HIT['splat'] + .30
    if not a0 <= t < a1 or T('hush') <= t < HIT['splat']: return
    s = t - a0; v = level(t) / 3; hot = float(ss(.6, 1.0, v)); q = rng(i, 3); k = max((np.exp(-(t - x) * 8) for x in X3 if t >= x), default=0.); e = t - HIT['splat']; g = tank(v, t, k, hot, min(1, max(0, e) * 30)); sc = hud.pop(s, .2, .3) * (1 + .22 * k); j = 3 * hot + 12 * k; x, y, r = 122 + q.normal(0, j), 1240 + q.normal(0, j), q.normal(0, hot * .8 + 2 * k)
    if e > 0: x += 1500 * e; y += -900 * e + 3000 * e * e; r -= 700 * e; sc *= 1 + 2 * e
    if e > 0: p_ = (g.shape[0] - g.shape[1]) // 2; g = np.pad(g, ((0, 0), (p_, p_), (0, 0)))
    hud.paste(img, g, x, y, sc, 1., r)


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
    if t < t0 or t > DUR - .12: return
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
def CAPY(t): return 350 if t >= T('next') else 345 if t < T('hunt') else 400
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X else dflt


GR = {'open': dict(sat=1.18, con=.36), 'hunt': dict(sat=1.20, con=.36), 'six': dict(sat=1.18, con=.36), 'saw': dict(sat=1.18, con=.36), 'bend': dict(sat=1.14, con=.32), 'found': dict(sat=1.14, con=.36), 'spit': dict(sat=1.14, con=.36), 'suck': dict(sat=1.14, con=.36), 'belly': dict(sat=1.14, con=.32),
      'swell': dict(sat=1.16, con=.34), 'pee': dict(sat=1.20, con=.38), 'shadow': dict(sat=1.18, con=.36), 'splat': dict(sat=1.18, con=.38), 'free': dict(sat=1.18, con=.36), 'eggs': dict(sat=1.20, con=.38), 'itch': dict(sat=1.14, con=.34), 'attack': dict(sat=1.14, con=.34), 'bump': dict(sat=1.18, con=.36), 'scratch': dict(sat=1.18, con=.36), 'ice': dict(sat=1.18, con=.36), 'next': dict(sat=1.16, con=.34)}


@lru_cache(2)
def frost_map(seed=4):
    """ferns of ice that grow from the edges of the lens: value = when a pixel freezes (0 = first)"""
    q = np.random.default_rng(seed); h, w = H // 2, W // 2; m = np.zeros((h, w), np.float32); g = np.ones((h, w), np.float32) * 9
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); edge = np.minimum(np.minimum(xx, w - xx) / (w * .5), np.minimum(yy, h - yy) / (h * .5)); n = cv2.GaussianBlur(q.normal(size=(h, w)).astype(np.float32), (0, 0), 26); n /= n.std(); e = edge + .10 * n
    def fern(p, a, L, wd, dep):
        k = max(3, int(L / 7)); 
        for j in range(k):
            a += q.normal(0, .06); r = p + 7 * np.array([np.cos(a), np.sin(a)]); cv2.line(m, tuple(p.astype(int)), tuple(r.astype(int)), float(q.uniform(.55, 1)), max(1, int(wd * (1 - j / k) + .5)), cv2.LINE_AA)
            if dep < 2 and j % 2 == 0:
                for sg in (-1, 1): fern(r.copy(), a + sg * q.uniform(.85, 1.1), L * (1 - j / k) * q.uniform(.28, .46), wd * .5, dep + 1)
            p = r
    for _ in range(95):
        s_ = q.integers(4); p = np.array([[q.uniform(0, w), 0], [q.uniform(0, w), h], [0, q.uniform(0, h)], [w, q.uniform(0, h)]][s_], float) if q.random() < .55 else np.array([q.uniform(0, w), q.uniform(0, h)]); a = np.arctan2(h / 2 - p[1], w / 2 - p[0]) + q.normal(0, .5); fern(p, a, q.uniform(60, 230), 2.4, 0)
    return m, e


def frost(img, k):
    """k 0..1: the lens freezes over from the edges inwards"""
    if k <= .01: return img
    m, e = frost_map(); u = ss(k * 1.35 + .02, k * 1.35 - .30, e); a = np.clip(u * (.22 + .95 * m) + .9 * ss(k * 1.35 - .25, k * 1.35 - .75, e), 0, 1); gx, gy = cv2.Sobel(m, cv2.CV_32F, 1, 0) * u, cv2.Sobel(m, cv2.CV_32F, 0, 1) * u; up = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR); a, gx, gy = up(a.astype(np.float32)), up(gx.astype(np.float32)), up(gy.astype(np.float32)); o = cv2.remap(img, np.clip(XX - gx * 14, 0, W - 1), np.clip(YY - gy * 14, 0, H - 1), cv2.INTER_LINEAR); l = np.clip(.80 + .35 * (-gx * .5 - gy * .8), .35, 1.15)[..., None]; A = a[..., None] * .92
    return o * (1 - A) + l * np.array([.74, .91, 1.0], np.float32) * A


def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k; L_ = K / FPS
    img = src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .26; wp = (0, 0); X = hp(d, f)

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    def buzz_(a): nonlocal dx, dy, r; dx += a * np.sin(t * 97); dy += a * np.cos(t * 83); r += .045 * a * np.sin(t * 61)
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]
    inn = lambda a, m=4: a * max(0, 1 - k / m) ** 2; out = lambda a, m=4: a * max(0, 1 - end / m) ** 2
    if n == 'open':
        a = aft('stab'); z = 1.05 + .06 * np.exp(-k / 3); ub = out(.30, 6); buzz_(2 + 7 * float(ss(-.7, 0, a)) * (a < 0)); hit(HIT['stab'], 80, 6); hit(HIT['perch'], 30, 9); fl = (.32 * np.exp(-a * 16) if a >= 0 else 0); flc = (1, .9, .8); ca = 1 + (9 * np.exp(-a * 6) if a >= 0 else 0) + out(5, 6); cx, cy = np.clip(X[0], 250, 830), np.clip(X[1], 500, 1400); z += .13 * np.exp(-max(a, 0) * 7) * (a >= 0); top = .18
    elif n == 'hunt':
        a = aft('land'); buzz_(5 * (a < 0)); ub = .22 * np.exp(-k / 2.5) + .05 * (a < 0) + out(.24); hit(HIT['land'], 50, 7); z = 1.05 + .06 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 2.5
    elif n == 'six':
        ub = .16 * np.exp(-k / 2.5); wp = (out(900), 0)
        for j, h in enumerate(SIX): hit(h, 14 + 3 * j, 12); z += .030 * np.exp(-max(t - h, 0) * 14) * (t >= h)
        ca = 1.5 + sum(3 * np.exp(-(t - h) * 9) for h in SIX if t >= h)
    elif n == 'saw': wp = (inn(900), 0); buzz_(4 + 11 * float(ss(.05, .3, q))); z = 1.06 + .05 * q; ca = 4; ub = out(.26)
    elif n == 'bend': ub = .24 * np.exp(-k / 2.5) + .03 + out(.28); buzz_(3 + 3 * q); r += 2.2 * np.sin(q * 6.2); z = 1.08; ca = 2.5
    elif n == 'found':
        a = aft('burst'); ub = .16 * np.exp(-k / 2) + out(.16); hit(HIT['burst'], 92, 5.5); fl = .40 * np.exp(-a * 15) if a >= 0 else 0; flc = (1, .75, .6); z = 1.04 + .15 * np.exp(-max(a, 0) * 7) * (a >= 0) + .05 * float(ss(-.36, 0, a)) * (a < 0); ca = 10 * np.exp(-a * 6) if a >= 0 else 2; cx, cy = 560, 760
    elif n == 'spit':
        a = aft('squirt'); hit(HIT['squirt'], 60, 6); ub = .14 * np.exp(-k / 2) + (.10 * np.exp(-a * 4) if a >= 0 else 0) + out(.36, 7); z = 1.05 + .10 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 7 * np.exp(-max(a, 0) * 5) if a >= 0 else 2; fl = .20 * np.exp(-a * 14) if a >= 0 else 0; flc = (.6, 1, .3)
    elif n == 'suck': ub = .30 * np.exp(-k / 3) + .09 + out(.24); buzz_(7); z = 1.06; ca = 4; cx, cy = 540 + .4 * (X[0] - 540), 960 + .4 * (X[1] - 960); fl = .22 * np.exp(-k / 1.6); flc = (1, .8, .4)
    elif n == 'belly':
        a = aft('drop'); hit(HIT['drop'], 70, 6); ub = .24 * np.exp(-k / 2.5); z = 1.04 + .11 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 7 * np.exp(-a * 6) if a >= 0 else 2; wp = (0, out(900)); fl = .16 * np.exp(-a * 14) if a >= 0 else 0; flc = (1, .5, .4)
    elif n == 'swell':
        wp = (0, inn(900)); buzz_(1.5 + 5 * level(t) / 3); z = 1.05; ub = out(.24)
        for j, h in enumerate(X3): hit(h, 36 + 18 * j, 7); z += (.05 + .025 * j) * np.exp(-max(t - h, 0) * 8) * (t >= h); fl += .16 * np.exp(-(t - h) * 16) if t >= h else 0; ca += (4 + 2 * j) * np.exp(-(t - h) * 8) if t >= h else 0
        flc = (1, .7, .6)
    elif n == 'pee': a = aft('pee'); hit(HIT['pee'], 44, 7); buzz_(5 * (a > 0)); ub = .18 * np.exp(-k / 2.5) + (.10 * np.exp(-a * 5) if a >= 0 else 0); z = 1.05 + .07 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 4 * np.exp(-max(a, 0) * 4); wp = (0, out(-900)); cx, cy = 620, 960
    elif n == 'shadow':
        g = float(ss(.35, L_ - .4, q)); wp = (0, inn(-900)); buzz_(1 + 9 * g * (t < HUSH)); z = 1.05 + .05 * g + (.10 * float(ss(HUSH, HUSH + .10, t)) + .05 * (t - HUSH) if t >= HUSH else 0); ca = 1 + 4 * g
        if t >= HUSH: ca = 1; dx = dy = r = 0
    elif n == 'splat': a = aft('splat'); hit(HIT['splat'], 120, 4.2); fl = 1.25 * np.exp(-a * 22) if a >= 0 else 0; flc = (1, .95, .88); ub = (.12 + .28 * np.exp(-a * 8)) if a >= 0 else .04; z = 1.06 + .16 * np.exp(-max(a, 0) * 6) * (a >= 0); ca = 13 * np.exp(-max(a, 0) * 3); cx, cy = 560, 1080; fl += out(.45, 3)
    elif n == 'free': fl = .40 * np.exp(-k / 1.7); flc = (1, .97, .85); ub = .16 * np.exp(-k / 3) + out(.20); z = 1.04 + .05 * q; ca = 5 * np.exp(-q * 4)
    elif n == 'eggs': u = float(ss(EG[0], EG[1], t)); ub = .20 * np.exp(-k / 2.5); buzz_(1 + 4 * u * (t < EG[1])); hit(EG[1], 34, 8); z = 1.05 + .07 * np.exp(-max(t - EG[1], 0) * 7) * (t >= EG[1]); ca = 1.5; wp = (out(900), 0)
    elif n == 'itch': wp = (inn(900), 0); buzz_(2.5); z = 1.05 + .04 * q; ca = 2; ub = out(.22)
    elif n == 'attack':
        a = aft('pop'); ub = .16 * np.exp(-k / 2) + out(.24); hit(HIT['pop'], 72, 6); buzz_(3 + 9 * float(ss(-.5, 0, a)) * (a < 0)); fl = .24 * np.exp(-a * 15) if a >= 0 else 0; flc = (1, .4, .75); z = 1.05 + .11 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 8 * np.exp(-a * 5) if a >= 0 else 2; cx, cy = 700, 1150
    elif n == 'bump': a = aft('bump'); hit(HIT['bump'], 46, 7); ub = .14 * np.exp(-k / 2); z = 1.05 + .10 * np.exp(-max(a, 0) * 6) * (a >= 0) + .05 * q; ca = 5 * np.exp(-max(a, 0) * 5); buzz_(3)
    elif n == 'scratch': a = aft('scr'); buzz_(2 + 16 * float(ss(0, .08, a)) * float(ss(.75, .55, a))); hit(HIT['scr'], 52, 6); ub = .14 * np.exp(-k / 2) + (.10 * np.exp(-a * 5) if a >= 0 else 0); z = 1.05 + .08 * np.exp(-max(a, 0) * 6) * (a >= 0); ca = 2 + (6 * np.exp(-a * 3) if a >= 0 else 0); wp = (0, out(900))
    elif n == 'ice': a = aft('ice'); wp = (0, inn(900)); hit(HIT['ice'], 92, 6); fl = .42 * np.exp(-a * 15) if a >= 0 else 0; flc = (.75, .93, 1); z = 1.04 + .14 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 8 * np.exp(-a * 7) if a >= 0 else 1; ub = out(.24)
    elif n == 'next': g = float(ss(L_ - 1.0, L_, q)); buzz_(1 + 9 * g * g); z = 1.05 + .10 * g; ub = .24 * np.exp(-k / 2.5) + out(.20, 7); ca = 1 + 4 * g; hit(HIT['frz'], 26, 7)
    img = grade(img, **GR.get(n, dict(sat=1.12, con=.3)))
    if t >= HUSH and n == 'shadow': u = float(ss(HUSH, HUSH + .10, t)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .35) * .62, u); img = vig(img, (0, 0, 0), .8 * u, .38)
    # light drawn into the scene
    if n == 'open' and on('stab'): lines(img, i, 30, (1, .55, .4), .40 * np.exp(-aft('stab') * 3), cx, cy, 300)
    if n == 'hunt' and not on('land'): lines(img, i, 26, (.75, 1, 1), .30, 540, 800, 420)
    if n == 'found' and on('burst'): lines(img, i, 44, (1, .6, .4), .50 * np.exp(-aft('burst') * 2.6), 560, 760, 240)
    if n == 'suck': lines(img, i, 34, (1, .88, .55), .34, cx, cy, 330)
    if n == 'spit' and end < 14: lines(img, i, 26, (1, .8, .5), .40 * float(ss(14, 4, end)), 560, 700, 260)
    if n in ('belly', 'swell'): img = vig(img, (.85, .02, .0), .32 * float(ss(1.2, 3.0, level(t))) * (.8 + .2 * np.sin(t * 11)), .62)
    if n == 'splat' and on('splat'): lines(img, i, 80, (1, .93, .8), .62 * np.exp(-aft('splat') * 2.6), cx, cy, 280, 3.2, (300, 900))
    if n == 'attack' and on('pop'):
        a = aft('pop'); D_ = np.hypot(XX - 760, YY - 1240); img = img + (np.exp(-((D_ - 90 - 1700 * a) / (30 + 70 * a)) ** 2) * .55 * np.exp(-a * 3))[..., None] * np.array([1, .35, .7], np.float32); lightning(img, i, (860, 640), 3, .55 * float(ss(.12, .25, a)) * (.6 + .4 * np.sin(t * 40)), (380, 820), (1., .30, .12), 4); img = vig(img, (.95, .03, .02), .40 * float(ss(.1, .3, a)) * (.8 + .2 * np.sin(t * 11)), .5)
    if n == 'bump': img = vig(img, (.95, .03, .02), .38 * (.8 + .2 * np.sin(t * 11)), .5)
    if n == 'ice' and on('ice'): lines(img, i, 40, (.75, .93, 1), .45 * np.exp(-aft('ice') * 3), 540, 1000, 330)
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1 if k < 6 else -1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    # liquid and ice on the lens
    if n == 'pee' and aft('pee') > .30: a = aft('pee') - .30; img = lens(img, splat_map(31, 9, 40, 105, 2), (1., .86, .25), .30, min(1, .5 + a * 8), 90 * a * a + 20 * a, .12)
    if n == 'splat' and aft('splat') > .10: a = aft('splat') - .10; img = lens(img, splat_map(12, 9, 40, 110, 3), (.80, .02, .02), .62, min(1, .4 + a * 8), 30 * a, .15)
    if n == 'free' and q < 1.1: img = lens(img, splat_map(12, 9, 40, 110, 3), (.80, .02, .02), .62, 1 - float(ss(.10, 1.0, q)), 260 * q * q + 50 * q + 20, .15)
    if n == 'ice' and on('ice'): img = frost(img, .34 * float(ss(.05, .9, aft('ice'))))
    if n == 'next': img = frost(img, .16 * float(ss(.2, 1.5, q)) + .95 * float(ss(L_ - .75, L_ - .10, q)) ** 1.4)
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.6))
    img = finish(img, i, .75, top=top, bl=.42)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


def you(img, x, y, R, q, a, b, side=-1, dy=1, size=120):
    """yellow YOU label with an arrow that follows the cell"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); bx, by = np.clip(x + side * 330, 150, 930), np.clip(y + dy * (R + 170), 300, 1700); bo = 10 * np.sin(q * 14); th = np.arctan2(y - by, x - bx); ex, ey = x - np.cos(th) * (R * .95 + 22 + bo), y - np.sin(th) * (R * .95 + 22 + bo); arrow(img, bx + 120 * np.cos(th) + 10, by + 95 * np.sin(th), ex, ey, op=op); hud.paste(img, T_(('YOU',), size, .13, (255, 214, 10)), bx, by + 15, hud.pop(q - a, .18, .3), op, -5)


def tag(img, s, x, y, bx, by, q, a, b, col, size=84, rot=-4):
    """coloured label with an arrow to a point"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); th = np.arctan2(y - by, x - bx); bo = 10 * np.sin(q * 14); arrow(img, bx + 130 * np.cos(th), by + 95 * np.sin(th), x - np.cos(th) * bo, y - np.sin(th) * bo, tuple(c / 255 for c in col), op=op); hud.paste(img, T_((s,), size, .13, col), bx, by + 12, hud.pop(q - a, .18, .3), op, rot)


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2]); aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); L_ = K / FPS; GRN, RED, YEL, ICE = (150, 255, 60), (255, 60, 40), (255, 214, 10), (150, 230, 255)
    if t < T('six') - .02: hud.badge(img, t)
    if n == 'open': you(img, X[0], X[1], X[2], q, .06, HIT['stab'] + .12, -1, -1); word(img, 'JAB!', 230, 285, 1210, t, HIT['stab'], 99, -8, RED, jit('stab', 12), i)
    if n == 'hunt': word(img, 'FROM 30 FEET AWAY', 118, 540, 1540, t, T('hunt') + .30, 99, -3, (120, 240, 255), 2, i)
    if n == 'six' and t >= SIX[0]:
        j = max(a for a, h in enumerate(SIX) if t >= h); e = t - SIX[j]; hud.paste(img, T_((f'{j + 1}',) if j < 5 else ('6 NEEDLES!',), 270 + 14 * j if j < 5 else 158, .12, YEL if j < 5 else RED), 540, 1540, 1 + .45 * np.exp(-e * 16), 1., -4)
    if n == 'saw': word(img, 'BZZZT!', 220, 540, 1590, t, HIT['cut'] + .04, 99, -5, (255, 150, 40), 12, i)
    if n == 'bend': word(img, 'RIGHT!', 200, 740, 1500, t, T('bend') + .44, T('bend') + .86, -8, (255, 170, 60), 3, i); word(img, 'LEFT!', 200, 330, 1500, t, T('bend') + .90, T('bend') + 1.34, 8, (255, 170, 60), 3, i)
    if n == 'found': word(img, 'GOTCHA!', 225, 540, 1560, t, HIT['burst'], 99, -6, RED, jit('burst'), i)
    if n == 'spit': tag(img, 'SPIT!', 660, 790, 800, 1130, q, HIT['squirt'] - T('spit') + .35, L_ - .1, GRN, 130)
    if n == 'suck': word(img, 'SLURP!', 270, 600, 1590, t, EV.get('slurp', T('suck') + .1), 99, -6, YEL, 9, i)
    if n == 'belly': you(img, X[0], X[1], X[2], q, .75, L_ - .08, 1 if X[0] < 540 else -1, -1, 110)
    if n == 'swell' and t >= X3[0]: j = max(a for a, h in enumerate(X3) if t >= h); e = t - X3[j]; hud.paste(img, T_((f'x{j + 1}',), 290 + 55 * j, .12, [YEL, (255, 150, 30), RED][j]), 600, 1520, 1 + .50 * np.exp(-e * 15), 1., -5)
    if n == 'pee': word(img, 'PSSSH!', 240, 560, 1540, t, HIT['pee'], 99, -6, YEL, 5, i)
    if n == 'splat': word(img, 'SPLAT!', 330, 540, 1470, t, HIT['splat'] + .03, 99, -7, YEL, jit('splat', 16), i, .10)
    if n == 'free': you(img, X[0], X[1], X[2], q, .55, L_ - .06, -1, 1, 120)
    if n == 'eggs' and t >= EG[0]:
        u = min(1, (t - EG[0]) / (EG[1] - EG[0])); v = int(round(1 + 199 * min(1, u ** (1 / .52)))); e = t - EG[1]; hud.paste(img, T_((f'{v}',), 300, .11, YEL), 540, 1450, hud.pop(t - EG[0], .16, .3) * (1 + (.22 * np.exp(-e * 9) if e >= 0 else 0)), 1.); hud.paste(img, T_(('EGGS',), 104, .13), 540, 1665, hud.pop(t - EG[0] - .05, .16, .2) if t > EG[0] + .05 else .01, 1.)
    if n == 'itch': tag(img, 'HER SPIT', 600, 900, 690, 1420, q, .35, L_ - .08, GRN, 130)
    if n == 'attack': tag(img, 'HISTAMINE!', 640, 1560, 800, 1270, t - HIT['pop'], .06, 9, (255, 90, 190), 118)
    if n == 'bump': word(img, 'ITCH!', 330, 540, 1500, t, EV.get('itch', T('bump') + .1), 99, -6, RED, 14 * np.exp(-max(t - EV.get('itch', T('bump') + .1), 0) * 5) + 4, i, .10)
    if n == 'scratch': word(img, 'NO!', 320, 540, 1540, t, EV.get('no', T('scratch') + .05), HIT['scr'] + .10, -7, RED, 16 * np.exp(-max(t - EV.get('no', T('scratch') + .05), 0) * 5) + 3, i); tag(img, 'GERMS', 560, 1010, 700, 1430, t - HIT['scr'], .55, 9 if K - k > 3 else .56, GRN, 130)
    if n == 'ice': word(img, 'AHHH...', 230, 540, 1540, t, HIT['ice'] + .06, 99, -4, ICE, 2, i, .16)
    draw_tank(img, t, i)
    if n == 'next': pill(img, t, EV.get('sub', T('next') + 1.7))
    captions(img, t)


if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
