"""Timeline of episode 10, shared by picture and sound. Seconds, 30 fps. `python tl.py env` prints the cue times the scenes read.
Every shot: (name, folder, first source frame, number of frames). A cue is a time inside its section of the scene; BASE = the source frame where that section starts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; _j = json.load(open(f'{HERE}/shots10.json'))
SHOTS = [tuple(x) for x in _j['shots']]; CUE = _j['cue']
BASE = dict(zap=int(float(CUE['H3Z0'])), boom=int(float(CUE['C1'])), why=int(float(CUE['C2'])), cake=int(float(CUE['H7B0'])), free=int(float(CUE['H5B0'])), sub=int(float(CUE['H16B0'])))
ST = {}; f = 0
for n, d, a, k in SHOTS: ST[n] = f / FPS; f += k
NF = f; DUR = NF / FPS; A0 = {n: a for n, d, a, k in SHOTS}; LEN = {n: k / FPS for n, d, a, k in SHOTS}


def shot(i):
    f = 0
    for n, d, a, k in SHOTS:
        if i < f + k: return n, d, a + i - f, i - f, k
        f += k
    n, d, a, k = SHOTS[0]; return n, d, a, 0, k


def at(n, s): return ST[n] + s - (A0[n] - BASE.get(n, 0)) / FPS      # film time of a scene time
c = {k: [float(x) for x in str(v).split(',')] for k, v in CUE.items()}
_of = dict(cold=('open', 'H1H0'), dhic=('doc', 'H14HIC'), ghop=('tip', 'H11HOP'), hic0=('open', 'H1HIC'), fast=('soda', 'H2FAST'), bump=('belly', 'H3BUMP'), zap=('zap', 'H3ZAP'), yank=('zap', 'H3YANK'), slam=('gate', 'H5GATE'), cards=('cards', 'H7HIC'), cake=('cake', 'H7CAKE'), hat=('why', 'H8HAT'), ice=('tip', 'H11ICE'), opens=('free', 'H5OPEN'), hop=('man', 'H13T1'), doc=('doc', 'H14DOC'), yawn=('next', 'H16Y'), hic=('sub', 'H16HIC'))
HIT = {k: at(n, c[q][0]) for k, (n, q) in _of.items() if n in ST and q in c}; HIT['boom'] = ST['boom']; HIT['end'] = DUR
_p = float(CUE['H13PER']); HIT['hops'] = [HIT['hop'] + _p * i for i in range(int((LEN['man'] + 4 / FPS - float(CUE['H13T1'])) / _p) + 1)]
HUSH = ST['boom'] - float(CUE.get('HUSH', .32))                             # everything goes quiet just before the big one
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}  +{LEN[n]:.2f}')
    print({k: (round(v, 2) if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in HIT.items()})
