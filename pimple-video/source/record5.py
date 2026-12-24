"""Record takes. python pz/record5.py <part> <nparts> [ids...]"""
import torch,time,sys,os,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]
sys.path.insert(0,'pz'); from lines import L
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_local('tts/cbm','cpu'); m.prepare_conditionals('pz/ref_hype.wav',exaggeration=.9)
S=[(1.0,.32,.8),(.85,.38,.8),(1.1,.30,.85),(.95,.35,.9),(1.0,.36,.8),(.9,.32,.85)]
jobs=[(q,k) for q in range(len(S)) for k in L if not only or k in only]
for i,(q,k) in enumerate(jobs):
    f=f'pz/takes/{k}_{q}.wav'
    if i%n!=part or os.path.exists(f): continue
    ex,cfg,T=S[q]; torch.manual_seed(400+q*53); t=time.time()
    try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
