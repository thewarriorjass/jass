"""The cut is built from the spoken words: every picture hit sits on its word. words.json/vo.json (measured at time 0) -> shots9.json + when.json"""
import json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); W=dict((k,v) for k,v in json.load(open(HERE+'/words.json'))); D={o['id']:o['d'] for o in json.load(open(HERE+'/vo.json'))}; T={}; S=[]; C={}
def w(l,p,n=0): X=[x[1] for x in W[l] if x[0].lower().strip('.,!?-').startswith(p)]; assert len(X)>n,(l,p,W[l]); return X[n]
F=lambda x:round(x*30); st=0
def cut(name,scene,a0,end):          # end = film time where the shot ends
    global st; k=F(end)-F(st); S.append((name,scene,a0,k)); st=F(end)/30; return k
# 1 pepper
T['a']=.06; gape=T['a']+w('a','here')-.08; chomp=T['a']+w('a','bite')+.03; s0=st; cut('open','r1',14,chomp+.20); C['R1OPEN']=gape-s0+14/30; C['R1IN']=chomp-s0+14/30; C['R1END']=130; C['R1P0']=150; C['R1N']=240
# 2 teeth
s0=st; T['b']=s0+.04; cr=T['b']+D['b']+.04; T['c']=cr-w('c','crunch'); C['CRUNCH']=cr-s0+10/30; C['R2N']=100; cut('bite','r2',10,T['c']+w('c','splat')-.15)
# 3 splat, alarms
s0=st; T['d']=T['c']+D['c']+.02; cut('splat','r3',0,T['d']+w('d','and')-.05); C['R3B0']=130; C['R3GO']=.12; C['R3N']=200
# 4 key
s0=st; ck=T['d']+D['d']+.05; T['e']=ck-w('e','click'); C['R4KEY']=ck-s0+14/30; cut('key','r4',14,T['e']+w('e','they')-.10); C['R4N']=S[-1][3]+18
# 5 all alarms
cut('alarm','r3',130,T['e']+D['e']-.02)
# 6 nerve
s0=st; T['f']=s0+.04; h=[T['f']+w('f','hot',i)-s0+4/30 for i in range(3)]; C['R6HOT']=h[0]-.55; C['R6HOTS']=','.join('%.3f'%x for x in h); cut('nerve','r6',4,T['f']+D['f']+.02); C['R6N']=S[-1][3]+8
# 7 race, brain
s0=st; T['g']=s0+.03; ar=T['g']+w('g','brain')-.05; T['h']=T['g']+D['g']+.05; bu=T['h']+w('h','you'); C['R7ARR']=ar-s0+4/30; C['R7FIRE']=bu-s0+4/30; cut('race','r7',4,T['h']+D['h']+.26); C['R7N']=S[-1][3]+8
# 8 countdown, hush, FIRE, nothing
s0=st; T['i']=s0+.03; C['HUSH']=.30; k=cut('head','r8',0,T['i']+D['i']+.02+.30); C['C1']=k; T['j']=st; k2=cut('fire','r8',k,T['j']+D['j']+.05); C['C2']=k+k2; T['k']=st+.28; k3=cut('calm','r8',k+k2,T['k']+D['k']+.14); C['N8']=k+k2+k3+4
# 9 sweat tears snot
s0=st; T['l']=s0+.02; C['R10TEARS']=T['l']+w('l','tear')-s0; C['R10SNOT']=T['l']+w('l','snot')-s0; cut('sweat','r10',0,T['l']+D['l']+.10); C['R10N']=S[-1][3]+4
# 10 milk
s0=st; T['m']=s0+.02; C['R11MILK']=T['m']+w('m','milk')+.02-s0+4/30; cut('milk','r11',4,T['m']+D['m']+.24); C['R11N']=S[-1][3]+8
s0=st; T['n']=s0+.04; T['N']=T['n']+D['n']+.03; C['R12HIT']=T['N']-s0+12/30-.02; cut('wave','r12',12,T['N']+D['N']+.06); C['R12N']=S[-1][3]+16
# 11 champion
s0=st; T['o']=s0+.04; k=cut('champ','r13',0,T['o']+w('o','got')-.02); C['R13CUT']=k; C['R13THUN']=T['o']+w('o','thunder')-s0; k2=cut('thund','r13',k,T['o']+D['o']+.36); C['R13N']=k+k2+4
# 12 next trip
s0=st; T['r']=s0+.08; T['s']=T['r']+D['r']+.12; T['t']=T['s']+D['s']+.10; C['R16H1']=T['r']+w('r','hicc')-s0+.04; k=cut('next','r16',0,T['s']-.02); C['R16B0']=k+6; s0=st; C['R16HIC']=T['t']-s0; k=cut('sub','r16',C['R16B0'],T['t']+.62); C['R16N']=C['R16B0']+k+4
cut('loop','r1',0,st+14/30)
json.dump(dict(shots=S,cue={k:(v if isinstance(v,str) else str(round(v,3))) for k,v in C.items()}),open(HERE+'/shots9.json','w')); json.dump({k:round(v,3) for k,v in T.items()},open(HERE+'/when.json','w')); print(round(st,2),'s')
