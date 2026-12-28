"""builds comp8.py from the shared parts of comp6.py plus the shots of this episode (comp8_shots.py)"""
s=open('comp6.py').read()
head=s[:s.index("# ------------------------------------------------------------------ overlays")]
head=head.replace("from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0","from tl import SHOTS, ST, HIT, HUSH, LEN, shot, NF, FPS, DUR, VO, A0, CUE, BASE\nimport smoke\nfrom smoke import cloud, blob").replace("from tank6 import tank","from tank8 import tank").replace("track6.json","track8.json")
a=s.index("@lru_cache(32)\ndef T_("); b=s.index("# ------------------------------------------------------------------ the shots"); mid=s[a:b]
e=s.index("def you(img, x, y, R"); f=s.index("def overlay(img, i, t, n, k, K, q):"); lab=s[e:f].replace('side=-1, dy=1, size=120):','side=-1, dy=1, size=120, by_=None):',1).replace('np.clip(y + dy * (R + 170), 300, 1700); bo','(np.clip(y + dy * (R + 170), 300, 1700) if by_ is None else by_); bo',1); main=s[s.index("if __name__ == '__main__':"):]
lv,fr,ov=open('comp8_shots.py').read().split('#=====\n')
open('comp8.py','w').write(head+lv+mid+"# ------------------------------------------------------------------ the shots\nEV = json.load(open(f'{HERE}/events.json')) if os.path.exists(f'{HERE}/events.json') else {}\n"+fr+lab+ov+main)
s=open('comp8.py').read(); a=s.count('t > DUR - .12'); s=s.replace('if t < t0 or t > DUR - .12: return',"if t < t0 or t > T('loop') - .02: return"); open('comp8.py','w').write(s)
s=open('comp8.py').read(); s=s.replace("/fin/{d}/[0-9]*.png')) or sorted(","/fin/{d}/[0-9]*.png')) + sorted("); open('comp8.py','w').write(s)      # drafts fill the gaps while the final frames are still coming in
