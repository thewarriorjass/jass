"""Record the narrator in nine acting moods; the best clip of each mood then steers the real lines. python gz/mood7.py <part> <parts>"""
import torch,time,sys,os,copy,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2])
from chatterbox.tts import ChatterboxTTS
M=dict(dead=("This is a very serious documentary. Please do not laugh. Nothing about this is funny. At all.",'spl',.30,.50,.65),
 sly=("Psst. Come closer. I know a secret. One of them did it... and nobody knows it but me.",'spl',.65,.35,.8),
 glee=("Ha ha! Yes! This is the best day ever! Oh wow, look at that! Woo hoo!",'act1',1.15,.30,.85),
 panic=("Oh no! Oh no no no! It's coming! Hold on! Hold on tight! Aaah!",'act2',1.3,.30,.85),
 guard=("Stop right there! Nobody moves! Show me your ticket! Right now, mister!",'act1',.9,.42,.8),
 gross=("Eww! Oh, that is disgusting! Yuck! Get it away from me! Blegh!",'act2',1.15,.30,.85),
 warm=("It's okay. Don't worry about it. Everybody does it. Even you, my friend.",'spl',.5,.42,.75),
 strain=("Hold it... hold it... don't let go... I can't... hold it... much longer!",'act2',1.1,.28,.85),
 evil=("Welcome to the dark side. Ha ha ha ha! I am evil. Pure... evil.",'spl',1.0,.35,.8))
m=ChatterboxTTS.from_local('tts/cbm','cpu'); C={}
for r,f in (('spl','gz/narrator_splinter.flac'),('act1','gz/ref_act1.wav'),('act2','gz/ref_act2.wav')): m.prepare_conditionals(f,exaggeration=.7); C[r]=m.conds
jobs=[(q,k) for q in range(4) for k in M]
for i,(q,k) in enumerate(jobs):
    f=f'gz/moods/{k}_{q}.wav'
    if i%n!=part or os.path.exists(f): continue
    tx,r,ex,cfg,T=M[k]; m.conds=C[r]; torch.manual_seed(70+q*31); t=time.time()
    try: w=m.generate(tx,exaggeration=ex*(1+.12*(q%2)),cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
