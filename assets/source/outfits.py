from faces import *
import numpy as np
def rgb(s):return np.array(bytes2(s),float)
def bytes2(s):return list(bytes.fromhex(s[1:]))
def tone(s,k):return '#%02x%02x%02x'%tuple(np.clip(rgb(s)*k,0,255).astype(int))
navy='#13233d';paper='#fff7e5';gold='#ffbf38';rust='#e04935'
rng=np.random.default_rng(57)
def patch(n,j,side):
 jacket=['#186bd6','#c73c45','#df7820','#009c81','#183452','#73518c'][n]
 pants=['#243757','#1c5359','#45323a','#18384f','#17263c','#453c61'][n]
 shoe=['#da4237','#79353a','#703a28','#10535d','#1f2332','#583c41'][n]
 trim=[gold,'#ffbd97',navy,paper,gold,'#ebb6be'][n]
 base=jacket if j<=1 else pants
 im=Image.new('RGB',(512,512),base);d=ImageDraw.Draw(im)
 def rect(x,y,a,b,col,rad=0,edge=None,w=3):d.rounded_rectangle((x,y,a,b),rad,col,outline=edge,width=w)
 def stroke(ps,color,w=4):d.line(ps,color,w,joint='curve')
 def circ(x,y,r,col,edge=None,w=3):d.ellipse((x-r,y-r,x+r,y+r),col,edge,w)
 def poly(ps,col):d.polygon(ps,col)
 def st(y,x=5,h=500): 
  for t in range(x,h,11):stroke([(t,y),(t+5,y)],tone(base,1.45),2)
 def mark(x,y,r):
  circ(x,y,r,navy,paper,3);circ(x,y,r-7,navy,trim,3)
  # lighthouse and rays
  poly([(x-8,y+13),(x-5,y-10),(x+5,y-10),(x+8,y+13)],paper)
  rect(x-6,y-16,x+6,y-10,gold);poly([(x-10,y-17),(x,y-24),(x+10,y-17)],rust)
  for s in [-1,1]:poly([(x+s*9,y-12),(x+s*22,y-17),(x+s*22,y-10)],gold)
  for yy in [y+13,y+19]:stroke([(x-18+t,yy+int(2*sin(t*.32)))for t in range(37)],'#56e6ea',3)
 if j==0:
  if n in [1,5]:
   for xx in range(6,510,13):stroke([(xx,0),(xx,512)],tone(base,.88),3)
  if n==0:
   rect(0,0,512,126,'#154793');rect(0,120,512,129,'#6fccff')
   rect(0,455,512,512,'#143775');rect(0,462,512,469,trim)
  if n==3:
   for a in range(-500,512,72):poly([(a,0),(a+28,0),(a+530,512),(a+502,512)],'#008e78')
   rect(0,460,512,512,pants)
  if side==0:
   if n!=3:
    half=[60,98,85,0,48,80][n];cut=135 if n!=4 else 206
    poly([(256-half,0),(256+half,0),(256+half//2,cut),(256,cut+34),(256-half//2,cut)],paper)
    for y in range(40,cut-5,30):
     if n!=4:rect(256-half+int(y*half/(cut*2)),y,256+half-int(y*half/(cut*2)),y+12,navy if n in (0,2) else '#257374')
    if n==4:poly([(231,0),(281,0),(264,34),(278,163),(256,201),(234,163),(248,34)],navy)
    for s in (-1,1):
     pts=[(256+s*half,0),(256+s*(half+57),0),(256+s*(half+31),78),(256+s*(half+55),96),(256,cut+40)]
     poly(pts,tone(jacket,.73));stroke(pts,tone(jacket,1.23),4)
    rect(245,cut+35,267,512,tone(base,.56));rect(252,cut+36,259,512,trim)
    if n==0:
     for yy in range(178,496,7):stroke([(248,yy),(262,yy)],navy,2)
     rect(245,170,268,199,trim,5,navy)
    for x in (103,409):
     if n!=4:
      rect(x-67,332,x+67,442,tone(jacket,.82),14,tone(jacket,.64),4);rect(x-69,322,x+69,360,tone(jacket,1.08),6,tone(jacket,.7),4);circ(x,345,7,trim);st(432,x-56,x+52)
     else:
      for y in (241,317,393):circ(256+(x-256)*.58,y,15,gold,'#916331',4)
    if n in (0,2,4):mark(402,197,41)
    if n in (1,5):
     for y in range(cut+47,485,66):circ(256,y,14,trim,navy,3);circ(256,y,4,base)
     for x in [67,440]:
      for y in [167,242]:
       for a in range(6):circ(x+13*cos(a*pi/3),y+13*sin(a*pi/3),7,trim)
       circ(x,y,6,gold)
   else:
    poly([(148,0),(256,105),(364,0)],paper);poly([(183,0),(256,66),(329,0)],skin[n]);mark(405,129,38)
    d.text((256,292),'7',font=ImageFont.truetype(BOLD,229),fill=paper,anchor='mm',stroke_width=5,stroke_fill='#075050')
   if n==4:
    for x in [69,444]:
     rect(x-56,0,x+56,44,'#11223c');rect(x-49,15,x+49,26,gold)
    for x,col in enumerate([rust,paper,gold,'#328fd0']):rect(74+x*18,173,91+x*18,199,col)
  if side==1:
   if n==3:
    d.text((256,75),'HARBOR',font=ImageFont.truetype(BOLD,65),fill=paper,anchor='mm')
    d.text((256,280),'7',font=ImageFont.truetype(BOLD,315),fill=paper,anchor='mm')
   else:
    stroke([(0,117),(256,157),(512,117)],tone(base,.62),6);st(180)
    if n==0:
     for y in [281,304,327]:stroke([(x,y+round(8*sin(x*.048)))for x in range(143,369)],paper,8)
    if n==4:rect(0,415,512,444,navy)
  st(487)
 if j==1:
  if n==0:rect(0,0,512,99,'#154793');rect(0,92,512,100,'#6fccff')
  for y in ([175,193] if n==3 else [338,363]):
   rect(0,y,512,y+11,trim)
  if n==4:
   for y in [283,310]:rect(0,y,512,y+10,gold)
  if n in [1,5]: 
   for x in range(0,512,19):stroke([(x,0),(x,380)],tone(base,.9),4)
  if side==2:
   rect(192,126,320,190,tone(base,.74),16,trim,5)
   for u in range(3):stroke([(214+u*29,172),(233+u*29,145)],trim,10)
  st(329);rect(0,210 if n==3 else 399,512,512,skin[n])
 if j==2:
  if n==3:
   rect(0,210,512,512,skin[n]);rect(0,277,512,512,paper)
   for y in [286,306]:rect(0,y,512,y+9,jacket)
  else:
   rect(0,15,512,34,tone(pants,.64));st(43)
   if side==0:stroke([(0,123),(75,103),(149,52)],tone(base,1.48),5)
   if side==1:rect(111,62,401,164,tone(pants,1.13),29,tone(base,.69),5);st(81,120,390)
   if side==2:
    for x in [219,245]:stroke([(x,0),(x,420)],tone(pants,1.43),7)
   for y in [221,346,373]:
    poly([(0,y),(240,y+10),(51,y+9)],tone(pants,.66))
  rect(0,390,512,512,shoe);rect(0,390,512,406,tone(shoe,.69));rect(0,479,512,512,paper);rect(0,496,512,502,navy)
  if side==0:
   for y in (417,437,457):
    for x in [141,371]:circ(x,y,13,navy)
    stroke([(140,y),(370,y)],paper,7)
  if side==2:poly([(75,444),(240,440),(399,410),(274,455),(105,457)],paper)
 if side==3:
  top=[jacket,jacket,pants][j];bot=[tone(jacket,.7),skin[n],'#22243a'][j];rect(0,0,512,255,top);rect(0,256,512,512,bot)
  if j==2:
   for y in range(278,500,39):stroke([(29,y),(256,y+15),(485,y)],'#494758',14)
 x=np.arange(512)[None,:];y=np.arange(512)[:,None]
 field=(.92+.09*np.sin((x+5)*pi/525)+.024*np.cos(y*.047)+.015*np.cos((x+y)*pi*.7))
 if side!=3:field+=.033*np.sin(.108*y+.008*x)*np.exp(-((y-340)/86)**2)
 return Image.fromarray(np.uint8(np.clip(np.array(im)*field[:,:,None]+rng.normal(0,1.8,(512,512,1)),0,255)))
for n,name in enumerate(names):
 out=Image.new('RGB',(2048,1536))
 for j in range(3):
  for side in range(4):out.paste(patch(n,j,side),(512*side,512*j))
 out.save('Textures/'+name+'_Outfit.png')
