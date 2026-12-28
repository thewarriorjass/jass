"""Timeline of episode 8, shared by picture and sound. Seconds, 30 fps. `python tl.py env` prints the cue times the scenes read.
Every shot: (name, folder, first source frame, number of frames). A cue is a time inside its section of the scene; BASE = the source frame where that section starts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
BASE = dict(open=0, big=200, grin=0, candy=100, eat=0, poop=200, melt=0, feel=200, dig=300, house=0, nerve=0, boop=200, scream=300, lord=0, drill=0, d1=200, d2=300, d3=400, evict=0, city=0, brush=0, gold=400, snore=500, loop=0)
SHOTS = [('open', 'c1', 14, 100), ('big', 'c1', 200, 58), ('grin', 'c2', 0, 48), ('candy', 'c2', 100, 48), ('eat', 'c3', 0, 50), ('poop', 'c3', 200, 105), ('melt', 'c4', 0, 72), ('feel', 'c2', 200, 72), ('dig', 'c5', 300, 34), ('house', 'c5', 0, 165), ('nerve', 'c6', 0, 58), ('boop', 'c6', 200, 105), ('scream', 'c2', 300, 48), ('lord', 'c7', 0, 118), ('drill', 'c8', 0, 96),
         ('d1', 'c8', 200, 26), ('d2', 'c8', 300, 26), ('d3', 'c8', 400, 34), ('evict', 'c9', 0, 66), ('city', 'c10', 0, 120), ('brush', 'c11', 0, 72), ('gold', 'c2', 400, 54), ('snore', 'c2', 500, 122), ('loop', 'c1', 0, 14)]
CUE = dict(SOLD='1.35', SLIDE='1.0', BITE='.95', EAT='.55', PLOP='1.5', LOW='2.0', OPEN='.55', BED='0', POOL='.8', DISCO='1.6', WIDE='2.9', DOWN='4.0', SEE='.9', BOOP='2.2', SCR='.10', RISE='1.0', SAY='1.9', TOUCH='.45', B1='.12', B2='.12', B3='.12', HITB='1.6', TING='.9', DIVE2='2.6')
if os.path.exists(f'{HERE}/shots8.json'): _j = json.load(open(f'{HERE}/shots8.json')); SHOTS = [tuple(x) for x in _j['shots']]; CUE.update(_j['cue'])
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
c = {k: [float(x) for x in v.split(',')] for k, v in CUE.items()}
_of = dict(slide=('big', 'SLIDE'), bite=('candy', 'BITE'), eat=('eat', 'EAT'), plop=('poop', 'PLOP'), low=('poop', 'LOW'), melt=('melt', 'OPEN'), bed=('house', 'BED'), pool=('house', 'POOL'), disco=('house', 'DISCO'), wide=('house', 'WIDE'), down=('house', 'DOWN'), see=('nerve', 'SEE'), boop=('boop', 'BOOP'), scr=('scream', 'SCR'), rise=('lord', 'RISE'), say=('lord', 'SAY'), touch=('drill', 'TOUCH'), b1=('d1', 'B1'), b2=('d2', 'B2'), b3=('d3', 'B3'), wave=('brush', 'HITB'), ting=('gold', 'TING'), dive=('snore', 'DIVE2'))
HIT = {k: at(n, c[q][0]) for k, (n, q) in _of.items()}; HIT['sold'] = at('open', c['SOLD'][0] + .47); HIT['boopz'] = HIT['boop'] - .38; HIT['splash'] = HIT['pool'] + .80; HIT['end'] = DUR
HUSH = ST['boop'] + .02                             # everything goes quiet: nobody touch the nerve
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}  +{LEN[n]:.2f}')
    print({k: round(v, 2) for k, v in HIT.items()})
