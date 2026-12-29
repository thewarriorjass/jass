"""Which take for each line, how fast, which pauses. python mkchoice10.py rel -> all lines at time 0 (to measure them); otherwise uses the times plan10.py worked out (when.json)"""
import json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
Q=dict(a='a1_2',b='b2_0',c='c1_2',d='d1_0',e='e2_0',f='f1_1',g='g2_3',h='h1_2',t='t3_0',j='j1_2',k='k1_0',l='l2_0',m='m1_2',n='n2_0',r='r1_0',s='s1_0',u='t3_0',v='t3_2',x='t3_2')
C=[('v',dict(a=.82,b=1.07,db=2,cap=[['HIC!']])),('x',dict(a=1.40,b=1.66,db=3,cap=[['HIC!']])),('a',dict(speed=1.12,gaps=[.05,.18])),('b',dict(speed=1.16,gaps=[.14])),('c',dict(speed=1.23,gap=.18)),('d',dict(speed=1.14,gaps=[.15,.13])),('e',dict(speed=1.12,gaps=[.14])),('f',dict(speed=1.16,gaps=[.07,.18,.06,.06])),('g',dict(speed=1.17,gaps=[.10,.22,.10])),('h',dict(speed=1.03,gaps=[.12,.24,.22,.16])),
('t',dict(a=1.22,b=1.54,db=2,cap=[["HIC!"]])),('j',dict(speed=1.10,gaps=[.28])),('k',dict(speed=1.20,gaps=[.18,.18])),('l',dict(speed=1.14,gaps=[.14,.12])),('m',dict(speed=1.13,gaps=[.06,.18])),('n',dict(speed=1.22,gaps=[.13,.13,.08,.06])),('r',dict(speed=1.18,gaps=[.14,.14])),('s',dict(speed=1.10,gaps=[.10])),('u',dict(a=1.60,b=1.97,db=1,cap=[["HIC!"]]))]
if not os.path.exists(HERE+'/shots10.json'):      # first run: an empty timeline, so that the lines can be measured
    json.dump(dict(shots=[[n,'h1',0,1] for n in ('zap','boom','why','cake','free','sub','man','hold','gate')],cue={k:'1' for k in ('H3Z0','C1','C2','H7B0','H5B0','H16B0','H13PER','H13T1','H1H0','H14HIC','H11HOP')}),open(HERE+'/shots10.json','w'))
REL=len(sys.argv)>1; P=HERE+'/when.json'; T={} if REL else json.load(open(P))
SC=json.load(open(HERE+'/scores2.json')); J=[dict(id=i,take=Q[i],t=T.get(i,0.),**k) for i,k in C]; json.dump(J,open(HERE+'/choice.json','w'),indent=0); print(len(J),'lines; not scored',[Q[i] for i,_ in C if Q[i] not in SC])
