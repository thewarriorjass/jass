"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0
from tank6 import tank
from functools import lru_cache
TR = json.load(open(f'{HERE}/track6.json')) if os.path.exists(f'{HERE}/track6.json') else {}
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
    """the freeze meter, 0..1"""
    P = [(HIT['smack'], .0), (HIT['smack'] + .25, .14), (T('web'), .18), (HIT['cold'], .22), (HIT['cold'] + .7, .40), (HIT['slam'] - .05, .44), (HIT['slam'] + .15, .56), (HIT['blow'] - .05, .58), (HIT['blow'] + .15, .66), (HIT['zap'], .68), (HIT['zap'] + .15, .76), (HIT['arr'], .82), (HIT['wrong'] + .1, .88), (T('head'), .90), (T('wait'), .94), (HUSH, .985), (HIT['frz'], 1.)]; return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))


KICK = ('smack', 'cold', 'slam', 'blow', 'zap', 'arr', 'wrong')
def draw_tank(img, t, i):
    a0, a1 = HIT['smack'] + .30, HIT['frz'] + .35
    if not a0 <= t < a1 or HUSH <= t < HIT['frz']: return
    s = t - a0; v = level(t); hot = float(ss(.75, 1.0, v)); q = rng(i, 3); k = max((np.exp(-(t - HIT[x]) * 8) for x in KICK if t >= HIT[x]), default=0.); e = t - HIT['frz']; g = tank(v, t, k, hot, min(1, max(0, e) * 30)); sc = hud.pop(s, .2, .3) * (1 + .20 * k); j = 3 * hot + 10 * k; x, y, r = 122 + q.normal(0, j), 1240 + q.normal(0, j), q.normal(0, hot * .8 + 2 * k)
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


def CAPY(t): return 350 if t >= T('next') else 1600 if t >= T('sip') else 330 if t >= T('cups') else 225 if T('head') <= t < T('wait') else 345 if t < T('suck') else 400
def hp(d, f, dflt=(540, 960, 120, 5)): X = TR.get(d); return X[int(np.clip(f, 0, len(X) - 1))] if X else dflt


def plug(a):
    """the far end of the vessel is open: fill the little black gap in the middle with glowing red"""
    h, w = a.shape[:2]; m = np.zeros((h, w), np.float32); y0, y1, x0, x1 = int(h * .36), int(h * .64), int(w * .30), int(w * .70); m[y0:y1, x0:x1] = (a[y0:y1, x0:x1].max(-1) < .09)
    if m.sum() < 4: return a
    m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 2.) * 1.3, 0, 1)[..., None]; return a * (1 - m) + np.array([.93, .16, .17], np.float32) * m


GR = {'open': dict(sat=1.18, con=.34), 'suck': dict(sat=1.18, con=.34), 'mouth': dict(sat=1.16, con=.34), 'web': dict(sat=1.14, con=.34), 'shut': dict(sat=1.16, con=.36), 'blow': dict(sat=1.16, con=.36), 'nerve': dict(sat=1.20, con=.38), 'race': dict(sat=1.16, con=.34), 'brain': dict(sat=1.18, con=.36), 'head': dict(sat=1.18, con=.36),
      'wait': dict(sat=1.18, con=.38), 'freeze': dict(sat=1.26, con=.46), 'fine': dict(sat=1.18, con=.36), 'tongue': dict(sat=1.18, con=.36), 'melt': dict(sat=1.18, con=.34), 'cups': dict(sat=1.18, con=.36), 'sip': dict(sat=1.16, con=.34), 'next': dict(sat=1.20, con=.38)}


def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; end = K - 1 - k; L_ = K / FPS
    img = plug(src(d, f).copy()) if d == 'q5' else src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 940; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .26; wp = (0, 0); X = hp(d, f); fro = 0.

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    def buzz_(a): nonlocal dx, dy, r; dx += a * np.sin(t * 97); dy += a * np.cos(t * 83); r += .045 * a * np.sin(t * 61)
    aft = lambda h: t - HIT[h]; on = lambda h: t >= HIT[h]; dec = lambda h, w: np.exp(-max(aft(h), 0) * w) * (aft(h) >= 0)
    inn = lambda a, m=4: a * max(0, 1 - k / m) ** 2; out = lambda a, m=4: a * max(0, 1 - end / m) ** 2
    if n == 'open':
        a = aft('stab'); z = 1.04 + .07 * dec('land', 7) + .15 * dec('stab', 7); hit(HIT['land'], 34, 8); hit(HIT['stab'], 92, 6); buzz_(1 + 8 * float(ss(-.5, 0, a)) * (a < 0)); ub = .22 * float(ss(-.22, 0, aft('rack')) * ss(.26, .02, aft('rack'))) + .16 * dec('stab', 7) + out(.26); fl = .26 * dec('stab', 16); flc = (.85, .95, 1); ca = 1 + 9 * dec('stab', 6) + 3 * dec('land', 7) + out(5); top = .18
        for h_, zk, hk in ((EV.get('hook', 1.93), .05, 26), (EV.get('hook2', 2.2), .11, 60), (EV.get('uh', 2.91), .07, 40)): e_ = np.exp(-max(t - h_, 0) * 6.5) * (t >= h_); z += zk * e_; ca += 5 * e_; ub += .10 * e_ * (zk > .06); hit(h_, hk, 7)
        hk2 = t - EV.get('hook2', 2.2); fro = .30 * float(ss(0, .16, hk2) * ss(1.0, .55, hk2)); cy = 940
    elif n == 'suck':
        a = aft('go'); g = float(ss(0, .5, a)); ub = .16 * np.exp(-k / 2.5) + .05 * g + .10 * dec('go', 5) + out(.42, 8); buzz_(2 + 7 * g); hit(HIT['go'], 50, 6); z = 1.05 + .07 * dec('go', 6); ca = 2 + 4 * g; cx, cy = 540 + .5 * (X[0] - 540), 960 + .5 * (X[1] - 960); fl = out(.20, 5); flc = (1, .82, .60)
    elif n == 'mouth':
        a = aft('smack'); fl = .14 * np.exp(-k / 2.) + .24 * dec('smack', 15); img *= 1 - .24 * float(ss(12, 5, k)); flc = (1, .84, .68) if a < 0 else (.8, .95, 1); ub = .30 * np.exp(-k / 4) + .06 * (a < 0) + .16 * dec('smack', 7) + out(.30, 6); hit(HIT['smack'], 115, 5.5); z = 1.04 + .17 * dec('smack', 6.5); buzz_(4 * (a < 0)); ca = 2 + 10 * dec('smack', 6) + out(5); cx, cy = np.clip(X[0], 300, 780), np.clip(X[1], 500, 1400)
    elif n == 'web':
        a = aft('cold'); fl = .16 * np.exp(-k / 2); img *= 1 + np.array([.34, .60, .75], np.float32) * float(ss(10, 6, k)); flc = (1, .3, .3); ub = .32 * np.exp(-k / 3.5) + out(.24); z = 1.05 + .05 * dec('cold', 6); buzz_(1 + 7 * float(ss(0, .4, a))); ca = 2.5 + 3 * dec('cold', 4); fro = .20 * float(ss(.1, 1.1, a)); hit(HIT['cold'], 26, 7)
    elif n == 'shut': ub = .16 * np.exp(-k / 2) + .05 * (not on('slam')) + .12 * dec('slam', 7); hit(HIT['slam'], 110, 5.5); z = 1.04 + .16 * dec('slam', 6.5); fl = .16 * dec('slam', 16); flc = (.6, .85, 1); ca = 2 + 9 * dec('slam', 6); fro = .20 + .10 * float(ss(0, .3, aft('slam'))) * on('slam')
    elif n == 'blow':
        a = aft('blow'); u = float(ss(-1.4, 0, a)); z = 1.05 + .08 * u * (a < 0) + .18 * dec('blow', 6); buzz_(2 + 13 * u * (a < 0) + 6 * dec('blow', 2)); hit(HIT['blow'], 120, 5); ub = .10 * np.exp(-k / 2) + (.10 + .24 * np.exp(-a * 5) if a >= 0 else 0) + out(.22); fl = 0.; flc = (1, .55, .35); ca = 2 + 11 * dec('blow', 4); fro = .30 * float(ss(-.1, -.8, a))
    elif n == 'nerve':
        a = aft('zap'); wp = (inn(900), 0); hit(HIT['zap'], 88, 5.5); buzz_(1 + 6 * float(ss(-.5, 0, a)) * (a < 0) + 5 * (a >= 0) * np.exp(-max(a, 0) * 1.2)); z = 1.05 + .13 * dec('zap', 6.5); fl = .34 * dec('zap', 13); flc = (1, .86, .45); ca = 2 + 9 * dec('zap', 5); ub = .14 * dec('zap', 6) + out(.32, 6); cx, cy = 540, 900; pk = 0.
        for p_ in EV.get('pain', []):
            if t >= p_: e_ = t - p_; pk = max(pk, np.exp(-e_ * 7)); hit(p_, 80, 7)
        z += .12 * pk; ca += 7 * pk; fl += .16 * pk
    elif n == 'race': ub = .22 * np.exp(-k / 3) + .10 + out(.24, 5); buzz_(7); z = 1.07; ca = 5; r += 1.6 * np.sin(q * 7)
    elif n == 'brain': a, b = aft('arr'), aft('wrong'); fl = .30 * dec('arr', 14) + .20 * dec('wrong', 14); flc = (1, .7, .85) if b < 0 else (1, .4, .3); hit(HIT['arr'], 80, 6); hit(HIT['wrong'], 90, 6); z = 1.04 + .10 * dec('arr', 7) + .13 * dec('wrong', 7); ub = .24 * np.exp(-k / 4) + out(.24); ca = 2 + 7 * dec('arr', 6) + 9 * dec('wrong', 5); buzz_(1.5); cx, cy = (540, 960) if b < 0 else (400, 850)
    elif n == 'head': ub = .20 * np.exp(-k / 2.5); bt = abs(np.sin((f / FPS) * np.pi * 2.2)) ** 3; z = 1.04 + .035 * bt + .03 * q; buzz_(1 + 5 * bt); ca = 1.5 + 3 * bt; wp = (0, 0); hit(T('head') + .02, 34, 7); ub += out(.20)
    elif n == 'wait':
        z = 1.04 + .05 * q; ca = 1; fro = .10 + .22 * float(ss(0, L_, q)); ub = .10 * np.exp(-k / 2)
        if t >= HUSH: z += .06 * float(ss(HUSH, HIT['frz'], t))
    elif n == 'freeze': a = aft('frz'); hit(HIT['frz'], 150, 3.6); buzz_((4 + 20 * np.exp(-max(a, 0) * 2.4)) * (a >= 0)); fl = 1.15 * dec('frz', 13); flc = (.86, .96, 1); ub = (.018 + .34 * np.exp(-a * 5.5)) if a >= 0 else .04; z = 1.07 + .20 * dec('frz', 5); ca = 3 + 14 * dec('frz', 2.6); cx, cy = 540, 760; fl += out(.12, 3); fro = .16 * float(ss(.15, .6, a))
    elif n == 'fine': a = aft('crack'); fl = .14 * np.exp(-k / 1.7) + .13 * dec('crack', 14); flc = (.86, .97, 1); hit(HIT['crack'], 96, 6); buzz_(1 + 8 * float(ss(-.35, 0, a)) * (a < 0)); z = 1.04 + .14 * dec('crack', 7); ub = .12 * dec('crack', 7) + out(.22); ca = 1.5 + 8 * dec('crack', 6) + 5 * dec('bonk', 7); hit(HIT['bonk'], 64, 7); z += .09 * dec('bonk', 7.5); ub += .10 * dec('bonk', 8)
    elif n == 'tongue': a = aft('up'); wp = (0, inn(900)); hit(HIT['up'], 96, 6); buzz_(1.5 + 6 * float(ss(-.5, 0, a)) * (a < 0)); z = 1.05 + .13 * dec('up', 6.5); ub = .12 * dec('up', 7) + out(.20); fl = .14 * dec('up', 14); flc = (1, .8, .5); ca = 2 + 8 * dec('up', 6); cx, cy = np.clip(X[0], 300, 780), np.clip(X[1], 500, 1400)
    elif n == 'melt': fl = .20 * np.exp(-k / 2); flc = (1, .85, .55); z = 1.04 + .04 * q; ca = .8; ub = out(.26)
    elif n == 'cups': a = aft('gulp'); wp = (inn(900), 0); buzz_(1 + 6 * float(ss(.1, .3, q)) * (a < 0)); hit(HIT['gulp'], 92, 6); z = 1.04 + .12 * dec('gulp', 7); fl = .28 * dec('gulp', 15); flc = (.75, .93, 1); ca = 1.5 + 8 * dec('gulp', 6); ub = .10 * dec('gulp', 7) + out(.18)
    elif n == 'sip': wp = (0, 0); ub = .22 * np.exp(-k / 2.5) + out(.24); z = 1.04; ca = 1; fl = .14 * np.exp(-k / 2); flc = (1, .85, .55)
    elif n == 'next': a = aft('pop'); g = float(ss(-1.2, 0, a)); ub = .24 * np.exp(-k / 2.5) + .26 * dec('pop', 7); buzz_(1 + 11 * g * g * (a < 0)); z = 1.05 + .09 * g * (a < 0) + .10 * dec('pop', 6); hit(HIT['pop'], 100, 6); ca = 2 + 4 * g + 6 * dec('pop', 6); fl = .55 * dec('pop', 10); flc = (.80, .95, 1); hit(T('next') + .02, 30, 7)
    img = grade(img, **GR.get(n, dict(sat=1.12, con=.3)))
    if t >= HUSH and n == 'wait': u = float(ss(HUSH, HUSH + .12, t)); L = img.mean(-1, keepdims=True); img = lerp(img, (L + (img - L) * .40) * .60, u); img = vig(img, (0, 0, .02), .8 * u, .38)
    # light drawn into the scene
    if n == 'open' and on('stab'): lines(img, i, 36, (.7, .9, 1), .42 * dec('stab', 4), 700, 1150, 300)
    if n == 'suck' and on('go'): lines(img, i, 34, (1, .95, .88), .34 * float(ss(0, .3, aft('go'))), cx, cy, 380)
    if n == 'mouth': lines(img, i, 40, (.75, .93, 1), .50 * dec('smack', 3.2) + .22 * (not on('smack')), cx, cy, 330)
    if n == 'shut' and on('slam'): lines(img, i, 40, (.7, .9, 1), .45 * dec('slam', 3), 540, 940, 330)
    if n == 'blow':
        if on('blow'): lines(img, i, 54, (1, .72, .45), .30 + .30 * dec('blow', 3), 540, 940, 300)
        else: img = vig(img, (.95, .03, .02), .50 * float(ss(-1.3, -.4, aft('blow'))) * (.72 + .28 * np.sin(t * 11)), .42)
    if n == 'nerve' and on('zap'): lightning(img, i, (540, 1000), 3, .55 * np.exp(-aft('zap') * 1.5) * (.6 + .4 * np.sin(t * 40)), (420, 950), (1., .66, .12), 5); lines(img, i, 34, (1, .88, .5), .40 * dec('zap', 3), 540, 900, 330)
    if n == 'race': lines(img, i, 36, (1, .85, .95), .30, 540, 900, 380)
    if n in ('race', 'brain') and on('arr'):      # the two places on the brain: first the right one, then the wrong one
        for key_, h_, col_ in (('q7', 'arr', (.25, 1., .20)), ('q7b', 'wrong', (1., .10, .03))):
            if not on(h_) or (key_ == 'q7' and on('wrong') and False): continue
            Sx = hp(key_, f, None)
            if Sx is None: continue
            e_ = aft(h_); R_ = 62 * (1 + .12 * np.sin(t * 9)); D_ = np.hypot(XX - Sx[0], YY - Sx[1]); am = min(1, e_ * 9) * (.35 if key_ == 'q7' and on('wrong') else 1.)
            img = img * (1 - (.86 * am * np.exp(-(D_ / (R_ * (4.2 if h_ == 'wrong' else 2.6))) ** 2))[..., None] * (1 - np.array(col_, np.float32))) + (np.exp(-(D_ / R_) ** 2) * 1.05 * am + np.exp(-(D_ / (R_ * 3.0)) ** 2) * .34 * am)[..., None] * np.array(col_, np.float32)
            for p_ in (0, .5):
                ph = (e_ * 1.6 + p_) % 1; img = img + (np.exp(-((D_ - 50 - 420 * ph) / (11 + 18 * ph)) ** 2) * .75 * am * (1 - ph) ** 1.3)[..., None] * np.array(col_, np.float32)
    if n == 'head':
        bt = abs(np.sin((f / FPS) * np.pi * 2.2)) ** 3; F_ = (540, 700); D_ = np.hypot(XX - F_[0], YY - F_[1]); ph = ((f / FPS) * 2.2) % 1; img = img + (np.exp(-((D_ - 90 - 620 * ph) / (16 + 34 * ph)) ** 2) * .34 * (1 - ph) ** 1.5)[..., None] * np.array([1, .12, .06], np.float32); img = vig(img, (.95, .02, .02), .32 * (.6 + .4 * bt), .55)
    if n == 'freeze' and on('frz'): lines(img, i, 80, (.85, .97, 1), .55 * dec('frz', 2.2) + .10, cx, cy, 300, 3., (300, 900))
    if n == 'fine' and on('crack'): lines(img, i, 40, (.95, 1, 1), .42 * dec('crack', 3.4), 540, 940, 380)
    if n == 'cups' and on('gulp'): lines(img, i, 36, (.75, .93, 1), .40 * dec('gulp', 3.2), 300, 900, 260)
    if n == 'next' and on('pop'): lines(img, i, 60, (.8, .97, 1), .60 * dec('pop', 3), 540, 960, 260)
    # camera
    if ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1 if k < 6 else -1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r); img = chroma(img, float(ca))
    # ice and slush on the lens
    if n == 'mouth' and aft('smack') > .06: a = aft('smack') - .06; img = lens(img, splat_map(31, 8, 34, 92, 3), (.35, .72, 1.), .34 * float(ss(.75, .25, a)), min(1, .4 + a * 8), 110 * a * a + 30 * a, .12)
    if n == 'blow' and aft('blow') > .10: a = aft('blow') - .10; img = lens(img, splat_map(12, 7, 34, 90, 3), (.80, .02, .02), .62, min(1, .4 + a * 8), 200 * a * a + 30 * a, .15)
    if n == 'tongue' and aft('up') > .04: a = aft('up') - .04; img = lens(img, splat_map(23, 7, 30, 80, 2), (1., .93, .90), .16, min(1, .4 + a * 8), 90 * a * a + 20 * a, .10)
    if fro > .01: img = frost(img, fro)
    if n == 'next' and aft('pop') > .02: a = aft('pop'); img = lens(img, splat_map(44, 8, 34, 92, 3), (.55, 1., .12), .40, min(1, .5 + a * 8) * float(ss(L_ + .01, L_ - .10, q)), 80 * a, .1)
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
    X = hp(shot(i)[1], shot(i)[2]); aft = lambda h: t - HIT[h]; jit = lambda h, a=9: a * np.exp(-max(t - HIT[h], 0) * 5); L_ = K / FPS; GRN, RED, YEL, ICE, BLU = (150, 255, 60), (255, 60, 40), (255, 214, 10), (150, 230, 255), (70, 170, 255); w0 = lambda e, d: EV.get(e, d)
    draw_tank(img, t, i)
    if t < T('mouth') - .02: hud.badge(img, t)
    if n == 'open': word(img, 'BRAIN', 225, 540, 400, t, w0('hook', 1.93), w0('hook2', 2.2) + .62, -4, (255, 255, 255), 3, i, .10); word(img, 'FREEZE!', 225, 540, 630, t, w0('hook2', 2.2), w0('hook2', 2.2) + .62, -4, ICE, 5, i, .10)
    if n == 'open': you(img, X[0], X[1], X[2], q, .06, min(T('open') + 1.72, HIT['rack']), -1 if X[0] > 480 else 1, 1); word(img, 'STAB!', 250, 330, 1500, t, HIT['stab'], 99, -8, RED, jit('stab', 12), i)
    if n == 'suck': word(img, 'SLURRRP!', 230, 560, 1590, t, HIT['go'] + .04, 99, -6, YEL, 9, i)
    if n == 'mouth': word(img, 'SMACK!', 300, 580, 1480, t, HIT['smack'], HIT['smack'] + .92, -7, YEL, jit('smack', 16), i, .10)
    if n == 'shut': w0('brrr', T('shut') + .1) <= t < HIT['slam'] - .03 and word(img, 'BRRRR!', 260, 560, 1500, t, w0('brrr', T('shut') + .1), 99, -5, ICE, 12, i); word(img, 'SLAM!', 300, 580, 1500, t, HIT['slam'], 99, -7, ICE, jit('slam', 16), i, .10)
    if n == 'blow': word(img, 'WHOOSH!', 250, 615, 1540, t, HIT['blow'], 99, -6, RED, jit('blow', 16) + 3, i, .10)
    if n in ('nerve', 'race'):                    # Pain! Pain! Pain! every shout bigger than the last
        PN = EV.get('pain', [])
        for j_, p_ in enumerate(PN):
            if p_ <= t < (PN[j_ + 1] if j_ + 1 < len(PN) else p_ + .42): word(img, 'PAIN!', (270, 320, 380)[min(j_, 2)], (480, 680, 600)[j_ % 3], (1500, 1340, 1460)[j_ % 3], t, p_, 99, (-9, 8, -5)[j_ % 3], ((255, 214, 10), (255, 120, 20), (255, 45, 30))[min(j_, 2)], 16 * np.exp(-(t - p_) * 5) + 5, i, .10)
    if n == 'nerve': tag(img, 'GIANT NERVE', 560, 800, 640, 1250, q, .18, HIT['zap'] - T('nerve') - .05, YEL, 120); t < min(EV.get('pain', [99]) or [99]) - .02 and word(img, 'ZAP!', 340, 620, 1520, t, HIT['zap'], 99, -8, YEL, jit('zap', 16) + 3, i, .10)
    if n == 'brain':
        A, B = hp('q7', shot(i)[2]), hp('q7b', shot(i)[2]); tag(img, 'MOUTH', A[0], A[1], np.clip(A[0] + 60, 200, 860), A[1] + 420, t - HIT['arr'], .16, HIT['wrong'] - HIT['arr'] - .10, GRN, 118, 4)
        tag(img, 'FOREHEAD', B[0], B[1], np.clip(B[0] - 20, 330, 860), max(B[1] - 235, 735), t - HIT['wrong'], .02, 9, (255, 255, 255), 118, -4); word(img, 'WRONG SPOT!', 170, 540, 1590, t, HIT['wrong'] + .02, 99, -4, RED, jit('wrong') + 2, i)
    if n == 'head':          # one OW! per yell, beside the mouth
        for (ox, oy, or_, oc, os_), tk in zip(((840, 1205, -9, YEL, 195), (855, 1430, 7, (255, 140, 30), 210), (850, 1672, -6, RED, 230)), (.03, .47, .92)): word(img, 'OW!', os_, ox, oy, t, T('head') + tk, 99, or_, oc, 5 + 14 * np.exp(-max(t - T('head') - tk, 0) * 6), i, .09)
    if n == 'wait':          # the countdown sits inside the dark lens of the sunglasses
        W3 = [EV.get('n3', T('wait') + .02), EV.get('n2', T('wait') + .37), EV.get('n1', T('wait') + .75), 99]
        for j_, dg in enumerate('321'):
            if W3[j_] <= t < W3[j_ + 1]: q_ = t - W3[j_]; hud.paste(img, T_((dg,), 560, .07, ((255, 255, 255), (170, 235, 255), ICE)[j_]), 500, 925, (1 + 1.0 * max(0, 1 - q_ / .10) ** 2) * (1 + .10 * q_), min(1, .3 + q_ / .06), (-5, 4, -3)[j_])
    if n == 'freeze': word(img, 'BRAIN', 330, 540, 290, t, w0('brain', HIT['frz']), w0('freeze', HIT['frz'] + .3) + .80, -6, (255, 255, 255), jit('frz', 20) + 4, i, .10); word(img, 'FREEZE!', 330, 540, 1640, t, w0('freeze', HIT['frz'] + .3), w0('freeze', HIT['frz'] + .3) + .80, -6, ICE, 14 * np.exp(-max(t - w0('freeze', HIT['frz'] + .3), 0) * 5) + 5, i, .10)
    if n == 'freeze': word(img, 'AAAAAH!', 230, 540, 1690, t, w0('freeze', HIT['frz'] + .3) + .86, 99, -4, ICE, 16, i, .10)
    if n == 'fine': word(img, 'NOT FROZEN!', 176, 540, 1560, t, HIT['crack'] + .30, HIT['bonk'] - .28, -4, GRN, 2, i); word(img, 'BONK!', 300, 540, 1560, t, HIT['bonk'], 99, -7, YEL, jit('bonk', 14), i, .10)
    if n == 'tongue': you(img, X[0], X[1], X[2], q, .10, HIT['up'] - T('tongue') - .05, 1 if X[0] < 540 else -1, 1, 110); word(img, 'SQUISH!', 262, 570, 1540, t, HIT['up'], 99, -6, (255, 150, 60), jit('up', 14), i, .10)
    if n == 'melt': word(img, 'AHHH...', 220, 540, 1590, t, T('melt') + .25, HIT['drop'] + .02, -4, (255, 190, 80), 2, i, .16)
    if n == 'cups':
        dec_ = lambda h_, w_: np.exp(-max(t - h_, 0) * w_) * (t >= h_)
        for s_, x, c_, p in (('FAST', 290, BLU, '27%'), ('SLOW', 795, (255, 110, 150), '13%')):
            hud.paste(img, T_((s_,), 150, .13, c_), x, 960, (hud.pop(q - .10, .18, .3) if q > .10 else .01) * (1 + (.45 * dec_(HIT['gulp'], 5) if s_ == 'FAST' else 0)), 1., -3); e = t - w0('twice', HIT['gulp'] + .5)
            if e >= 0: hud.paste(img, T_((p,), 210 if s_ == 'FAST' else 165, .12, YEL if s_ == 'FAST' else None), x, 1545, hud.pop(e - (0 if s_ == 'FAST' else .10), .16, .35) if e > .10 or s_ == 'FAST' else .01, 1., -4)
    if n == 'sip': word(img, 'SIP IT!', 260, 540, 1600, t, w0('sip', T('sip') + .7), 99, -5, YEL, 1, i)
    if n == 'next': pill(img, t, w0('sub', T('next') + 1.7))
    captions(img, t)


if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
