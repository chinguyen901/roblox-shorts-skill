from PIL import Image, ImageDraw, ImageFont
import numpy as np, subprocess as sp, cv2, wave, tempfile
cv2.setNumThreads(2)
import argparse,json
from pathlib import Path
ap=argparse.ArgumentParser(description='60 fps before/after reel with matching edits and 48 kHz stereo s16 PCM audio.')
for k in ['old','new','mix','ranges','out']:ap.add_argument(k,type=Path)
import os
FONT=next((f for f in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f)),'arialbd.ttf')
ap.add_argument('--font',default=FONT)
args=ap.parse_args()
seq=json.loads(args.ranges.read_text())
if args.out.exists() or not seq:ap.error('Supply a new file and at least one range')
srcs=[cv2.VideoCapture(str(p)) for p in (args.old,args.new)]
for cap in srcs:
 if not cap.isOpened() or abs(cap.get(cv2.CAP_PROP_FPS)-60)>.0001:ap.error('Expected two 60 fps sources')
 if not all(1<=a<b<=cap.get(cv2.CAP_PROP_FRAME_COUNT)+1 for a,b,_ in seq):ap.error('Invalid frame range')
fg='#e6f0ff'; mint='#76efcf';bg='#0a1524'
font=lambda size: ImageFont.truetype(args.font,size)
with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
 with wave.open(str(args.mix)) as src, wave.open(tmp.name,'wb') as out:
  if (src.getframerate(),src.getnchannels(),src.getsampwidth())!=(48000,2,2):ap.error('Use a 48000 stereo s16 WAV')
  out.setparams(src.getparams())
  for a,b,l in seq:
   src.setpos(800*(a-1));aud=np.frombuffer(src.readframes((b-a)*800),dtype='<i2').reshape(-1,2).astype(float)
   if len(aud)<800*(b-a):
    if 800*(b-a)-len(aud)>800:ap.error('Audio does not cover selected frames')
    aud=np.pad(aud,((0,800*(b-a)-len(aud)),(0,0)))
   ramp=np.linspace(0,1,300).reshape(-1,1);aud[:300]*=ramp;aud[-300:]*=ramp[::-1]
   out.writeframes(aud.astype('<i2').tobytes())
 p=sp.Popen(['ffmpeg','-loglevel','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1080x812','-framerate','60','-i','-','-i',tmp.name,'-c:v','libx264','-threads','5','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(args.out)],stdin=sp.PIPE)
 for j,(a,b,l) in enumerate(seq):
  im=Image.new('RGB',(1080,812),bg);d=ImageDraw.Draw(im)
  for x,col,lab in [(24,'#abbacd','BEFORE'),(552,mint,'AFTER')]:
   d.rounded_rectangle((x,22,x+7,44),3,fill=col);d.text((x+21,33),lab,font=font(22),fill=col,anchor='lm')
  d.text((24,775),l,font=font(25),fill=fg,anchor='lm')
  d.text((1056,775),f'{(a-1)//3600:02}:{(a-1)%3600/60:05.2f}    /    {j+1:02}  ·  {len(seq):02}',font=font(21),fill='#b6cbe4',anchor='rm')
  comp=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
  for cap in srcs:cap.set(cv2.CAP_PROP_POS_FRAMES,a-1)
  for i in range(a,b):
   for k,cap in enumerate(srcs):
    ok,v=cap.read();assert ok
    x=24+k*528
    ratio=min(504/v.shape[1],672/v.shape[0])
    w,h=round(v.shape[1]*ratio),round(v.shape[0]*ratio)
    left=x+(504-w)//2;top=63+(672-h)//2
    comp[top:top+h,left:left+w]=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA if k else cv2.INTER_CUBIC)
   comp[737:741,24:24+int(1032*(i-a+1)/(b-a))]=(207,239,118)
   p.stdin.write(comp.tobytes())
 p.stdin.close();assert p.wait()==0
