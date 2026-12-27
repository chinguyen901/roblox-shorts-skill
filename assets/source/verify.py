import bpy as b
from pathlib import Path
import math
from mathutils import Vector,Quaternion
P=Path(__file__).resolve().parent.parent
for file in [*sorted((P/'Models').glob('*.blend')),P/'Cast.blend']:
 b.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 ctx=b.context
 arms=[o for o in ctx.scene.objects if o.type=='ARMATURE']
 assert len(arms)==(1 if file.parent.name=='Models' else 6)
 for o in arms:
  who=o.name.split(' |')[0]
  head=b.data.objects[who+' | Face'];body=b.data.objects[who+' | Outfit']
  for ob in (head,body):
   assert ob.modifiers[0].object==o
   tx=next(k for k in ob.active_material.node_tree.nodes if k.type=='TEX_IMAGE')
   assert tx.image.packed_file and tx.image.size[0]>=2048,(who,tx.image.name)
  offset=next(k for k in head.active_material.node_tree.nodes if k.type=='VECT_MATH').inputs[1]
  for num in range(30):
   o['Expression']=num;o.update_tag();ctx.view_layer.update()
   u,v,z=offset.default_value
   assert abs(u-(num%6)/6)<1e-5 and abs(v-(4-num//6)/5)<1e-5,(who,num,u,v)
  for bn in ['Head_01','Torso_00','Left Arm_02','Right Arm_03','Left Leg_04','Right Leg_05']:
   mesh=head if bn=='Head_01' else body
   g=mesh.vertex_groups[bn].index
   v=max((x for x in mesh.data.vertices if x.groups[0].group==g),key=lambda x:(x.co-o.data.bones[bn].head_local).length)
   def get():return mesh.evaluated_get(ctx.evaluated_depsgraph_get()).data.vertices[v.index].co.copy()
   orig=get()
   pb=o.pose.bones[bn];pb.rotation_mode='QUATERNION';pb.rotation_quaternion=Quaternion((1,0,0),.45);ctx.view_layer.update()
   assert (orig-get()).length>.01,(who,bn)
   pb.rotation_quaternion=Quaternion();ctx.view_layer.update()
  print('OK',file.name,who,30,6)
print('PASSED')
