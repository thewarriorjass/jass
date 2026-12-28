"""Word-by-word captions: the spoken word turns yellow. words.json + capspec8.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec8.json')); SPEC={c['id']:c.get('cap') or SPEC[c['take'].split('_')[0]] for c in json.load(open('choice.json'))}; WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]; HIDE=('GRANDMA.','ACID.','NOTHING.','AAAAAAAH!','AAAAAAAAAH!','AAH!','AAAAH!','MY TOOTH!','BOOP!','DRILLED.','FILLED.','SEALED.','DRILLED!','FILLED!','SEALED!','RUN!','RUN! RUN!','PARTY!','AAAH!')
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
def f(k,*ws,dflt=None,n=0):
    X=[x[1] for x in WD.get(k,[]) if any(x[0].lower().strip('.,!?:-').startswith(w) for w in ws)]; return X[n] if len(X)>n else dflt
T0=tl.ST; H=tl.HIT
ev=dict(germ=f('a','germ',dflt=T0['open']+.7),cong=f('a','congr','today',dflt=T0['open']+1.4),house=f('a','house',dflt=H['sold']+.6),big=f('b','big',dflt=T0['big']+.2),white=f('b','white',dflt=T0['big']+1.),gma=f('b','grandma',dflt=T0['grin']+.3),acid=f('D','acid',dflt=H['plop']+.5),excuse=f('t','excuse','oh','oops',dflt=H['plop']+1.2),nothing=f('e','nothing','feel',dflt=T0['feel']+1.4),
 dig=f('f','dig',dflt=T0['dig']+.2),bed=f('f','bed',dflt=H['bed']+.1),pool=f('f','swim','pool',dflt=H['pool']+.1),disco=f('f','disco',dflt=H['disco']+.1),party=f('g','party','woo',dflt=H['wide']+.15),deep=f('h','deep',dflt=H['down']+.3),nerve=f('h','nerve',dflt=H['see']),boopw=f('z','boop',dflt=H['boop']-.33),uh=f('k','uh',dflt=T0['lord']+.15),lord=f('k','landlord',dflt=H['rise']+.15),open=f('l','open',dflt=H['say']),
 drill=f('m','drill',dflt=T0['drill']+.2),four=f('m','four','400',dflt=T0['drill']+.8),run=f('m','run',dflt=T0['drill']+2.6),d1=f('n','drill',dflt=H['b1']),d2=f('n','fill',dflt=H['b2']),d3=f('n','seal',dflt=H['b3']),n2=f('p','two','2',dflt=T0['city']+1.),pick=f('p','pick',dflt=T0['evict']+5.),tb=f('q','toothbrush','tooth',dflt=T0['brush']+.6),snore=f('x','snore','snor',dflt=T0['snore']+1.4),sub=f('y','subs',dflt=T0['snore']+2.2))
ev={k:round(v-.02,3) for k,v in ev.items() if v is not None}; json.dump(ev,open('events.json','w')); print(ev)
