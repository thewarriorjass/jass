import glob,json,os,sys,numpy as np,soundfile as sf,librosa,torch,difflib,re
sys.path.insert(0,'cz'); torch.set_num_threads(1)
from who import emb,f0; from faster_whisper import WhisperModel
R=emb('cz/narrator_splinter.flac')[0]; m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=1)
for f in sorted([q for k in sys.argv[1:] for q in glob.glob(f'cz/moods/{k}_*.wav')]):
    x,sr=sf.read(f); y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); t=' '.join(s.text.strip() for s in m.transcribe(y,language='en',beam_size=1,temperature=0)[0]); E,yy=emb(f); q=f0(yy); e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; v=e[e>e.max()*.1]
    print(f"{os.path.basename(f)[:-4]:9s} same {float(E@R):.2f} pitch {q[0]:.0f} {q[1]:.0f} {q[2]:.0f} move {12*np.log2(q[2]/q[0]):4.1f} dyn {20*np.log10(np.percentile(v,95)/np.percentile(v,20)):4.1f} rate {len(re.findall('[aeiouy]+',t.lower()))/(len(yy)/16000):.1f} | {t[:110]}",flush=True)
