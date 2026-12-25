"""Timeline shared by picture and sound. Times in seconds, frames at 30 fps. `python tl.py env` prints the cue times the scenes read."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
# (name, folder, first source frame, number of frames)
SHOTS = [('open', 'p1', 0, 88), ('hunt', 'p2', 0, 52), ('six', 'p3', 4, 60), ('saw', 'p4', 0, 40), ('bend', 'p5', 4, 50), ('found', 'p6', 0, 30), ('spit', 'p7', 0, 58), ('suck', 'p8', 0, 44), ('belly', 'p9', 0, 54), ('swell', 'p10', 0, 62),
         ('pee', 'p11', 0, 42), ('shadow', 'p12', 0, 50), ('splat', 'p13', 0, 26), ('free', 'p14', 0, 46), ('eggs', 'pe', 0, 84), ('itch', 'p15', 0, 50), ('attack', 'p15', 56, 60), ('bump', 'p16', 0, 26), ('scratch', 'p16', 50, 66), ('ice', 'p17', 0, 48), ('next', 'p18', 0, 100)]
CUE = dict(STAB='1.62', T3='.52,.64,.76,.88,1.00,1.12', T7Q='.55', T7='2.06', T10='.30,.86,1.42', T11='.40', TE='.25,2.1', T15='3.00', T16='.10', T16S='2.55', T17='.42', T18='.25')
if os.path.exists(f'{HERE}/shots.json'): _j = json.load(open(f'{HERE}/shots.json')); SHOTS = [tuple(x) for x in _j['shots']]; CUE.update(_j['cue'])
ST = {}; f = 0
for n, d, a, k in SHOTS: ST[n] = f / FPS; f += k
NF = f; DUR = NF / FPS; A0 = {n: a for n, d, a, k in SHOTS}; LEN = {n: k / FPS for n, d, a, k in SHOTS}


def shot(i):
    f = 0
    for n, d, a, k in SHOTS:
        if i < f + k: return n, d, a + i - f, i - f, k
        f += k
    n, d, a, k = SHOTS[0]; return n, d, a, 0, k


def at(n, s): return ST[n] + s - A0[n] / FPS      # film time of a scene time (seconds)
c = {k: [float(x) for x in v.split(',')] for k, v in CUE.items()}


SIX = [at('six', x) for x in c['T3']]; X3 = [at('swell', x) for x in c['T10']]; EG = [at('eggs', x) for x in c['TE']]
HIT = dict(perch=at('open', .34), stab=at('open', c['STAB'][0]), land=at('hunt', 1.30), cut=at('saw', .10), burst=at('found', .36), squirt=at('spit', c['T7Q'][0]), yank=at('spit', c['T7'][0]), drop=at('belly', .62), pee=at('pee', c['T11'][0]), splat=at('splat', .15), pop=at('attack', c['T15'][0]), bump=at('bump', c['T16'][0]), scr=at('scratch', c['T16S'][0]), ice=at('ice', c['T17'][0]), frz=at('next', c['T18'][0]), end=DUR)
HUSH = ST['splat'] - .42                      # everything goes quiet before the hand lands
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}')
