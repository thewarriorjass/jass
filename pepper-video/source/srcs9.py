"""list every local file episode 9 needs (follows the imports)"""
import re,os
S=['r%d'%i for i in (1,2,3,4,6,7,8,10,11,12,13,16)]+['hot','firesim2','brain','comp9','comp9_shots','mk_comp9','tank9','mk_snd9','snd9','snd8_lib','snd9_parts','caps9','capspec9','mkchoice9','plan9','pickvo9','mix2','lines','record_voice','judge_voice','judge_mood','mood8','who','proj9','render_all9','need9','thumb9','pw9','cs9','tl','flash','verify2','asr2','asr3','repng','srcs9','fsheet','render_all9b']; done=set()
while S:
    m=S.pop()
    if m in done or not os.path.exists(m+'.py'): continue
    done.add(m); t=open(m+'.py').read()
    for a in re.findall(r'(?:^|[;\n])\s*(?:from|import)\s+([\w, ]+)',t): S+=[x.strip().split(' as ')[0].split(' import')[0].strip() for x in a.split(',')]
print(' '.join(sorted(x+'.py' for x in done)))
