"""Timeline of episode 7, shared by picture and sound. Seconds, 30 fps. `python tl.py env` prints the cue times the scenes read.
Every shot: (name, folder, first source frame, number of frames). A cue is a time inside its section of the scene; BASE = the source frame where that section starts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
BASE = dict(open=0, lift=0, beans=0, bugs=0, evil=0, ride=0, full=200, clench=300, blood=0, breath=310, hold=400, pip=530, burst=540, boom=660, after=760, flap=0, who=880, fact=1020, next=0)
SHOTS = [('open', 'g1', 0, 90), ('lift', 'g2', 2, 116), ('beans', 'g3', 0, 84), ('bugs', 'g4', 0, 130), ('evil', 'g5', 0, 136), ('ride', 'g6', 0, 288), ('full', 'g2', 202, 84), ('clench', 'g6', 301, 66), ('blood', 'g7', 0, 90), ('breath', 'g2', 312, 70), ('hold', 'g2', 402, 100), ('pip', 'g2', 532, 90), ('burst', 'g6', 541, 18), ('boom', 'g2', 663, 80),
         ('after', 'g2', 762, 90), ('flap', 'g8', 0, 90), ('who', 'g2', 882, 112), ('fact', 'g2', 1022, 150), ('next', 'g9', 0, 170)]
CUE = dict(TINY='1.55', OPN='.35', PUSH='1.5,1.95,2.4,2.85,3.4', BLAND='.45', AVAL='1.75', BURP='2.0', EVIL='2.3', GO='1.30', CHK='4.60', OK='8.60', CLN='1.9', SLAM='1.55', PUF='.7', HCUT='.85,1.7,2.55', PIP='.55', BST='.25', BLAST='.20', FALL='1.1', LOOK='.9', OOPS='2.3', FHZ='3.6',TOOTS='.4,.8,1.2,1.6,3.2', DSHUT='3.7', DIVE='4.6')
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


def at(n, s): return ST[n] + s - (A0[n] - BASE[n]) / FPS      # film time of a scene time
c = {k: [float(x) for x in v.split(',')] for k, v in CUE.items()}
_of = dict(tiny=('open', 'TINY'), opn=('lift', 'OPN'), bland=('beans', 'BLAND'), aval=('beans', 'AVAL'), burp=('bugs', 'BURP'), evil=('evil', 'EVIL'), go=('ride', 'GO'), chk=('ride', 'CHK'), ok=('ride', 'OK'), cln=('full', 'CLN'), slam=('clench', 'SLAM'), puf=('breath', 'PUF'), pip=('pip', 'PIP'), bst=('burst', 'BST'), blast=('boom', 'BLAST'), fall=('after', 'FALL'), look=('who', 'LOOK'), oops=('who', 'OOPS'), dshut=('fact', 'DSHUT'), dive=('next', 'DIVE'))
HIT = {k: at(n, c[q][0]) for k, (n, q) in _of.items()}; HIT['land'] = at('open', .22); HIT['end'] = DUR
PUSH = [at('lift', x) for x in c['PUSH']]; HCUT = [at('hold', x) for x in c['HCUT']]; TOOTS = [at('fact', x) for x in c['TOOTS']]
HUSH = ST['pip']                                  # everything goes quiet: did it stay in?
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    if len(sys.argv) > 1: print('export ' + ' '.join(f"{k}='{v}'" for k, v in CUE.items())); sys.exit()
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:8s} {ST[n]:6.2f}  +{LEN[n]:.2f}')
    print({k: round(v, 2) for k, v in HIT.items()})
