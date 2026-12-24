"""Round 4: a few targeted lines"""
import torch,time,os,soundfile as sf
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_local('tts/cbm','cpu')
L=dict(h2="The throat slams shut!",i4="The pressure keeps building! And building!",f4="Get it out! NOW!",g2="Lungs! Fill up!",c4="Eww, gross! Snot!")
m.prepare_conditionals('sz/ref_hype.wav',exaggeration=.9)
for s_ in range(4):
    for k in L:
        f=f'sz/takes/{k}_h{s_+20}.wav'
        if os.path.exists(f): continue
        torch.manual_seed(2600+s_*71); t=time.time(); ex=[1.0,.85,1.1,.95][s_]; cfg=[.32,.38,.3,.35][s_]
        try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=.8); sf.write(f,w[0].numpy(),m.sr); print(k,s_,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
        except Exception as e: print(k,s_,'ERR',e,flush=True)
print('DONE',flush=True)
