exec((P/'Source/poses.py').read_text(encoding='utf-8'))
credit="""Roblox R6 [Rigged] • youK197_YT (shown on Sketchfab as p0x38 in December 2026)
https://sketchfab.com/3d-models/roblox-r6-rigged-fd308c3375a94116b5958085ee6d77b8
CC BY-SA 4.0 • https://creativecommons.org/licenses/by-sa/4.0/
Changes • Six characters, R6 pose setup, UV maps, original face and outfit textures, accessories and expression drivers.
The adapted characters are shared under the same licence.
"""
if custom:credit=custom+'\nChanges • Six characters, R6 pose setup, UV maps, original face and outfit textures, accessories and expression drivers.\n'
def save(path):
 b.ops.object.select_all(action='DESELECT')
 ctx.view_layer.objects.active=rigs[0];rigs[0].select_set(True)
 for a in ctx.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active
   sp.overlay.show_overlays=False
   sp.shading.type='MATERIAL';sp.shading.studio_light='studio.exr' if 'studio.exr' in [k.name for k in ctx.preferences.studio_lights] else sp.shading.studio_light
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=7
  if a.type=='PROPERTIES':a.spaces.active.context='OBJECT'
 sc.render.filepath='//Previews/';sc.cycles.samples=32
 t=D.texts.new('01 • HOW TO USE')
 t.write('Select the RIG object of a character in the Outliner.\nObject Properties > Custom Properties > Expression. Enter a whole number from 0 to 29.\nHover over it and press I to add a keyframe. Press Ctrl+Tab for poses.\nTo see the bones, turn on overlays with Shift+Alt+Z and, if needed, enable In Front.\n\n'+'\n'.join(f'{k:02}   {title}'for k,title in enumerate(titles))+'\n\n'+credit)
 for img in D.images:
  if img.packed_file:img.filepath='//'+('../' if path.parent.name=='Models' else '')+'Textures/'+img.name
 for k in list(D.collections):
  if not k.objects and not k.children:D.collections.remove(k)
 ctx.view_layer.update()
 b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
if solo is not None:
 layout([0],1,1080,1220,2.18)
 C.location=(0,-14,2.72);aim(C,(0,0,scales[solo]*2.65))
 sc.name=names[solo]+' • R6'
 save(P/'Models'/(names[solo]+'.blend'))
else:
 sc.name='Roblox R6 • Cast'
 (P/'CREDITS.txt').write_text(credit,encoding='utf-8')
 if 'beauty' in sys.argv:
  sc.cycles.samples=18
  family();render('Family.png')
  clear()
  layout([5,3,1,0,2,4],1.53,2400,675,9.46)
  render('Cast.png')
  clear()
  layout([1,0,2],1.44,1650,600,4.45)
  C.location=(0,-14,2.18);aim(C,(0,0,1.424))
  for j,k in enumerate([12,10,6]):
   rigs[j]['Expression']=k;rigs[j].update_tag()
  render('Reactions.png')
  clear()
 C.location=(0,-14,3.33);aim(C,(0,0,.985))
 layout([5,3,1,0,2,4],1.53,2400,675,9.46)
 save(P/'Cast.blend')
