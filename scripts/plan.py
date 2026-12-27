"""Convert a PCM WAV, SRT and optional shot/cue JSON to a one-based Blender timeline."""
import argparse, csv, json, re, wave
from pathlib import Path
from bisect import bisect_right

p=argparse.ArgumentParser(description=__doc__)
for k in ('wav','srt','out'):p.add_argument(k,type=Path)
p.add_argument('--fps',type=int,default=60)
p.add_argument('--cues',type=Path)
a=p.parse_args()
fps=a.fps
with wave.open(str(a.wav)) as w:
    duration=w.getnframes()/w.getframerate()
n=round(fps*duration)
if n<1:p.error('Empty timeline')
def frame(t):return 1+round(t*fps)
def clock(s):
    h,m,s=s.replace(',','.').split(':')
    return 3600*int(h)+60*int(m)+float(s)
lines=[]
for block in re.split(r'\n\s*\n',a.srt.read_text(encoding='utf-8-sig').strip()):
    _,times,*words=block.splitlines()
    t,z=map(clock,times.split(' --> '))
    if not words or not 0<=t<z<=duration+.001 or (lines and t<lines[-1][1]):p.error('Check SRT '+times)
    lines.append((t,z,' '.join(words)))
events=json.loads(a.cues.read_text()) if a.cues else [dict(time=t,shot=str(i+1),audio=text) for i,(t,_,text) in enumerate(lines)]
markers={}
for event in events:
    k=frame(float(event['time']))
    if not 1<=k<=n:p.error(f'Cue outside film at frame {k}')
    markers.setdefault(k,[]).append(event)
starts=sorted(set([1,*markers]))
edges=starts+[n+1]
inspect={1,n,*range(1,n+1,max(1,round(2.4*fps)))}
for k in starts:inspect.update(range(max(1,k-2),min(k+3,n+1)))
a.out.mkdir(exist_ok=False,parents=True)
fields=['shot','action','camera','focus','transition','graphic']
def joined(k,key):return ' / '.join(str(ev.get(key,'')) for ev in markers.get(k,[]))
idx=0
with (a.out/'Frames.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['frame','start_s','end_exclusive_s','check','first_frame','last_frame','line','audio',*fields])
    for k in range(1,n+1):
        t=(k-1)/fps
        while idx<len(lines) and frame(lines[idx][1])<=k:idx+=1
        text=lines[idx][2] if idx<len(lines) and frame(lines[idx][0])<=k else ''
        j=bisect_right(starts,k)-1
        b=starts[j]
        w.writerow([k,f'{t:.8f}',f'{k/fps:.8f}',int(k in inspect),b,edges[j+1]-1,text,joined(k,'audio'),*[joined(b,key) for key in fields]])
(a.out/'check.json').write_text(json.dumps(dict(fps=fps,frames=n,seconds=duration,markers=starts,inspect=sorted(inspect))))
print(n,'frames,',len(starts),'markers,',len(inspect),'review frames')
