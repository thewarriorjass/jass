"""A real-looking brass pressure gauge: chrome ring, printed dial, needle, glass, cracks."""
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.abspath(__file__)) + '/../Anton.ttf'
R = 170                      # radius at 1x
S = 3
N = 2 * R + 40
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
u, v = (xx - N / 2) / R, (yy - N / 2) / R
rr = np.sqrt(u * u + v * v)
A0, A1 = 225, -45            # dial angles in degrees (0 = right, counter clockwise)


def ang(p): return np.radians(A0 + (A1 - A0) * p)


def _dial():
    im = Image.new('RGB', (N * S, N * S), (244, 240, 228)); d = ImageDraw.Draw(im); c = N * S / 2; rad = R * S
    f = ImageFont.truetype(F, 24 * S); f2 = ImageFont.truetype(F, 26 * S)
    box = [c - rad * .74, c - rad * .74, c + rad * .74, c + rad * .74]
    for a, b, col in ((0, .45, (40, 160, 80)), (.45, .72, (245, 180, 20)), (.72, 1., (215, 25, 25))):
        d.arc(box, -np.degrees(ang(a)), -np.degrees(ang(b)), fill=col, width=int(rad * .10))
    for k in range(41):
        p = k / 40; a = ang(p); big = k % 8 == 0; r0, r1 = rad * (.52 if big else .58), rad * .64
        d.line([c + r0 * np.cos(a), c - r0 * np.sin(a), c + r1 * np.cos(a), c - r1 * np.sin(a)], fill=(25, 22, 20), width=int((3.2 if big else 1.4) * S))
        if big: d.text((c + rad * .40 * np.cos(a), c - rad * .40 * np.sin(a)), str(k // 8 * 4), font=f, fill=(25, 22, 20), anchor='mm')
    d.text((c, c + rad * .52), 'PRESSURE', font=f2, fill=(190, 20, 20), anchor='mm')
    return np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255


DIAL = _dial()
r_ = np.random.default_rng(5)


def _cracks():
    m = np.zeros((N * 2, N * 2), np.uint8); c = np.array([N * 2 * .60, N * 2 * .40])
    for k in range(11):
        a = k / 11 * 6.28 + r_.uniform(-.25, .25); p = c.copy()
        for j in range(12):
            a += r_.normal(0, .28); q = p + np.array([np.cos(a), np.sin(a)]) * r_.uniform(14, 34); cv2.line(m, tuple(p.astype(int)), tuple(q.astype(int)), 255, 2 if j < 4 else 1, cv2.LINE_AA)
            if r_.random() < .3: b = a + r_.choice([-1, 1]) * .9; w = q + np.array([np.cos(b), np.sin(b)]) * r_.uniform(15, 50); cv2.line(m, tuple(q.astype(int)), tuple(w.astype(int)), 180, 1, cv2.LINE_AA)
            p = q
    return cv2.resize(m, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


CR = _cracks()


def gauge(p, crack=0., glow=0.):
    """p 0..1.1 -> premultiplied RGBA"""
    out = np.zeros((N, N, 4), np.float32); edge = np.clip((1 - rr) * R, 0, 1)
    th = np.arctan2(v, u); chrome = .46 + .34 * np.sin(th * 2 - .9) + .22 * np.sin(th * 5 + 1.) ; bev = np.clip((rr - .80) / .20, 0, 1); ring = chrome * (.55 + .75 * np.sin(bev * np.pi)) + .5 * np.exp(-((bev - .32) / .10) ** 2)
    ring = np.clip(ring, .05, 1.15)[..., None] * np.array([1., .86, .58], np.float32)
    face = DIAL * (1 - .35 * np.clip((rr - .52) / .28, 0, 1) ** 2)[..., None]; sh = np.clip(1 - .5 * np.exp(-((rr - .80) / .05) ** 2), 0, 1); face = face * sh[..., None]
    if glow: face = face * (1 - glow * .75 * np.array([.05, .75, .8], np.float32)) + np.array([.45, .02, .01], np.float32) * glow * .6
    a = ang(min(p, 1.12)); du, dv = np.cos(a), -np.sin(a)
    for off, col, k in ((.035, (0., 0., 0.), .35), (0., (.70, .03, .03), 1.)):
        uu, vv = u - off, v - off; al = uu * du + vv * dv; pe = np.abs(-uu * dv + vv * du); w = np.clip(.052 * (1 - np.clip(al, 0, .66) / .72), .006, 1); m = np.clip((w - pe) * R + .5, 0, 1) * (al > -.20) * (al < .64); face = face * (1 - (m * k)[..., None]) + np.array(col, np.float32) * (m * k)[..., None]
    hub = np.clip((.10 - rr) * R, 0, 1)[..., None]; face = face * (1 - hub) + hub * (np.array([.85, .72, .45], np.float32) * np.clip(1.05 - (u + v) * 4, .2, 1.4)[..., None])
    gl = np.clip(1 - np.hypot((u + .22) / .62, (v + .38) / .34), 0, 1) ** .7 * .26; face = face + gl[..., None]
    if crack: face = face + (CR * crack * .95)[..., None] * np.array([1, 1, 1], np.float32)
    ri = np.clip((rr - .80) * R + .5, 0, 1)[..., None]; col = face * (1 - ri) + ring * ri
    s = cv2.GaussianBlur(np.roll(edge, 10, 0), (0, 0), 9) * .65; out[..., 3] = s
    out[..., :3] = np.clip(col, 0, 1.2) * edge[..., None]; out[..., 3] = s * (1 - edge) + edge
    return out


if __name__ == '__main__':
    bg = np.zeros((N, N * 3, 3), np.float32) + np.array([.5, .1, .1], np.float32)
    for k, (p, c, g) in enumerate(((.1, 0, 0), (.62, 0, .2), (1.05, 1, .8))):
        q = gauge(p, c, g); t = bg[:, k * N:(k + 1) * N]; t[:] = t * (1 - q[..., 3:]) + q[..., :3]
    cv2.imwrite('../z.jpg', np.clip(bg[..., ::-1], 0, 1) * 255)
