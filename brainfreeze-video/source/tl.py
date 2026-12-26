"""Timeline shared by picture and sound. Times in seconds, frames at 30 fps. `python tl.py env` prints the cue times the scenes read."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
# (name, folder, first source frame, number of frames)
SHOTS = [('open', 'q1', 0, 144), ('suck', 'q2', 0, 54), ('mouth', 'q3', 0, 62), ('web', 'q4', 0, 84), ('shut', 'q5', 0, 36), ('blow', 'q5', 62, 70), ('nerve', 'q6', 0, 74), ('race', 'q7', 0, 42), ('brain', 'q7', 42, 58), ('head', 'q8', 4, 46), ('wait', 'q8', 76, 38), ('freeze', 'q8', 140, 62),
         ('fine', 'q9', 0, 84), ('tongue', 'q10', 4, 54), ('melt', 'q10', 80, 54), ('cups', 'q11', 0, 74), ('sip', 'q12', 0, 46), ('next', 'q13', 0, 104)]
CUE = dict(RACK='1.75', STAB='4.20', GO='.30', SM='.80', COLD='2.0', SHUT='.55', BLOW='3.30', ZAP='.95', ARR='1.35', WRONG='2.55', BZ='.10', CRACK='.42', UP='1.20', DROP='3.70', GULP='1.05', POP='3.20')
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
HIT = dict(land=at('open', .27), rack=at('open', c['RACK'][0]), stab=at('open', c['STAB'][0]), go=at('suck', c['GO'][0]), smack=at('mouth', c['SM'][0]), cold=at('web', c['COLD'][0]), slam=at('shut', c['SHUT'][0]), blow=at('blow', c['BLOW'][0]), zap=at('nerve', c['ZAP'][0]), arr=at('race', c['ARR'][0]), wrong=at('brain', c['WRONG'][0]), frz=at('freeze', 140 / FPS + c['BZ'][0]), crack=at('fine', c['CRACK'][0]), bonk=at('fine', c['BONK'][0]), up=at('tongue', c['UP'][0]), drop=at('melt', c['DROP'][0]), gulp=at('cups', c['GULP'][0]), pop=at('next', c['POP'][0]), end=DUR)
HUSH = HIT['frz'] - .40                       # everything goes quiet before the brain freeze
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}')
    print({k: round(v, 2) for k, v in HIT.items()})
