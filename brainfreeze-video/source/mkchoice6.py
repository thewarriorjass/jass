"""Pick takes for each line -> choice.json (t = shot + seconds, or on = [spoken word, hit])"""
import json, os
C=[('a','a1_0',dict(t=0.0,speed=1.25,gap=.07,db=1)),('b','b1_1',dict(on=['straw','stab'],off=-.03,speed=1.15,gap=.07,db=1)),('c','c1_0',dict(t='suck+0.06',speed=1.25,gap=.07,db=1)),('d','d1_1',dict(on=['smack','smack'],off=-.02,speed=1.15,gap=.10,db=2.6)),('e','e1_0',dict(t='web+0.02',speed=1.25,gap=.08)),
('f','f2_0',dict(on=['slam','slam'],off=-.04,speed=1.1,gap=.10,db=1)),('g','g1_0',dict(t='blow+0.04',speed=1.22,gap=.08,db=1)),('h','h2_0',dict(t='nerve+0.03',speed=1.18,gap=.10,db=1)),('i','i1_0',dict(on=['brain','arr'],off=-.02,speed=1.12,gap=.10,db=1)),('j','j2_0',dict(t='brain+0.55',speed=1.25,gap=.07)),
('k','k2_0',dict(t='wait+0.00',speed=1.15,gap=.14)),('l','l1_0',dict(t='freeze+0.09',speed=1.02,hall=.20,db=4)),('m','m1_0',dict(t='fine+0.06',speed=1.25,gap=.08,db=1)),('n','n1_0',dict(on=['there','up'],off=-.05,speed=1.22,gap=.08,db=2)),('o','o1_0',dict(t='melt+0.10',speed=1.12,gap=.12)),
('p','p2_1',dict(t='cups+0.02',speed=1.25,gap=.08)),('q','q1_0',dict(t='sip+0.05',speed=1.05,gap=.10)),('r','r1_0',dict(t='next+0.05',speed=1.12,gap=.10)),('s','s1_1',dict(t='next+1.98',speed=1.15,gap=.08,db=1))]
json.dump([dict(id=i,take=t,**k) for i,t,k in C],open(os.path.dirname(os.path.abspath(__file__))+'/choice.json','w'),indent=0)
