"""Timeline of episode 9, shared by picture and sound. Seconds, 30 fps. `python tl.py env` prints the cue times the scenes read.
Every shot: (name, folder, first source frame, number of frames). A cue is a time inside its section of the scene; BASE = the source frame where that section starts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; _j = json.load(open(f'{HERE}/shots9.json'))
SHOTS = [tuple(x) for x in _j['shots']]; CUE = _j['cue']
BASE = dict(open=0, bite=0, splat=0, key=0, alarm=int(CUE['R3B0']), nerve=0, race=0, burn=0, head=0, fire=0, calm=0, sweat=0, milk=0, wave=0, champ=0, thund=0, next=0, sub=int(CUE.get('R16B0', 0)), loop=0)
ST = {}; f = 0
for n, d, a, k in SHOTS: ST[n] = f / FPS; f += k
NF = f; DUR = NF / FPS; A0 = {n: a for n, d, a, k in SHOTS}; LEN = {n: k / FPS for n, d, a, k in SHOTS}


def shot(i):
    f = 0
    for n, d, a, k in SHOTS:
        if i < f + k: return n, d, a + i - f, i - f, k
        f += k
    n, d, a, k = SHOTS[0]; return n, d, a, 0, k


def at(n, s): return ST[n] + s - (A0[n] - BASE[n]) / FPS      # film time of a scene time
c = {k: [float(x) for x in str(v).split(',')] for k, v in CUE.items()}
_of = dict(gape=('open', 'R1OPEN'), chomp=('open', 'R1IN'), crunch=('bite', 'CRUNCH'), key=('key', 'R4KEY'), go=('alarm', 'R3GO'), zap=('nerve', 'R6HOT'), arr=('race', 'R7ARR'), burn=('race', 'R7FIRE'), tears=('sweat', 'R10TEARS'), snot=('sweat', 'R10SNOT'), slam=('milk', 'R11MILK'), wash=('wave', 'R12HIT'), thun=('thund', 'R13THUN'), hic1=('next', 'R16H1'), hic=('sub', 'R16HIC'))
HIT = {k: at(n, c[q][0]) for k, (n, q) in _of.items() if n in ST and q in c}; HIT['land'] = at('splat', .16); HIT['fire'] = ST['fire']; HIT['hots'] = [at('nerve', x) for x in c['R6HOTS']]; HIT['end'] = DUR
HUSH = ST['fire'] - float(CUE.get('HUSH', .30))                             # everything goes quiet just before the fire
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}  +{LEN[n]:.2f}')
    print({k: (round(v, 2) if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in HIT.items()})
