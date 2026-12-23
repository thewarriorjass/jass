"""Painted and drawn looks, computed from the 2D/3D renders.  python paint.py dir"""
import sys, os, cv2, numpy as np, OpenEXR
from scipy import ndimage as nd
D = sys.argv[1]; H, W = 1080, 1920
rng = np.random.default_rng(1)
rd = lambda n: cv2.imread(f'{D}/{n}.png')[..., :3].astype(np.float32) / 255
wr = lambda n, x: cv2.imwrite(f'{D}/{n}.png', (np.clip(x, 0, 1) * 255).astype(np.uint8))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32) / 255
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def fbm(scale, octs=4, seed=0, sx=1, sy=1):
    g = np.random.default_rng(seed); o = np.zeros((H, W), np.float32); a = 1
    for _ in range(octs):
        h, w = max(2, int(H / scale / sy)) + 2, max(2, int(W / scale / sx)) + 2
        o += a * cv2.resize(g.standard_normal((h, w)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); a *= .5; scale = max(scale / 2, 1)
    return o / o.std()
paper = np.clip(1 + .022 * fbm(3, 2, 5) + .012 * fbm(40, 3, 6), .8, 1.1)[..., None]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def warp(x, amp, sc, seed): return cv2.remap(x, XX + amp * fbm(sc, 3, seed), YY + amp * fbm(sc, 3, seed + 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
lum = lambda x: x @ np.array([.114, .587, .299], np.float32)

# --- geometry buffers from Blender
f = OpenEXR.File(f'{D}/gbuf.exr'); B = {}
for p in f.parts:
    for k, v in p.channels.items(): B[k.split('.', 1)[1]] = v.pixels
alb = B['Diffuse Color'][..., ::-1].astype(np.float32); beauty = B['Combined'][..., 2::-1].astype(np.float32)
nrm = np.stack([B['Normal.X'], B['Normal.Y'], B['Normal.Z']], -1).astype(np.float32)
z = np.minimum(B['Depth.Z'], 2000).astype(np.float32); fg = (B['Object Index.X'] > .5).astype(np.float32); isky = z > 1500
srgb = lambda x: np.clip(x, 0, 1) ** (1 / 2.2)
def edges(dt, nt):
    lz = np.log(z)
    e = np.maximum(np.abs(cv2.Sobel(lz, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(lz, cv2.CV_32F, 0, 1))) / dt
    n = np.sqrt(sum(cv2.Sobel(nrm[..., i], cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(nrm[..., i], cv2.CV_32F, 0, 1) ** 2 for i in range(3))) / nt
    m = np.sqrt((np.stack([cv2.Sobel(srgb(alb[..., i]), cv2.CV_32F, 1, 0) for i in range(3)], -1) ** 2).sum(-1)) / 1.6 * fg
    return np.clip(np.maximum(np.maximum(e, n * fg), m) - .5, 0, 1)
shade = lum(beauty) / (lum(alb) + .04); shade = G(cv2.medianBlur(np.clip(shade, 0, 4).astype(np.float32), 5), 1.5)
sil = np.clip(cv2.dilate(fg, np.ones((5, 5))) - cv2.erode(fg, np.ones((3, 3))), 0, 1)
clean = np.stack([cv2.medianBlur(np.clip(alb[..., i], 0, 1).astype(np.float32), 5) for i in range(3)], -1)

def clouds(seed):
    m = np.zeros((H, W), np.float32); g = np.random.default_rng(seed)
    for cx, cy, s in ((260, 330, 1.5), (1500, 210, 1.9), (900, 150, 1.0)):
        one = np.zeros((H, W), np.float32)
        for _ in range(26):
            x = cx + g.normal(0, 120 * s); r = g.uniform(28, 74) * s * np.exp(-((x - cx) / (190 * s)) ** 2)
            cv2.circle(one, (int(x), int(cy - r * .55)), int(max(r, 4)), 1, -1)
        one[int(cy + 8):] = 0; m = np.maximum(m, one)
    return m

# --- anime cel
lit = np.clip((G(shade, 1) - np.median(shade[fg > 0])* .72) * 9, 0, 1)[..., None]
col = srgb(clean); hsv = cv2.cvtColor(np.clip(col, 0, 1), cv2.COLOR_BGR2HSV); hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 1); hsv[..., 2] = np.clip(hsv[..., 2] * 1.14 + .03, 0, 1)
col = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
cel = col * lit + col * np.array([.92, .66, .66], np.float32) * (1 - lit)
g = np.clip(YY / 420, 0, 1)[..., None]
sk = rgb('#2f7fe0') * (1 - g) + rgb('#bfeaff') * g
cm = G(clouds(3), 1.2)[..., None]; cs = np.clip(cv2.warpAffine(cm[..., 0], np.float32([[1, 0, -16], [0, 1, 26]]), (W, H)), 0, 1)[..., None]
sk = sk * (1 - cm) + cm * (rgb('#c9dcf7') * cs + rgb('#ffffff') * (1 - cs))
sea = (~isky) & (alb[..., 0] > alb[..., 2] * 1.9) & (fg < .5) & (z > 11)
an = np.where(isky[..., None], sk, cel)
sg = np.clip((YY - 340) / 300, 0, 1)[..., None]
glint = (fbm(5, 2, 9, 9, 1) > 1.75)[..., None]
an = np.where(sea[..., None], np.where(glint, 1.0, rgb('#58c4e8') * (1 - sg) + rgb('#1668b8') * sg), an)
e = np.clip(edges(.10, 2.6) + sil * .8, 0, 1)[..., None] * (~isky)[..., None]
e = np.maximum(e * np.maximum(fg[..., None], .35), sil[..., None] * .9)
an = an * (1 - e) + rgb('#2a1c33') * e
wr('anime', an + G(np.clip(an - .82, 0, 1), 18) * .5)

# --- comic halftone
def quant(x, cols): 
    P = np.stack([rgb(c) for c in cols]); return P[((x[..., None, :] - P) ** 2).sum(-1).argmin(-1)]
hs = cv2.cvtColor(np.clip(srgb(clean), 0, 1), cv2.COLOR_BGR2HSV); hs[..., 1] = np.clip(hs[..., 1] * 1.7, 0, 1); hs[..., 2] = np.clip(hs[..., 2] * 1.6, 0, 1)
flat = quant(cv2.cvtColor(hs, cv2.COLOR_HSV2BGR), ['#fff6e0', '#ffcf24', '#ff8a1f', '#e4222e', '#12a19a', '#1d2a5c', '#141220', '#c98a4a', '#7dbb4a'])
def dots(v, p, a):
    u, w_ = (XX * np.cos(a) + YY * np.sin(a)) / p, (-XX * np.sin(a) + YY * np.cos(a)) / p
    d = np.hypot(u - np.round(u), w_ - np.round(w_)); return np.clip((np.sqrt(np.clip(v, 0, 1) / np.pi) * 1.05 - d) * p + .5, 0, 1)[..., None]
bgc = np.broadcast_to(rgb('#ffd93b'), (H, W, 3)).copy(); a = np.arctan2(YY - 480, XX - 960)
bgc = np.where((np.sin(a * 18) > 0)[..., None], rgb('#ffd93b'), rgb('#ff9f1c')); d = dots(np.clip(np.hypot(XX - 960, YY - 480) / 1500, 0, .6), 17, .4); bgc = bgc * (1 - d) + rgb('#e4222e') * d
ground = (YY > 760 + (XX - 960) * .10) ; bgc = np.where(ground[..., None], rgb('#2b4fc2'), bgc); d = dots(np.where(ground, .32, 0), 15, .8); bgc = bgc * (1 - d) + rgb('#141220') * d
sh = np.clip((.80 - G(shade, 2) / np.percentile(shade[fg > 0], 75)) * 1.5, 0, .62) * fg
d = dots(sh, 10, .78); fc = flat * (1 - d) + rgb('#33407a') * d * .75 + flat * d * .25
fgs = G(fg, .8)[..., None]; halo = G(cv2.dilate(fg, cv2.getStructuringElement(2, (19, 19))), .8)[..., None]
co = bgc * (1 - halo) + rgb('#fffaf0') * halo; co = co * (1 - fgs) + fc * fgs
ke = np.clip(G(cv2.dilate(np.maximum(edges(.12, 3.2) * fg, sil), np.ones((3, 3))), .8) * 1.2, 0, 1)[..., None]
co = co * (1 - ke) + rgb('#141220') * ke
cv2_im = (np.clip(co * paper, 0, 1) * 255).astype(np.uint8)
from PIL import Image, ImageDraw, ImageFont
im = Image.fromarray(cv2_im[..., ::-1]).convert('RGB')
fp = [os.path.join(r, x) for r, _, fs in os.walk('/usr/share/fonts') for x in fs if x in ('Inter-BlackItalic.otf', 'InterDisplay-BlackItalic.otf', 'DejaVuSans-Bold.ttf')]
fnt = ImageFont.truetype(sorted(fp, key=lambda x: 'BlackItalic' not in x)[0], 150)
t = Image.new('RGBA', (900, 320)); dr = ImageDraw.Draw(t); dr.text((60, 60), 'SNAP!', font=fnt, fill='#fff6e0', stroke_width=18, stroke_fill='#141220'); dr.text((60, 60), 'SNAP!', font=fnt, fill='#e4222e', stroke_width=6, stroke_fill='#fff6e0')
t = t.rotate(12, expand=True, resample=3); im.paste(t, (1290, 110), t)
dr = ImageDraw.Draw(im); dr.rectangle((0, 0, W - 1, H - 1), outline='#fffaf0', width=26); dr.rectangle((26, 26, W - 27, H - 27), outline='#141220', width=9); im.save(f'{D}/comic.png')

# --- pencil
def hatch(a, p, seed):
    w_ = (-XX * np.sin(a) + YY * np.cos(a)) + 2.2 * fbm(70, 2, seed); return np.clip(np.cos(w_ / p * 2 * np.pi) * 1.4 + .1, 0, 1) * np.clip(.75 + .3 * fbm(6, 2, seed + 1), 0, 1)
tone = srgb(lum(np.clip(beauty, 0, 4)) / 1.1); tone = G(tone, 2.2); dark = np.clip(1 - tone * 1.12, 0, 1); dark = np.where(fg > .5, dark, dark * .62 * np.clip(1.25 - np.hypot((XX - 940) / 1000, (YY - 560) / 620), 0, 1))
dark[isky] *= .25
ink_ = sum(np.clip((dark - th) * 3.2, 0, 1) * hatch(a_, p_, s_) * k for th, a_, p_, s_, k in ((.10, -.9, 6.5, 1, .42), (.30, -.75, 5.5, 3, .45), (.48, .5, 6, 5, .5), (.66, -.2, 4.6, 7, .6)))
ee = np.clip(edges(.08, 2.2) + sil, 0, 1) * np.where(fg > .5, 1, .5) * (~isky)
lines = np.maximum(warp(ee, 1.0, 45, 21), .55 * warp(ee, 2.4, 60, 31)); lines = G(lines, .7) * np.clip(.85 + .22 * fbm(5, 2, 41), .3, 1.1)
v = 1 - np.clip(ink_ * 1.15 + lines * 1.5, 0, .95); grain = np.clip(1 + .03 * fbm(1.6, 1, 50), .9, 1.1)
pc = (v[..., None] ** .95 * grain[..., None]); wr('pencil', (pc * (rgb('#f6f1e6') - rgb('#2c2a2e')) + rgb('#2c2a2e')) * paper)

# --- watercolour
pl = rd('plain'); hsv = cv2.cvtColor(pl, cv2.COLOR_BGR2HSV); 
b = pl.copy()
for i in range(3): b = cv2.bilateralFilter(b, 9, .10, 7)
b = warp(b, 3.2, 38, 61); lab = np.round(G(b, 1.5) * 9) / 9; b = b * .55 + G(lab, 1.1) * .45
ed = np.clip(np.sqrt(sum(cv2.Sobel(G(b[..., i], 1.6), cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(G(b[..., i], 1.6), cv2.CV_32F, 0, 1) ** 2 for i in range(3))) * 1.5, 0, 1)
dens = 1 + .20 * fbm(130, 5, 71) + .05 * fbm(4, 2, 73) + ed * .75
wash = 1 - (1 - b) * .80; wash = np.clip(wash, .02, 1) ** np.clip(dens, .45, 2.1)[..., None]
edge = np.minimum(np.minimum(XX, W - XX), np.minimum(YY, H - YY)) - 62 + 17 * fbm(60, 4, 77); mask = np.clip(edge / 5, 0, 1); rim = np.clip(1 - np.abs(edge - 8) / 9, 0, 1) * .3
wash = wash ** (1 + rim[..., None]); wc = wash * mask[..., None] + (1 - mask[..., None])
gc = cv2.cvtColor((rd('cartoon') * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
pen = np.clip((.27 - warp(gc, 1.3, 40, 81)) * 6, 0, 1) * np.clip(.7 + .35 * fbm(9, 2, 85), 0, 1) * mask * (YY < 940); wc = wc * (1 - .62 * pen[..., None]) + rgb('#4a3a4c') * .62 * pen[..., None]
wr('watercolor', wc * rgb('#fdf8ee') * paper)

# --- oil: layered brush strokes that follow the picture
src = rd('real'); src = np.clip((src - .5) * 1.18 + .52, 0, 1); hs = cv2.cvtColor(src, cv2.COLOR_BGR2HSV); hs[..., 1] = np.clip(hs[..., 1] * 1.45, 0, 1); src = cv2.cvtColor(hs, cv2.COLOR_HSV2BGR)
cv = np.broadcast_to(rgb('#7a5238'), (H, W, 3)).copy(); hmap = np.zeros((H, W), np.float32); fgw = cv2.dilate(fg, np.ones((15, 15)))
gl = lum(G(src, 4)); gx, gy = cv2.Sobel(gl, cv2.CV_32F, 1, 0), cv2.Sobel(gl, cv2.CV_32F, 0, 1)
J = [G(gx * gx, 9), G(gx * gy, 9), G(gy * gy, 9)]; th = .5 * np.arctan2(2 * J[1], J[0] - J[2]) + np.pi / 2; coh = np.sqrt((J[0] - J[2]) ** 2 + 4 * J[1] ** 2)
th = np.where(coh < 2e-5, .22 * fbm(160, 2, 91), th)
for w_, L_, n, only, tol in ((46, 170, 1500, 0, 0), (24, 95, 6500, 0, .03), (12, 52, 20000, 0, .035), (6, 26, 42000, 1, .04), (3, 14, 60000, 1, .05)):
    ref = G(src, w_ / 3.2); err = np.abs(cv - ref).sum(-1)
    xs, ys = rng.integers(0, W, n), rng.integers(0, H, n)
    for x, y in zip(xs, ys):
        if err[y, x] < tol * 3 or (only and fgw[y, x] < .5): continue
        c = ref[y, x] * (1 + rng.normal(0, .035)) + rng.normal(0, .012, 3); a = th[y, x] + rng.normal(0, .12); l = L_ * rng.uniform(.6, 1.1); dx, dy = np.cos(a) * l / 2, np.sin(a) * l / 2
        nb = max(3, w_ // 3)
        for k in range(nb):
            o = (k / (nb - 1) - .5) * w_; q = rng.uniform(-.12, .12) * l; s_ = 1 + rng.normal(0, .035)
            p0 = (int(x - dx - np.sin(a) * o + np.cos(a) * q), int(y - dy + np.cos(a) * o + np.sin(a) * q)); p1 = (int(x + dx - np.sin(a) * o + np.cos(a) * q), int(y + dy + np.cos(a) * o + np.sin(a) * q))
            t_ = max(1, int(w_ / nb * 1.7)); cv2.line(cv, p0, p1, [float(v_) for v_ in np.clip(c * s_, 0, 1)], t_, cv2.LINE_AA); cv2.line(hmap, p0, p1, float(rng.uniform(.2, 1)), t_, cv2.LINE_AA)
hm = G(hmap, .8); rel = cv2.Sobel(hm, cv2.CV_32F, 1, 1) * 0 + cv2.Sobel(hm, cv2.CV_32F, 1, 0) + cv2.Sobel(hm, cv2.CV_32F, 0, 1)
wr('oil', cv * (1 + np.clip(rel, -1.5, 1.5)[..., None] * .07))

# --- pixel art
sm = cv2.resize(rd('cartoon'), (240, 135), interpolation=cv2.INTER_AREA); sm = np.clip((sm - .5) * 1.15 + .52, 0, 1)
bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
lab = cv2.cvtColor(sm, cv2.COLOR_BGR2Lab).reshape(-1, 3); cv2.setRNGSeed(3)
_, _, cen = cv2.kmeans(lab.astype(np.float32), 30, None, (3, 60, .1), 4, cv2.KMEANS_PP_CENTERS)
dt = sm + (np.tile(bay, (34, 60))[:135, :240, None] * .055).astype(np.float32); l2 = cv2.cvtColor(np.clip(dt, 0, 1).astype(np.float32), cv2.COLOR_BGR2Lab).reshape(-1, 1, 3)
px = cen[((l2 - cen[None]) ** 2).sum(-1).argmin(1)].reshape(135, 240, 3); wr('pixel', cv2.resize(cv2.cvtColor(px, cv2.COLOR_Lab2BGR), (W, H), interpolation=cv2.INTER_NEAREST))

# --- 1930s film
vi = lum(rd('vintage')); vi = np.clip((vi - .42) * 1.45 + .56, 0, 1); vi = G(vi, 1.5) + .22 * G(np.clip(vi - .7, 0, 1), 20)
vi = vi * np.clip(1.28 - (np.hypot((XX - 960) / 1060, (YY - 540) / 640)) ** 2.4 * .62, 0, 1.05) + .045 * rng.standard_normal((H, W)) + .02 * fbm(90, 2, 95)
for x in (412, 1377, 1391): vi[:, x:x + 2] += .22 * np.clip(fbm(200, 1, x)[:, x:x + 1] + .4, 0, 1)
for _ in range(38): cv2.circle(vi, (int(rng.integers(W)), int(rng.integers(H))), int(rng.integers(1, 5)), float(rng.choice([.05, .95])), -1)
fr = np.zeros((H, W), np.float32); cv2.rectangle(fr, (165, 55), (W - 165, H - 55), 1, -1); fr = np.clip((G(fr, 26) - .45) * 22, 0, 1)
wr('film', (np.clip(vi, 0, 1)[..., None] * (rgb('#f7ecd4') - rgb('#17120e')) + rgb('#17120e')) * G(fr, 1.5)[..., None])

# --- woodblock print
fl = cv2.resize(rd('plain'), (W, H)); 
for i in range(4): fl = cv2.bilateralFilter(fl, 9, .12, 7)
pr = quant(fl, ['#efe2c4', '#e0c79c', '#d99a6c', '#c4532d', '#1f3f66', '#4d7ea0', '#9dbcc0', '#26262e', '#7c8a5c', '#e3a83c', '#3f7f78'])
pr = np.stack([cv2.medianBlur((pr[..., i] * 255).astype(np.uint8), 5) for i in range(3)], -1).astype(np.float32) / 255
yh = 608
sk = rgb('#efe2c4') * np.ones((H, W, 1), np.float32); g = np.clip(1 - YY / 230, 0, 1)[..., None] ** 1.3; sk = sk * (1 - g) + rgb('#1f3f66') * g; g = np.clip((YY - 380) / 230, 0, 1)[..., None]; sk = sk * (1 - g * .75) + rgb('#d98a5c') * g * .75
sn = np.clip(112 - np.hypot(XX - 1560, YY - 400) + .5, 0, 1)[..., None]; sk = sk * (1 - sn) + rgb('#c4402a') * sn
bgw = np.where((YY < yh)[..., None], sk, rgb('#4d7ea0'))
for j in range(9):                       # overlapping scalloped waves
    y0 = yh + 26 + j * 30; r_ = 46 + j * 6
    for i in range(-1, W // int(r_ * 2) + 2):
        cx = i * r_ * 2 + (j % 2) * r_
        for q, cc in ((1, '#efe2c4'), (.93, '#1f3f66'), (.74, '#efe2c4'), (.68, '#4d7ea0'), (.46, '#efe2c4'), (.40, '#9dbcc0')):
            bgw = np.ascontiguousarray(bgw.astype(np.float32)); cv2.circle(bgw, (int(cx), int(y0 + r_ * .6)), int(r_ * q), [float(v_) for v_ in rgb(cc)], -1, cv2.LINE_AA)
bgw[860:] = rgb('#e0c79c'); g = np.clip((YY - 860) / 220, 0, 1)[..., None]; bgw = np.where((YY >= 860)[..., None], rgb('#e0c79c') * (1 - g) + rgb('#a8794f') * g, bgw); bgw[858:864] = rgb('#26262e')
mk = cv2.imread(f'{D}/mask.png', -1)[..., 3].astype(np.float32)[..., None] / 255
wb = bgw * (1 - mk) + pr * mk
kl = np.clip((.24 - G(gc, .8)) * 9, 0, 1)[..., None] * mk; wb = wb * (1 - kl) + rgb('#26262e') * kl
gr = np.clip(1 + .045 * fbm(5, 3, 101, 26, 1) + .03 * fbm(2, 1, 103), .75, 1.12)[..., None]; wb = wb * gr
fr = np.zeros((H, W, 1), np.float32); fr[34:-34, 34:-34] = 1; wb = wb * fr + rgb('#f3e9d2') * paper * (1 - fr); cv2.rectangle(wb := np.ascontiguousarray(wb.astype(np.float32)), (34, 34), (W - 35, H - 35), [float(v_) for v_ in rgb('#26262e')], 4)
wr('woodblock', wb)
wr('papercut', rd('paper') * np.clip(1.07 + .030 * fbm(2, 2, 111) + .02 * fbm(14, 2, 113), .9, 1.2)[..., None])
