import bpy as b, mathutils as mu, json, sys,os
from math import *
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent
names,titles,skin=json.load(open(P/'Source/data.json'))
b.ops.wm.read_factory_settings(use_empty=True)
D=b.data;ctx=b.context;sc=ctx.scene
ctx.preferences.filepaths.save_version=0
src=os.environ['ROBLOX_R6_GLB']
custom=os.environ.get('ROBLOX_CREDIT')
b.ops.import_scene.gltf(filepath=src)
arm0=next(o for o in sc.objects if o.type=='ARMATURE')
body0=D.objects['Object_19'];head0=D.objects['Object_18']
for ob in [body0,head0]:
 ob.data.update()
 ob.data.materials.clear()
 uv=ob.data.uv_layers.new(name='CastUV')
 ob.data.uv_layers.active=uv;uv.active_render=True
 for f in ob.data.polygons:
  if ob==head0:
   f.use_smooth=True
   for li in f.loop_indices:
    x,y,z=ob.data.vertices[ob.data.loops[li].vertex_index].co
    a=atan2(x,-y)
    U=max(.009,min(.991,.5+a/2.86)) if f.center.y<0 else .012
    V=max(.009,min(.991,.5+(z-2.51)/1.38))
    if f.center.y>=0:V=.955
    uv.data[li].uv=U/6,V/5
  else:
   g=ob.vertex_groups[ob.data.vertices[f.vertices[0]].groups[0].group].name
   j=0 if 'Torso' in g else 1 if 'Arm' in g else 2
   a=1 if 'Left' in g else -1;cx=a*[0,1.5,.5][j];cz=[1,1,-1][j]
   norm=f.normal;side=3 if abs(norm.z)>.71 else (2 if abs(norm.x)>.71 else int(norm.y>0))
   for li in f.loop_indices:
    x,y,z=ob.data.vertices[ob.data.loops[li].vertex_index].co
    u=.5+(x-cx)/(1 if j else 2)
    if j==2 and a<0:u=1-u
    if side==1:u=1-u
    if side==2:u=.5+y*(1 if norm.x>0 else -1)
    v=.5+(z-cz)/2
    if side==3:v=(.75 if norm.z>0 else .25)+y*.464
    uv.data[li].uv=(side+.009+.982*u)/4,(2-j+.009+.982*v)/3
for o in list(sc.objects):
 if o not in [arm0,head0,body0]:D.objects.remove(o,do_unlink=True)
arm0.parent=None;arm0.matrix_world=Matrix.Identity(4)
for p in arm0.pose.bones:p.matrix_basis=Matrix.Identity(4)
for o in (head0,body0):
 o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4)
 for mod in list(o.modifiers):o.modifiers.remove(mod)
for o in (head0,body0,arm0):
 for c in list(o.users_collection):c.objects.unlink(o)
def col(h):
 vals=[k/255 for k in bytes.fromhex(h.strip('#'))]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in vals)+(1,)
def material(name,h,rough=.65,metal=0):
 if D.materials.get(name):return D.materials[name]
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=col(h)
 bs=next(node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=col(h);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 bs.inputs['Specular IOR Level'].default_value=.23
 return m
def texture(face):
 name=who+('_Face' if face else '_Outfit')
 m=material(name,skin[n] if face else '#286391',.7)
 nt=m.node_tree;mk=nt.nodes.new;link=nt.links.new
 bs=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED')
 tx=mk('ShaderNodeTexImage');tx.location=(-410,310);tx.image=D.images.load(str(P/'Textures'/(name+'.png')));tx.image.pack();tx.extension='EXTEND'
 uv=mk('ShaderNodeUVMap');uv.uv_map='CastUV';uv.location=(-1060,330)
 v=uv.outputs[0]
 if face:
  add=mk('ShaderNodeVectorMath');add.operation='ADD';add.location=(-640,330)
  link(v,add.inputs[0]);v=add.outputs[0];add.label='30 expressions • RIG > Expression'
  for ix,expr in enumerate(['(k%6)/6','(4-floor(k/6))/5']):
   dr=add.inputs[1].driver_add('default_value',ix).driver
   var=dr.variables.new();var.name='k';var.type='SINGLE_PROP';var.targets[0].id=arm;var.targets[0].data_path='["Expression"]'
   dr.expression=expr
 link(v,tx.inputs[0]);link(tx.outputs['Color'],bs.inputs['Base Color']);nt.nodes.active=tx
 return m
def move(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 group.objects.link(o)
def finish(o,id,color,bone):
 o.name=who+' • '+id;move(o)
 if isinstance(color,str):color=material('Color '+color,color)
 o.data.materials.append(color)
 if bone:
  mat=o.matrix_basis.copy();o.parent=arm;o.parent_type='BONE';o.parent_bone=bone
  p=arm.data.bones[bone]
  o.matrix_parent_inverse=(p.matrix_local@Matrix.Translation((0,p.length,0))).inverted()
  o.matrix_basis=mat
 return o
H='Head_01';T='Torso_00';A='Left Arm_02'
def oval(id,pos,r,c,rot=(0,0,0),bone=H):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=18,radius=1,location=pos,rotation=rot)
 o=ctx.object;o.scale=r
 for p in o.data.polygons:p.use_smooth=True
 return finish(o,id,c,bone)
def solid(id,pos,size,c,rad=.03,bone=H,rot=(0,0,0),cyl=False):
 if cyl:b.ops.mesh.primitive_cylinder_add(vertices=64,radius=1,depth=2,location=pos,rotation=rot)
 else:b.ops.mesh.primitive_cube_add(size=2,location=pos,rotation=rot)
 o=ctx.object;o.data.transform(Matrix.Diagonal(Vector([s/2 for s in size]+[1])))
 if rad:
  mod=o.modifiers.new('Soft edge','BEVEL');mod.width=rad;mod.segments=3;mod.harden_normals=True
  o.modifiers.new('Normal','WEIGHTED_NORMAL')
 return finish(o,id,c,bone)
def strand(id,pts,r,c,bone=H):
 cv=D.curves.new(id,'CURVE');cv.dimensions='3D';cv.resolution_u=10;cv.bevel_depth=r;cv.bevel_resolution=3;cv.use_fill_caps=True
 sp=cv.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for v,co in zip(sp.bezier_points,pts):
  v.co=co[:3];v.handle_left_type=v.handle_right_type='AUTO'
  if len(co)>3:v.radius=co[3]
 o=D.objects.new(id,cv);return finish(o,id,c,bone)
gold=material('Brass','#ffb942',.33,.48)
navy='#122744';cream='#fff2ce';red='#cb3739';blue='#175bac'
def extras():
 if n==0:
  oval('Hood',(0,.424,1.84),(.904,.38,.43),blue,bone=T)
  for s in [-1,1]:
   strand('Collar',[(s*.23,-.54,1.66,.18),(s*.55,-.5,1.88,.88),(s*.682,-.15,1.96),(s*.65,.32,1.99)],.134,blue,T)
   strand('Drawstring',[(s*.53,-.59,1.845),(s*.49,-.58,1.56),(s*.42,-.55,1.33)],.021,cream,T)
   solid('Cord tip',(s*.42,-.55,1.31),(.052,.061,.118),gold,.016,T)
  solid('Zipper',(0,-.531,1.25),(.093,.057,.167),gold,.02,T)
 if n in (1,5):
  base,hi,shade=('#672f26','#904536','#452024') if n==1 else ('#c8bfc1','#f6ede3','#998f9a')
  oval('Hair • back',(0,.26,2.59),(.677,.526,.651),shade)
  oval('Hair • top',(0,.03,2.994),(.693,.667,.285),base)
  oval('Bun',(.12,.398,3.25),(.415,.414,.356),base)
  for j in range(4):
   oval('Bun strand',(.12+.19*cos(j*pi/2),.40+.195*sin(j*pi/2),3.28),(.234,.215,.314),base if j%2==0 else hi,(.36*sin(j*pi/2),.33*cos(j*pi/2),0))
  for s in [-1,1]:
   strand('Hair curl',[(.165,-.50,3.067,.67),(s*.32,-.49,2.994,1.1),(s*.565,-.249,2.817,.87),(s*.58,-.125,2.52,.37),(s*.579,-.205,2.387,.06)],.176,base)
   for d in [0,.065]:
    strand('Hair highlight',[(.14,-.625,3.067+d,.15),(s*.307,-.657,2.987+d),(s*.562,-.4,2.849+d,.8),(s*.668,-.199,2.666,.1)],.012,hi)
   oval('Earring',(s*.619,-.128,2.335),(.068,.064,.087),gold if n==1 else cream)
   if n==1:strand('Nape',[(s*.49,.28,2.83),(s*.558,.36,2.5),(s*.526,.36,2.23,.8),(s*.745,.293,2.11,.07)],.18,base)
  if n==1:
   strand('Scarf', [(-.69,-.15,1.97),(-.38,-.53,1.864),(.25,-.59,1.835),(.639,-.37,1.966)],.099,'#38aba8',T)
   strand('Scarf end',[(-.37,-.59,1.87),(-.29,-.606,1.67),(-.52,-.605,1.368,.4)],.104,'#238788',T)
   oval('Scarf clip',(-.37,-.635,1.831),(.098,.043,.098),gold,bone=T)
  else:
   strand('Pearl',[(.47*cos(q*pi/18),-.546,1.98-.55*sin(q*pi/18))for q in range(19)],.019,cream,T)
   for q in range(17):oval('Pearl',(.47*cos(q*pi/16),-.581,1.98-.55*sin(q*pi/16)),(.045,)*3,cream,bone=T)
 if n==2:
  oval('Knit beanie',(0,.045,3.022),(.65,.66,.414),navy)
  solid('Beanie • band',(0,-.003,2.978),(1.342,1.342,.26),'#1e3859',.076,cyl=True)
  for j in range(40):
   p=j*2*pi/40;strand('Rib',[(.668*cos(p),.668*sin(p),2.889,.33),(.674*cos(p),.674*sin(p),2.975),(.664*cos(p),.664*sin(p),3.069,.32)],.014,'#304765')
  solid('Label',(.278,-.625,2.99),(.21,.043,.176),'#d68a49',.016,H,(0,0,.418))
  for s in [-1,1]:strand('Collar',[(s*.271,-.548,1.632,.1),(s*.55,-.51,1.929),(s*.59,.25,2.01,.69)],.111,'#934117',T)
 if n==3:
  oval('Hair',(0,.042,3.024),(.66,.65,.28),'#322032')
  for k in range(11):
   p=k*2*pi/11;oval('Curl',(.486*cos(p),.48*sin(p),3.012+.077*sin(3*p)),(.208,.216,.174+.056*cos(4*p)),'#42242e' if k%3 else '#59302d')
  solid('Sweatband',(0,.02,2.905),(1.256,1.25,.127),'#f6d173',.02,cyl=True)
 if n==4:
  solid('Hat',(0,0,3.124),(1.586,1.514,.34),'#f6f3e8',.118,cyl=True)
  solid('Captain band',(0,0,2.987),(1.352,1.35,.237),navy,.045,cyl=True)
  oval('Visor',(0,-.482,2.883),(.636,.443,.064),navy)
  oval('Badge',(0,-.709,3.07),(.164,.055,.164),gold)
  oval('Badge centre',(0,-.76,3.07),(.129,.022,.129),navy)
  strand('Anchor',[(0,-.79,3.155),(0,-.79,2.994)],.015,gold)
  strand('Anchor',[(-.088,-.79,3.06),(0,-.79,2.996),(.088,-.79,3.06)],.015,gold)
  strand('Anchor',[(-.049,-.79,3.106),(.049,-.79,3.106)],.01,gold)
def bag():
 global group
 orig=group;group=D.collections.new('Dad • Bread');orig.children.link(group)
 brown='#cc8346'
 solid('Bag',(1.45,-.846,.18),(.86,.59,.955),brown,.035,A)
 solid('Fold',(1.45,-.846,.658),(.899,.63,.121),'#e3a962',.023,A)
 for i,x in enumerate([1.245,1.64]):
  oval('Loaf',(x,-.845,.826),(.187,.202,.57 if i else .425),'#e89a39' if i else '#d07b2e',(0,.18 if i else -.2,0),A)
  for z in [.827,.953,1.069]:
   xx=x+(z-.812)*(.2 if i else -.2)
   oval('Score',(xx,-1.023+(z-.827)*.159,z),(.13,.028,.042),'#ffdd8f',(0,-.406,0),A)
 for j in [-1,1]:solid('Bag trim',(1.45,-1.146,.144+j*.274),(.836,.018,.035),red,.006,A)
 strand('Wheat',[(1.45,-1.16,-.024),(1.45,-1.16,.31)],.012,cream,A)
 for j in range(3):
  for s in [-1,1]:oval('Ear of wheat',(1.45+s*.064,-1.154,.085+j*.082),(.04,.015,.081),cream,(0,s*.79,0),A)
 group=orig
rigs=[];groups=[];scales=[.267,.326,.351,.25,.34,.297]
initial=[4,1,1,19,5,29]
solo=int(sys.argv[-1]) if sys.argv[-1].isdigit() else None
for n,who in enumerate(names):
 if solo is not None and solo!=n:continue
 group=D.collections.new('R6 • '+who);sc.collection.children.link(group);groups.append(group)
 arm=arm0.copy();arm.data=arm0.data.copy();arm.rotation_mode="XYZ";arm.name=who+' | RIG';arm.data.name=who+' | R6';arm.data.display_type='STICK';arm.show_in_front=False
 group.objects.link(arm);rigs.append(arm);arm.location=(0,0,2*scales[n]);arm.scale=(scales[n],)*3
 for p in arm.data.bones:
  if '_end_' in p.name or 'root' in p.name:p.hide=True
 arm['Expression']=initial[n];arm.id_properties_ui('Expression').update(min=0,max=29,default=0,description='0–29 • '+', '.join(str(j)+' '+t for j,t in enumerate(titles)))
 arm['Credit']=custom or 'youK197_YT • Roblox R6 [Rigged] • CC BY-SA 4.0'
 for o0 in [head0,body0]:
  face=o0==head0;o=o0.copy();o.data=o0.data.copy();o.parent=arm;group.objects.link(o)
  o.name=who+(' | Face' if face else ' | Outfit');o.data.name=o.name;o.data.materials.append(texture(face))
  if face and n==0:o.data.transform(Matrix.Translation((0,0,2))@Matrix.Scale(1.13,4)@Matrix.Translation((0,0,-2)))
  md=o.modifiers.new('R6','ARMATURE');md.object=arm
 extras()
 if n==2:bag()
 group.asset_mark()
 group.asset_data.description='Roblox R6 • '+who+' • Expression 0–29 • '+(custom or 'youK197_YT base model / CC BY-SA 4.0')
for o in [body0,head0,arm0]:D.objects.remove(o,do_unlink=True)
group=D.collections.new('Studio');sc.collection.children.link(group)
def link(o):group.objects.link(o);return o
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(pos,target,w):
 d=D.cameras.new('Portrait');o=link(D.objects.new('Portrait',d));o.location=pos;aim(o,target);d.type='ORTHO';d.ortho_scale=w;sc.camera=o;return o
def light(name,pos,power,size,c):
 d=D.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col(c)[:3];o=link(D.objects.new(name,d));o.location=pos;aim(o,(0,0,1))
light('Key',(-4,-4.5,6),615,5,'#fff1e5');light('Fill',(4,-3,3.8),275,4,'#d7e7ff');light('Rim',(1,2,4),780,3,'#fff3da')
sc.world=D.worlds.new('Sky');sc.world.color=(.37,.44,.57)
def backdrop():
 a=[(-30,0),(1.5,0)]+[(1.5+2*sin(q*pi/40),2-2*cos(q*pi/40))for q in range(1,21)]+[(3.5,20)]
 m=D.meshes.new('Backdrop');m.from_pydata([(x,y,z)for y,z in a for x in [-35,35]],[],[(k,k+1,k+3,k+2)for k in range(0,len(a)*2-2,2)]);o=link(D.objects.new('Backdrop',m));m.materials.append(material('Sea mist','#7897ab'))
 for p in m.polygons:p.use_smooth=True
backdrop()
C=cam((0,-14,3.33),(0,0,.985),4.64)
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.fps=60;sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
def layout(ids,step,w,h,span):
 for j,r in enumerate(rigs):
  groups[j].hide_render=j not in ids;groups[j].hide_viewport=j not in ids
  if j in ids:
   ix=ids.index(j);r.location.x=(ix-(len(ids)-1)/2)*step;r.rotation_euler.z=-r.location.x*.068
 C.data.ortho_scale=span;sc.render.resolution_x=w;sc.render.resolution_y=h
 ctx.view_layer.update()
def render(name):
 sc.render.filepath=str(P/'Previews'/name);b.ops.render.render(write_still=True)
if solo is None:layout([1,0,2],1.51,1050,558,4.72)
if 'preview' in sys.argv:
 render('Test.png')
else:
 exec((P/'Source/deliver.py').read_text(encoding='utf-8'))
