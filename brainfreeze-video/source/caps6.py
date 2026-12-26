"""Word-by-word captions: the spoken word turns yellow. words.json + capspec6.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec6.json')); SPEC={c['id']:SPEC[c['take'].split('_')[0]] for c in json.load(open('choice.json'))}; WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]; HIDE=('THREE...','TWO...','ONE...','SMACK!','SLURP!','BRRR!','BRAIN FREEZE!','PAIN!','FAST','SIP IT!','AAAH!','AAAAAAH!')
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
pn=[round(x[1]-.02,3) for x in WD.get(g('h'),[]) if x[0].lower().startswith('pain')]
kw=[round(x[1]-.02,3) for x in WD.get(g('k'),[])]+[None]*3
ev=dict(**{n_:v for n_,v in zip(('n3','n2','n1'),kw) if v},hook=f(g('a'),'brain',dflt=1.95)-.02,hook2=f(g('a'),'free','frz',dflt=2.22)-.02,uh=f(g('b'),'uh',dflt=2.92),pain=pn,brrr=f(g('f'),'br',dflt=T0['shut']+.05)-.02,sub=f(g('s'),'subs',dflt=T0['next']+1.7)-.04,brain=f(g('l'),'brain',dflt=tl.HIT['frz'])-.02,freeze=f(g('l'),'free','frz',dflt=tl.HIT['frz']+.3)-.02,twice=f(g('p'),'twice',dflt=tl.HIT['gulp']+.5)-.03,sip=f(g('q'),'sip',dflt=T0['sip']+.6)-.02,fart=f(g('r'),'fart',dflt=T0['next']+1.)-.02); json.dump(ev,open('events.json','w')); print(ev)
