import soundfile as sf,numpy as np,re
from scipy.signal import resample_poly
from pocketsphinx import Decoder
x,sr=sf.read(__import__('sys').argv[1]); m=resample_poly(x.mean(1),1,3); 
P=re.findall(r'\("(\w+)","(.*?)",([\d.]+),([\d.]+),',open('vo2.py').read())
def dec(y,align=None):
    d=Decoder(samprate=16000,loglevel='FATAL') if not align else Decoder(samprate=16000,loglevel='FATAL',lm=None)
    if align: d.set_align_text(align)
    d.start_utt(); d.process_raw((np.clip(y,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); d.end_utt(); return d
for n,l,a,b in P:
    i=int(float(a)*16000); L=int(sf.info(f'vo/{n}.wav').duration*16000); pad=np.zeros(3200); d=dec(np.concatenate([pad,m[max(i-800,0):i+L+800],pad])); h=d.hyp(); print(n,'| said:',l,'| heard:',h.hypstr if h else None)
r=lambda a,b:round(20*np.log10(np.sqrt((x[int(a*sr):int(b*sr)]**2).mean())+1e-9),1)
print('levels dB', {f'{a}-{b}':r(a,b) for a,b in ((13.6,13.72),(13.72,13.95),(14.62,14.64),(17.02,17.3),(18.6,18.95),(18.95,19.3),(19.3,20.2),(21.3,21.6),(22.55,22.8))})
