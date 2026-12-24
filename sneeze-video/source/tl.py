"""Timeline shared by picture and sound. Times in seconds, frames at 30 fps."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
# (name, folder, first source frame, number of frames)
SHOTS = [('dive', 's1', 0, 88), ('hairs', 's2', 0, 63), ('snot', 's3', 2, 46), ('nerve', 's4', 0, 86), ('brain', 's4b', 2, 40), ('lungs', 's5', 2, 36), ('cords', 's6', 0, 45),
         ('press', 's7c', 1, 56), ('aah1', 's7b2', 0, 23), ('aah2', 's7b2', 31, 23), ('aah3', 's7b2', 63, 35), ('hold', 's7b2', 99, 11), ('choo', 's9', 0, 29), ('cloud', 's10g', 1, 99),
         ('pinch', 's11', 0, 62), ('tear', 's11b', 0, 90), ('pimple', 's12', 0, 126)]
ST = {}; f = 0
for n, d, a, k in SHOTS: ST[n] = f / FPS; f += k
NF = f; DUR = NF / FPS


def shot(i):
    f = 0
    for n, d, a, k in SHOTS:
        if i < f + k: return n, d, a + i - f, i - f, k
        f += k
    n, d, a, k = SHOTS[0]; return n, d, a, 0, k


HIT = dict(snot=ST['snot'] + 7 / 30, spark=ST['nerve'] + 27 / 30, brain=ST['brain'] + 3 / 30, slam=ST['cords'] + 17 / 30, choo=ST['choo'], burst=ST['cloud'], rip=ST['tear'] + 1.25, end=DUR)
# voice: id -> (take file, start time, playback speed); filled by pickvo.py
VO = json.load(open(f'{HERE}/vo.json')) if os.path.exists(f'{HERE}/vo.json') else {}
if __name__ == '__main__':
    print(NF, 'frames', round(DUR, 2), 's')
    for n, *_ in SHOTS: print(f'{n:7s} {ST[n]:6.2f}')
