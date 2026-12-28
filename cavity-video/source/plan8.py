"""Timing for episode 8 -> shots8.json (frames per shot, and the cue times inside the scenes)"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
S=[('open','c1',14,105),('big','c1',200,82),('grin','c2',0,35),('candy','c2',100,51),('eat','c3',0,41),('poop','c3',200,97),('melt','c4',0,62),('feel','c2',200,62),('dig','c5',300,30),('house','c5',0,157),('nerve','c6',0,62),('boop','c6',200,106),('scream','c2',300,58),('lord','c7',0,118),('drill','c8',0,83),
   ('d1','c8',200,23),('d2','c8',300,24),('d3','c8',400,36),('evict','c9',0,66),('city','c10',0,99),('brush','c11',0,78),('gold','c2',400,54),('snore','c2',500,157),('loop','c1',0,14)]
C=dict(SOLD='1.12',SLIDE='1.0',BITE='1.16',EAT='.30',PLOP='.95',LOW='2.10',OPEN='.45',BED='0',POOL='.74',DISCO='1.68',WIDE='2.38',DOWN='3.85',SEE='.98',BOOP='2.95',SCR='.06',RISE='1.62',SAY='2.70',TOUCH='.52',B1='.10',B2='.10',B3='.10',HITB='1.80',TING='1.30',DIVE2='4.60')
if __name__=='__main__': json.dump(dict(shots=S,cue=C),open(HERE+'/shots8.json','w')); print(sum(s[3] for s in S)/30)
