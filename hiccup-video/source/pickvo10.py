"""Place the chosen takes at a natural pace. The pauses are set by hand: that is where the jokes are.
choice.json: id, take, t | on, speed, gaps=[length of 1st, 2nd ... pause in the line], fx = guard | lift | gran"""
import json, os, sys, subprocess, numpy as np, soundfile as sf, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
from scipy.signal import resample_poly
import tl; ST = tl.ST; SC = json.load(open('scores2.json')); CH = json.load(open('choice.json')); FF = imageio_ffmpeg.get_ffmpeg_exe(); os.makedirs('vox', exist_ok=True); vo = []; words = []
def when(s):
    if not isinstance(s, str): return s
    for o in '+-':
        if o in s: a, b = s.split(o); return (tl.HIT.get(a) if a in tl.HIT and a not in ST else ST[a]) + (1 if o == '+' else -1) * float(b)
    return tl.HIT.get(s, ST.get(s))
def character(z, sr, kind):
    """other voices: pitch and throat size moved with Praat"""
    import parselmouth; from parselmouth.praat import call
    p = dict(gran=(1.10, 285, 1.25, 1.0), guard=(.90, 118, 1.35, 1.), lift=(1.06, 215, .55, 1.06), gran8=(1.12, 300, 1.15, 1.), scream=(1.10, 520, 1.30, 1.), crew=(1.24, 330, 1.25, .94), dent=(.86, 96, .70, 1.04)).get(kind)
    s = parselmouth.Sound(z, sr); s = call(s, 'Change gender', 75, 600, p[0], p[1], p[2], p[3]); y = s.values[0]; t = np.arange(len(y)) / sr
    if kind in ('gran', 'gran8'): y = y * (1 + .16 * np.sin(2 * np.pi * 6.3 * t)); y = np.interp(t + .00042 * np.sin(2 * np.pi * 5.7 * t), t, y)
    if kind == 'scream': y = np.tanh(2.2 * y / np.abs(y).max()) * (1 + .22 * np.sin(2 * np.pi * 7.5 * t)); y = np.interp(t + .0011 * np.sin(2 * np.pi * 7.1 * t), t, y) * .8
    if kind == 'dent': y = y + .35 * np.r_[np.zeros(int(.011 * sr)), y[:-int(.011 * sr)]]
    return y
for c in CH:
    n = c['take']; x, sr = sf.read(f'takes/{n}.wav'); x = resample_poly(x, 2, 1); sr *= 2; h = int(.006 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(2 * h) / (2 * h), 'same')); th = e.max() * .022; W = SC[n]['words']
    i = np.where(e > th)[0]; a = c.get('a', max(0, i[0] / sr - .02)); b = c.get('b', min(len(x) / sr, i[-1] / sr + .07)); y = x[int(a * sr):int(b * sr)]; on = np.sqrt(np.convolve(y ** 2, np.ones(2 * h) / (2 * h), 'same')) > th * 1.4
    P = []; j = 0
    while j < len(y):                       # find the pauses
        if on[j]: j += 1; continue
        k = j
        while k < len(y) and not on[k]: k += 1
        if (k - j) / sr > .10 and j > 0 and k < len(y): P.append((j, k))
        j = k
    W = [list(w) for w in W]          # word times from the recogniser are loose: snap them to the real pauses
    ins = [w for w in W if w[2] > a + .03 and w[1] < b]
    if ins: ins[0][1] = max(ins[0][1], a)
    for j_, k_ in P:
        p_, q_ = a + j_ / sr, a + k_ / sr; nx = [w for w in ins if (w[1] + w[2]) / 2 > (p_ + q_) / 2 - .02]
        if nx: nx[0][1] = q_; iw = ins.index(nx[0]); iw and ins[iw - 1].__setitem__(2, min(ins[iw - 1][2], p_)); nx[0][2] = max(nx[0][2], q_ + .08); [w.__setitem__(1, max(w[1], nx[0][2] if n_ == 0 else w[1])) for n_, w in enumerate(ins[iw + 1:iw + 2])]
    G = c.get('gaps', []); mx = c.get('gap', .34); segs = []; m = []; p0 = 0; out = 0.; fd = int(.005 * sr)
    for q, (j, k) in enumerate(P + [(len(y), len(y))]):
        s = y[p0:j].copy(); m.append((p0 / sr, j / sr, out)); out += len(s) / sr; s[:fd] *= np.linspace(0, 1, fd); s[-fd:] *= np.linspace(1, 0, fd); segs.append(s)
        if q < len(P): g = G[q] if q < len(G) and G[q] is not None else min((k - j) / sr, mx); tail = y[j:min(k, j + int(g * sr))].copy(); z_ = np.zeros(int(g * sr)); tail[-fd:] *= np.linspace(1, 0, fd); z_[:len(tail)] = tail; segs.append(z_); out += len(z_) / sr
        p0 = k
    z = np.concatenate(segs); sp = c.get('speed', 1.)
    if c.get('fx'): z = character(z, sr, c['fx'])
    sf.write(f"vox/_{c['id']}.wav", z, sr); flt = f'atempo={sp}' if not c.get('semi') else f"asetrate={int(sr * 2 ** (c['semi'] / 12))},aresample={sr},atempo={sp / 2 ** (c['semi'] / 12):.4f}"
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', f"vox/_{c['id']}.wav", '-af', flt, '-ar', '48000', f"vox/{c['id']}.wav"], check=True); d = sf.info(f"vox/{c['id']}.wav").duration
    def tm(t):
        t = t - a
        for s0, s1, o0 in m[::-1]:
            if t >= s0 - .06: return (o0 + min(max(t - s0, 0), s1 - s0)) / sp
        return 0.
    if 'on' in c: k, target = c['on']; w = [w for w in W if w[0].lower().strip('.,!?:').startswith(k)][0]; t0 = when(target) - tm(w[1]) + c.get('off', 0)
    else: t0 = when(c.get('t', 0.))
    ws = [(w[0], round(t0 + max(0, tm(w[1])), 2), round(t0 + tm(w[2]), 2)) for w in W if w[2] > a + .03 and w[1] < b]; words.append((c['id'], ws)); o = dict(id=c['id'], file=f"{c['id']}.wav", t=round(t0, 3), d=round(d, 2)); o.update({k: c[k] for k in ('db', 'hall', 'fx', 'pan', 'dyn') if k in c}); vo.append(o)
    print(f"{c['id']:4s}{n:6s}{t0:6.2f}-{t0 + d:6.2f} pauses {[(float(round(a + j / sr, 2)), round((k - j) / sr, 2)) for j, k in P]} |", ' '.join(f'{w}@{p}' for w, p, _ in ws))
json.dump(vo, open('vo.json', 'w'), indent=0); json.dump(words, open('words.json', 'w'))
