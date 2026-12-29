"""Which take for each line, how fast, which pauses. python mkchoice10.py rel -> all lines at time 0 (to measure them); otherwise uses the times plan10.py worked out (when.json)"""
import json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
Q=dict(a='a1_1',b='b2_0',c='c1_1',d='d1_0',e='e2_0',f='f1_1',g='g2_0',h='h1_0',t='t3_0',j='j1_0',k='k1_0',l='l2_0',m='m1_0',n='n2_0',r='r1_0',s='s1_0',u='t3_0')
C=[('a',dict(speed=1.12,gaps=[.14,.08,.06])),('b',dict(speed=1.16,gaps=[.14])),('c',dict(speed=1.23,gaps=[.12,.08])),('d',dict(speed=1.14,gaps=[.15,.13])),('e',dict(speed=1.12,gaps=[.14])),('f',dict(speed=1.16,gaps=[.07,.18,.06,.06])),('g',dict(speed=1.17,gaps=[.07,.15,.16,.12])),('h',dict(speed=1.03,gaps=[.12,.26,.20])),
('t',dict(a=1.22,b=1.54,db=2,cap=[["HIC!"]])),('j',dict(speed=1.06,gaps=[.30])),('k',dict(speed=1.20,gaps=[.18,.18])),('l',dict(speed=1.14,gaps=[.14,.12])),('m',dict(speed=1.13,gaps=[.16])),('n',dict(speed=1.22,gaps=[.13,.13,.08,.06])),('r',dict(speed=1.18,gaps=[.14,.14])),('s',dict(speed=1.10,gaps=[.10])),('u',dict(a=1.60,b=1.97,db=1,cap=[["HIC!"]]))]
if not os.path.exists(HERE+'/shots10.json'):      # first run: an empty timeline, so that the lines can be measured
    json.dump(dict(shots=[[n,'h1',0,1] for n in ('zap','boom','why','cake','free','sub','man','hold','gate')],cue={k:'1' for k in ('H3Z0','C1','C2','H7B0','H5B0','H16B0','H13PER','H13T1')}),open(HERE+'/shots10.json','w'))
REL=len(sys.argv)>1; P=HERE+'/when.json'; T={} if REL else json.load(open(P))
SC=json.load(open(HERE+'/scores2.json')); J=[dict(id=i,take=Q[i],t=T.get(i,0.),**k) for i,k in C]; json.dump(J,open(HERE+'/choice.json','w'),indent=0); print(len(J),'lines; not scored',[Q[i] for i,_ in C if Q[i] not in SC])
