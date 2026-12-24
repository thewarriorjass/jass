"""Round 3: linking lines and character voices, after round 2 has finished"""
import torch,time,os,soundfile as sf
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_local('tts/cbm','cpu')
L=dict(d4="Uh oh! You tickled a nerve, and it screams at the brain:",d5="You just tickled a nerve, and it screams at the brain:",f3="GET! IT! OUT!",f1="GET IT OUT!",j3="Aaah... Aaaah... Aaaaaaah...",m2="Thousands of droplets! Flying up to twenty-seven feet!",o3="Next trip: inside a pimple! Subscribe, before it pops!",n4="One guy did... and he tore a hole in his windpipe!",l1="Woooohoooo!")
want=[('hype',dict(d4=4,d5=4,m2=2,o3=3,n4=3,j3=3,l1=2)),('deep',dict(f3=3,f1=3))]
for r,w_ in want:
    m.prepare_conditionals(f'sz/ref_{r}.wav',exaggeration=.9)
    for s_ in range(4):
        for k in w_:
            f=f'sz/takes/{k}_{r[0]}{s_+10}.wav'
            if s_>=w_[k] or os.path.exists(f): continue
            torch.manual_seed(1700+s_*61); t=time.time(); ex=[1.0,.85,1.15,.9][s_]; cfg=[.3,.38,.3,.35][s_]
            try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=.8); sf.write(f,w[0].numpy(),m.sr); print(k,r,s_,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
            except Exception as e: print(k,s_,'ERR',e,flush=True)
print('DONE',flush=True)
