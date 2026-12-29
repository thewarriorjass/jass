"""Word-by-word captions: the spoken word turns yellow. words.json + capspec10.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec10.json')); SPEC={c['id']:c.get('cap') or SPEC[c['take'].split('_')[0]] for c in json.load(open('choice.json'))}; WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]; HIDE=("A HICCUP!","TOO FAST!","ZAP!","IT YANKS DOWN!","SLAMS SHUT!","WHOA!","AND ANOTHER!","THREE...","TWO...","ONE...","HIC!","HICCUP!","OH!","NOBODY KNOWS","NO PROMISES!","BYE BYE!","A YAWN!","OH NO,")
for k in [o['id'] for o in sorted(VO.values(),key=lambda o:o['t']) if o['id'] in SPEC]:
    g=SPEC[k]; n=sum(len(l.split()) for G in g for l in G); w=WD[k]; o=VO[k]; T=[x[1] for x in w] if len(w)==n else [o['t']+o['d']*.94*i/n for i in range(n)]
    if len(w)!=n: print('spread evenly:',k,n,len(w),[x[0] for x in w])
    i=0
    for G in g:
        m=sum(len(l.split()) for l in G); starts.append((k,i,T[i],T[i:i+m],G)); i+=m
for q,(k,i,t0,T,G) in enumerate(starts):
    if G[0] in HIDE: continue      # the giant word shows these
    o=VO[k]; e=o['t']+o['d']+.25; nx=starts[q+1][2] if q+1<len(starts) else tl.DUR-.1; end=min(nx,e if nx>e else nx); T=list(T); T[0]=max(0,T[0]-.05)
    for j in range(len(T)):
        a=T[j]; b=T[j+1] if j+1<len(T) else end-.05*(nx<=e); L=[];c=0
        for l in G:
            r=[]
            for w in l.split(): r.append(f'*{w}*' if c==j else w); c+=1
            L.append(' '.join(r).replace('* *',' '))
        a=0. if a<.06 else a
        if b>a: caps.append([round(a,3),round(b,3),L,round(T[0],3)])
json.dump(caps,open('caps.json','w'),indent=0); print(len(caps),'caption steps')
for c in caps: print(c[0],c[1],' / '.join(c[2]))
def f(k,*ws,dflt=None,n=0):
    X=[x[1] for x in WD.get(k,[]) if any(x[0].lower().strip('.,!?:-').startswith(w) for w in ws)]; return X[n] if len(X)>n else dflt
T0=tl.ST; H=tl.HIT
ev=dict(hicw=f('a','hiccup'),fast=f('b','fast','giant'),way=f('b','way'),ball=f('c','balloon'),mus=f('c','muscle'),craz=f('d','crazy'),yank=f('d','yank'),whoa=f('e','whoa'),slam=f('f','slam'),thehic=f('g','hic'),an1=f('g','another'),an2=f('g','another',n=1),quick=f('h','quick',dflt=T0['hold']+.05),n3=f('h','three','3',dflt=T0['hold']+1.6),n2=f('h','two','2',dflt=T0['hold']+2.3),n1=f('h','one','1',dflt=T0['hold']+3.),
 nob=f('j','nobody'),ice=f('k','ice'),prom=f('k','no'),free=f('l','free'),bye=f('l','bye'),two=f('n','two','2'),air=f('a','air'),sixty=f('m','six','68',dflt=T0['man']+1.6),doc=f('n','doctor'),yawn=f('r','yawn'),sub=f('s','subs',dflt=T0['sub']+.05))
ev={k:round(v-.02,3) for k,v in ev.items() if v is not None}; json.dump(ev,open('events.json','w')); print(ev)
