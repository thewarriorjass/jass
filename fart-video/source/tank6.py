"""A glass test tube that fills with ice. tank(v 0..1, time, kick, heat, crack) -> premultiplied RGBA"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.abspath(__file__)) + '/../Anton.ttf'
W_, H_ = 200, 760; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); CX, R, Y0, Y1 = 78., 46., 60., 690.
def _sd(r, y0, y1): c = np.clip(yy, y0, y1); return np.hypot(xx - CX, yy - c) - r
sd = np.where(yy < Y0, np.maximum(np.abs(xx - CX) - R, Y0 - yy), _sd(R, Y0, Y1 - R)); AA = lambda d: np.clip(.5 - d, 0, 1)
RIM = np.maximum(np.abs(xx - CX) - R - 9, np.abs(yy - Y0) - 11)
def _marks():
    S = 3; im = Image.new('L', (W_ * S, H_ * S)); st = Image.new('L', im.size); d, o = ImageDraw.Draw(im), ImageDraw.Draw(st); f = ImageFont.truetype(F, 46 * S)
    for k in range(13):
        y = LV(k / 12) * S; big = k % 4 == 0; x0 = (CX + R - (30 if big else 16)) * S; x1 = (CX + R - 5) * S; d.line([x0, y, x1, y], fill=255, width=(6 if big else 3) * S)
    for a_ in (0, 60, 120):                       # a snowflake sits in the bulb
        c_, s_ = np.cos(np.radians(a_ + 30)), np.sin(np.radians(a_ + 30)); X, Y, r = CX * S, 640 * S, 27 * S; d.line([X - c_ * r, Y - s_ * r, X + c_ * r, Y + s_ * r], fill=255, width=6 * S)
        for sg in (1, -1):
            for w_ in (.6, -.6): px, py = X + sg * c_ * r * .55, Y + sg * s_ * r * .55; q = np.radians(a_ + 30) + w_ + (0 if sg > 0 else np.pi); d.line([px, py, px + np.cos(q) * r * .42, py + np.sin(q) * r * .42], fill=255, width=5 * S)
    return [np.asarray(a.resize((W_, H_), Image.LANCZOS), np.float32) / 255 for a in (im, st)]
LV = lambda v: 672. - v * 545.
MK, MS = _marks(); r_ = np.random.default_rng(3); BB = [(r_.uniform(-30, 30), r_.uniform(0, 1), r_.uniform(2.5, 8)) for _ in range(26)]
def _crack():
    m = np.zeros((H_, W_), np.uint8)
    for _ in range(9):
        p = np.array([CX + 10, 330.]); a = r_.uniform(0, 6.28)
        for _ in range(9): a += r_.normal(0, .4); q = p + np.array([np.cos(a) * 13, np.sin(a) * 34]); cv2.line(m, tuple(p.astype(int)), tuple(q.astype(int)), 255, 2, cv2.LINE_AA); p = q
    return m.astype(np.float32) / 255
CR = _crack()
def tank(v, t, kick=0., hot=0., crack=0.):
    out = np.zeros((H_, W_, 4), np.float32); g = AA(sd); body = np.maximum(AA(sd - 4), AA(RIM)); sh = cv2.GaussianBlur(np.roll(np.maximum(body, 0), 8, 0), (0, 0), 9) * .6
    u = (xx - CX) / R; col = np.zeros((H_, W_, 3), np.float32) + np.array([.03, .06, .12], np.float32) + (.16 * np.abs(u) ** 3)[..., None]; a = g * .62
    top = LV(v) + (4 + 16 * kick) * np.sin(xx * .07 + t * 13) + 3 * np.sin(xx * .16 - t * 9); lq = AA(sd + 7) * np.clip(yy - top + .5, 0, 1) * (v > .004); sf = np.exp(-((yy - top - 5) / 5) ** 2) * lq; sh_ = np.sqrt(np.clip(1 - u * u, 0, 1)); L = (.45 + .75 * sh_)[..., None] * np.array([.02 + .30 * hot, .50 + .30 * hot, 1.], np.float32) * (1 + .22 * hot * np.sin(t * 11)); L = L + (.45 * sf)[..., None] * np.array([.7, .95, 1.], np.float32)
    for bx, p0, br in BB:
        p = (p0 + t * (.5 + p0 * .6)) % 1; y = 672 - p * v * 545; d = np.hypot(xx - CX - bx * .9 - 4 * np.sin(t * 5 + p0 * 30), yy - y); L = L + (np.exp(-((d - br) / 1.7) ** 2) * .45)[..., None]
    col = col * (1 - lq[..., None]) + L * lq[..., None]; a = np.maximum(a, lq)
    gl = np.exp(-((u + .58) / .13) ** 2) * .75 * g + np.exp(-((u - .72) / .08) ** 2) * .28 * g; ed = np.exp(-((sd + 1.5) / 3.) ** 2) * .85; rim = AA(RIM); gl = np.maximum(gl, ed * .9); rg = rim * (.55 + .45 * np.exp(-((u + .5) / .25) ** 2)); gl = np.maximum(gl, rg)
    col = col + gl[..., None] * np.array([.92, .98, 1.], np.float32); a = np.maximum(a, np.clip(gl, 0, 1)); m = MK * np.maximum(g, 1 - 0 * g); a = np.maximum(a, MS); col = np.where(MS[..., None] > 0, col * (1 - MS[..., None]) + .03 * MS[..., None], col); col = col * (1 - m[..., None]) + m[..., None] * np.array([1., 1., 1.], np.float32); a = np.maximum(a, m)
    if crack: col = col + (CR * crack)[..., None]
    out[..., :3] = np.clip(col, 0, 1.2) * a[..., None]; out[..., 3] = a + sh * (1 - a); return out
if __name__ == '__main__':
    bg = np.zeros((H_, W_ * 4, 3), np.float32) + np.array([.25, .5, .8], np.float32)
    for k, (v, q, h, c) in enumerate(((.05, 0, 0, 0), (.36, .8, .1, 0), (.68, 0, .5, 0), (1., .5, 1, 1))): g = tank(v, 1.3 + k, q, h, c); s = bg[:, k * W_:(k + 1) * W_]; s[:] = s * (1 - g[..., 3:]) + g[..., :3]
    cv2.imwrite('../z.jpg', np.clip(bg[..., ::-1], 0, 1) * 255)
