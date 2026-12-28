s=open('snd5.py').read()
lib=s[:s.index("E_ = lambda n:")].replace('Inside a mosquito','Inside a fart').replace("from tl import ST, HIT, DUR, SHOTS, FPS, SIX, X3, EG, HUSH, LEN","from tl import ST, HIT, DUR, SHOTS, FPS, HUSH, LEN, A0, PUSH, HCUT, TOOTS, CUE")
m0=s.index("# ================= music: 150 bpm"); m1=s.index("# hook\nh = HIT['stab']"); mus=s[m0:m1]
fxp,mup=open('snd7_parts.py').read().split('#=====\n')
open('snd7.py','w').write(lib+fxp+mus+mup)
