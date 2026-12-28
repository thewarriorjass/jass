"""Pick takes for each line -> choice.json. t = moment (shot, hit or either + seconds); on = [spoken word, hit]; gaps = the pauses, by hand"""
import json, os, sys
Q=dict(a='a2_0',b='b1_0',c='c1_0',d='d2_2',e='e1_0',f='f1_0',h='h1_0',i='i2_0',j='j2_1',k='k1_0',l='l1_1',m='m1_0',n='n1_0',o='o1_0',p='p1_0',q='q4_1',r='r1_0',s='s1_1',v='v2_0',t='t1_0',w='w1_0',x='x1_0',y='y1_0',u='u2_0')
HERE=os.path.dirname(os.path.abspath(__file__))
C=[('a',dict(t='open+0.10',gaps=[.50])),('b',dict(t='lift+0.10')),('c',dict(on=['beans','bland'],off=-.03)),('d',dict(t='bugs+0.03',speed=1.08,gaps=[None,None,.14,.72,.05,.20])),('e',dict(t='evil+0.05')),('f',dict(on=['evil','evil'],off=-.03)),
('h',dict(t='ride+0.03',speed=1.08)),('i',dict(on=['stop','chk'],off=.02,speed=1.04,fx='guard')),('j',dict(t='ok-0.10',speed=1.12,gaps=[.12,.12])),('k',dict(on=['cl','cln'],off=-.03)),('l',dict(t='blood+0.03',speed=1.07)),('m',dict(t='breath+1.40')),('n',dict(t='hold+0.02')),('o',dict(t='pip+0.55',db=-3)),
('p',dict(t='after+2.32')),('u',dict(t='after+0.42',fx='lift',b=1.74,speed=1.03)),('q',dict(t='flap+0.03',speed=1.04)),('r',dict(t='who+0.05')),('v',dict(t='oops-0.05',fx='gran')),('s',dict(t='oops+1.12',db=-1)),('t',dict(t='fact+0.03',speed=1.09,gaps=[.22,.28])),('w',dict(t='fact+3.40')),('x',dict(t='next+0.03',speed=1.04)),('y',dict(t='next+2.25',speed=1.04))]
if __name__=='__main__':
    have=set(f[:-4] for f in os.listdir(HERE+'/takes')); SC=json.load(open(HERE+'/scores2.json')) if os.path.exists(HERE+'/scores2.json') else {}
    J=[dict(id=i,take=Q[i],**k) for i,k in C if Q[i] in have and Q[i] in SC]; json.dump(J,open(HERE+'/choice.json','w'),indent=0); print(len(J),'lines; missing',[i for i,_ in C if Q[i] not in SC])
