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
 o2="Subscribe, before it pops!")
refs={'deep':'sz/ref_deep.wav','hype':'sz/ref_hype.wav','mix':'sz/ref_mix.wav'}
S=[('deep',.7,.4,.8),('hype',.7,.4,.8),('mix',.8,.35,.85),('hype',1.0,.3,.8),('deep',1.0,.3,.9),('mix',.6,.5,.8),('hype',.85,.4,.9),('deep',.85,.5,.8)]
jobs=[(q,k) for q in range(len(S)) for k in L]
C={}
for r,p in refs.items(): m.prepare_conditionals(p,exaggeration=.7); C[r]=m.conds
for idx,(q,k) in enumerate(jobs):
    if idx%n!=part: continue
    f=f'sz/takes/{k}_{q}.wav'
    if os.path.exists(f): continue
    r,ex,cfg,T=S[q]; m.conds=C[r]; torch.manual_seed(100+q*37); t=time.time()
    try: w=m.generate(L[k],exaggeration=ex,cfg_weight=cfg,temperature=T); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,2),round(time.time()-t),flush=True)
    except Exception as e: print(k,q,'ERR',e,flush=True)
print('DONE',flush=True)
