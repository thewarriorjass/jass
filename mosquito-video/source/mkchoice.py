"""Pick takes for each line -> choice.json"""
import json
C=[('a','a1_0',dict(t=0.0,speed=1.2,gap=.08,db=1)),('b','b3_5',dict(t='rew+0.0',a=1.4,speed=1.0,db=1)),('c','c1_1',dict(t='ride+0.10',speed=1.17,gap=.06)),('d','d4_1',dict(t='jam+0.22',a=.60,speed=1.3,gap=.06,db=1)),('e','e4_2',dict(t='germs+0.10',speed=1.1,gap=.08)),
('f','f1_0',dict(t='alarm-0.07',speed=1.2,gap=.08,db=1)),('g','g1_0',dict(on=['smash','crash'],off=-.04,speed=1.2,gap=.06,db=1)),('h','h2_2',dict(t='pus+0.08',speed=1.17,gap=.09)),('i','i2_3',dict(t='finger+0.06',speed=1.25,gap=.09)),('j1','j5_2',dict(t='squeeze+0.02',a=.47,speed=1.38,db=1)),('j2','j4_1',dict(t='squeeze+0.80',a=1.88,speed=1.25,hall=.12)),
('k1','k4_2',dict(t='pop+0.04',a=1.40,speed=.9,semi=-1,hall=.3,db=6)),('k2','k7_5',dict(t='pop+0.62',a=1.06,speed=1.05,gap=.12,hall=.15,db=1)),('l','l1_2',dict(t='free+1.03',speed=1.15,gap=.08)),('m','m2_2',dict(on=['blast','rip'],off=-.04,speed=1.18,gap=.08)),('n','n2_4',dict(t='scar+0.04',speed=1.2,gap=.12)),('o','o1_1',dict(on=['slap','slap'],off=-.02,a=.30,speed=1.1,gap=.1,db=1)),
('p','p2_1',dict(t='patch+1.95',speed=1.1,gap=.08)),('q','q2_4',dict(t='next+0.10',speed=1.24,gap=.08)),('r','r2_1',dict(t='next+1.96',speed=1.2,gap=.08,db=1))]
json.dump([dict(id=i,take=t,**k) for i,t,k in C],open('mz/choice.json','w'),indent=0)
