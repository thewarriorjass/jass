"""which source frames the edit needs and which are missing"""
import os,sys,comp4 as comp,tl
miss={}; seen=set(); o=comp.src
def rec(d,f):
    seen.add((d,int(f)))
    return comp.np.zeros((comp.H,comp.W,3),comp.np.float32)+.2
comp.src=rec
for i in range(comp.NF):
    try: comp.frame(i,ui=False)
    except TypeError: comp.frame(i)
for d,f in sorted(seen):
    if not os.path.exists(f'{comp.HERE}/fin/{d}/{f:04d}.png'): miss.setdefault(d,[]).append(f)
print('needed',len(seen)); print('missing',{k:(len(v),v[:6],v[-1]) for k,v in miss.items()})
