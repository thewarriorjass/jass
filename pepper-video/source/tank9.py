"""The heat meter: a glass thermometer with glowing lava in it. tank(v 0..1, t, kick, hot 0..1) -> premultiplied RGBA. The lava turns from orange to white-hot, flames lick out of the top."""
import os, numpy as np, cv2, glob
from PIL import Image, ImageDraw, ImageFont
H0 = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 260, 860; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); CX, R, RB, YB, YT = 120., 33., 66., 742., 210.
AA = lambda d: np.clip(.5 - d, 0, 1); S_ = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
SD = smin(np.hypot(xx - CX, yy - np.clip(yy, YT, YB)) - R, np.hypot(xx - CX, yy - YB) - RB, 14); LV = lambda v: 668. - v * 452.
def marks():
    S = 3; im = Image.new('L', (W_ * S, H_ * S)); d = ImageDraw.Draw(im)
    for k in range(13): y = LV(k / 12) * S; b = k % 3 == 0; d.rounded_rectangle([(CX + R + 15) * S, y - 3 * S, (CX + R + (45 if b else 32)) * S, y + 3 * S], 3 * S, fill=255)
    return np.asarray(im.resize((W_, H_), Image.LANCZOS), np.float32) / 255
MK = marks(); FL = [cv2.imread(f, -1).astype(np.float32) / 255 for f in sorted(glob.glob(f'{H0}/tex/fire2/torch/*.png'))[::2]]
def firecol(h): return np.stack([np.clip(h * 3.0, 0, 1), np.clip(h * 2.0 - .42, 0, 1) ** 1.25, np.clip(h * 1.5 - 1.02, 0, 1)], -1)
def tank(v, t, kick=0., hot=0.):
    out = np.zeros((H_, W_, 4), np.float32); g = AA(SD); body = AA(SD - 8); sh = cv2.GaussianBlur(np.roll(body, 9, 0), (0, 0), 9) * .62; u = (xx - CX) / R
    top = LV(v) + (3 + 13 * kick) * np.sin(xx * .09 + t * 14) + 2.4 * np.sin(xx * .21 - t * 10); lq = AA(SD + 8) * np.clip(yy - top + .5, 0, 1)
    b = .5 + .5 * np.sin(yy * .055 + 2.1 * np.sin(xx * .05 + t * 2.2) + t * 5.2); lava = np.array([1., .16, .01], np.float32) * (.62 + .30 * b)[..., None] + np.array([0, .52, .05], np.float32) * (b ** 3 * (.45 + .75 * hot) + .35 * hot * (.6 + .4 * np.sin(t * 13)))[..., None]
    c = np.zeros((H_, W_, 3), np.float32) + np.array([.10, .035, .05], np.float32) + .16 * (np.clip(np.abs(u), 0, 1) ** 3)[..., None]; c = c * (1 - lq[..., None]) + lava * lq[..., None]; sf = np.exp(-((yy - top - 4) / 5) ** 2) * lq; c = c + (sf * .8)[..., None] * np.array([1., .85, .4], np.float32)
    gl = np.exp(-((xx - CX + 15) / 5.5) ** 2) * S_(YT - 14, YT + 26, yy) * S_(YB - 40, YB - 110, yy) * .62 + np.exp(-((xx - CX + 26) ** 2 + (yy - YB + 26) ** 2) / 190) * .8; c = c + gl[..., None]; ol = (body * (1 - g))[..., None]; c = c * (1 - ol) + ol * np.array([.99, .97, .94], np.float32); c = c + kick * .30 * g[..., None]
    # dark rim around the white glass, white marks
    B2 = AA(SD - 15); rm = (B2 * (1 - body))[..., None]; c = c * (1 - rm) + rm * np.array([.05, .02, .04], np.float32); body = np.maximum(body, B2); dl = cv2.dilate(MK, np.ones((9, 9))) * (1 - body); c = c * (1 - dl[..., None]) + dl[..., None] * np.array([.05, .02, .04], np.float32); c = c * (1 - (MK * (1 - AA(SD - 8)))[..., None]) + (MK * (1 - AA(SD - 8)))[..., None]; body = np.maximum(body, np.maximum(dl, MK))
    out[..., :3] = np.clip(c, 0, 1.15) * body[..., None]; out[..., 3] = body + sh * (1 - body)
    if hot > .03:         # flames from the top of the glass
        f = FL[int(t * 30) % len(FL)]; h = int(120 + 260 * hot); w = int(120 + 90 * hot); f = cv2.resize(f, (w, h)); y1 = int(YT - 4); y0 = max(0, y1 - h); x0 = int(CX - w / 2); q = np.zeros((H_, W_), np.float32); q[y0:y1, x0:x0 + w] = f[h - (y1 - y0):]; q *= min(1, hot * 1.6); col = firecol(q); a = np.clip(q * 2.4, 0, 1); out[..., :3] = out[..., :3] * (1 - a[..., None] * (1 - B2[..., None])) + col * (a * (1 - B2))[..., None]; out[..., 3] = np.maximum(out[..., 3], a)
    return out
if __name__ == '__main__':
    bg = np.zeros((H_, W_ * 6, 3), np.float32) + np.array([.55, .12, .30], np.float32)
    for k, (v, q0, h) in enumerate(((.05, 0, 0), (.3, 0, .1), (.62, .5, .3), (.8, 0, .6), (.95, 0, .85), (1., 1, 1))): g = tank(v, 1.3 + k, q0, h); s = bg[:, k * W_:(k + 1) * W_]; s[:] = s * (1 - g[..., 3:]) + g[..., :3]
    cv2.imwrite('tmp/tank9.jpg', np.clip(bg[..., ::-1], 0, 1) * 255)
