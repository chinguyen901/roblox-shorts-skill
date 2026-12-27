from PIL import Image,ImageDraw,ImageFont
import os as _os
def _find_bold():
    for f in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if _os.path.exists(f):return f
    return 'arialbd.ttf'
BOLD=_find_bold()
from math import *
from pathlib import Path
import json
names=['Kid','Mom','Dad','Friend','Captain','Passenger']
skin=['#fff6e8','#ffe5d3','#f9ddbb','#c58b64','#e6b591','#fff0df']
titles='Neutral|Smile|Joy|Laugh|Curious|Suspicious|Surprised|Shocked|Worried|Scared|Scream|Sad|Teary eyes|Crying|Tears of joy|Angry|Determined|Straining|Eyes closed|Wink|Look left|Look right|Look up|Look down|Talk A|Talk E|Talk O|Talk M|Call out|Relief'.split('|')
json.dump([names,titles,skin],open('Source/data.json','w'),ensure_ascii=False)
ink='#201b2b'; white='#fffdfa';lip='#501d32';pink='#fb727e';blue='#4bcaf5'
def face(n,k):
 im=Image.new('RGB',(1024,1024),skin[n]);d=ImageDraw.Draw(im)
 def ov(x,y,a,b,f=ink,l=None,w=4):d.ellipse(tuple(round(i*2) for i in (x-a,y-b,x+a,y+b)),fill=f,outline=l,width=w*2)
 def line(ps,c=ink,w=6):
  d.line([(round(x*2),round(y*2))for x,y in ps],fill=c,width=w*2,joint='curve')
  for x,y in [ps[0],ps[-1]]:ov(x,y,w/2,w/2,c)
 def q(a,b,c,col=ink,w=6):
  line([tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c))for t in [j/30 for j in range(31)]],col,w)
 def poly(pts,col):d.polygon([(round(x*2),round(y*2)) for x,y in pts],fill=col)
 if n in (2,4):
  hair=['','','#543332','','#66616c'][n]
  for s in [-1,1]:
   poly([(256+s*x,y)for x,y in [(215,220),(178,236),(152,297),(134,282),(124,330),(111,323),(77,377),(0,410),(0,499),(182,484)]],hair)
   for j in range(5):line([(256+s*(105+j*10),379-j*9),(256+s*(101+j*10),389-j*9)],'#936450' if n==2 else '#ccc1ae',3)
  ov(256,425,111,54,hair)
  for j in range(-3,4):line([(256+j*22,402-abs(j)*4),(256+j*21,412-abs(j)*4)],'#946759' if n==2 else '#e2d4c9',3)
 for s in [-1,1]:
  x=256+s*(74 if n!=3 else 79);y=239 if n!=2 else 231
  blush=['#ffbd9e','#f8ad9f','#e8a57d','#ad634b','#d99372','#fec3ac'][n]
  ov(x+s*31,302,27,10,blush)
  if n in (0,3):
   for u,v in [(21,299),(33,305),(42,295)]:ov(x+s*u,v,3,3,'#b96a4c' if n==0 else '#804638')
  if n==5:ov(x,y,67,64,'#fff1dc','#784343',7);line([(251,232),(261,232)],'#784343',7)
  if k in [3,14,17,18,29] or (k==19 and s==1):
   if k==17:line([(x+s*38,y-18),(x-s*30,y+5),(x+s*38,y+20)],ink,9)
   else:q((x-35,y),(x,y+(39 if k in (18,29) else -48)),(x+35,y),ink,9)
  else:
   r=52 if k in (6,7,9,10,28) else (37 if k in (5,15,16) else 44)
   rx=r*1.02
   ov(x,y,rx,r,white,ink,6)
   u,v={20:(-24,0),21:(24,0),22:(0,-24),23:(0,24),4:(-12,-7),5:(14,-2),8:(-5,5),11:(0,12)}.get(k,(0,0))
   rr=9 if k in (7,10) else 26 if k in (12,13,14) else 18 if n in (1,3) else 16
   ov(x+u,y+v,rr,rr+2,ink);ov(x+u-4,y+v-6,rr*.29,rr*.29,white)
   if n==1:
    q((x-42,y-13),(x,y-75),(x+42,y-13),ink,7);line([(x+s*33,y-26),(x+s*48,y-35)],ink,6)
  if k in (12,13,14):
   yy=y+30 if k!=14 else y+4
   ov(x,yy,31,9,blue);ov(x-5,yy,17,3,white)
   if k!=12:
    q((x+s*24,yy),(x+s*30,yy+46),(x+s*42,yy+85),blue,14);ov(x+s*42,yy+86,9,13,blue);line([(x+s*25,yy+7),(x+s*30,yy+39)],white,3)
  sy=170 if n!=5 else 156
  if k in (9,10,6,7,28):sy-=19
  a,b,c=sy,sy-11,sy
  if k in (8,9,10,11,12,13,14,28,29):a-=24;c+=16
  if k in (15,16,17):a+=30;c-=20;b+=12
  if k in (4,5,19):
   a+=s*19;b+=s*27;c+=s*19
  if k in (6,7):b-=27
  brow=['#302434','#5a3029','#4b302d','#33212b','#625557','#97726a'][n]
  q((x-s*33,a),(x,b),(x+s*35,c),brow,[7,7,13,8,15,6][n])
 Y=337 if n not in (2,4) else 327
 if k in (0,18,20,21,22,23,27):q((227,Y),(256,Y+(9 if k!=27 else -4)),(285,Y),ink,7)
 elif k in (1,4,16,19,29):q((205,Y-10),(255,Y+38),(307,Y-(24 if k in (4,16) else 10)),ink,8)
 elif k in (2,14,25):
  pts=[(256+t,Y-15+round(4*cos(t*.024))) for t in range(-65,66)]+[(256+t,Y-15+round(53*cos(t*.024)))for t in range(65,-66,-1)]
  poly(pts,white);line(pts+[pts[0]],ink,7)
  if k==25:line([(208,Y+6),(304,Y+6)],lip,4)
 elif k in (5,8,11,12):
  if k==8:line([(219,Y+4),(241,Y-4),(263,Y+4),(280,Y-4),(296,Y+3)],ink,7)
  else:q((218,Y+6),(254,Y-23),(295,Y+(0 if k==5 else 6)),ink,8)
 elif k in (9,15,17):
  d.rounded_rectangle((406,2*(Y-17),618,2*(Y+15)),18,fill=white,outline=ink,width=12)
  line([(210,Y),(302,Y)],ink,4)
  for x in [235,270]:line([(x,Y-10),(x,Y+9)],'#94707a',3)
 elif k in (6,7,26):ov(256,Y,21 if k!=7 else 34,24 if k==6 else 37,lip,ink,7)
 else:
  a,b={3:(65,40),10:(54,56),13:(45,34),24:(39,26),28:(46,41)}[k]
  ov(256,Y,a,b,lip,ink,7);ov(256,Y+b*.47,a*.62,b*.31,pink)
  if k in (3,10,28):ov(256,Y-b*.57,a*.60,b*.19,white)
 return im.resize((512,512),Image.Resampling.LANCZOS)
if __name__=='__main__':
 for n,name in enumerate(names):
  atlas=Image.new('RGB',(3072,2560));guide=Image.new('RGB',(1440,1420),'#12202e');g=ImageDraw.Draw(guide)
  for k,t in enumerate(titles):
   img=face(n,k);atlas.paste(img,(512*(k%6),512*(k//6)))
   x=k%6*240;y=k//6*284
   guide.paste(img.resize((224,224)),(x+8,y+8))
   g.text((x+13,y+240),f'{k:02d}   {t}',fill='white',font=ImageFont.truetype(BOLD,20))
  atlas.save('Textures/'+name+'_Face.png');guide.save('Previews/'+name+'_Expressions.jpg',quality=92)
