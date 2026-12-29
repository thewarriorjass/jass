"""The cut is built from the spoken words: every picture hit sits on its word. words.json/vo.json (measured at time 0) -> shots10.json + when.json"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); W=dict((k,v) for k,v in json.load(open(HERE+'/words.json'))); D={o['id']:o['d'] for o in json.load(open(HERE+'/vo.json'))}; T={}; S=[]; C={}
def w(l,*p,n=0):
    X=[x[1] for x in W[l] if any(x[0].lower().strip('.,!?-').startswith(q) for q in p)]; assert len(X)>n,(l,p,W[l]); return X[n]
F=lambda x:round(x*30); st=0
def cut(name,scene,a0,end):          # end = film time where the shot ends
    global st; k=F(end)-F(st); S.append((name,scene,a0,k)); st=F(end)/30; return k
# 1 open: HIC on the word
OC=float(os.environ.get('COLD','.36')); T['v']=.02; C['H1H0']=14/30+.06; T['a']=.06+OC; h=T['a']+w('a','hiccup'); C['H1HIC']=h+14/30; cut('open','h1',14,max(h+.62,T['a']+D['a']+.02)); C['H1N']=14+S[-1][3]+8
# 2 soda
s0=st; T['b']=s0+.05; C['H2FAST']=T['b']+w('b','way','giant')-s0-.10; cut('soda','h2',0,T['b']+D['b']+.06); C['H2N']=S[-1][3]+8
# 3 belly, 4 zap
s0=st; T['c']=s0+.04; C['H3BUMP']=T['c']+w('c','bump')-s0; k=cut('belly','h3',0,T['c']+D['c']+.03); z0=k+14; C['H3Z0']=z0
s0=st; T['d']=s0+.05; C['H3ZAP']=T['d']+w('d','zap')-s0+.02; C['H3YANK']=T['d']+w('d','yank')-s0; k=cut('zap','h3',z0,T['d']+D['d']+.04); C['H3N']=z0+k+6
# 5 suck, 6 gate: the slam, then the line about the slam
s0=st; T['e']=s0+.03; k=cut('suck','h5',0,T['e']+D['e']+.02); T['f']=st+.02; sl=T['f']+w('f','slam')+.10; C['H5GATE']=sl-s0; T['g']=max(T['f']+D['f'],sl+.35)+.10; k2=cut('gate','h5',k,T['g']+w('g','here')-.16); b0=k+k2+12; C['H5B0']=b0
# 7 cards, 8 cake
s0=st; C['H7HIC']=T['g']+w('g','another')-s0+.05; k=cut('cards','h7',0,T['g']+w('g','another',n=1)-.34); C['H7B0']=k+10; s0=st; C['H7CAKE']=T['g']+w('g','another',n=1)-s0+.06; k=cut('cake','h7',C['H7B0'],T['g']+D['g']+.28); C['H7N']=C['H7B0']+k+4
# 9 hold your breath, hush, 10 the big one, 11 nobody knows
s0=st; T['h']=s0+.03; C['HUSH']=.32; k=cut('hold','h8',0,T['h']+D['h']+.02+.32); C['C1']=k; T['t']=st-.02; k2=cut('boom','h8',k,st+1.80); C['C2']=k+k2; s0=st; T['j']=st+.12; C['H8HAT']=T['j']+w('j','nobody')-.20-s0; k3=cut('why','h8',k+k2,T['j']+D['j']+.12); C['N8']=k+k2+k3+4
# 12 ice water
s0=st; T['k']=s0+.04; C['H11ICE']=T['k']+w('k','ice')+.02-s0; C['H11HOP']=T['k']+w('k','it')+.16-s0; cut('tip','h11',0,T['k']+D['k']+.10); C['H11N']=S[-1][3]+8
# 13 the gate opens
s0=st; T['l']=s0+.02; C['H5OPEN']=T['l']+w('l','opens')-s0; k=cut('free','h5',b0,T['l']+D['l']+.06); C['H5N']=b0+k+6
# 14 the man, 15 the doctor
s0=st; T['m']=s0+.06; k=cut('man','h13',0,T['m']+D['m']+.24); C['H13T1']=.30; C['H13PER']=round((k/30-.30-.30)/max(1,round((k/30-.60)/.44)),3); C['H13N']=k+4
s0=st; T['n']=s0+.04; C['H14DOC']=T['n']+w('n','doctor')-s0; T['x']=T['n']+D['n']+.02; C['H14HIC']=T['x']-s0+.02; k=cut('doc','h14',0,T['x']+.56); C['H14N']=k+4
# 16 next trip, 17 subscribe
s0=st; T['r']=s0+.06; T['s']=T['r']+D['r']+.14; T['u']=T['s']+D['s']+.02; C['H16Y']=T['r']+w('r','yawn')-s0+.04; k=cut('next','h16',0,T['s']-.02); C['H16B0']=k+6; s0=st; C['H16HIC']=T['u']-s0; k=cut('sub','h16',C['H16B0'],T['u']+.60); C['H16N']=C['H16B0']+k+4
cut('loop','h1',0,st+14/30)
json.dump(dict(shots=S,cue={k:str(round(v,3)) for k,v in C.items()}),open(HERE+'/shots10.json','w')); json.dump({k:round(v,3) for k,v in T.items()},open(HERE+'/when.json','w')); print(round(st,2),'s')
