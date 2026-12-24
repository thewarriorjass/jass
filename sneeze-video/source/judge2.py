"""Score every take + word times (Whisper). run from S: ttsv/bin/python sz/judge2.py -> sz/scores2.json"""
import glob,os,json,re,numpy as np,soundfile as sf,librosa,difflib,sys
from faster_whisper import WhisperModel
L={}
for f in ('record.py','record2.py','record3.py','record4.py'):
    s=open('sz/'+f).read().split('L=dict(')[1]; d=0
    for i,c in enumerate(s):
        d+=c=='('; d-=c==')'
        if d<0 and s[i-1]=='"': break
    L.update(eval('dict('+s[:i]+')'))
only=sys.argv[1:]
db=json.load(open('sz/scores2.json')) if os.path.exists('sz/scores2.json') else {}
m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=2)
W=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower().replace('-',' ').replace('twenty seven','27')).split()
for f in sorted(glob.glob('sz/takes/*.wav')):
    n=os.path.basename(f)[:-4]; k=n.split('_')[0]
    if n in db or k not in L or (only and k not in only): continue
    x,sr=sf.read(f); y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); seg,_=m.transcribe(y,language='en',beam_size=1,temperature=0,condition_on_previous_text=False,word_timestamps=True); seg=list(seg); txt=' '.join(s.text.strip() for s in seg); ws=[(w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)) for s in seg for w in s.words]; acc=difflib.SequenceMatcher(None,W(L[k]),W(txt)).ratio()
    f0=librosa.yin(y,fmin=70,fmax=600,sr=16000,frame_length=1024,hop_length=256); e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; q=min(len(f0),len(e)); v=e[:q]>e.max()*.12; st=12*np.log2(f0[:q][v]/100); i=np.where(e>e.max()*.04)[0]*256/16000
    db[n]=dict(acc=round(acc,2),txt=txt,dur=round(len(x)/sr,2),on=round(float(i[0]),2),off=round(float(i[-1]),2),pitch=round(float(np.median(f0[:q][v]))),move=round(float(np.percentile(st,90)-np.percentile(st,10)),1),dyn=round(float(20*np.log10(np.percentile(e[:q][v],95)/np.percentile(e[:q][v],20))),1),words=ws); json.dump(db,open('sz/scores2.json','w'),indent=0)
for k in sorted(db):
    d=db[k]
    if only and k.split('_')[0] not in only: continue
    print(k,d['acc'],f"{d['on']}-{d['off']}/{d['dur']}s {d['pitch']}Hz mv{d['move']} dy{d['dyn']}",' '.join(f"{w[0]}@{w[1]}" for w in d['words'])[:150])
