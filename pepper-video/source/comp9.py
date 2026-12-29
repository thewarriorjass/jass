"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0, CUE, BASE

from tank9 import tank
from functools import lru_cache
TR = json.load(open(f'{HERE}/track9.json')) if os.path.exists(f'{HERE}/track9.json') else {}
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


# ------------------------------------------------------------------ fire and heat drawn over the picture
import glob as _g
FIRE = {}
def clip(name):
    if name not in FIRE: FIRE[name] = [cv2.imread(p, -1) for p in sorted(_g.glob(f'{HERE}/tex/fire2/{name}/*.png'))]
    return FIRE[name]


def firecol(h): return np.stack([np.clip(h * 2.9, 0, 1), np.clip(h * 1.75 - .40, 0, 1) ** 1.2 * .92, np.clip(h * 1.5 - 1.08, 0, 1) * .8], -1)
def flames(img, t, h, a=1., seed=0, y1=1980, sp=1.):
    """a wall of real simulated fire standing on the lower edge of the screen, h pixels tall"""
    if h < 30 or a < .02: return img
    C = clip('wall'); q = C[int(t * 30 * sp + seed * 37) % len(C)].astype(np.float32) / 255; q = np.roll(q, seed * 131, 1); hh = int(max(h, 1000)); q = cv2.resize(np.concatenate([q, q, q[:, :96]], 1), (1296, hh), interpolation=cv2.INTER_CUBIC)[:, 90:90 + W]; g = np.zeros((H, W), np.float32); y0 = int(y1 - hh); s0 = max(0, -y0); e = min(H, y1); g[max(0, y0):e] = q[s0:s0 + e - max(0, y0)]
    up = np.clip((y1 - YY) / h, 0, 3); g = np.clip(np.clip(g, 0, 1) * (1 - .55 * np.minimum(up, 1)) - .85 * np.clip(up - .35, 0, 2) ** 1.5 * (hh > h), 0, 1); al = (ss(.10, .42, g) * a)[..., None]; gl = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)); return img * (1 - al) + firecol(g) * al + (gl * a * .55)[..., None] * np.array([1., .22, .02], np.float32)


@lru_cache(1)
def hazemap():
    from scipy.ndimage import gaussian_filter
    q = np.random.default_rng(8); f = lambda k: gaussian_filter(q.normal(size=(480, 270)), k, mode='wrap').astype(np.float32); a, b = f(9), f(4.5); return a / a.std() + .5 * b / b.std()
def haze(img, k, t):
    """hot air shimmers: the picture wobbles in rising waves, k pixels"""
    if k < .5: return img
    m = hazemap(); a = np.roll(m, -int(t * 520) % 480, 0); b = np.roll(m[::-1], -int(t * 380 + 100) % 480, 0); up = lambda x: cv2.resize(cv2.GaussianBlur(x, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_LINEAR); return cv2.remap(img, np.clip(XX + up(a) * k, 0, W - 1), np.clip(YY + up(b) * k * .7, 0, H - 1), cv2.INTER_LINEAR)


# ------------------------------------------------------------------ overlays
def level(t):
    """the heat meter, 0..1"""
    h = HIT; P = [(h['land'], .0), (h['land'] + .25, .10), (T('key'), .15), (h['key'], .18), (h['go'], .26), (T('nerve') - .05, .40), (h['zap'], .46), (h['hots'][0], .50), (h['hots'][0] + .1, .57), (h['hots'][1], .58), (h['hots'][1] + .1, .65), (h['hots'][2], .66), (h['hots'][2] + .1, .73), (h['arr'], .80), (h['burn'], .84), (h['burn'] + .15, .92), (T('head'), .93), (HUSH, .985), (h['fire'], 1.)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


def draw_tank(img, t, i):
    a0, a1 = HIT['land'] + .55, HIT['fire'] + .35
    if not a0 <= t < a1 or HUSH <= t < HIT['fire']: return
    KT = [HIT[x] for x in ('land', 'key', 'go', 'zap', 'arr', 'burn')] + HIT['hots']; s = t - a0; v = level(t); hot = float(ss(.30, 1.0, v)); q = rng(i, 3); k = max((np.exp(-(t - x) * 8) for x in KT if t >= x), default=0.); e = t - HIT['fire']; g = tank(v, t, k, hot); sc = .94 * hud.pop(s, .2, .3) * (1 + .20 * k); j = 4 * hot + 10 * k; x, y, r = 128 + q.normal(0, j), 1190 + q.normal(0, j), q.normal(0, hot * .8 + 2 * k)
    if e > 0: x -= 1900 * e; y += -2600 * e + 5000 * e * e; r -= 900 * e; sc *= 1 + 1.2 * e; p_ = (g.shape[0] - g.shape[1]) // 2; g = np.pad(g, ((0, 0), (p_, p_), (0, 0)))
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
CAPS_Y = dict(open=400, bite=330, splat=330, key=330, alarm=330, nerve=330, race=330, head=300, fire=300, calm=300, sweat=300, milk=300, wave=330, champ=300, thund=300, nope=300, next=330)
def CAPY(t): return CAPS_Y.get(shot(min(int(t * FPS + 1e-6), NF - 1))[0], 330)
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X and X[int(np.clip(f, 0, len(X) - 1))] else dflt


GR = {'open': dict(sat=1.14, con=.30), 'bite': dict(sat=1.14, con=.32), 'key': dict(sat=1.14, con=.32), 'fire': dict(sat=1.18, con=.36), 'milk': dict(sat=1.20, con=.36), 'wave': dict(sat=1.14, con=.28), 'champ': dict(sat=1.18, con=.34), 'thund': dict(sat=1.18, con=.36)}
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
    if n == 'open':
        z = 1.04 + .05 * dw('hot1', 6.5) + .10 * dw('hot2', 6.5) + .08 * dec('gape', 7) + .10 * dec('chomp', 8); hit(w0('hot1'), 28, 7); hit(w0('hot2'), 62, 7); hit(HIT['gape'], 46, 7); hit(HIT['chomp'], 60, 7); u = float(ss(HIT['gape'], HIT['chomp'], t)); buzz_(1 + 7 * u); ub = .10 * dw('hot2', 7) + .10 * u * (t < HIT['chomp']) + .12 * dec('gape', 8) + out(.36, 6); ca = 1 + 5 * dw('hot2', 6) + 5 * u; top = .16; hz = 6 * float(ss(0, .3, t - w0('hot1', 1.)))
    elif n == 'bite': a = aft('crunch'); u = float(ss(-.9, 0, a)) * (a < 0); ub = .32 * np.exp(-k / 3) + .06 * u + .22 * dec('crunch', 6) + out(.30, 5); buzz_(2 + 7 * u + 8 * dec('crunch', 3)); hit(HIT['crunch'], 130, 5.2); z = 1.05 + .06 * u + .19 * dec('crunch', 6); fl = .16 * dec('crunch', 14); flc = (1, .45, .25); ca = 2 + 11 * dec('crunch', 5) + 3 * u
    elif n == 'splat': a = aft('land'); ub = .34 * np.exp(-k / 3) + .18 * dec('land', 7) + out(.26, 5); hit(HIT['land'], 120, 5.5); z = 1.04 + .16 * dec('land', 6.5) + .05 * dw('alm', 7); hit(w0('alm'), 34, 8); buzz_(1); ca = 2 + 9 * dec('land', 6) + 3 * dw('alm', 6); fl = .10 * dec('land', 14); flc = (1, .7, .3); hz = 4 * float(ss(.4, 1., a))
    elif n == 'key': a = aft('key'); u = float(ss(-.7, 0, a)) * (a < 0); wp = (inn(900), 0); buzz_(1 + 4 * u); hit(HIT['key'], 84, 6.5); z = 1.04 + .05 * u + .15 * dec('key', 7); fl = .14 * dec('key', 14); flc = (1, .8, .4); ub = .14 * dec('key', 7) + out(.26, 4); ca = 1.5 + 8 * dec('key', 6)
    elif n == 'alarm': a = aft('go'); ub = .26 * np.exp(-k / 2.5) + .08 * dec('go', 5) + out(.34, 5); hit(HIT['go'], 80, 5); buzz_(3 + 6 * (a > 0)); z = 1.05 + .11 * dec('go', 5); ca = 3 + 6 * dec('go', 4); hz = 7
    elif n == 'nerve':
        wp = (0, inn(900)); hit(HIT['zap'], 88, 5.5); a = aft('zap'); buzz_(1 + 6 * float(ss(-.5, 0, a)) * (a < 0) + 5 * dec('zap', 1.2)); z = 1.05 + .12 * dec('zap', 6.5); fl = .16 * dec('zap', 13); flc = (1, .55, .2); ca = 2 + 8 * dec('zap', 5); ub = .14 * dec('zap', 6) + out(.32, 6); cy = 900; hz = 5; pk = 0.
        for p_ in HIT['hots']:
            if t >= p_: e_ = t - p_; pk = max(pk, np.exp(-e_ * 7)); hit(p_, 84, 7)
        z += .12 * pk; ca += 7 * pk; fh = 260 * float(ss(HIT['hots'][0], HIT['hots'][2], t)) + 150 * pk * (t >= HIT['hots'][0])
    elif n == 'race':
        a, b = aft('arr'), aft('burn')
        if a < 0: ub = .22 * np.exp(-k / 3) + .10; buzz_(7); z = 1.07; ca = 5; r += 1.6 * np.sin(q * 7)
        else: hit(HIT['arr'], 80, 6); hit(HIT['burn'], 110, 5); z = 1.04 + .10 * dec('arr', 7) + .15 * dec('burn', 6); ub = .16 * dec('arr', 8) + .14 * dec('burn', 7) + out(.26); ca = 2 + 7 * dec('arr', 6) + 9 * dec('burn', 5); buzz_(1.5 + 5 * (b > 0)); fl = .16 * dec('arr', 14) + .16 * dec('burn', 10); flc = (1, .7, .85) if b < 0 else (1, .35, .08); hz = 6 * (b > 0); fh = 420 * float(ss(0, .25, b)) * (b > 0)
    elif n == 'head':
        z = 1.04 + .03 * q; ca = 1.5; ub = .12 * np.exp(-k / 2); hz = 2 + 4 * float(ss(0, L_, q)); buzz_(1 + 5 * float(ss(0, L_, q)))
        for e_ in ('n3', 'n2', 'n1'): z += .05 * dw(e_, 7); hit(w0(e_), 30, 8); ca += 3 * dw(e_, 6)
        fh = 90 + 260 * float(ss(0, L_, q))
        if t >= HUSH: z += .07 * float(ss(HUSH, HIT['fire'], t)); fh = 0; hz = 0
    elif n == 'fire': a = aft('fire'); hit(HIT['fire'], 150, 3.6); buzz_(4 + 20 * np.exp(-a * 2.4)); fl = .95 * dec('fire', 12); flc = (1, .72, .32); ub = .02 + .34 * np.exp(-a * 5.5); z = 1.07 + .20 * dec('fire', 5); ca = 3 + 14 * dec('fire', 2.6); cx, cy = 540, 760; ub += out(.10, 3); hz = 4.5; fh = 460 + 300 * np.exp(-a * 2.2); hit(w0('aah'), 60, 5)
    elif n == 'calm': fl = 0; z = 1.04 + .015 * q; ca = .6; ub = .05 * np.exp(-k / 2) + out(.24); img *= 1.; hit(w0('noth'), 20, 9); z += .04 * dw('noth', 8) + .05 * dw('trick', 8)
    elif n == 'sweat':
        wp = (inn(800), 0); z = 1.04; buzz_(2); ca = 1.5; ub = out(.26)
        for e_ in ('sweat', 'tears', 'snot'): z += .10 * dw(e_, 7); hit(w0(e_), 64, 7); ca += 5 * dw(e_, 6); ub += .10 * dw(e_, 9)
    elif n == 'milk': a = aft('slam'); wp = (inn(900), 0) if k < 8 else (0, 0); buzz_(1 + 5 * float(ss(-.25, 0, a)) * (a < 0)); hit(HIT['slam'], 120, 5.5); z = 1.05 + .16 * dec('slam', 6.5); fl = .12 * dec('slam', 14); flc = (.9, .97, 1); ca = 1.2 + 8 * dec('slam', 6); ub = .12 * dec('slam', 7) + out(.30); cy = 1000
    elif n == 'wave': a = aft('wash'); ub = .30 * np.exp(-k / 2.5) + .10 * dec('wash', 6) + out(.30, 5); hit(HIT['wash'], 80, 6); buzz_(3); z = 1.05 + .10 * dec('wash', 6); ca = 2 + 5 * dec('wash', 6)
    elif n == 'champ': wp = (0, inn(700)); z = 1.04 + .03 * q; buzz_(1); ca = 1.; ub = out(.26); hit(w0('man', T('champ') + .05), 22, 8)
    elif n == 'thund': a = aft('thun'); ub = .18 * np.exp(-k / 2.5) + .16 * dec('thun', 6) + out(.22); hit(HIT['thun'], 140, 4.6); buzz_((3 + 9 * dec('thun', 2)) * (a >= 0) + 1); z = 1.05 + .18 * dec('thun', 5.5); fl = .55 * dec('thun', 9); flc = (.80, .74, 1); ca = 2 + 11 * dec('thun', 4); cy = 760
    elif n == 'nope': z = 1.04 + .05 * q; ca = .8; ub = .16 * np.exp(-k / 2.5) + out(.30); hit(w0('dont'), 34, 8); z += .06 * dw('dont', 8)
    elif n == 'next':
        a = aft('hic1'); ub = .24 * np.exp(-k / 2.5) + .26 * dec('hic1', 6); buzz_(1 + 6 * dec('hic1', 3)); z = 1.05 + .16 * dec('hic1', 6); hit(HIT['hic1'], 90, 5); ca = 2 + 8 * dec('hic1', 5)
    elif n == 'sub':
        a = aft('hic'); u = float(ss(-.4, 0, a)) * (a < 0); ub = .22 * np.exp(-k / 2.5) + .30 * dec('hic', 6) + out(.26, 4); buzz_(1 + 4 * u + 6 * dec('hic', 3)); z = 1.03 + .04 * u + .18 * dec('hic', 6); hit(HIT['hic'], 140, 5); ca = 2 + 10 * dec('hic', 5)
        img = vig(img, (.10, .0, .10), .55, .55)
    elif n == 'loop': ub = .30 * np.exp(-k / 3); z = 1.04; ca = 1
    img = grade(img, **GR.get(n, dict(sat=1.14, con=.32)))
    if t >= HUSH and n == 'head': u = float(ss(HUSH, HUSH + .10, t)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .55) * .55, u); img = vig(img, (.02, 0, 0), .8 * u, .38)
    # light drawn into the scene
    if n == 'bite' and on('crunch'): lines(img, i, 46, (1, .55, .30), .45 * dec('crunch', 3), 540, 900, 300)
    if n == 'splat': lines(img, i, 40, (1, .75, .40), .45 * dec('land', 3.2), 540, 1000, 330)
    if n == 'key' and on('key'): lines(img, i, 40, (1, .9, .55), .50 * dec('key', 3.4), 540, 940, 330)
    if n == 'alarm': img = vig(img, (.30, .0, .03), .42, .62)
    if n == 'nerve' and on('zap'): lightning(img, i, (540, 1000), 3, .42 * np.exp(-aft('zap') * 1.5), (420, 950), (1., .42, .06), 5); lines(img, i, 34, (1, .7, .35), .36 * dec('zap', 3), 540, 900, 330)
    if n == 'race' and not on('arr'): lines(img, i, 36, (1, .80, .55), .30, 540, 900, 380)
    if n == 'race' and on('burn'): lines(img, i, 40, (1, .55, .2), .40 * dec('burn', 3), 540, 940, 330)
    if n == 'head': img = vig(img, (.95, .05, .0), .40 * float(ss(0, L_, q)) * (t < HUSH), .55)
    if n == 'fire': lines(img, i, 80, (1, .75, .30), .50 * dec('fire', 2.4) + .08, cx, cy, 300, 3., (300, 900))
    if n == 'milk' and on('slam'): lines(img, i, 44, (.95, 1, 1), .45 * dec('slam', 3.2), 540, 900, 330)
    if n == 'thund' and on('thun'): lines(img, i, 56, (.85, .80, 1), .50 * dec('thun', 2.6), 540, 700, 300)
    if n == 'next' and on('hic1'): lines(img, i, 60, (1, .90, .70), .45 * dec('hic1', 3), 540, 1000, 300)
    if n == 'sub' and on('hic'): lines(img, i, 60, (1, .90, .70), .55 * dec('hic', 3), 540, 1000, 300)
    if hz: img = haze(img, hz, t)
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    # liquid on the lens, fire at the lower edge
    if n == 'bite' and aft('crunch') > .06: a = aft('crunch') - .06; img = lens(img, splat_map(31, 7, 30, 84, 3), (1., .30, .02), .40, min(1, .4 + a * 8), 130 * a * a + 30 * a, .12)
    if n == 'milk' and aft('slam') > .05: a = aft('slam') - .05; img = lens(img, splat_map(12, 7, 30, 84, 3), (1., .99, .95), .80, min(1, .4 + a * 8), 150 * a * a + 30 * a, .10)
    if n == 'wave' and aft('wash') > .10: a = aft('wash') - .10; img = lens(img, splat_map(23, 8, 34, 90, 2), (1., .99, .95), .72, min(1, .4 + a * 8), 90 * a * a + 20 * a, .10)
    if fh > 40: img = flames(img, t, fh * (1 + .05 * np.sin(t * 23)), .96, 0); n == 'fire' and (img := flames(img, t + .4, fh * .62, .96, 1))
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.6))
    img = finish(img, i, .75, top=top, bl=.36)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


def you(img, x, y, R, q, a, b, side=-1, dy=1, size=120, by_=None):
    """yellow YOU label with an arrow that follows the cell"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); bx, by = np.clip(x + side * 330, 150, 930), (np.clip(y + dy * (R + 170), 300, 1700) if by_ is None else by_); bo = 10 * np.sin(q * 14); th = np.arctan2(y - by, x - bx); ex, ey = x - np.cos(th) * (R * .95 + 22 + bo), y - np.sin(th) * (R * .95 + 22 + bo); arrow(img, bx + 120 * np.cos(th) + 10, by + 95 * np.sin(th), ex, ey, op=op); hud.paste(img, T_(('YOU',), size, .13, (255, 214, 10)), bx, by + 15, hud.pop(q - a, .18, .3), op, -5)


def tag(img, s, x, y, bx, by, q, a, b, col, size=84, rot=-4):
    """coloured label with an arrow to a point"""
    if not a <= q < b: return
    op = min(1, (q - a) / .08) * min(1, (b - q) / .1); th = np.arctan2(y - by, x - bx); bo = 10 * np.sin(q * 14); arrow(img, bx + 130 * np.cos(th), by + 95 * np.sin(th), x - np.cos(th) * bo, y - np.sin(th) * bo, tuple(c / 255 for c in col), op=op); hud.paste(img, T_((s,), size, .13, col), bx, by + 12, hud.pop(q - a, .18, .3), op, rot)


def stamp(img, s, x, y, t, t0, col, size=200, rot=-10):
    if t < t0: return
    u = min(1, (t - t0) / .10); hud.paste(img, T_((s,), size, .10, col), x, y, 1 + 1.6 * (1 - u) ** 2, min(1, .3 + u), rot)


def overlay(img, i, t, n, k, K, q):
    X = hp(shot(i)[1], shot(i)[2]); aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); jw = lambda e, a=12: a * np.exp(-max(t - w0(e), 0) * 5); L_ = K / FPS; GRN, RED, YEL, ORA, CYA, WHT, BLU = (150, 255, 60), (255, 52, 30), (255, 214, 10), (255, 130, 20), (130, 230, 255), (255, 255, 255), (70, 180, 255)
    draw_tank(img, t, i)
    if t < T('bite') - .02: hud.badge(img, t)
    if n == 'open':
        a_, b_ = w0('hot1', 1.), w0('hot2', 1.5); e_ = w0('andh', b_ + .8) - .02; you(img, X[0], X[1], X[2], q, -.30, a_ - .04, -1, 1, by_=1500); word(img, 'ON EARTH!', 235, 560, 1610, t, w0('earth', b_ + .4), e_ + .10, -6, YEL, 5, i, .10); word(img, 'HOTTEST', 220, 540, 400, t, a_, e_, -4, WHT, 3, i, .10); word(img, 'PEPPER!', 270, 540, 640, t, b_, e_, -4, RED, 5, i, .10)
        word(img, 'CHOMP!', 270, 540, 1620, t, HIT['gape'] + .04, 99, -6, YEL, 6, i, .10)
    if n == 'bite': word(img, 'CRUNCH!', 300, 560, 1500, t, HIT['crunch'], 99, -7, YEL, jit('crunch', 18) + 2, i, .09)
    if n == 'splat': word(img, 'SPLAT!', 310, 560, 1540, t, HIT['land'], HIT['land'] + .95, -7, ORA, jit('land', 16), i, .10); word(img, 'HEAT ALARMS!', 164, 580, 1590, t, w0('alm'), 99, -4, RED, jw('alm', 10) + 2, i, .10)
    if n == 'key': X_ = X; t < HIT['key'] - .06 and you(img, X[0], X[1], X[2], q, .06, 9, SIDE('key'), 1); word(img, 'CLICK!', 320, 580, 1540, t, HIT['key'], 99, -7, YEL, jit('key', 16), i, .09)
    if n == 'alarm':
        for j, (x_, y_, s_, r_) in enumerate(((760, 720, 150, 9), (420, 1010, 180, -8), (690, 1330, 220, 6), (480, 1610, 270, -6))): word(img, 'BEEP!', s_, x_, y_, t, HIT['go'] + .10 + .20 * j, 99, r_, (YEL, ORA, YEL, RED)[j], 6, i, .09)
    if n == 'nerve':
        PN = HIT['hots']; tag(img, 'GIANT NERVE', 560, 820, 640, 1270, q, .30, PN[0] - T('nerve') - .10, YEL, 120)
        for j_, p_ in enumerate(PN):
            if p_ <= t < (PN[j_ + 1] if j_ + 1 < 3 else 99): word(img, 'HOT!', (290, 360, 450)[j_], (500, 700, 580)[j_], (1480, 1330, 1440)[j_], t, p_, 99, (-9, 8, -5)[j_], (YEL, ORA, RED)[j_], 16 * np.exp(-(t - p_) * 5) + 5, i, .10)
    if n == 'race': t < HIT['arr'] and word(img, 'ZOOOOM!', 230, 580, 1560, t, T('race') + .12, 99, -6, YEL, 10, i); word(img, 'ON FIRE!', 262, 580, 1560, t, HIT['burn'], 99, -6, RED, jit('burn', 16) + 4, i, .10)
    if n == 'head' and t < HUSH + .02:
        W3 = [w0('n3', T('head') + .02), w0('n2', T('head') + .6), w0('n1', T('head') + 1.2), 99]
        for j_, dg in enumerate('321'):
            if W3[j_] <= t < W3[j_ + 1]: q_ = t - W3[j_]; hud.paste(img, T_((dg,), 620, .08, (YEL, ORA, RED)[j_]), 570, 1480, (1 + 1.0 * max(0, 1 - q_ / .10) ** 2) * (1 + .10 * q_), min(1, .3 + q_ / .06), (-5, 4, -3)[j_])
    if n == 'fire': a_ = w0('aah', HIT['fire'] + .7); word(img, 'FIRE!', 470, 540, 330, t, HIT['fire'], HIT['fire'] + .92, -6, YEL, jit('fire', 24) + 5, i, .10); word(img, 'AAAAAAH!', 225, 540, 1735, t, a_, 99, -4, WHT, 16, i, .12)
    if n == 'calm': word(img, 'NO FIRE.', 250, 540, 1600, t, w0('noth'), w0('trick') - .03, -4, GRN, 1, i, .10); word(img, 'A TRICK!', 270, 540, 1600, t, w0('trick'), 99, 5, YEL, jw('trick', 12) + 1, i, .10)
    if n == 'sweat':
        for j_, (e_, s_, c_, r_) in enumerate((('sweat', 'SWEAT!', CYA, -6), ('tears', 'TEARS!', BLU, 6), ('snot', 'SNOT!', GRN, -7))): word(img, s_, (300, 310, 400)[j_], 540, 1610, t, w0(e_), w0(('tears', 'snot', 'zz')[j_]) - .03, r_, c_, jw(e_, 14) + 2, i, .09)
    if n == 'milk':
        a = t - w0('water')
        if 0 <= a and t < HIT['slam']: word(img, 'WATER?', 250, 540, 1600, t, w0('water') - .02, 99, -5, BLU, 2, i, .10); u = float(np.clip((a - .12) / .16, 0, 1)); u > 0 and [cv2.line(img, (250, 700), (int(250 + 580 * min(1, u * 2)), int(700 + 640 * min(1, u * 2))), c_, w_, cv2.LINE_AA) for c_, w_ in (((.05, .01, .02), 74), ((1., .10, .06), 50))]; u > .5 and [cv2.line(img, (830, 700), (int(830 - 580 * (u - .5) * 2), int(700 + 640 * (u - .5) * 2)), c_, w_, cv2.LINE_AA) for c_, w_ in (((.05, .01, .02), 74), ((1., .10, .06), 50))]
        word(img, 'MILK!', 430, 540, 1600, t, HIT['slam'], 99, -6, WHT, jit('slam', 18) + 1, i, .09)
    if n == 'wave': t < HIT['wash'] - .02 and you(img, X[0], X[1], X[2], q, .05, 9, 1, 1); word(img, 'BYE BYE!', 260, 540, 1590, t, w0('bye', HIT['wash']), 99, -5, YEL, 5, i, .10)
    if n == 'champ': stamp(img, 'TRUE STORY', 540, 1640, t, T('champ') + .22, YEL, 170, -6)
    if n == 'thund': word(img, 'KA-BOOM!', 252, 540, 1610, t, HIT['thun'], 99, -6, YEL, jit('thun', 22) + 4, i, .09)
    if n == 'nope': word(img, 'NOPE.', 380, 540, 1600, t, w0('dont', T('nope') + .7), 99, -5, YEL, jw('dont', 10), i, .10)
    if n == 'next': word(img, 'A HICCUP!', 250, 545, 1590, t, HIT['hic1'] - .02, 99, -5, YEL, jit('hic1', 14) + 1, i, .08)
    if n == 'sub': t < HIT['hic'] and t >= w0('sub') and pill(img, t, w0('sub')); word(img, 'HIC!', 440, 540, 270, t, HIT['hic'], 99, -8, YEL, jit('hic', 24) + 3, i, .08)
    captions(img, t)
if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
