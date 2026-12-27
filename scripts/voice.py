"""English role-script to 48 kHz stems and line timings with local Kokoro ONNX."""
import argparse, ctypes as c, re, subprocess, json
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
import espeakng_loader as e, onnxruntime as rt
ap=argparse.ArgumentParser(description=__doc__)
for name in ('story','model','voices','out'):
    ap.add_argument(name,type=Path)
ap.add_argument('--tempo',type=float,default=1)
ap.add_argument('--music',type=Path)
ap.add_argument('--fx',type=Path,help='Timed FX stem starting at t=0')
ap.add_argument('--roles',type=Path,help='JSON object mapping short role names to voice stems')
a=ap.parse_args()
if not .5<=a.tempo<=2:ap.error('tempo must be 0.5..2')
roles=json.loads(a.roles.read_text()) if a.roles else {'N':'am_fenrir','M':'af_heart','D':'am_michael','F':'am_puck'}
tmp=a.voices
lib=e.load_library()
lib.espeak_Initialize(2,0,e.get_data_path().encode(),0)
lib.espeak_SetVoiceByName(b'en-us')
lib.espeak_TextToPhonemes.restype=c.c_char_p
def ipa(t):
 def convert(m):
  x=c.c_char_p(m[0].strip().encode())
  return lib.espeak_TextToPhonemes(c.byref(x),1,2).decode().strip()
 t=re.sub('[^,.!?]+',convert,t)
 for a,b in [('aɪ','I'),('eɪ','A'),('aʊ','W'),('oʊ','O'),('ɔɪ','Y'),('tʃ','ʧ'),('dʒ','ʤ'),('ɜː','ɜɹ'),('ː',''),('ɹɹ','ɹ'),('ɬ','l'),('ɐ','ə'),('ʔ','t')]:t=t.replace(a,b)
 return re.sub('([,.!?])(?=.)',r'\1 ',t)
voc=json.load(open(tmp/'tokenizer.json'))['model']['vocab']
sess=rt.InferenceSession(str(a.model),providers=['CPUExecutionProvider'])
lines=[line.strip().split(maxsplit=1) for line in a.story.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
if not lines or any(len(x)!=2 or x[0] not in roles for x in lines):ap.error('Expected a known role and English text on every line')
a.out.mkdir(parents=True,exist_ok=False)
R=48000
def stamp(t):
    n=round(t*1000/R)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def loud(x,level):
    return x*(level/max(float(np.sqrt(np.mean(x*x))),1e-5))
def decode(args,raw=None):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error',*args,'-ar',str(R),'-f','f32le','-'],input=raw),'<f4').copy()
chunks=[];times=[];start=0
for i,(role,text) in enumerate(lines,1):
    style=np.fromfile(tmp/(roles[role]+'.bin'),'<f4').reshape(-1,256)
    ph=ipa(text)
    if ph.startswith('I '):ph='ˈ'+ph
    ids=[voc[x] for x in ph if x in voc]
    if not 0<len(ids)<min(len(style),511):raise ValueError(f'Check or split line {i}')
    if set(ph)-set(voc):print('Unmapped phones',i,set(ph)-set(voc))
    speed=.945 if role=='N' else 1.
    y=sess.run(None,dict(input_ids=np.array([[0,*ids,0]],'int64'),style=style[len(ids)][None,:],speed=np.array([speed],'f')))[0].flatten()
    nz=np.flatnonzero(abs(y)>.006)
    if not len(nz):raise ValueError(f'Silent line {i}')
    y=y[max(nz[0]-650,0):nz[-1]+1201]
    k=a.tempo*{'N':1.165,'D':.98,'F':1.16,'M':1.045}.get(role,1)
    y=decode(['-f','f32le','-ar','24000','-ac','1','-i','pipe:0','-af',f'atempo={k**.5},atempo={k**.5}'],y.tobytes())
    if not len(y):raise ValueError(f'Empty retime {i}')
    y=np.tanh(loud(y,.21))*.65
    ramp=np.linspace(0,1,min(240,len(y)//2))
    y[:len(ramp)]*=ramp;y[-len(ramp):]*=ramp[::-1]
    end=start+len(y)
    times.append(f'{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n')
    gap=round(R*(.24 if text.endswith(('!','?')) else .135)/a.tempo)
    chunks.extend([y,np.zeros(gap,'f')]);start=end+gap
v=np.concatenate(chunks)
def layer(path):
    if path is None:return np.zeros((len(v),2),'f')
    x=decode(['-i',str(path),'-t',str(len(v)/R),'-ac','2']).reshape(-1,2)[:len(v)]
    return np.pad(x,((0,len(v)-len(x)),(0,0)))
music=loud(layer(a.music),.027)
r=np.linspace(1,0,min(R//6,len(v)))
music[-len(r):]*=r[:,None]
fx=layer(a.fx)
mix=v[:,None]+music+fx
gain=.94/max(.94,max(float(np.abs(x).max()) for x in [v,music,fx,mix]))
for filename,x in [('Voice',v),('Music',music),('FX',fx),('Mix',mix)]:
    write(a.out/(filename+'.wav'),R,np.round(x*gain*32767).astype('<i2'))
(a.out/'Mix.srt').write_text(''.join(times))
print('Seconds',len(v)/R)
