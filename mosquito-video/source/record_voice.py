"""Record the narration with the Splinter narrator, acted. python mz/record_voice.py <part> <nparts> [ids...]"""
import torch,time,sys,os,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]
sys.path.insert(0,'mz'); from lines import L
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_local('tts/cbm','cpu'); C={}
for r in ('act1','act2'): m.prepare_conditionals(f'mz/ref_{r}.wav',exaggeration=.9); C[r]=m.conds
S=[('act1',1.0,.35,.8),('act2',.85,.38,.8),('act2',1.05,.32,.85),('act1',1.15,.30,.85),('act2',.95,.35,.9),('act1',.9,.4,.9)]
from lines import L as _L; IDS=only or list(_L)
jobs=[(q,k) for q in range(len(S)) for k in IDS]
for i,(q,k) in enumerate(jobs):
    f=f'mz/takes/{k}_{q}.wav'
    if i%n!=part or os.path.exists(f): continue
    r,ex,cfg,T=S[q]; m.conds=C[r]; torch.manual_seed(900+q*37); t=time.time()
    try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
