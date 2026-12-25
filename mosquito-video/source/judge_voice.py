"""Score takes: words right (Whisper), same actor as the Splinter narrator, pitch, movement, loud/quiet contrast -> mz/scores2.json"""
import glob,os,json,re,sys,difflib,numpy as np,soundfile as sf,librosa,torch
sys.path.insert(0,'mz'); torch.set_num_threads(2)
from who import emb,f0; from lines import L; from faster_whisper import WhisperModel
P='mz/scores2.json'; db=json.load(open(P)) if os.path.exists(P) else {}; R=emb('mz/narrator_splinter.flac')[0]
m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('CT','4')))
W=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower().replace('-',' ').replace('%',' percent').replace('eighty five','85')).split()
todo=[f for f in sorted(glob.glob('mz/takes/*.wav'),key=os.path.getmtime) if os.path.basename(f)[:-4] not in db]
part,n=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1); out={}
for f in todo[part::n]:
    k=os.path.basename(f)[:-4]; x,sr=sf.read(f); y=librosa.resample(x.astype(np.float32),orig_sr=sr,target_sr=16000); seg=list(m.transcribe(y,language='en',beam_size=1,temperature=0,condition_on_previous_text=False,word_timestamps=True)[0]); txt=' '.join(s.text.strip() for s in seg)
    ws=[(w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)) for s in seg for w in s.words]; e=librosa.feature.rms(y=y,frame_length=1024,hop_length=256)[0]; i=np.where(e>e.max()*.04)[0]*256/16000; v=e[e>e.max()*.1]; E,yy=emb(f); q=f0(yy)
    out[k]=dict(acc=round(difflib.SequenceMatcher(None,W(L[k.split('_')[0]]),W(txt)).ratio(),2),same=round(float(E@R),2),pitch=[int(a) for a in q],move=round(float(12*np.log2(q[2]/q[0])),1),dyn=round(float(20*np.log10(np.percentile(v,95)/np.percentile(v,20))),1),dur=round(len(x)/sr,2),on=round(float(i[0]),2),off=round(float(i[-1]),2),txt=txt,words=ws)
    json.dump(out,open(f'mz/log/sc_{part}.json','w')); d=out[k]; print(f"{k:6s} words {d['acc']:.2f} same {d['same']:.2f} pitch {d['pitch']} move {d['move']:4.1f} {d['on']}-{d['off']}s | {txt[:90]}",flush=True)
db=json.load(open(P)) if os.path.exists(P) else {}; db.update(out); json.dump(db,open(P,'w'),indent=0)
