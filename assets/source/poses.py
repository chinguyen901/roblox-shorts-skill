def pose(j,bone,x=0,y=0,z=0):
 pb=rigs[j].pose.bones[bone]
 basis=pb.bone.matrix_local.to_3x3()
 pb.rotation_mode='QUATERNION'
 pb.rotation_quaternion=(basis.inverted()@mu.Euler(tuple(radians(t)for t in (x,y,z))).to_matrix()@basis).to_quaternion()
def clear():
 for k,rig in enumerate(rigs):
  for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
  rig['Expression']=initial[k];rig.update_tag()
 ctx.view_layer.update()
def family():
 layout([1,0,2],1.51,1550,864,4.8)
 for j,k in enumerate([2,1,1]):
  rigs[j]['Expression']=k;rigs[j].update_tag()
 pose(1,H,10,8,-14);pose(2,H,8,-8,16);pose(0,H,-14,-6,22)
 pose(0,'Right Arm_03',-27,13,-6);pose(0,A,-43,-13,5)
 pose(2,A,-26,-5,-5);pose(2,'Right Arm_03',-12,7,-5)
 pose(1,A,-14,-9,2);pose(1,'Right Arm_03',-8,8,0)
 ctx.view_layer.update()
