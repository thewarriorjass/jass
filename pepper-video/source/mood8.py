"""Record the narrator in nine acting moods; the best clip of each mood then steers the real lines. python fz/mood7.py <part> <parts>"""
import torch,time,sys,os,copy,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2])
from chatterbox.tts import ChatterboxTTS
M=dict(sales=("Welcome, welcome, welcome! Have I got a deal for you! Look at this place! It's gorgeous! You are going to love it!",'act1',1.05,.32,.85),
 whisper=("Shhh. Quiet. Don't move. Don't even breathe. Nobody... make... a sound.",'spl',.55,.38,.75))
m=ChatterboxTTS.from_local('tts/cbm','cpu'); C={}
for r,f in (('spl','fz/narrator_splinter.flac'),('act1','fz/ref_act1.wav'),('act2','fz/ref_act2.wav')): m.prepare_conditionals(f,exaggeration=.7); C[r]=m.conds
jobs=[(q,k) for q in range(3) for k in M]
for i,(q,k) in enumerate(jobs):
    f=f'fz/moods/{k}_{q}.wav'
    if i%n!=part or os.path.exists(f): continue
    tx,r,ex,cfg,T=M[k]; m.conds=C[r]; torch.manual_seed(70+q*31); t=time.time()
    try: w=m.generate(tx,exaggeration=ex*(1+.12*(q%2)),cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
