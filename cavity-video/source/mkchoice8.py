"""Pick takes for each line -> choice.json. t = moment (shot, hit or either + seconds); on = [spoken word, hit]; gaps = the pauses, by hand; cap = own caption split when a line is cut in two"""
import json, os, sys
Q=dict(a='a1_1',b='b1_1',c='c1_0',d='d1_0',D='d1_0',t='t1_0',e='e1_0',f='f1_0',g='g2_0',h='h1_1',i='i1_0',z='t3_0',j='j1_0',k='k1_0',l='l1_0',m='m1_1',n='n2_0',o='o1_1',p='p1_0',q='q3_1',w='t4_0',r='r1_0',x='x1_1',y='y1_0')
HERE=os.path.dirname(os.path.abspath(__file__))
C=[('a',dict(t='open+0.08',speed=1.10,gaps=[.42])),('b',dict(t='big+0.03',speed=1.12,gaps=[.24,.26,.12,.34])),('c',dict(t='candy+0.02',fx='gran8',gaps=[.12])),('d',dict(t='eat+0.05',speed=1.06,b=1.83,gaps=[.46],cap=[["YOU EAT","THE SUGAR."],["AND THEN..."]])),('D',dict(t='plop+0.22',a=1.84,cap=[["YOU POOP"],["ACID."]])),('t',dict(t='low+0.10',fx='crew',db=-1)),
('e',dict(t='melt+0.05',speed=1.06)),('f',dict(t='dig+0.02',gaps=[.42,.26,.20])),('g',dict(t='wide+0.02',fx='crew')),('h',dict(t='down+0.02',gaps=[.24,.30])),('i',dict(t='nerve+2.32',speed=1.0,db=2)),('z',dict(t='boopz+0.0',fx='crew',db=-3,b=.42)),('j',dict(t='scr-0.02',fx='scream',db=1.5)),
('k',dict(t='lord+0.14')),('l',dict(t='say+0.0',fx='dent',db=1)),('m',dict(t='drill+0.03',speed=1.20,gaps=[.16,.10])),('n',dict(t='d1+0.06',gaps=[.30,.42])),('o',dict(t='evict+0.10')),('p',dict(t='city+0.04',speed=1.05)),('q',dict(t='brush+0.03',speed=1.12,gaps=[.16])),('w',dict(t='wave+0.04',fx='crew',db=-5,b=.95)),('r',dict(t='gold+0.05',fx='gran8')),('x',dict(t='snore+0.08')),('y',dict(t='snore+2.45'))]
if __name__=='__main__':
    have=set(f[:-4] for f in os.listdir(HERE+'/takes')); SC=json.load(open(HERE+'/scores2.json')) if os.path.exists(HERE+'/scores2.json') else {}
    J=[dict(id=i,take=Q[i],**k) for i,k in C if Q[i] in have and Q[i] in SC]; json.dump(J,open(HERE+'/choice.json','w'),indent=0); print(len(J),'lines; missing',[i for i,_ in C if Q[i] not in SC])
