"""Record the lines, every line in its own acting mood. python fz/record_voice.py <part> <parts> [ids...]
mood = what he hears just before he speaks (fz/moods/pick.json); voice = always the same narrator (Splinter)"""
import torch,time,sys,os,json,copy,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]
sys.path.insert(0,'fz'); from lines import M
from chatterbox.tts import ChatterboxTTS,Conditionals
from chatterbox.models.t3.modules.cond_enc import T3Cond
m=ChatterboxTTS.from_local('tts/cbm','cpu'); builtin=m.conds; PK=json.load(open('fz/moods/pick.json')); G={}
for r,f in (('spl','fz/narrator_splinter.flac'),('act1','fz/ref_act1.wav'),('act2','fz/ref_act2.wav')): m.prepare_conditionals(f,exaggeration=.7); G[r]=m.conds
#        exaggeration, how strictly he follows the text, freedom
MO=dict(dead=(.35,.45,.70,'spl'),sly=(.65,.35,.80,'spl'),glee=(1.10,.32,.85,'act1'),panic=(1.25,.30,.85,'act2'),guard=(.95,.40,.80,'act1'),gross=(1.10,.32,.85,'act2'),warm=(.55,.40,.78,'spl'),strain=(1.15,.28,.88,'act2'),evil=(1.0,.34,.82,'spl'),sales=(1.05,.34,.85,'act1'),whisper=(.60,.38,.75,'spl'))
C={}
for k,f in PK.items():
    m.prepare_conditionals(f,exaggeration=.7); c=m.conds; b=MO[k][3]; C[k]=[Conditionals(T3Cond(speaker_emb=G[b].t3.speaker_emb,cond_prompt_speech_tokens=c.t3.cond_prompt_speech_tokens,emotion_adv=c.t3.emotion_adv),G[b].gen),Conditionals(T3Cond(speaker_emb=G['spl'].t3.speaker_emb,cond_prompt_speech_tokens=c.t3.cond_prompt_speech_tokens,emotion_adv=c.t3.emotion_adv),c.gen)]
NQ=int(os.environ.get('NQ','6')); Q0=int(os.environ.get('Q0','0')); IDS=only or list(M); jobs=[(q,k) for q in range(Q0,Q0+NQ) for k in IDS]
for i,(q,k) in enumerate(jobs):
    f=f'fz/takes/{k}_{q}.wav'
    if i%n!=part or os.path.exists(f): continue
    mo,tx=M[k]; torch.manual_seed(1300+q*37); t=time.time()
    if mo in 'GUVWTD': m.conds=builtin; ex,cfg,T={'G':(.9,.4,.8),'U':(.25,.6,.6),'V':(1.0,.35,.85),'W':(1.6,.25,.95),'T':(1.3,.30,.9),'D':(.30,.55,.65)}[mo]
    else: ex,cfg,T,_=MO[mo]; m.conds=C[mo][q%2]; ex*=(1,1,1.2,.85,1.1,1.25)[q%6]; T+=(0,0,.05,0,.1,.05)[q%6]
    try: w=m.generate(tx,exaggeration=ex,cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
