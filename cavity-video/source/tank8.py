"""The hole meter: a little tooth cut in half. The hole gets deeper: enamel, dentin, nerve. tank(v 0..1, t, kick, hot, fix 0..1) -> premultiplied RGBA. fix: the dentist fills it from below."""
import os, numpy as np, cv2
W_, H_ = 260, 380; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); CX = 130.; S_ = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); AA = lambda d: np.clip(.5 - d, 0, 1)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(a, b, ra, rb): p = np.stack([xx - a[0], yy - a[1]], -1); d = np.array(b, np.float32) - a; h = np.clip(p @ d / (d @ d), 0, 1); return np.linalg.norm(p - h[..., None] * d, axis=-1) - (ra * (1 - h) + rb * h)
X = np.abs(xx - CX); crown = ((X / 88) ** 3.2 + (np.abs(yy - 122) / 82) ** 3.2) ** (1 / 3.2) * 80 - 80; crown = smin(crown, np.hypot(X - 46, yy - 66) - 36, 18); crown = np.maximum(crown, -(np.hypot(X, yy - 22) - 26)); q = np.abs(xx - CX)
def mir(a, b, ra, rb): p = np.stack([q - a[0], yy - a[1]], -1); d = np.array(b, np.float32) - np.array(a, np.float32); h = np.clip(p @ d / (d @ d), 0, 1); return np.linalg.norm(p - h[..., None] * d, axis=-1) - (ra * (1 - h) + rb * h)
SD = smin(crown, mir((44, 185), (56, 330), 34, 11), 20); DN = np.maximum(SD + 20 - 14 * S_(170, 215, yy), 0 * SD - 1e3); PU = smin(np.maximum(((q / 40) ** 2.4 + (np.abs(yy - 178) / 24) ** 2.4) ** (1 / 2.4) * 24 - 24, -1e3), mir((32, 180), (53, 318), 10, 4), 8)
n_ = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H_, W_)).astype(np.float32), (0, 0), 7); n_ /= np.abs(n_).max(); PATH = np.array([(146, 34), (150, 74), (140, 112), (134, 150), (130, 178)], np.float32)
def pit(v):
    u = np.clip(v, 0, 1) * 4; d = np.full((H_, W_), 1e3, np.float32)
    for k in np.linspace(0, u, 26): i = min(int(k), 3); p = PATH[i] + (PATH[i + 1] - PATH[i]) * (k - i); r = 12 + 15 * np.sin(np.pi * min(1, k / 3.4)) * min(1, u); d = smin(d, np.hypot(xx - p[0], yy - p[1]) - r, 6)
    return d + n_ * 9
def tank(v, t, kick=0., hot=0., fix=0.):
    out = np.zeros((H_, W_, 4), np.float32); g = AA(SD); a = AA(SD - 7); sh = cv2.GaussianBlur(np.roll(a, 9, 0), (0, 0), 9) * .65; li = np.clip(1.08 - .0011 * (yy - 40) - .10 * (xx - CX) / 88, .6, 1.15)
    c = np.zeros((H_, W_, 3), np.float32) + np.array([.98, .98, 1.], np.float32); d = AA(DN)[..., None]; c = c * (1 - d) + d * np.array([1., .70, .24], np.float32); c = c * li[..., None]; p = AA(PU)[..., None]; pu = (.5 + .5 * np.sin(t * (7 + 26 * hot))); c = c * (1 - p) + p * (np.array([.95, .10, .16], np.float32) * (1 + .5 * hot * pu)); ne = AA(PU + 7)[..., None]; c = c * (1 - ne) + ne * (np.array([1., .80, .15], np.float32) * (.85 + .5 * pu * (.3 + hot)))
    if v > .003:
        h = pit(v); m = (AA(h) * g)[..., None]; ed = np.exp(-(np.abs(h - 3) / 6) ** 2)[..., None] * g[..., None] * (1 - m); c = c * (1 - .75 * ed) + .75 * ed * np.array([.40, .17, .04], np.float32); lo = PATH[:, 1].max() + 30; fy = lo - (lo - 10) * fix; fm = np.clip(yy - fy, 0, 1)[..., None] * (fix > 0); dk = np.array([.10, .035, .02], np.float32); c = c * (1 - m) + m * (dk * (1 - fm) + fm * np.array([.72, .92, 1.], np.float32)); k = 1 - .9 * fix; c = c * 1. if fix < 1 else c
        if fix <= 0: i = min(int(v * 4), 3); q_ = PATH[i] + (PATH[i + 1] - PATH[i]) * (min(v, 1) * 4 - i); r = np.hypot(xx - q_[0], yy - q_[1] + 3 * np.sin(t * 9)); b = AA(r - 12)[..., None]; c = c * (1 - b) + b * np.array([.62, 1., .10], np.float32); e = AA(np.abs(np.hypot(np.abs(xx - q_[0]) - 5.2, yy - q_[1] + 3 * np.sin(t * 9) + 2)) - 4.6)[..., None]; c = c * (1 - e) + e * np.array([.02, .02, .03], np.float32)
    gl = np.exp(-((xx - 72) / 9) ** 2) * S_(40, 80, yy) * S_(180, 120, yy) * .6 * g; c = c + gl[..., None]; ol = (a * (1 - g))[..., None]; c = c * (1 - ol) + ol * np.array([.05, .03, .07], np.float32); c = c + kick * .35 * g[..., None]
    out[..., :3] = np.clip(c, 0, 1.2) * a[..., None]; out[..., 3] = a + sh * (1 - a); return out
if __name__ == '__main__':
    bg = np.zeros((H_, W_ * 6, 3), np.float32) + np.array([.55, .12, .35], np.float32)
    for k, (v, q0, h, f) in enumerate(((.05, 0, 0, 0), (.3, 0, .1, 0), (.62, 0, .3, 0), (1., 0, 1, 0), (1., 0, 0, .5), (1., 0, 0, 1))): g = tank(v, 1.3 + k, q0, h, f); s = bg[:, k * W_:(k + 1) * W_]; s[:] = s * (1 - g[..., 3:]) + g[..., :3]
    cv2.imwrite('tmp/tank8.jpg', np.clip(bg[..., ::-1], 0, 1) * 255)
