import sys,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=3)
for a in sys.argv[1:]:
    f,*r=a.split('@'); x,s=sf.read(f); x=x if x.ndim==1 else x.mean(1)
    if r: p,q=map(float,r[0].split('-')); x=x[int(p*s):int(q*s)]
    g=np.gcd(16000,s); y=resample_poly(x,16000//g,s//g).astype(np.float32); seg,_=m.transcribe(y,language='en',beam_size=1,temperature=0,condition_on_previous_text=False); print(a,'|',' '.join(z.text for z in seg))
