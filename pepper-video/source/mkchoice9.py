"""Which take for each line, how fast, which pauses. python mkchoice9.py rel -> all lines at time 0 (to measure them); otherwise uses the times plan9.py worked out (when.json)"""
import json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
Q=dict(a='a4_2',b='b1_0',c='c3_1',d='d3_2',e='e1_0',f='f2_0',g='g2_1',h='h3_1',i='i1_0',j='j2_1',k='k1_0',l='l3_0',m='m1_0',n='n2_1',N='n2_1',o='o3_0',r='r2_1',s='s1_0',t='t1_0')
C=[('a',dict(speed=1.14,gaps=[.16,.16])),('b',dict(speed=1.05,gaps=[.16])),('c',dict(speed=1.05,gaps=[.16,.16])),('d',dict(speed=1.15,gaps=[.18,.12])),('e',dict(speed=1.05,gaps=[.18])),('f',dict(speed=1.05,gaps=[.18,.13,.13])),('g',dict(speed=1.08)),('h',dict(speed=1.12,gaps=[.18])),('i',dict(speed=1.0,gaps=[.26,.30])),
('j',dict(a=.50,db=1.5,gaps=[.12,.12,.12],cap=[["FIRE!"],["FIRE!"],["FIRE!"],["AAAAAAH!"]])),('k',dict(speed=1.07,gaps=[.32,.20])),('l',dict(speed=1.12,gaps=[.14,.08,.12])),('m',dict(speed=1.07,gaps=[.12,.14])),('n',dict(b=.72,cap=[["UH OH!"]])),('N',dict(a=2.20,cap=[["BYE BYE!"]])),('o',dict(speed=1.13,gaps=[.14,.12])),('r',dict(speed=1.04,gaps=[.14,.12])),('s',dict(speed=1.10,gaps=[.14])),('t',dict(b=.42,db=1))]
REL=len(sys.argv)>1; P=HERE+'/when.json'; T={} if REL else json.load(open(P))
SC=json.load(open(HERE+'/scores2.json')); J=[dict(id=i,take=Q[i],t=T.get(i,0.),**k) for i,k in C]; json.dump(J,open(HERE+'/choice.json','w'),indent=0); print(len(J),'lines; not scored',[Q[i] for i,_ in C if Q[i] not in SC])
