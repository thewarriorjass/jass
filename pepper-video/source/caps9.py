"""Word-by-word captions: the spoken word turns yellow. words.json + capspec9.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec9.json')); SPEC={c['id']:c.get('cap') or SPEC[c['take'].split('_')[0]] for c in json.load(open('choice.json'))}; WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]; HIDE=("THE HOTTEST","HOTTEST PEPPER","PEPPER","ON EARTH...","ON EARTH!","CRUNCH!","SPLAT!","CLICK!","HOT!","THREE...","TWO...","ONE...","FIRE!","AAAAH!","AAAAAAH!","SWEAT!","TEARS!","SNOT!","SWEAT.","TEARS.","SNOT.","MILK!","NOT WATER!","BYE BYE!","A HICCUP!","HIC!","DON'T.","JUST DON'T.","IT'S A TRICK.","AT ONCE!")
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
ev=dict(hot1=f('a','hottest',dflt=.9),hot2=f('a','pepper',dflt=1.3),andh=f('b','and'),earth=f('a','on'),here=f('a','here','somebody',dflt=2.4),alm=f('d','alarm',dflt=T0['splat']+2.4),n3=f('i','three','3',dflt=T0['head']+.02),n2=f('i','two','2',dflt=T0['head']+.6),n1=f('i','one','1',dflt=T0['head']+1.2),aah=f('j','a','oh','ugh',dflt=T0['fire']+1.2),
 noth=f('k','nothing',dflt=T0['calm']+.8),trick=f('k','trick',dflt=T0['calm']+2.2),sweat=f('l','sweat',dflt=T0['sweat']+1.1),tears=f('l','tear',dflt=H['tears']),snot=f('l','snot',dflt=H['snot']),water=f('m','water',dflt=T0['milk']+1.),bye=f('N','bye',dflt=T0['wave']+.4),man=f('o','man',dflt=T0['champ']+.1),hicw=f('r','hic',dflt=T0['next']+1.3),sub=f('s','subs',dflt=T0['next']+2.2))
ev={k:round(v-.02,3) for k,v in ev.items() if v is not None}; json.dump(ev,open('events.json','w')); print(ev)
