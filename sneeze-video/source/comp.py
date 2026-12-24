"""Final picture: 3D frames + camera hits, transitions, lens effects, gauge, captions. frame(i) -> RGB float 1080x1920"""
import sys, os, json, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..'); sys.path.insert(0, HERE)
import core, hud
from core import W, H, XX, YY, ss, lerp, kf, finish
from tl import SHOTS, ST, HIT, shot, NF, FPS, DUR, VO
from gauge import gauge, N as GN
from functools import lru_cache
TR = json.load(open(f'{HERE}/track.json')) if os.path.exists(f'{HERE}/track.json') else {}
CAPS = json.load(open(f'{HERE}/caps.json')) if os.path.exists(f'{HERE}/caps.json') else []
rng = lambda *k: np.random.default_rng([int(abs(x)) for x in k])
T = lambda n: ST[n]


# ------------------------------------------------------------------ source frames
@lru_cache(1)
def _calm():
    F = list(range(1, 57)); m = np.array([((cv2.imread(f'{HERE}/fin/s7c/{i:04d}.png')[::4, ::4, 2] / 255.) ** 2.2).mean() for i in F]); p = np.polyval(np.polyfit(F, m, 2), F); return {i: float(q / v) * (1 + .03 * np.sin(i * .35)) for i, q, v in zip(F, p, m)}


def calm(f): return _calm().get(int(f), 1.)


@lru_cache(4)
def src(d, f):
    p = f'{HERE}/fin/{d}/{f:04d}.png'
    if not os.path.exists(p):
        c = sorted(glob.glob(f'{HERE}/fin/{d}/[0-9]*.png')) or sorted(glob.glob(f'{HERE}/an/{d}/[0-9]*.png'))
        if not c: return np.zeros((H, W, 3), np.float32) + .2
        p = min(c, key=lambda q: abs(int(q[-8:-4]) - f))
    a = cv2.imread(p)[..., ::-1].astype(np.float32) / 255
    if d == 's7c': a = np.clip(a ** 2.2 * calm(f), 0, 1) ** (1 / 2.2)      # no rapid red flicker
    if d == 's2': a = a[:, ::-1].copy()          # mirrored so that left is left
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


def lens(img, h, tint, body, k, slide=0.):
    """refract the picture through liquid on the lens; k = strength 0..1"""
    if k <= .01: return img
    if slide: h = cv2.warpAffine(h, np.float32([[1, 0, 0], [0, 1, slide / 2]]), (W // 2, H // 2), borderMode=cv2.BORDER_REPLICATE);
    g = cv2.GaussianBlur(h, (0, 0), 2.5); m = np.clip((g - (1.02 - .62 * k)) / .16, 0, 1); m = m * m * (3 - 2 * m); p = np.sqrt(np.clip((g - (1.02 - .62 * k)), 0, 2)); gx, gy = cv2.Sobel(p, cv2.CV_32F, 1, 0, ksize=5) * .05, cv2.Sobel(p, cv2.CV_32F, 0, 1, ksize=5) * .05
    up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); m, gx, gy = up(m), up(gx), up(gy); o = cv2.remap(img, np.clip(XX - gx * 620, 0, W - 1), np.clip(YY - gy * 620, 0, H - 1), cv2.INTER_LINEAR); t = np.array(tint, np.float32)
    o = o * (1 - body) * (.35 + .65 * t) + t * body * (.72 + .5 * np.clip(-gy * 5, -.8, 1))[..., None]; sp = np.clip((-gx * .5 - gy * .85) * 3.1 - .55, 0, 1) ** 2; dark = np.clip((gy * .9 + gx * .3) * 2.2, 0, .55); o = o * (1 - dark[..., None]) + sp[..., None] * .95; M = m[..., None]; return img * (1 - M) + o * M


def vig(img, col, a, r=.62):
    if a <= .01: return img
    d = np.sqrt(((XX - 540) / 760) ** 2 + ((YY - 960) / 1240) ** 2); m = (ss(r, 1.25, d) * a)[..., None]; return img * (1 - m) + np.array(col, np.float32) * m


# ------------------------------------------------------------------ overlays
def pressure(t):
    """needle position 0..1.1"""
    P = [(T('lungs') - .05, .02), (T('cords'), .30), (HIT['slam'], .36), (HIT['slam'] + .08, .52), (T('press'), .56), (T('aah1'), .74), (T('aah2'), .84), (T('aah3'), .94), (T('hold'), 1.08), (T('choo'), 1.10)]
    if t < T('pinch'): return float(np.interp(t, [a for a, _ in P], [b for _, b in P]))
    Q = [(T('pinch') + .1, .05), (T('tear'), .72), (HIT['rip'], 1.08), (HIT['rip'] + .5, .10), (HIT['rip'] + 1.2, .04)]; return float(np.interp(t, [a for a, _ in Q], [b for _, b in Q]))


def draw_gauge(img, t, i):
    a0, a1, b0, b1 = T('lungs') + .06, T('choo') + .34, T('pinch') + .30, T('tear') + 2.2
    if a0 <= t < a1: s = t - a0; crack = float(ss(T('aah3') + .55, T('aah3') + .62, t)); e = t - T('choo')
    elif b0 <= t < b1: s = t - b0; crack = float(t >= HIT['rip'] - .12); e = t - HIT['rip'] - 9
    else: return
    p = pressure(t); hot = float(ss(.55, 1.0, p)); q = rng(i, 3); j = hot * hot * 11; p += q.normal(0, .004 + .022 * hot); g = gauge(p, crack, hot * (.55 + .45 * np.sin(t * 24))); sc = hud.pop(s, .2, .3) * (1.0 + .22 * hot); x, y, r, op = 190 + 22 * hot + q.normal(0, j), 1165 + q.normal(0, j), q.normal(0, hot * 2.2), 1.
    if e > 0: x -= 1900 * e; y += 300 * e - 900 * e + 2600 * e * e; r += 900 * e; sc *= 1 + 2.2 * e
    if b1 - t < .2 and t > b0: sc *= max(.01, (b1 - t) / .2)
    hud.paste(img, g, x, y, sc, op, r)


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
    im[..., 3] = sh * (1 - M) + M; im[..., :3] = C * M[..., None]; tx = T_(('SUBSCRIBED' if on else 'SUBSCRIBE',), 88 if on else 96, .0); hud.paste(im[..., :3], tx, w / 2 + 40, h / 2 + 36); hud.paste(img, im, 540, 1420, k)
    e = t - pr
    if 0 < e < .5: r = 180 + 1300 * e; d = np.abs(np.hypot((XX - 540) * .62, YY - 1420) - r * .55); img += (np.clip(1 - d / (16 - 20 * e), 0, 1) * (1 - e / .5) * .7)[..., None]
    fx, fy = 700, kf(t, (t0 + .15, 1980), (pr - .02, 1520), (pr + .08, 1528), (pr + .5, 1640), (pr + .9, 2050)); cursor(img, fx, fy, 1 - .1 * float(ss(pr - .06, pr, t) * (1 - ss(pr + .08, pr + .2, t))))


@lru_cache(1)
def _cur():
    from PIL import Image, ImageDraw
    S = 4; P = [(0, 0), (0, 118), (28, 92), (48, 138), (70, 128), (50, 84), (88, 82)]; im = Image.new('L', (150 * S, 190 * S)); a = Image.new('L', im.size); Q = [((x + 24) * S, (y + 20) * S) for x, y in P]; d = ImageDraw.Draw(im); d.line(Q + Q[:2], fill=255, width=13 * S, joint='curve'); d.polygon(Q, fill=255); ImageDraw.Draw(a).polygon(Q, fill=255); o, f = [np.asarray(x.resize((150, 190), Image.LANCZOS), np.float32) / 255 for x in (im, a)]; r = np.zeros((190, 150, 4), np.float32); r[..., 3] = np.maximum(o, cv2.GaussianBlur(np.roll(o, 8, 0), (0, 0), 6) * .6); r[..., :3] = f[..., None] + .02 * (o - f)[..., None]; return r


def cursor(img, x, y, s): hud.paste(img, _cur(), x + 45, y + 70, s * 1.15)


def captions(img, t):
    for a, b, L, g0 in CAPS:
        if a <= t < b - 1e-6:
            L = tuple(L); n = max(len(l.replace('*', '')) for l in L); size = 118 if n <= 14 else 104 if n <= 17 else 92; r = T_(L, size, .125); hud.paste(img, r, 540, (430 if t < T('pimple') else 350) + (30 if len(L) > 1 else 0), (hud.pop(t - g0, .12, .30) if g0 > .05 else 1.) * (1 + .055 * np.exp(-(t - a) * 13)), 1, 0)


# ------------------------------------------------------------------ the shots
def frame(i, ui=True):
    n, d, f, k, K = shot(i); t = i / FPS; q = k / FPS; img = src(d, f).copy(); z, dx, dy, r = 1.04, 0., 0., 0.; ub = 0.; cx, cy = 540, 900; end = K - 1 - k; fl = 0.; flc = (1, 1, 1); ca = 0.; top = .34; wp = (0, 0); gr = dict()

    def hit(t0, a, dd=8.):
        nonlocal dx, dy, r; x = shake(t, t0, a, dd); dx += x[0]; dy += x[1]; r += x[2]
    if n == 'dive':
        fl = .75 * np.exp(-k / 1.1); z = 1.04 + .05 * np.exp(-k / 4); sp = float(ss(1.7, 2.6, q)); ub = .10 * sp + .35 * max(0, 1 - end / 5) ** 2; X = TR['s1'][min(f, 91)]; cx, cy = np.clip(X[0], 200, 880), np.clip(X[1], 500, 1300)
    elif n == 'hairs':
        ub = .05 + .30 * np.exp(-k / 2.5); fl = .25 * np.exp(-k / 2); flc = (1, .3, .2); wp = (900 * max(0, 1 - end / 4) ** 2, 0); ca = 2
        for w in ('left', 'right'):
            if w in EV: hit(EV[w], 16, 9)
    elif n == 'snot':
        wp = (900 * max(0, 1 - k / 4) ** 2, 0); hit(HIT['snot'], 60, 6.5); fl = .38 * np.exp(-max(t - HIT['snot'], 0) * 20) * (t >= HIT['snot']); flc = (.7, 1, .3); z = 1.04 + .10 * np.exp(-max(t - HIT['snot'], 0) * 6) * (t >= HIT['snot']); ub = .28 * max(0, 1 - end / 4) ** 2; ca = 9 * np.exp(-max(t - HIT['snot'], 0) * 7) * (t >= HIT['snot'])
    elif n == 'nerve':
        a = t - HIT['spark']; ub = .28 * np.exp(-k / 2) + (.10 if a > 0 else 0) + .4 * max(0, 1 - end / 4) ** 2; hit(HIT['spark'], 46, 6); fl = .55 * np.exp(-a * 12) if a >= 0 else 0; flc = (.55, .8, 1); ca = (2.5 + 8 * np.exp(-a * 6)) if a >= 0 else 0
        if a < 0: dx += np.sin(t * 90) * 3.2 * float(ss(.1, .3, q)); dy += np.cos(t * 77) * 2.5 * float(ss(.1, .3, q))
        if 's4head' in TR: X = TR['s4head'][min(f, 85)]; cx, cy = np.clip(X[0], 150, 930), np.clip(X[1], 350, 1500)
    elif n == 'brain':
        a = t - HIT['brain']; hit(HIT['brain'], 52, 5); fl = .55 * np.exp(-a * 12) if a >= 0 else .3 * (1 - k / 3); flc = (.6, .85, 1); z = 1.04 + .10 * abs(np.sin(max(a, 0) * 10.2)) ** 6 * np.exp(-max(a, 0) * .8); ca = 5 * np.exp(-max(a, 0) * 4); ub = .22 * max(0, 1 - end / 4) ** 2
    elif n == 'lungs':
        z = 1.10 - .06 * float(ss(0, .5, q)); ub = .22 * np.exp(-k / 2.5) + .05 * (1 - float(ss(.3, 1., q))) + .25 * max(0, 1 - end / 4) ** 2
    elif n == 'cords':
        a = t - HIT['slam']; ub = .10 * (a < 0) + .25 * np.exp(-k / 2); hit(HIT['slam'], 90, 6.5); fl = .55 * np.exp(-a * 16) if a >= 0 else 0; flc = (1, .92, .85); z = 1.04 + .16 * np.exp(-max(a, 0) * 7) * (a >= 0); ca = 10 * np.exp(-a * 7) if a >= 0 else 1
    elif n == 'press':
        g = float(ss(0, 1.9, q)); a = 3 + 17 * g * g; dx, dy, r = a * np.sin(t * 101), a * np.cos(t * 89), .05 * a * np.sin(t * 61); z = 1.05 + .10 * g; fl = .3 * np.exp(-k / 1.5); flc = (1, .3, .2); ca = 6 * g
    elif n in ('aah1', 'aah2', 'aah3'):
        g = dict(aah1=.35, aah2=.65, aah3=1.)[n]; u = k / K; a = (2 + 15 * g * u); dx, dy, r = a * np.sin(t * 97), a * np.cos(t * 83), .05 * a * np.sin(t * 59); z = 1.05 + (.07 + .12 * g) * u; fl = .34 * np.exp(-k / 1.4); flc = (1, .35, .25); ca = 9 * g * u; ub = .08 * g * u + .15 * np.exp(-k / 1.8)
    elif n == 'hold':
        z = 1.24 + .012 * k; r = 0;
    elif n == 'choo':
        a = 48 * np.exp(-q * 1.2); dx, dy, r = a * np.sin(t * 103), a * np.cos(t * 91), .04 * a * np.sin(t * 67); fl = 1.5 * np.exp(-k / 1.3) + .75 * max(0, 1 - end / 3) ** 1.5; ub = .13 + .25 * np.exp(-k / 3); ca = 12 * np.exp(-q * 1.6); z = 1.10; X = TR['s9'][min(f, 29)]; cx, cy = 540, 940
    elif n == 'cloud':
        fl = .80 * np.exp(-k / 1.8); hit(T('cloud'), 50, 5); ub = .22 * np.exp(-k / 3); z = 1.04 + .05 * float(ss(.3, 3.3, q)); ca = 8 * np.exp(-q * 4); wp = (0, 900 * max(0, 1 - end / 4) ** 2); top = .30
    elif n == 'pinch':
        g = float(ss(0, 2., q)); a = 2 + 9 * g; wp = (0, 900 * max(0, 1 - k / 4) ** 2); dx, dy, r = a * np.sin(t * 99), a * np.cos(t * 87), 0; z = 1.05 + .06 * g; ub = .30 * max(0, 1 - end / 4) ** 2
    elif n == 'tear':
        a = t - HIT['rip']; g = float(ss(0, 1.25, q)); ub = .28 * np.exp(-k / 2);
        if a < 0: b = 2 + 15 * g * g; dx, dy = b * np.sin(t * 101), b * np.cos(t * 88); z = 1.04 + .09 * g
        else: hit(HIT['rip'], 80, 5); fl = .42 * np.exp(-a * 12); flc = (.8, .95, 1); z = 1.04 + .16 * np.exp(-a * 6); ca = 10 * np.exp(-a * 5)
        wp = (900 * max(0, 1 - end / 4) ** 2, 0)
    elif n == 'pimple':
        wp = (900 * max(0, 1 - k / 4) ** 2, 0); g = float(ss(2.6, 4.2, q)); a = 13 * g * g; dx, dy = a * np.sin(t * 98), a * np.cos(t * 85); hb = abs(np.sin(q * 2 * np.pi * 1.15)) ** 8; z = 1.04 + .022 * hb; fl = 1.5 * max(0, 1 - end / 4) ** 1.6; ub = .30 * max(0, 1 - end / 6) ** 2
    img = grade(img, **{**dict(sat=1.18, con=.30), **{'dive': dict(sat=1.14, con=.36), 'cloud': dict(sat=1.26), 'pinch': dict(sat=1.02, con=.36), 'pimple': dict(sat=1.30, con=.40, lift=.0), 'aah1': dict(sat=1.10, con=.36), 'aah2': dict(sat=1.10, con=.36), 'aah3': dict(sat=1.08, con=.36), 'lungs': dict(con=.42), 'brain': dict(sat=1.1), 'cords': dict(sat=1.32, con=.36, tint=(1.12, .97, .92)), 'tear': dict(con=.42), 'snot': dict(con=.40, sat=1.12)}.get(n, {})})
    if n == 'cords': ch = img.max(-1) - img.min(-1); m = cv2.GaussianBlur(np.clip(1 - ch / .42, 0, 1).astype(np.float32), (0, 0), 6)[..., None]; img = img * (1 + m * np.array([.75, .50, .42], np.float32))      # pearly cords
    if n == 'hold': L = img.mean(-1, keepdims=True); img = L + (img - L) * .35; img = img * .80
    # light drawn into the scene
    if n == 'dive' and q > 1.5: lines(img, i, 26, (1, .95, .8), .35 * float(ss(1.5, 2.4, q)), cx, cy, 380)
    if n == 'hairs': lines(img, i, 24, (.6, .9, 1), .30)
    if n == 'nerve' and t >= HIT['spark']: a = t - HIT['spark']; lightning(img, i, (cx, cy), 3 if a > .15 else 6, .55 + .35 * np.exp(-a * 5), (260, 900) if a > .15 else (500, 1200)); lines(img, i, 22, (.4, .75, 1), .30, cx, cy, 380)
    if n == 'brain' and t >= HIT['brain']: a = t - HIT['brain']; lightning(img, i, (540, 1000), 5, .9 * np.exp(-a * 3.2) + .25 * (np.sin(a * 20) > .5), (300, 900)); img = vig(img, (.95, .02, .02), .55 * abs(np.sin(a * 10.2)) + .15, .5)
    if n == 'lungs': lines(img, i, 40, (.55, .9, 1), .50 * (1 - .5 * float(ss(.6, 1.2, q))), 540, 960, 260)
    if n == 'cords' and t < HIT['slam']: lines(img, i, 26, (.6, .92, 1), .35)
    if n in ('press', 'aah1', 'aah2', 'aah3'): p = pressure(t); img = vig(img, (.85, .02, .0), (.18 + .5 * float(ss(.55, 1.05, p))) * (.80 + .20 * np.sin(t * 10)), .55)
    if n in ('aah1', 'aah2', 'aah3'): lines(img, i, 18, (1, 1, 1), .22 * k / K, 540, 960, 520)
    if n == 'pinch': img = vig(img, (.85, .02, .0), .55 * float(ss(.3, 2., q)) * (.7 + .3 * np.sin(t * 22)), .5)
    if n == 'tear' and t < HIT['rip']: img = vig(img, (.8, .0, .0), .5 * float(ss(.2, 1.2, q)) * (.7 + .3 * np.sin(t * 25)), .5)
    if n == 'choo': lines(img, i, 90, (1, 1, .95), .75, 540, 940, 300, 3.2, (300, 900))
    if n == 'tear' and t >= HIT['rip']: lines(img, i, 34, (.7, .95, 1), .55 * np.exp(-(t - HIT['rip']) * 2.2), 560, 930, 240)
    # camera
    if cx is not None and ub > .004: img = zoomblur(img, float(ub), cx, cy)
    if abs(wp[0]) + abs(wp[1]) > 5: s = 1 if n in ('snot', 'pinch', 'pimple') else -1; dx += s * wp[0] * .55; dy += s * wp[1] * .55; img = whip(img, wp[0], wp[1])
    z = max(z, 1.02 + 1.2 * (abs(dx) / W if abs(wp[0]) < 5 else .02) + 1.2 * (abs(dy) / H if abs(wp[1]) < 5 else .02) + abs(r) * .03); img = warp(img, z, dx, dy, r)
    img = chroma(img, float(ca))
    # liquid on the lens
    if t >= HIT['snot'] and n == 'snot': a = t - HIT['snot']; img = lens(img, splat_map(3, 15, 70, 210, 5), (.62, 1., .10), .34, min(1, a * 14) * (1 - .35 * float(ss(.5, 1.6, a))), 60 * a * a + 26 * a)
    if n == 'cloud' and q < 2.6: img = lens(img, splat_map(8, 22, 34, 110, 2), (.90, .98, 1.), .05, min(1, .35 + q * 9) * (1 - float(ss(1.1, 2.6, q))), 30 * q * q + 8 * q)
    if n == 'choo' and k > 5: img = lens(img, splat_map(12, 26, 16, 58, 2), (.90, 1., .75), .22, min(1, (k - 5) / 6))
    if fl > .004: img = img + np.array(flc, np.float32) * float(min(fl, 1.6))
    img = finish(img, i, .75 if n not in ('hold',) else 1.3, top=top, bl=.42)
    if not ui: return img
    overlay(img, i, t, n, k, K, q); return img


EV = json.load(open(f'{HERE}/events.json')) if os.path.exists(f'{HERE}/events.json') else {}


def overlay(img, i, t, n, k, K, q):
    if t < T('hairs') - .02: hud.badge(img, t)
    if n == 'dive' and .06 <= q < 1.45:
        X = TR['s1'][min(k, 91)]; op = min(1, (q - .06) / .08) * min(1, (1.45 - q) / .1); x, y, R = X[:3]; bx, by = np.clip(x - 330, 150, 800), y + R + 160; b = 10 * np.sin(q * 14); th = np.arctan2(y - by, x - bx); ex, ey = x - np.cos(th) * (R * .92 + 26 + b), y - np.sin(th) * (R * .92 + 26 + b); arrow(img, bx + 120 * np.cos(th) + 10, by + 95 * np.sin(th), ex, ey, op=op); hud.paste(img, T_(('YOU',), 120, .13, (255, 214, 10)), bx, by + 15, hud.pop(q - .06, .18, .3), op, -5)
    if n == 'hairs':
        for w, sx in (('left', -1), ('right', 1)):
            if w in EV and EV[w] <= t < EV[w] + .40: e = t - EV[w]; u = min(e / .12, 1); x = 540 + sx * (150 + 60 * u + 16 * np.sin(e * 30)); arrow(img, x - sx * 130, 1450, x + sx * 170, 1450, w=44, op=min(1, .3 + u) * min(1, (.40 - e) / .06))
    if n == 'snot': word(img, 'SPLAT!', 210, 560, 1430, t, HIT['snot'] + .02, HIT['snot'] + .75, -8, (150, 240, 40), 5 * np.exp(-(t - HIT['snot']) * 6), i)
    if n == 'nerve': word(img, 'ZAP!', 200, 700, 1450, t, HIT['spark'] + .03, HIT['spark'] + .60, 7, (120, 215, 255), 6, i)
    if n == 'cords': word(img, 'SLAM!', 215, 560, 1510, t, HIT['slam'], HIT['slam'] + .70, -6, None, 9 * np.exp(-(t - HIT['slam']) * 5), i)
    for a, b, s, sz, jt in ((T('aah1') + .05, T('aah2'), 'AAH...', 170, 2), (T('aah2'), T('aah3'), 'AAAAH...', 220, 5), (T('aah3'), T('hold'), 'AAAAAAH!', 262, 11)): word(img, s, sz, 545, 1530 if sz > 200 else 1500, t, a, b, -3, (255, 214, 10) if sz < 260 else (255, 60, 40), jt, i, .09)
    if n == 'choo': word(img, 'AH-', 200, 300, 640, t, T('choo'), T('choo') + .74, -8, None, 14, i, .06); word(img, 'CHOOO!', 330, 545, 940, t, T('choo') + .10, T('choo') + .78, -5, (255, 214, 10), 17, i, .08)
    if n == 'cloud' and q > EV.get('feet0', .9):
        u = min(1, (q - EV.get('feet0', .9)) / .95); v = int(round(27 * (1 - (1 - u) ** 2.2))); s = f'{v} FEET'; hud.paste(img, T_((s,), 190, .12, (255, 214, 10)), 540, 1470, hud.pop(q - EV.get('feet0', .9), .16, .3) * (1 + .12 * np.exp(-max(0, q - EV.get('feet0', .9) - .95) * 9) * (u >= 1)), min(1, (K - k) / 3));
    if n == 'tear': word(img, 'TRUE STORY', 96, 640, 1500, t, T('tear') + .12, HIT['rip'] - .01, -7, (255, 255, 255), 0, i); word(img, 'RIIIP!', 215, 570, 1510, t, HIT['rip'], HIT['rip'] + .85, -7, (150, 225, 255), 9 * np.exp(-(t - HIT['rip']) * 4), i)
    draw_gauge(img, t, i)
    if n == 'pimple': pill(img, t, EV.get('sub', T('pimple') + 2.3))
    captions(img, t)


if __name__ == '__main__':
    out = sys.argv[1]; P = [int(x) if x.isdigit() else int(round((T(x.split('+')[0]) + float(x.split('+')[1])) * FPS)) for x in sys.argv[2:]]; I = [(cv2.resize(np.clip(frame(i), 0, 1), (360, 640), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)[..., ::-1].copy() for i in P]
    for im, i in zip(I, P): cv2.putText(im, f'{shot(i)[0]} {i}', (6, 632), 0, .5, (255, 255, 255), 1)
    per = 7
    while len(I) % per: I.append(np.zeros((640, 360, 3), np.uint8))
    cv2.imwrite(out, np.vstack([np.hstack(I[a:a + per]) for a in range(0, len(I), per)]), [1, 90])
