import json,glob,numpy as np,librosa,soundfile as sf,sys; sys.path.insert(0,'pz'); from who import emb,f0; from faster_whisper import WhisperModel
R=emb('pz/narrator_splinter.flac')[0]; m=WhisperModel('tts/whm',device='cpu',compute_type='int8',cpu_threads=4)
F=sys.argv[1:] or [f"pz/vox/{o['id']}.wav" for o in json.load(open('pz/vo.json'))]
for f in F:
    E,y=emb(f); q=f0(y); z=np.concatenate([np.zeros(8000),y*.5/np.abs(y).max(),np.zeros(8000)]).astype(np.float32); t=' '.join(s.text for s in m.transcribe(z,language='en',beam_size=1,temperature=0)[0]); print(f"{f.split('/')[-1]:14s} same {float(E@R):.2f} pitch {q.astype(int)} {len(y)/16000:.2f}s |{t}",flush=True)
