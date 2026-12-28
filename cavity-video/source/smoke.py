"""Green gas as a real little volume: 3D noise cloud, lit from above with its own shadows, drawn over the picture.
cloud(img, t, dens, ...) : dens = how much gas is where (map 240x135 or number 0..1)"""
import numpy as np, cv2
from functools import lru_cache
from scipy.ndimage import map_coordinates, gaussian_filter
W, H = 1080, 1920; w, h, D = 135, 240, 34; F = np.float32
@lru_cache(4)
def vol(seed=1, N=96):
    """seamless 3D noise"""
    r = np.random.default_rng(seed); a = np.zeros((N, N, N), F)
    for s, g in ((9., 1.), (5., .55), (2.8, .25)): n = gaussian_filter(r.normal(size=(N, N, N)).astype(F), s, mode='wrap'); a += g * (n / n.std())
    a = a / a.std(); return np.pad(a, ((0, 1),) * 3, 'wrap')
yy, xx = np.mgrid[0:h, 0:w].astype(F); Z, Y, X = np.mgrid[0:D, 0:h, 0:w].astype(F); zc = (Z - D / 2) / (D / 2)
def smp(v, x, y, z): return map_coordinates(v, [z % 96, y % 96, x % 96], order=1, prefilter=False, output=F)
def cloud(img, t, dens, seed=1, scale=1., grow=0., cx=67., cy=120., rise=22., cols=((.03, .16, .01), (.24, .80, .04), (.86, 1., .34)), top=.97, thick=.5, amp=.42, amb=.26):
    d = np.zeros((h, w), F) + dens
    if d.max() <= .02: return img
    z_ = scale * (1 + grow); x, y, z = (X - cx) / z_ + cx, (Y - cy) / z_ + cy, Z / z_; v = vol(seed)
    a = smp(v, x * .42 + 11 + t * 3, y * .42 + t * rise * .5, z * .5 + t * 5); n = smp(v, x * .80 + a * 5, y * .80 + t * rise + a * 4 + 31, z * 1.2 + t * 6 + 17)
    e = np.minimum(d, .78)[None]; n2 = smp(v, x * 1.9 + n * 5, y * 1.9 + t * rise * 1.7 + a * 5, z * 2.6 + t * 9 + 50); bil = 1 - 1.5 * np.abs(n) + .62 * (.75 - 1.5 * np.abs(n2)); rho = np.clip((e * 1.25 - .22 - 1.15 * np.clip(-zc, 0, 1) ** 1.3 - .35 * np.clip(zc, 0, 1) ** 2 + amp * (.46 * bil + .55 * a) * (.35 + .65 * np.clip(e * 1.6, 0, 1))) * 1.7, 0, 1) * np.clip(d[None] * 4, 0, 1) * thick
    sh = np.zeros_like(rho); s = rho
    for j in range(1, 9):               # how much gas is between this spot and the lamp (up, left, front)
        s = np.zeros_like(rho); dy, dx, dz = int(round(j * 2.2)), int(round(j * 1.1)), int(round(j * .9)); s[dz:] = rho[:D - dz][:, np.clip(np.arange(h) - dy, 0, h)][:, :, np.clip(np.arange(w) - dx, 0, w)]; sh += s
    L = np.exp(-sh * .55) * .78 + amb * np.exp(-sh * .16); T = np.exp(-np.cumsum(rho, 0) * .85); T0 = np.concatenate([np.ones((1, h, w), F), T[:-1]]); wt = T0 - T; al = 1 - T[-1]; lum = (wt * L).sum(0) / (al + 1e-4)
    al = cv2.resize(al, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None] * top; k = cv2.resize(lum, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]; C0, C1, C2 = [np.array(c_, F) for c_ in cols]; C = np.where(k < .5, C0 + (C1 - C0) * k * 2, C1 + (C2 - C1) * (k * 2 - 1)); return img * (1 - al) + C.astype(F) * al
def blob(cx, cy, r, soft=1.): return np.clip(1.25 - np.hypot(xx - cx, yy - cy) / max(r, 1.), 0, 1) ** soft
if __name__ == '__main__':
    import time; O = []
    for k in range(4): im = np.zeros((H, W, 3), F) + np.array([.5, .25, .4], F); d = blob(67, 142, 24 + 48 * k); t0 = time.time(); O.append(cv2.resize(cloud(im, .3 * k, d if k < 3 else 1., grow=.3 * k), (450, 800))); print(round(time.time() - t0, 2))
    cv2.imwrite('z2.jpg', np.hstack(O)[..., ::-1].clip(0, 1) * 255)
