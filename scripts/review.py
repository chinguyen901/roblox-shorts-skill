"""Decode presentation frames, find suspect changes, build a local review desk."""
import argparse, csv, json, subprocess as sp, html, os
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote
from PIL import Image
import numpy as np
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('video',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--plan',type=Path)
p.add_argument('--mix',type=Path)
p.add_argument('--old',type=Path)
a=p.parse_args()
plan=json.loads(a.plan.read_text()) if a.plan else {}
src=a.video.resolve(strict=True)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
streams=probe(src)
v=next(s for s in streams if s['codec_type']=='video')
audio=next((s for s in streams if s['codec_type']=='audio'),None)
fps=float(Fraction(v['avg_frame_rate']))
timestamps=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(src)]))['frames']
ts=np.array([float(t['best_effort_timestamp_time']) for t in timestamps])
if len(ts)==0 or np.any(np.diff(ts)<=0):p.error('Missing or non-increasing PTS')
n=len(ts)
warn=[]
if plan:
    if n!=plan['frames'] or abs(fps-plan['fps'])>.001:warn.append('Frame count or fps differs from the plan')
    if np.max(np.abs(ts-np.arange(n)/plan['fps']))>.001:warn.append('Timestamps differ from the plan')
if audio and 'duration' in audio and 'duration' in v and abs(float(audio['duration'])-float(v['duration']))>1/fps:
    warn.append('Audio and video lengths differ')
if not audio and (plan or a.mix):warn.append('No audio stream')
if a.old:
    old=next(s for s in probe(a.old.resolve(strict=True)) if s['codec_type']=='video')
    if old.get('nb_frames')!=v.get('nb_frames') or old['avg_frame_rate']!=v['avg_frame_rate']:warn.append('The old edit has a different timeline')
a.out.mkdir(parents=True,exist_ok=False)
w=180;h=round(w*v['height']/v['width'])
cmd=['ffmpeg','-v','error','-xerror','-i',str(src),'-map','0:v:0','-vf',f'scale={w}:{h}:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
def frames():
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for k in range(1,n+1):
            data=proc.stdout.read(w*h*3)
            if len(data)!=w*h*3:raise ValueError(f'Truncated decode at frame {k}')
            yield k,np.frombuffer(data,'u1').reshape(h,w,3)
        if proc.stdout.read(1) or proc.wait():raise ValueError('Decode count mismatch')
rows=[];prev=None;freezes=[];start=None
for k,img in frames():
    y=img.astype('f')@np.array([.299,.587,.114],'f')
    delta=0 if prev is None else float(np.mean(abs(y-prev)))
    rows.append((k,ts[k-1],float(y.mean()),float(y.std()),delta))
    if k>1 and delta<.25:
        if start is None:start=k-1
    elif start is not None:
        if k-start>=max(3,round(fps*.15)):freezes.append([start,k-1])
        start=None
    prev=y
if start is not None and n+1-start>=max(3,round(fps*.15)):freezes.append([start,n])
with (a.out/'measurements.csv').open('w',newline='') as f:
    c=csv.writer(f);c.writerow(['frame','pts','brightness','contrast','absolute_change']);c.writerows(rows)
peaks=[]
for k,*_,d in sorted(rows[1:],key=lambda row:-row[-1]):
    if d<1 or len(peaks)>=20:break
    if all(abs(k-j)>fps*.16 for j in peaks):peaks.append(k)
picks={1,n,*plan.get('inspect',[])}
picks.update(int(np.searchsorted(ts,t))+1 for t in np.arange(ts[0],ts[-1],2.4))
picks.update(k for k in [1,7,25,61,106,151,180] if abs(fps-60)<.001)
for k in peaks+[t for pair in freezes for t in pair]:
    picks.update(range(k-2,k+3))
picks=sorted(k for k in picks if 1<=k<=n)
indices=set(picks)
for k,img in frames():
    if k in indices:Image.fromarray(img).save(a.out/f'F{k:06d}.jpg',quality=92)
def sound(file):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-']),'f')
corr=[]
if a.mix and audio:
    x,y=sound(src),sound(a.mix)
    if abs(len(x)-len(y))>16000/fps+512:warn.append('Audio sample count differs')
    for i in range(0,min(len(x),len(y)),16000):
        end=min(i+16000,len(x),len(y))
        if end-i>=800 and np.std(y[i:end])>1e-4:
            corr.append([i/16000,float(np.corrcoef(x[i:end],y[i:end])[0,1]) if np.std(x[i:end])>1e-6 else 0.])
    if any(z<.95 for _,z in corr):warn.append('Check the audio waveform and sync')
report=dict(width=v['width'],height=v['height'],frames=n,fps=fps,pts_start=float(ts[0]),pts_last=float(ts[-1]),audio=bool(audio),near_still=freezes,largest_changes=peaks,review=len(picks),warnings=warn,audio_corr=corr)
(a.out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
def url(path):return html.escape(quote(os.path.relpath(path.resolve(),a.out.resolve())))
cards=''.join(f'<button onclick="go({k-1})"><img loading="lazy" src="F{k:06d}.jpg">{ts[k-1]:.3f} s · F{k}</button>' for k in picks)
videos=f'<video src="{url(src)}" controls playsinline></video>'
if a.old:videos+=f'<video src="{url(a.old)}" controls muted playsinline></video>'
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Roblox Shorts · Frames</title>
<style>body{background:#0a1626;color:#eff9ff;font:15px system-ui;margin:2%}aside{position:sticky;top:0;background:#0a1626;padding:.6em 0}video{max-width:46%;max-height:50vh}button{background:#193652;color:white;border:0;padding:.6em;cursor:pointer;margin:.2em}button:hover{background:#157470}img{width:100%;display:block;margin-bottom:.4em}section{display:grid;grid-template-columns:repeat(auto-fill,minmax(126px,1fr))}output{color:#8ceada}</style>
<aside><div>VIDEOS</div><button onclick="go(pos()-1)">←</button><button onclick="go(pos()+1)">→</button><button onclick="v.playbackRate=v.playbackRate===1 ? 0.5 : 1;this.textContent=v.playbackRate+'×'">1×</button><output id="tc"></output></aside>
<p>The pictures come from the first video. Choose a frame to move the open videos to that time. Frame numbers start at one.</p><section>CARDS</section>
<script>const t=TIMES,vs=[...document.querySelectorAll('video')],v=vs[0];
function pos(){let i=0,j=t.length;while(i<j){let m=(i+j)>>1;if(t[m]<=v.currentTime+.00005)i=m+1;else j=m}return Math.max(0,i-1)}
function go(i){i=Math.max(0,Math.min(i,t.length-1));for(let z of vs){z.pause();z.currentTime=t[i]+.0001}}
document.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();go(pos()+(e.key==='ArrowRight'?1:-1))}};
function tick(){document.getElementById('tc').textContent=v.currentTime.toFixed(3)+' s · F'+(pos()+1);requestAnimationFrame(tick)}tick()</script></html>"""
(a.out/'Review.html').write_text(page.replace('TIMES',json.dumps(ts.tolist())).replace('CARDS',cards).replace('VIDEOS',videos))
print(n,'frames',len(picks),'samples',warn)
if warn:raise SystemExit(2)
