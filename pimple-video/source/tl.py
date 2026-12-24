"""Timeline shared by picture and sound. Times in seconds, frames at 30 fps."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
# (name, folder, first source frame, number of frames)
SHOTS = [('open', 'p1', 0, 88), ('rew', 'REW', 0, 20), ('ride', 'p3', 6, 50), ('jam', 'p4', 14, 62), ('germs', 'p5b', 4, 72), ('alarm', 'p6', 0, 36), ('breach', 'p7', 0, 56), ('pus', 'p8d', 0, 46),
         ('swell', 'p8b', 0, 38), ('finger', 'p9', 0, 56), ('squeeze', 'p10', 0, 44), ('hold', 'p10', 44, 10), ('pop', 'p11', 0, 26), ('free', 'p12b', 0, 94), ('below', 'p13', 0, 78), ('scar', 'p14', 0, 48), ('patch', 'p15b', 0, 104), ('next', 'p16', 0, 106)]
if os.path.exists(f'{HERE}/shots.json'): SHOTS = [tuple(x) for x in json.load(open(f'{HERE}/shots.json'))]
ST = {}; f = 0
for n, d, a, k in SHOTS: ST[n] = f / FPS; f += k
NF = f; DUR = NF / FPS; A0 = {n: a for n, d, a, k in SHOTS}


def shot(i):
    f = 0
    for n, d, a, k in SHOTS:
        if i < f + k: return n, d, a + i - f, i - f, k
        f += k
    n, d, a, k = SHOTS[0]; return n, d, a, 0, k


def at(n, sf): return ST[n] + (sf - A0[n]) / FPS      # time of a source frame


HIT = dict(slam=at('jam', 22), wave=at('alarm', 3), crash=at('breach', 20), pop=ST['pop'], burst=ST['free'], rip=at('below', 39), slap=at('patch', 24), land=at('next', 12.6), end=DUR)
TK = [at('germs', t * 30) for t in (.55, .80, 1.02, 1.22, 1.40, 1.56, 1.70, 1.83)]; POUNCE = at('germs', 62)
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}')
