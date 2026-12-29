"""Encode the MP4 of a classic-pipeline film: 30 fps frames + Film_Mix.wav + captions.ass.

classic_finish.py <frames dir> <mix.wav> <captions.ass> <out.mp4>"""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__)
for name in ('frames', 'mix', 'captions', 'out'):
    ap.add_argument(name, type=Path)
a = ap.parse_args()
if a.out.exists():
    sys.exit(f'{a.out} already exists')
a.out.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:     # the ass filter cannot take a Windows path with a drive colon
    shutil.copyfile(a.captions, Path(tmp) / 'captions.ass')
    part = a.out.with_suffix('.part.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-start_number', '1', '-i', str(a.frames.resolve() / '%06d.jpg'),
                    '-i', str(a.mix.resolve()), '-vf', 'ass=captions.ass', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(part.resolve())],
                   cwd=tmp, check=True)
    part.replace(a.out)
print(a.out)
