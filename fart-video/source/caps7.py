"""Word-by-word captions: the spoken word turns yellow. words.json + capspec7.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec7.json')); SPEC={c['id']:SPEC[c['take'].split('_')[0]] for c in json.load(open('choice.json'))}; WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]; HIDE=('SORRY.','WITH BEANS.','EVIL.','CLENCH!','HOLD IT...','HOLD IT...!','MUCH LONGER!','GRANDMA?!','OOPSIE!','OOPS!','EWW!','HALT!')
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
        if b>a: caps.append([round(a,3),round(b,3),L,round(T[0],3)])
json.dump(caps,open('caps.json','w'),indent=0); print(len(caps),'caption steps')
for c in caps: print(c[0],c[1],' / '.join(c[2]))
def f(k,*ws,dflt=None):
    for x in WD.get(k,[]):
        if any(x[0].lower().strip('.,!?:').startswith(w) for w in ws): return x[1]
    return dflt
T0=tl.ST; o={x['id'][0]:x['id'] for x in VO.values()}; g=lambda c: o.get(c,c+'1')
nt=lambda c,n_,*ws: ([x[1] for x in WD.get(g(c),[]) if any(x[0].lower().strip('.,!?:').startswith(w) for w in ws)]+[None]*9)[n_]
ev=dict(fart=f(g('a'),'fart',dflt=.8),sorry=f(g('a'),'sorry',dflt=T0['open']+2.3),beans=f(g('c'),'beans',dflt=tl.HIT['bland']),n99=f(g('e'),'ninety','99',dflt=T0['evil']+.4),n1=f(g('f'),'one','1',dflt=tl.HIT['evil']-.7),halt=f(o.get('g',g('i')),'halt','stop','hold',dflt=tl.HIT['chk']),sneak=f(g('l'),'sneaks','leaks','sneak','leak',dflt=T0['blood']+.6),
 eww=f(g('l'),'ew','e',dflt=tl.HIT['puf']+.5),who=f(g('r'),'who',dflt=T0['who']+.4),gma=f(g('s'),'grandma',dflt=T0['who']+3.),n25=f(g('t'),'twenty','25','five',dflt=tl.TOOTS[3]),thirty=f(g('w'),'thirty','30','number',dflt=tl.TOOTS[4]+1.),cav=f(g('x'),'cavity',dflt=T0['next']+1.4),sub=f(g('y'),'subs',dflt=T0['next']+2.4),clonk=round(tl.HIT['fall']+.95,3))
ev={k:round(v-.02,3) for k,v in ev.items() if v is not None}; json.dump(ev,open('events.json','w')); print(ev)
