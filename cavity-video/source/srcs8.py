"""list every local file episode 8 needs (follows the imports)"""
import re,os
S=['c%d'%i for i in range(1,12)]+['germ','house','gran8','comp8','comp8_shots','mk_comp8','tank8','mk_snd8','snd8','snd8_lib','snd8_parts','caps8','capspec8','mkchoice8','plan8','pickvo8','mix2','lines','record_voice','judge_voice','judge_mood','mood8','who','proj8','render_all8','need8','thumb8','pw8','cs8','tl','flash','verify2','asr2','strip','sheet','deflick','repng','srcs8']; done=set()
while S:
    m=S.pop()
    if m in done or not os.path.exists(m+'.py'): continue
    done.add(m); t=open(m+'.py').read()
    for a in re.findall(r'(?:^|[;\n])\s*(?:from|import)\s+([\w, ]+)',t): S+=[x.strip().split(' as ')[0].split(' import')[0].strip() for x in a.split(',')]
print(' '.join(sorted(x+'.py' for x in done)))
