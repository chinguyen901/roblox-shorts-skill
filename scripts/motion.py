"""Blender 5.3 / R6 rig helpers. Import in a fresh scene, one take at a time."""
from math import *
from mathutils import Vector as V, Euler, Quaternion
def begin(camera, start, end, seed=1, impacts=()):
 global cam,lo,hi,C,shots,impulses
 if end < start or start<1: raise ValueError('Invalid frame range')
 cam,lo,hi,C,shots,impulses=camera,start,end,seed,{},list(impacts)
def key(o,f,props=('location','rotation_euler')):
 for prop in props:o.keyframe_insert(data_path=prop,frame=f)
def pose(r,bone,x,y,z,f=0):
 pb=r.pose.bones[bone];basis=pb.bone.matrix_local.to_3x3()
 pb.rotation_mode='QUATERNION';pb.rotation_quaternion=(basis.inverted()@Euler(tuple(radians(v)for v in (x,y,z))).to_matrix()@basis).to_quaternion()
 if f:key(pb,f,['rotation_quaternion'])
H='Head_01';R='Right Arm_03';A='Left Arm_02'
def act(o,f,x,y,z,a,face,head=(0,0,0),arms=(-8,-8),stride=0,spread=9,tilt=0):
 o.location=(x,y,z+2*o.scale.x);o.rotation_euler=(radians(tilt),0,radians(a));key(o,f)
 o['Expression']=face;key(o,f,['["Expression"]'])
 pose(o,H,*head,f)
 for i,bone in enumerate([R,A]):
  rot=arms[i];pose(o,bone,*(rot if type(rot)==tuple else (rot,spread*(1-2*i),0)),f)
 for i,bone in enumerate(['Right Leg_05','Left Leg_04']):pose(o,bone,stride*(2*i-1),0,0,f)
def face(o,*pairs):
 for f,k in pairs:o['Expression']=k;key(o,f,['["Expression"]'])
def shotRaw(f,p,target,lens,roll=0):
 cam.location=p;cam.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
 cam.rotation_euler.rotate_axis('Z',radians(roll));cam.data.lens=lens;key(cam,f);key(cam.data,f,['lens'])
def clamp(x):return max(0,min(1,x))
def ease(t):
 t=clamp(t);return t*t*(3-2*t)
def bell(f,c,w):return exp(-((f-c)/w)**2)
def wrap(a,b):return a+2*pi*round((b-a)/(2*pi))
def phases(x):return .5-.5*cos(pi*clamp(x))
def run(o,f,g,a,z,ang,expr,steps):
 # Swing and stance phases share a planted contact.
 delta=V(z)-V(a);tall=o.scale.x*2
 span=min(tall*.72,delta.length/steps*.72)
 amp=degrees(asin(span/tall))
 for j in range(steps*4+1):
  u=j/(4*steps);k=cos(pi*j/4)
  frame=round(f+(g-f)*u);v=V(a).lerp(V(z),u)
  v.z+=.062*abs(sin(pi*j/4))**2
  act(o,frame,*v,ang+4*k,expr,(-11,3*k,-4*k),(-8-44*k,-8+44*k),k*amp,13,8)
def camkey(f,p,t,l,roll=0):
 shots[f]=(V(p),V(t),l,radians(roll))
def fcs(o):
 return o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
def animateCam():
 # Use independent, continuous cubic position and aim splines inside each shot.
 ks=sorted(shots);parts=[]
 for i,f in enumerate(ks):
  if not i or f-ks[i-1]<=1:parts.append([])
  parts[-1].append(f)
 for seg in parts:
  if len(seg)==1:
   shotRaw(seg[0],*shots[seg[0]][:3],degrees(shots[seg[0]][3]));continue
  def arr(x):
   p,t,l,r=shots[x];return (*p,*t,l,r)
  last=None;N=len(seg)
  def slope(i,j):
   if i<0 or i>N-2:return 0
   return (arr(seg[i+1])[j]-arr(seg[i])[j])/(seg[i+1]-seg[i])
  def vel(i,j):
   if i==0:return slope(0,j)*.38
   if i==N-1:return slope(N-2,j)*.19
   a=slope(i-1,j);b=slope(i,j)
   if a*b<=0:return 0
   return 2*a*b/(a+b)
  for ix,(a,z) in enumerate(zip(seg,seg[1:])):
   L=z-a;t0=arr(a);t1=arr(z)
   start=[vel(ix,j)*L for j in range(8)];stop=[vel(ix+1,j)*L for j in range(8)]
   for f in range(a,z+1):
    u=(f-a)/L
    q=[t0[j]+(t1[j]-t0[j])*ease(u)+u*(1-u)*((1-u)*start[j]-u*stop[j]) for j in range(8)]
    p=V(q[:3]);t=V(q[3:6]);travel=max(.5,min(5,(t-p).length))
    env=sin(pi*(f-seg[0])/(seg[-1]-seg[0]))**2
    p.x+=.009*travel*sin(f*.044)*env;p.z+=.006*travel*sin(f*.057)*env
    for center,magnitude in impulses:
     if 0<f-center<31:
      h=f-center;p.z+=magnitude*travel*sin(h*.44)*exp(-h*.112)
    rot=(t-p).to_track_quat('-Z','Y').to_euler()
    rot.rotate_axis('Z',q[7])
    if last:rot.make_compatible(last)
    last=rot.copy()
    cam.location=p;cam.rotation_euler=rot;cam.data.lens=q[6];key(cam,f);key(cam.data,f,['lens'])
 for owner in (cam,cam.data):
  if not owner.animation_data:continue
  for fc in fcs(owner):
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def life(o,index,protected=(),plant=True):
 # Read the authored performances, preserve the impacts and add delayed follow-through.
 if not o.animation_data or not o.animation_data.action:return
 name=o.name.split(' |')[0]; curves={(ch.data_path,ch.array_index):ch for ch in fcs(o)}
 def get(k,f,d):
  return tuple(curves[k,i].evaluate(f) if (k,i)in curves else defv for i,defv in enumerate(d))
 bones=[H,R,A,'Right Leg_05','Left Leg_04','Torso_00']
 binds={n:o.pose.bones[n].bone.matrix_local.to_3x3().to_quaternion()for n in bones}
 def raw(n,f):
  q=Quaternion(get('pose.bones["'+n+'"].rotation_quaternion',f,(1,0,0,0)));q.normalize();return q
 def pulse(f):return sin(f*.071+1.72*index)
 phi=index*2.95+C
 marks=[]
 import random as ran
 rand=ran.Random(index*15+C*13)
 f=lo+rand.randint(41,138)
 while f<hi-10:marks.append(f);f+=rand.randint(153,266)
 def atten(f):return min([1]+[max(.08,clamp(max(l-f,f-h,0)/14))for l,h in protected])
 for (target,axis),curve in curves.items():
  if 'Expression' in target:
   for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
   curve.update()
 angles=[];ch=curves.get(('rotation_euler',2))
 if ch:
  for kp in ch.keyframe_points:
   q=kp.co[1]
   if angles:
    v=wrap(q,angles[-1]);kp.co.y=v
   angles.append(kp.co.y)
  ch.update()
 # Original keys are replaced with a sampled pass. Preserve a copy of the source for re-editing.
 ta=o.animation_data.action;ta.name=name+' • Key poses';ta.use_fake_user=True
 o.animation_data_clear();o.rotation_mode='XYZ'
 phase=phi;last={};prev=None
 for f in range(lo,hi+1):
  m=atten(f);breath=sin(f*.047+phase)+.26*sin(f*.109+phase)
  expr=round(get('["Expression"]',f,(4,))[0])
  if expr in [0,1,2,4,5,6,8,11,16,22,23,29] and any(0<=f-t<5 for t in marks) and m>.9:expr=18
  if expr!=prev:
   o['Expression']=expr;key(o,f,['["Expression"]']);prev=expr
  if (f-lo)%3 and f<hi:continue
  loc=V(get('location',f,o.location));rot=Euler(get('rotation_euler',f,(0,0,0)))
  rv=rot.to_quaternion()
  qts={}
  for n in bones:
   delay=.75 if n in (R,A) else 0
   if m<.4:delay=0
   t=f-delay
   rawq=raw(n,t)
   smooth=raw(n,t-2).slerp(raw(n,t+2),.5)
   rawq=rawq.slerp(smooth,.28)
   if n==H:xyz=(1.65*breath,1.43*sin(f*.059+phi),2.35*sin(f*.042+phi)+1.05*sin(f*.14))
   elif n in (R,A):
    k=1 if n==R else -1;xyz=(3.4*sin(f*.066+phi+1.24*k),k*2.38*breath,2.6*pulse(f))
   elif n=='Torso_00':xyz=(1.86*breath,1.54*sin(f*.051+phi),2.7*sin(f*.039+phi))
   else:xyz=(0,0,0)
   bq=binds[n];extra=Euler(tuple(radians(k*m)for k in xyz)).to_quaternion()
   qts[n]=bq.inverted()@extra@bq@rawq
  # Keep the sole of the lowest leg on the ground, including weight shifts.
  if plant:
   bottom=99
   world=rv@binds['Torso_00']@qts['Torso_00']@binds['Torso_00'].inverted()
   for n,k in [('Right Leg_05',-1),('Left Leg_04',1)]:
    zmat=(world@binds[n]@qts[n]@binds[n].inverted()).to_matrix()
    bottom=min(bottom,(world@V((k*.5,0,0))).z-2*zmat[2][2]-.5*(abs(zmat[2][0])+abs(zmat[2][1])))
   loc.z+=o.scale.z*(-2-bottom)
  o.location=loc;o.rotation_euler=rot;key(o,f)
  for n,q in qts.items():
   if n in last and q.dot(last[n])<0:q.negate()
   last[n]=q.copy();pb=o.pose.bones[n];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q;key(pb,f,['rotation_quaternion'])
 o.animation_data.action.name=name+' • Performance'
 for fc in fcs(o):
  if 'Expression' in fc.data_path:
   for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
   fc.update()
