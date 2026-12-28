"""list every local file episode 7 needs (follows the imports)"""
import re,os
S=['g%d'%i for i in range(1,10)]+['comp7','comp7_shots','mk_comp7','comp6','mk_snd7','snd5','snd7','snd7_lib','snd7_parts','caps7','mkspec7','mkchoice7','plan7','pickvo7','mix2','lines','record_voice','judge_voice','judge_mood','mood7','who','proj7','render_all7','need7','thumb7','pw7','cs7','tl','flash','verify2','asr2','strip','sheet','deflick']; done=set()
while S:
    m=S.pop()
    if m in done or not os.path.exists(m+'.py'): continue
    done.add(m); t=open(m+'.py').read()
    for a in re.findall(r'(?:^|[;\n])\s*(?:from|import)\s+([\w, ]+)',t): S+=[x.strip().split(' as ')[0].split(' import')[0].strip() for x in a.split(',')]
print(' '.join(sorted(x+'.py' for x in done)))
