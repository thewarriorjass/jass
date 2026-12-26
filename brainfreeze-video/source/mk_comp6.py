"""builds comp6.py from the shared parts of comp5.py plus the shots of this episode"""
s=open('comp5.py').read()
head=s[:s.index("# ------------------------------------------------------------------ overlays")]
head=head.replace("from tl import SHOTS, ST, HIT, SIX, X3, EG, HUSH, LEN, shot, NF, FPS, DUR, VO, A0","from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0").replace("from tank import tank","from tank6 import tank").replace("track5.json","track6.json")
a=s.index("@lru_cache(32)\ndef T_("); b=s.index("# ------------------------------------------------------------------ the shots"); mid=s[a:b]
c=s.index("@lru_cache(2)\ndef frost_map"); d=s.index("def frame(i, ui=True):"); fro=s[c:d]
e=s.index("def you(img, x, y, R"); f=s.index("def overlay(img, i, t, n, k, K, q):"); lab=s[e:f]
g=s.index("if __name__ == '__main__':"); main=s[g:]
new=open('comp6_shots.py').read(); lv,fr,ov=new.split('#=====\n')
open('comp6.py','w').write(head+lv+mid+"# ------------------------------------------------------------------ the shots\nEV = json.load(open(f'{HERE}/events.json')) if os.path.exists(f'{HERE}/events.json') else {}\n"+fro+fr+lab+ov+main)
