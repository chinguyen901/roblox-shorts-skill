"""Build a new six-character R6 cast from the matching Roblox R6 GLB."""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('glb',type=Path,help='Roblox R6 [Rigged] .glb, or a boneless R6 .blend (see convert_rig.py)')
p.add_argument('--credit',help='Credit line for the base model; needed for any model other than the Sketchfab one')
p.add_argument('out',type=Path,help='New folder for the cast')
import glob
def _blender():
    w=shutil.which('blender')
    if w:return w
    c=['/Applications/Blender.app/Contents/MacOS/Blender']+sorted(glob.glob('C:/Program Files/Blender Foundation/Blender*/blender.exe'),reverse=True)
    return next((x for x in c if os.path.exists(x)),c[0])
p.add_argument('--blender',default=_blender(),help='Path of the Blender executable')
p.add_argument('--solo',action='store_true',help='Also export six individual .blend files')
a=p.parse_args()
glb=a.glb.resolve(strict=True)
root=a.out.resolve()
root.mkdir(parents=True,exist_ok=False)
src=Path(__file__).resolve().parents[1]/'assets'/'source'
shutil.copytree(src,root/'Source',ignore=shutil.ignore_patterns('__pycache__'))
for d in ('Textures','Models','Previews'):
    (root/d).mkdir()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
env.pop('ROBLOX_CREDIT',None)
def run(cmd):
    subprocess.run(cmd,cwd=root,env=env,check=True)
credit=a.credit
if glb.suffix.lower()=='.blend':
    converted=root/'Source'/'model.glb'
    run([a.blender,'-b','--factory-startup','--python-exit-code','1','-P',str(Path(__file__).resolve().parent/'convert_rig.py'),'--',str(glb),str(converted)])
    credit=credit or f'Base model: {glb.name}, supplied by the user.'
    glb=converted
env['ROBLOX_R6_GLB']=str(glb)
if credit:env['ROBLOX_CREDIT']=credit
for script in ['faces.py','outfits.py']:
    run([sys.executable,'Source/'+script])
b=[a.blender,'-b','--factory-startup','-t','5','--python-exit-code','1','-P']
run(b+['Source/build.py','--','cast'])
if a.solo:
    for i in range(6):
        run(b+['Source/build.py','--',str(i)])
run(b+['Source/verify.py'])
