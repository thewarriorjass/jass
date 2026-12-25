"""Pick takes for each line -> choice.json"""
import json, os
C=[('a','a1_1',dict(t=0.0,speed=1.2,gap=.08,db=1)),('b','b1_0',dict(t='hunt+0.04',speed=1.15,gap=.08)),('c','c2_1',dict(t='six+0.00',speed=1.2,gap=.10)),('d','d1_1',dict(t='saw+0.05',speed=1.1,db=1)),('e','e1_1',dict(t='bend+0.00',speed=1.22,gap=.10)),
('f','f1_1',dict(t='found+0.17',speed=1.08,gap=.10,db=1)),('g','g1_0',dict(on=['spits','squirt'],off=-.04,speed=1.25,gap=.06)),('h','h1_1',dict(on=['slurp','suck'],off=.0,speed=1.06,db=2)),('i','i1_1',dict(t='belly+0.02',speed=1.2)),('j','j1_1',dict(t='swell+0.02',speed=1.2)),
('k','k1_0',dict(on=['pees','pee'],off=-.03,speed=1.24)),('l','l2_1',dict(t='shadow+0.10',speed=1.06,gap=.12)),('m','m2_0',dict(on=['splat','splat'],a=1.50,speed=1.0,hall=.22,db=5)),('n','n1_1',dict(t='free+0.02',speed=1.2,gap=.07,hall=.15,db=1)),
('o','o1_0',dict(t='eggs+0.02',speed=1.24,gap=.12)),('p','p1_0',dict(t='itch+0.02',speed=1.2)),('q','q1_0',dict(t='attack+0.02',speed=1.2,gap=.10)),('r','r2_1',dict(t='scratch+0.03',speed=1.24,gap=.06,db=1)),('s','s2_0',dict(on=['ice','ice'],off=-.02,speed=1.12,gap=.1,db=1)),('t','t1_0',dict(t='next+0.08',speed=1.1,gap=.08)),('u','u1_0',dict(t='next+1.80',speed=1.2,gap=.08,db=1))]
json.dump([dict(id=i,take=t,**k) for i,t,k in C],open(os.path.dirname(os.path.abspath(__file__))+'/choice.json','w'),indent=0)
