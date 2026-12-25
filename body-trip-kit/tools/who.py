"""Same actor? Compares the voice print of each file with the Splinter narrator (1 = same person), plus pitch and pitch movement."""
import sys,glob,torch,numpy as np,librosa,warnings; warnings.filterwarnings('ignore'); torch.set_num_threads(1)
from chatterbox.models.voice_encoder import VoiceEncoder
from safetensors.torch import load_file
ve=VoiceEncoder(); ve.load_state_dict(load_file('tts/cbm/ve.safetensors')); ve.eval()
def emb(f):
    y=librosa.load(f,sr=16000)[0]; y=librosa.effects.trim(y,top_db=30)[0]; e=ve.embeds_from_wavs([y],sample_rate=16000); e=np.asarray(e).mean(0); return e/np.linalg.norm(e),y
def f0(y):
    import parselmouth; p=parselmouth.Sound(y.astype(float),16000).to_pitch_ac(time_step=.01,pitch_floor=65,pitch_ceiling=400,voicing_threshold=.35).selected_array['frequency']; z=p[p>0]; return np.percentile(z,[10,50,90]) if len(z)>9 else np.array([1,1,1.])
if __name__=='__main__':
    R=emb('pz/narrator_splinter.flac')[0]
    for g in sys.argv[1:]:
        for f in sorted(glob.glob(g)):
            e,y=emb(f); q=f0(y); print(f'{f:38s} same-voice {float(e@R):.2f}  pitch {q[0]:4.0f} {q[1]:4.0f} {q[2]:4.0f}  move {12*np.log2(q[2]/q[0]):4.1f} st  {len(y)/16000:.1f}s',flush=True)
