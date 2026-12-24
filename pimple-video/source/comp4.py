"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, shot, NF, FPS, DUR, VO, TK, POUNCE, A0
from gauge import gauge, N as GN
from functools import lru_cache
TR = json.load(open(f'{HERE}/track4.json')) if os.path.exists(f'{HERE}/track4.json') else {}
CAPS = json.load(open(f'{HERE}/caps.json')) if os.path.exists(f'{HERE}/caps.json') else []
rng = lambda *k: np.random.default_rng([int(abs(x)) for x in k])
T = lambda n: ST[n]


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
def pressure(t):
    """needle position 0..1.1"""
    P = [(T('pus') - .05, .10), (T('swell'), .50), (T('finger'), .62), (T('squeeze'), .70), (T('squeeze') + 1.2, 1.0), (T('hold'), 1.09), (T('pop'), 1.10)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


def draw_gauge(img, t, i):
    a0, a1 = T('pus') + .06, T('pop') + .34
    if not a0 <= t < a1: return
    s = t - a0; crack = float(ss(T('hold') - .25, T('hold') - .18, t)); e = t - T('pop')
    p = pressure(t); hot = float(ss(.55, 1.0, p)); q = rng(i, 3); j = hot * hot * 9; p += q.normal(0, .004 + .018 * hot); g = gauge(p, crack, hot * (.70 + .15 * np.sin(t * 9))); sc = hud.pop(s, .2, .3) * (1.0 + .20 * hot); x, y, r = 190 + 22 * hot + q.normal(0, j), 1330 + q.normal(0, j), q.normal(0, hot * 2.)
    if e > 0: x -= 1900 * e; y += -600 * e + 2600 * e * e; r += 900 * e; sc *= 1 + 2.2 * e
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
def CAPY(t): return 350 if T('swell') <= t < T('squeeze') or t >= T('next') else 380 if T('squeeze') <= t < T('pop') else 430
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X else dflt


REWS = [('p9', 40), ('p7', 26), ('p5b', 58), ('p4', 26), ('p3', 40)]       # what flashes past while the film spools backwards


def rewind(k, K):
    """the film runs backwards: coming shots, last one first, tape noise, tracking tears"""
    u = k / K * len(REWS); j = min(int(u), len(REWS) - 1); d, f = REWS[j]; img = src(d, int(f - (u - j) * 12)).copy(); img = np.clip(img * np.clip(.36 / (img.mean() + 1e-4), .5, 2.2), 0, 1); q = rng(k, 91); img = whip(warp(img, 1.12, 0, 0), 0, 150 + 130 * abs(np.sin(u * np.pi))); y = np.arange(H); sh = np.zeros(H)
    for _ in range(5): c, w = q.uniform(0, H), q.uniform(20, 130); sh += np.exp(-((y - c) / w) ** 2) * q.uniform(-150, 150)
    sh += 5 * np.sin(y * .05 + k); mx = (XX + sh[:, None]).astype(np.float32); img = cv2.remap(img, mx, YY.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); r = np.roll(img[..., 0], 14, 1); b = np.roll(img[..., 2], -14, 1); img = np.stack([r, img[..., 1], b], -1)
    n = cv2.resize(q.random((H // 4, 60)).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); band = np.exp(-((y - ((k * 260 + 300) % (H + 300) - 150)) / 46) ** 2)[:, None]; img = img * (1 - .10 * (np.sin(y * 1.9)[:, None, None] > 0)) + ((n > .72) * band * .55)[..., None] + ((n > .985) * .30)[..., None]; L = img.mean(-1, keepdims=True); return np.clip(L + (img - L) * .80, 0, 1) * np.array([.92, 1., 1.10], np.float32)


GR = {'open': dict(sat=1.24, con=.44), 'ride': dict(sat=1.14, con=.34), 'jam': dict(sat=1.12, con=.32), 'germs': dict(sat=1.12, con=.30), 'alarm': dict(sat=1.05, con=.30), 'breach': dict(sat=1.14, con=.34), 'pus': dict(sat=1.12, con=.32), 'swell': dict(sat=1.24, con=.40), 'finger': dict(sat=1.20, con=.40), 'squeeze': dict(sat=1.20, con=.44), 'hold': dict(sat=1.20, con=.44), 'pop': dict(sat=1.20, con=.38), 'free': dict(sat=1.18, con=.38), 'below': dict(sat=1.16, con=.34), 'scar': dict(sat=1.12, con=.36), 'patch': dict(sat=1.20, con=.40), 'next': dict(sat=1.18, con=.38)}


def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k
    img = rewind(k, K) if n == 'rew' else src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .30; wp = (0, 0); X = hp(d, f)

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]
    if n == 'open':
        fl = .05 * np.exp(-k / 1.2); g = float(ss(.5, 2.4, q)); a = 2 + 11 * g * g; dx, dy, r = a * np.sin(t * 97), a * np.cos(t * 83), .04 * a * np.sin(t * 61); z = 1.05 + .04 * g + .07 * np.exp(-k / 3); u = float(ss(K / FPS - .62, K / FPS, q)); ub = .22 * u + .10 * np.exp(-k / 3); cx, cy = np.clip(X[0], 250, 830), np.clip(X[1], 500, 1300); ca = 1 + 6 * u; top = .22
    elif n == 'rew': ca = 3; z = 1.05
    elif n == 'ride':
        ub = .05 + .28 * np.exp(-k / 2.5) + .20 * max(0, 1 - end / 5) ** 2; fl = .10 * np.exp(-k / 2); flc = (1, .7, .4); cx, cy = 540 + .4 * (X[0] - 540), 960 + .4 * (X[1] - 960); ca = 2
    elif n == 'jam':
        a = aft('slam'); ub = .22 * np.exp(-k / 2) + .25 * max(0, 1 - end / 4) ** 2; hit(HIT['slam'], 88, 6.); fl = .42 * np.exp(-a * 16) if a >= 0 else 0; flc = (1, .92, .8); z = 1.04 + .15 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 10 * np.exp(-a * 7) if a >= 0 else 1
    elif n == 'germs':
        ub = .20 * np.exp(-k / 2.5) + .20 * max(0, 1 - end / 4) ** 2
        for j, h in enumerate(TK): hit(h, 10 + 2.5 * j, 12); z += .028 * np.exp(-max(t - h, 0) * 14) * (t >= h)
        p = float(ss(POUNCE, POUNCE + .5, t)); a = 13 * p; dx += a * np.sin(t * 93); dy += a * np.cos(t * 81); z += .05 * p; ca = 1.5 + 5 * p
    elif n == 'alarm':
        a = aft('wave'); hit(HIT['wave'], 55, 5); ub = .20 * np.exp(-k / 2) + .05 + .25 * max(0, 1 - end / 4) ** 2; fl = .28 * np.exp(-a * 12) if a >= 0 else 0; flc = (1, .6, .2); z = 1.05 + .06 * np.exp(-max(a, 0) * 5); ca = 6 * np.exp(-max(a, 0) * 4)
    elif n == 'breach':
        a = aft('crash'); ub = .20 * np.exp(-k / 2) + (.12 * np.exp(-a * 3) if a > 0 else 0) + .25 * max(0, 1 - end / 4) ** 2; hit(HIT['crash'], 95, 5.5); fl = .50 * np.exp(-a * 14) if a >= 0 else 0; flc = (.7, .9, 1); z = 1.04 + .14 * np.exp(-max(a, 0) * 6) * (a >= 0); ca = 11 * np.exp(-a * 5) if a >= 0 else 1
        if a < 0: b = 14 * float(ss(-.4, 0, a)); dx += b * np.sin(t * 101); dy += b * np.cos(t * 88)
    elif n == 'pus':
        g = float(ss(0, K / FPS, q)); a = 3 + 15 * g * g; dx, dy, r = a * np.sin(t * 101), a * np.cos(t * 89), .05 * a * np.sin(t * 61); z = 1.05 + .09 * g; ub = .20 * np.exp(-k / 2); ca = 5 * g; fl = .22 * np.exp(-k / 1.5); flc = (1, .8, .3)
    elif n == 'swell':
        g = q / (K / FPS); a = 2 + 12 * g * g; dx, dy, r = a * np.sin(t * 95), a * np.cos(t * 82), .05 * a * np.sin(t * 57); z = 1.05 + .05 * g; fl = .22 * np.exp(-k / 1.4); flc = (1, .5, .7); ca = 1 + 4 * g; wp = (0, 900 * max(0, 1 - end / 4) ** 2); top = .24
    elif n == 'finger':
        g = float(ss(.1, K / FPS - .1, q)); a = 1 + 12 * g * g; wp = (0, 900 * max(0, 1 - k / 4) ** 2); dx, dy = a * np.sin(t * 91), a * np.cos(t * 79); z = 1.05 + .08 * g; ca = 1 + 4 * g; ub = .22 * max(0, 1 - end / 4) ** 2; top = .22
    elif n == 'squeeze':
        g = float(ss(0, K / FPS, q)); a = 3 + 19 * g ** 1.4; dx, dy, r = a * np.sin(t * 97), a * np.cos(t * 83), .05 * a * np.sin(t * 59); z = 1.05 + .13 * g; fl = .30 * np.exp(-k / 1.4); flc = (1, .5, .4); ca = 2 + 8 * g; ub = .15 * np.exp(-k / 1.8) + .04 * g
    elif n == 'hold': z = 1.22 + .012 * k; top = .4
    elif n == 'pop':
        a = 52 * np.exp(-q * 1.8); dx, dy, r = a * np.sin(t * 103), a * np.cos(t * 91), .04 * a * np.sin(t * 67); fl = 1.35 * np.exp(-k / 1.2) + .60 * max(0, 1 - end / 3) ** 1.5; flc = (1, .97, .85); ub = .10 + .28 * np.exp(-k / 3); ca = 13 * np.exp(-q * 2); z = 1.08; cx, cy = 540, 1060
    elif n == 'free':
        fl = .60 * np.exp(-k / 1.8); flc = (1, .95, .8); hit(T('free'), 44, 5); ub = .20 * np.exp(-k / 3); z = 1.04 + .05 * float(ss(.3, 3.3, q)); ca = 7 * np.exp(-q * 4); wp = (0, -900 * max(0, 1 - end / 4) ** 2); top = .24
    elif n == 'below':
        a = aft('rip'); g = float(ss(0, HIT['rip'] - T('below'), q)); wp = (0, -900 * max(0, 1 - k / 4) ** 2); ub = .22 * max(0, 1 - end / 4) ** 2
        if a < 0: b = 2 + 13 * g * g; dx, dy = b * np.sin(t * 101), b * np.cos(t * 88); z = 1.04 + .08 * g
        else: hit(HIT['rip'], 84, 5); fl = .38 * np.exp(-a * 12); flc = (1, .85, .5); z = 1.04 + .15 * np.exp(-a * 6); ca = 10 * np.exp(-a * 5); ub += .08 * np.exp(-a * 2); cx, cy = 620, 700
    elif n == 'scar': ub = .16 * np.exp(-k / 2.5); z = 1.04 + .06 * float(ss(0, 1.2, q)); wp = (900 * max(0, 1 - end / 4) ** 2, 0); top = .24
    elif n == 'patch':
        a = aft('slap'); wp = (900 * max(0, 1 - k / 4) ** 2, 0); hit(HIT['slap'], 78, 6.5); fl = .40 * np.exp(-a * 16) if a >= 0 else 0; flc = (.85, 1, .97); z = 1.04 + .12 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 8 * np.exp(-a * 7) if a >= 0 else 1; ub = .25 * max(0, 1 - end / 4) ** 2; top = .22
    elif n == 'next':
        a = aft('land'); g = float(ss(K / FPS - 1.0, K / FPS, q)); hit(HIT['land'], 40, 7); b = 14 * g * g; dx += b * np.sin(t * 98); dy += b * np.cos(t * 85); z = 1.05 + .10 * g; fl = 1.4 * max(0, 1 - end / 4) ** 1.6; ub = .25 * np.exp(-k / 2.5) + .32 * max(0, 1 - end / 7) ** 2; ca = 1 + 5 * g; top = .22
    img = grade(img, **GR.get(n, dict(sat=1.12, con=.3))) if n != 'rew' else img
    if n == 'hold': L = img.mean(-1, keepdims=True); img = (L + (img - L) * .40) * .74; img = vig(img, (0, 0, 0), .75, .42)
    # light drawn into the scene
    if n == 'open' and end < 20: lines(img, i, 26, (1, .92, .6), .35 * float(ss(20, 5, end)), cx, cy, 380)
    if n == 'ride': lines(img, i, 26, (1, .78, .45), .32, cx, cy, 360)
    if n == 'jam' and t < HIT['slam']: lines(img, i, 20, (.6, .9, 1), .30, 540, 940, 380)
    if n == 'germs' and t > POUNCE: lines(img, i, 26, (.6, 1, .4), .30 * float(ss(POUNCE, POUNCE + .4, t)), 540, 960, 420)
    if n == 'alarm' and on('wave'):
        a = aft('wave'); R = 120 + 1500 * a; D_ = np.hypot(XX - X[0], (YY - X[1])); img = img + (np.exp(-((D_ - R) / (30 + 60 * a)) ** 2) * .55 * np.exp(-a * 2.2))[..., None] * np.array([1, .62, .2], np.float32); img = vig(img, (.95, .05, .0), .42 * (.72 + .28 * np.sin(a * 11)), .5)
    if n == 'breach' and on('crash'): lines(img, i, 44, (.6, .9, 1), .55 * np.exp(-aft('crash') * 2.4), 540, 960, 260)
    if n in ('pus', 'swell', 'squeeze'): p = pressure(t); img = vig(img, (.85, .02, .0), (.10 + .48 * float(ss(.5, 1.05, p))) * (.85 + .15 * np.sin(t * 9)), .55)
    if n == 'squeeze': lines(img, i, 18, (1, 1, 1), .22 * k / K, 540, 900, 520)
    if n == 'pop': lines(img, i, 80, (1, .97, .75), .65 * np.exp(-q * 1.5), 540, 1060, 300, 3.2, (300, 900))
    if n == 'below' and on('rip'): lines(img, i, 30, (1, .85, .4), .42 * np.exp(-aft('rip') * 2.2), 640, 760, 240)
    if n == 'next' and end < 26: lines(img, i, 24, (1, .7, .8), .35 * float(ss(26, 6, end)), 540, 1000, 380)
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1 if k < 6 else -1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r)
    img = chroma(img, float(ca))
    # liquid on the lens
    if n == 'pop' and k > 99: img = lens(img, splat_map(12, 16, 40, 120, 3), (1., .90, .40), .62, min(1, (k - 4) / 5), 0., .12)
    if n == 'free' and q < 2.0: img = lens(img, splat_map(21, 13, 34, 100, 2), (1., .93, .62), .16, min(1, .4 + q * 9) * (1 - float(ss(.8, 2.0, q))), 60 * q * q + 14 * q, .10)
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.6))
    img = finish(img, i, .75 if n != 'hold' else 1.2, top=top, bl=.42)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


def you(img, x, y, R, q, a, b, side=-1, dy=1, size=120):
    """yellow YOU label with an arrow that follows the drop"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); bx, by = np.clip(x + side * 330, 150, 930), np.clip(y + dy * (R + 170), 300, 1700); bo = 10 * np.sin(q * 14); th = np.arctan2(y - by, x - bx); ex, ey = x - np.cos(th) * (R * .95 + 22 + bo), y - np.sin(th) * (R * .95 + 22 + bo); arrow(img, bx + 120 * np.cos(th) + 10, by + 95 * np.sin(th), ex, ey, op=op); hud.paste(img, T_(('YOU',), size, .13, (255, 214, 10)), bx, by + 15, hud.pop(q - a, .18, .3), op, -5)


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2])
    if t < T('ride') - .02: hud.badge(img, t)
    if n == 'open': you(img, X[0], X[1], X[2], q, .06, K / FPS - .62, -1, 1)
    if n == 'rew':
        for j in range(3): c = (.55 + .45 * np.sin(k * .7 - j * 1.1)); m = np.zeros((H // 2, W // 2), np.uint8); x0 = 270 + (j - 1) * 95; cv2.fillPoly(m, [np.array([[x0 + 42, 640], [x0 - 42, 700], [x0 + 42, 760]], np.int32)], 255, cv2.LINE_AA); o = cv2.dilate(m, np.ones((13, 13))); up = lambda a: cv2.resize(a, (W, H)).astype(np.float32)[..., None] / 255; img *= 1 - up(o) * .9; img += up(m) * np.array([1, .84, .04], np.float32) * c
        word(img, 'REWIND!', 190, 540, 1160, t, T('rew'), T('rew') + 9, -4, None, 6, i, .08)
    if n == 'ride': you(img, X[0], X[1], X[2], q, .10, 1.0, 1 if X[0] < 540 else -1, 1, 104)
    if n == 'jam': word(img, 'SLAM!', 225, 550, 1480, t, HIT['slam'], HIT['slam'] + .72, -6, None, 9 * np.exp(-max(t - HIT['slam'], 0) * 5), i)
    if n == 'germs' and t >= TK[0] and t < POUNCE + .12:
        j = max(a for a, h in enumerate(TK) if t >= h); e = t - TK[j]; s = f'x{2 ** (j + 1)}'; hud.paste(img, T_((s,), 170 + 9 * j, .12, (170, 255, 60)), 540, 1500, 1 + .45 * np.exp(-e * 16), min(1, (POUNCE + .12 - t) / .08), -4)
    if n == 'germs': word(img, 'YUM!', 235, 545, 1500, t, POUNCE + .14, 99, -7, (170, 255, 60), 8, i)
    if n == 'breach': word(img, 'CRASH!', 215, 550, 1500, t, HIT['crash'], HIT['crash'] + .75, -6, (150, 225, 255), 9 * np.exp(-max(t - HIT['crash'], 0) * 5), i)
    if n == 'squeeze': word(img, 'NOOOO!', 250, 560, 1650, t, T('squeeze') + .80, T('hold') + .10, -3, (255, 60, 40), 4 + 9 * k / K, i, .09)
    if n == 'pop': word(img, 'POP!', 440, 540, 1010, t, T('pop') + .03, 99, -7, (255, 214, 10), 15 * np.exp(-q * 3), i, .10)
    if n == 'free':
        a0 = EV.get('pct0', 1.5)
        if q > a0: u = min(1, (q - a0) / .80); v = int(round(85 * (1 - (1 - u) ** 2.2))); hud.paste(img, T_((f'{v}%',), 270, .11, (255, 214, 10)), 540, 1440, hud.pop(q - a0, .16, .3) * (1 + .12 * np.exp(-max(0, q - a0 - .80) * 9) * (u >= 1)), min(1, (K - k) / 3)); hud.paste(img, T_(('OF 12 TO 24 YEAR OLDS',), 62, .13), 540, 1640, hud.pop(q - a0 - .1, .16, .2) if q > a0 + .1 else 0.01, min(1, (K - k) / 3))
    if n == 'below':
        e = t - HIT['rip']; word(img, 'DEEPER!', 215, 540, 1530, t, EV.get('deeper', HIT['rip']), 99, -5, (255, 90, 50), 9 * np.exp(-max(t - EV.get('deeper', 0), 0) * 4), i)
        if .12 < e < 1.0: b = 26 * abs(np.sin(e * 7)); arrow(img, 890, 1000 + b, 890, 1290 + b, (1., .35, .2), 44, min(1, (e - .12) / .08) * min(1, (1.0 - e) / .1))
    if n == 'scar' and 'forever' in EV: word(img, 'FOREVER', 215, 540, 1500, t, EV['forever'], 99, -4, (170, 215, 255), 3, i)
    if n == 'patch': word(img, 'HANDS OFF!', 205, 540, 1500, t, T('patch') + .07, HIT['slap'] - .02, -5, (255, 70, 50), 4, i, .09)
    if n == 'patch': word(img, 'SLAP!', 235, 550, 1500, t, HIT['slap'], HIT['slap'] + .66, -7, (120, 255, 225), 9 * np.exp(-max(t - HIT['slap'], 0) * 5), i)
    draw_gauge(img, t, i)
    if n == 'next': pill(img, t, EV.get('sub', T('next') + 2.0))
    captions(img, t)


if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
