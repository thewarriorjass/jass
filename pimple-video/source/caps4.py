"""Word-by-word captions: the spoken word turns yellow. words.json + capspec4.json -> caps.json; also picture cues -> events.json"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE); import tl
SPEC=json.load(open('capspec4.json')); WD=dict((k,v) for k,v in json.load(open('words.json'))); VO={o['id']:o for o in json.load(open('vo.json'))}
caps=[]; starts=[]
for k in [o['id'] for o in sorted(VO.values(),key=lambda o:o['t']) if o['id'] in SPEC]:
    g=SPEC[k]; n=sum(len(l.split()) for G in g for l in G); w=WD[k]; o=VO[k]; T=[x[1] for x in w] if len(w)==n else [o['t']+o['d']*.94*i/n for i in range(n)]
    if len(w)!=n: print('spread evenly:',k,n,len(w),[x[0] for x in w])
    i=0
    for G in g:
        m=sum(len(l.split()) for l in G); starts.append((k,i,T[i],T[i:i+m],G)); i+=m
for q,(k,i,t0,T,G) in enumerate(starts):
    if G[0] in ('SLAM!','FOREVER.','HANDS OFF!'): continue      # the giant word shows these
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
ev=dict(pct0=round(f('l','85','eighty',dflt=tl.ST['free']+1.5)-tl.ST['free']-.03,3),deeper=f('m','deeper',dflt=tl.HIT['rip']+.5)-.05,forever=f('n','forever',dflt=tl.ST['scar']+.8)-.05,sub=f('r','subs',dflt=tl.ST['next']+2)-.04); json.dump(ev,open('events.json','w')); print(ev)
