"""Score takes: word accuracy (Whisper), pitch movement, loudness movement, pace. python judge.py [line ids]"""
import sys,glob,os,json,re,numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
import difflib
src=open('sz/record.py').read(); L=eval('dict('+src.split('L=dict(')[1].split('\nrefs=')[0]); 
db=json.load(open('sz/scores.json')) if os.path.exists('sz/scores.json') else {}
m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=4)
W=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower().replace('-',' ').replace('twenty seven','27')).split()
for f in sorted(glob.glob('sz/takes/*.wav')):
    n=os.path.basename(f)[:-4]
    if n in db: continue
    x,sr=sf.read(f); y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); seg,_=m.transcribe(y,language='en',beam_size=1,temperature=0,condition_on_previous_text=False); txt=' '.join(s.text.strip() for s in seg); a,b=W(L[n.split('_')[0]]),W(txt); acc=difflib.SequenceMatcher(None,a,b).ratio()
    f0=librosa.yin(y,fmin=70,fmax=500,sr=16000,frame_length=1024,hop_length=256); e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; k=min(len(f0),len(e)); v=e[:k]>e.max()*.12; st=12*np.log2(f0[:k][v]/100); db[n]=dict(acc=round(acc,2),txt=txt,dur=round(len(x)/sr,2),pitch=round(float(np.median(f0[:k][v]))),move=round(float(np.percentile(st,90)-np.percentile(st,10)),1),dyn=round(float(20*np.log10(np.percentile(e[:k][v],95)/np.percentile(e[:k][v],20))),1)); json.dump(db,open('sz/scores.json','w'),indent=0)
for k in sorted(db): d=db[k]; print(k,d['acc'],f"{d['dur']}s {d['pitch']}Hz move{d['move']} dyn{d['dyn']}",d['txt'][:70])
