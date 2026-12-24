"""Record many takes of each line with Chatterbox. python record.py <part> <nparts>"""
import torch,time,sys,os,soundfile as sf
torch.set_num_threads(2); part,n=int(sys.argv[1]),int(sys.argv[2])
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_local('tts/cbm','cpu')
L=dict(
 a1="You're a speck of pollen... and you just flew up the wrong nose!",
 b1="Dodge the hairs! Left! Right!",
 b2="Dodge the hairs! Go left! Go right!",
 c1="Ewww! Snot!",
 c2="Ugh! Straight into the snot!",
 d1="Now you've tickled a nerve,",
 d2="Uh oh. You just tickled a nerve!",
 e1="and it screams at the brain:",
 f1="GET IT OUT!",
 f2="Get it out! Get it out!",
 g1="Lungs fill up!",
 h1="Throat slams shut!",
 i1="Pressure's building! Three! Two!",
 i2="The pressure builds! Three! Two! One!",
 j1="Aah! Aaah! Aaaaaah!",
 k1="Ah-CHOO!",
 l1="Woooohoooo!",
 l2="Wooooaaaah!",
 m1="Thousands of droplets, flying up to twenty-seven feet!",
 n1="And never, ever hold one in.",
 n2="One man did that, and tore a hole in his windpipe.",
 o1="Next trip: inside a pimple!",
 o2="Subscribe, before it pops!",
 i3="Pressure's building! And building!",
 n3="One guy did... and it tore a hole in his windpipe!",
 c3="Eww! Straight into the snot!",
 k2="Aaah... Aaah... AAAAH-CHOOOO!",
 j2="Ah... aah... aaaah... AAAAAAH!",
 u1="Uh oh.")
refs={'deep':'sz/ref_deep.wav','hype':'sz/ref_hype.wav','mix':'sz/ref_mix.wav'}
import random
want=dict(e1=5,f1=5,g1=4,h1=4,i3=5,n1=4,n3=4,o1=4,o2=3,a1=4,b1=4,c3=4,d2=3,k2=5,k1=5,j2=5,m1=3,u1=3)
C={}
m.prepare_conditionals(refs['hype'],exaggeration=.9); C=m.conds
jobs=[(k,s_) for s_ in range(5) for k in want if s_<want[k]]
for idx,(k,s_) in enumerate(jobs):
    f=f'sz/takes/{k}_h{s_}.wav'
    if os.path.exists(f): continue
    m.conds=C; torch.manual_seed(900+s_*53); t=time.time(); ex=[1.0,.9,1.15,.8,1.05][s_]; cfg=[.3,.35,.3,.4,.25][s_]
    try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=.8); sf.write(f,w[0].numpy(),m.sr); print(k,s_,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,s_,'ERR',e,flush=True)
print('DONE',flush=True)
