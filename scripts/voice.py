"""English role-script to 48 kHz stems and line timings with local Kokoro ONNX or Chatterbox.

voice.py story.txt model.onnx Voices Audio01                      (Kokoro)
voice.py story.txt Audio01 --chatterbox path/to/voice_paths.json  (Chatterbox, installed by shorts-studio)
"""
import argparse, ctypes as c, os, re, subprocess, json, tempfile
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('story',type=Path)
ap.add_argument('paths',type=Path,nargs='+',help='model voices out, or only out with --chatterbox')
ap.add_argument('--chatterbox',type=Path,help='voice_paths.json of a shorts-studio install')
ap.add_argument('--tempo',type=float,default=1)
ap.add_argument('--music',type=Path)
ap.add_argument('--fx',type=Path,help='Timed FX stem starting at t=0')
ap.add_argument('--roles',type=Path,help='JSON object: role to Kokoro voice stem, or with --chatterbox to a ~10 s speaker WAV (null: built-in voice)')
a=ap.parse_args()
if not .5<=a.tempo<=2:ap.error('tempo must be 0.5..2')
if len(a.paths)!=(1 if a.chatterbox else 3):ap.error('Expected: story model voices out, or story out --chatterbox voice_paths.json')
a.out=a.paths[-1]
default={'N':None,'M':None,'D':None,'F':None} if a.chatterbox else {'N':'am_fenrir','M':'af_heart','D':'am_michael','F':'am_puck'}
roles=json.loads(a.roles.read_text(encoding='utf-8-sig')) if a.roles else default
def ipa(t):
 def convert(m):
  x=c.c_char_p(m[0].strip().encode())
  return lib.espeak_TextToPhonemes(c.byref(x),1,2).decode().strip()
 t=re.sub('[^,.!?]+',convert,t)
 for a,b in [('aɪ','I'),('eɪ','A'),('aʊ','W'),('oʊ','O'),('ɔɪ','Y'),('tʃ','ʧ'),('dʒ','ʤ'),('ɜː','ɜɹ'),('ː',''),('ɹɹ','ɹ'),('ɬ','l'),('ɐ','ə'),('ʔ','t')]:t=t.replace(a,b)
 return re.sub('([,.!?])(?=.)',r'\1 ',t)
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
def kokoro():
    global lib
    import espeakng_loader as e, onnxruntime as rt
    model,tmp=a.paths[0],a.paths[1]
    lib=e.load_library()
    lib.espeak_Initialize(2,0,e.get_data_path().encode(),0)
    lib.espeak_SetVoiceByName(b'en-us')
    lib.espeak_TextToPhonemes.restype=c.c_char_p
    voc=json.loads((tmp/'tokenizer.json').read_text(encoding='utf-8'))['model']['vocab']
    sess=rt.InferenceSession(str(model),providers=['CPUExecutionProvider'])
    for i,(role,text) in enumerate(lines,1):
        style=np.fromfile(tmp/(roles[role]+'.bin'),'<f4').reshape(-1,256)
        ph=ipa(text)
        if ph.startswith('I '):ph='ˈ'+ph
        ids=[voc[x] for x in ph if x in voc]
        if not 0<len(ids)<min(len(style),511):raise ValueError(f'Check or split line {i}')
        if set(ph)-set(voc):print('Unmapped phones',i,set(ph)-set(voc))
        speed=.945 if role=='N' else 1.
        yield sess.run(None,dict(input_ids=np.array([[0,*ids,0]],'int64'),style=style[len(ids)][None,:],speed=np.array([speed],'f')))[0].flatten()
def chatterbox():
    cfg=json.loads(a.chatterbox.read_text(encoding='utf-8-sig'))
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    if cfg.get('hf_home'):env['HF_HOME']=cfg['hf_home']
    if cfg.get('torch_home'):env['TORCH_HOME']=cfg['torch_home']
    refs={r:(str((a.roles.parent/v).resolve(strict=True)) if v else None) for r,v in roles.items()} if a.roles else roles
    with tempfile.TemporaryDirectory() as work:
        jobs=[dict(text=text,ref=refs[role],out=str(Path(work)/f'{i:04}.wav'),seed=7+i) for i,(role,text) in enumerate(lines)]
        job=Path(work)/'job.json';job.write_text(json.dumps(jobs),encoding='utf-8')
        cmd=[cfg['chatterbox_py'],str(Path(__file__).with_name('chatterbox_lines.py')),str(a.chatterbox.resolve().parent/'scripts'),str(job)]
        for attempt in (1,2,3):
            code=subprocess.run(cmd,env=env).returncode
            if not code:break
            # torch on Windows sometimes dies natively while the model loads
            if attempt==3 or code not in (3221225477,-1073741819):raise subprocess.CalledProcessError(code,cmd)
        for x in jobs:yield decode_at(x['out'],24000)
def decode_at(path,rate):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4').copy()
chunks=[];times=[];start=0
for i,((role,text),y) in enumerate(zip(lines,chatterbox() if a.chatterbox else kokoro()),1):
    nz=np.flatnonzero(abs(y)>.006)
    if not len(nz):raise ValueError(f'Silent line {i}')
    y=y[max(nz[0]-650,0):nz[-1]+1201]
    # The role factors are tuned for Kokoro; Chatterbox already speaks at a natural pace.
    k=a.tempo*(1 if a.chatterbox else {'N':1.165,'D':.98,'F':1.16,'M':1.045}.get(role,1))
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
(a.out/'Mix.srt').write_text(''.join(times),encoding='utf-8')
print('Seconds',len(v)/R)
