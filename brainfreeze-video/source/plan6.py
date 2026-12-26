"""timing plan: shot lengths and cues chosen from the spoken words -> shots.json"""
import json,os
S=[('open','q1',0,130),('suck','q2',0,58),('mouth','q3',2,68),('web','q4',9,72),('shut','q5',0,40),('blow','q5',62,66),('nerve','q6',0,76),('race','q7',0,36),('brain','q7',36,62),('head','q8',4,38),('wait','q8',78,44),('freeze','q8',140,72),('fine','q9',0,72),('tongue','q10',6,50),('melt','q10',80,50),('cups','q11',0,72),('sip','q12',0,44),('next','q13',0,116)]
C=dict(RACK='1.45',STAB='3.77',GO='.30',SM='.72',COLD='1.85',SHUT='.68',BLOW='3.45',ZAP='1.10',ARR='1.20',WRONG='2.75',BZ='.10',CRACK='.42',BONK='1.86',UP='1.27',DROP='3.80',GULP='1.00',POP='3.45')
json.dump(dict(shots=S,cue=C),open(os.path.dirname(os.path.abspath(__file__))+'/shots.json','w'),indent=0); print(sum(x[3] for x in S),sum(x[3] for x in S)/30)
