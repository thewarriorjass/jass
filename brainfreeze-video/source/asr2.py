import sys,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]:
    x,s=sf.read(f); y=resample_poly(x.mean(1),1,3).astype(np.float32); seg,_=m.transcribe(y,language='en',beam_size=1,temperature=0,condition_on_previous_text=False)
    print(f); [print(f'  {g.start:5.1f} {g.text}') for g in seg]
