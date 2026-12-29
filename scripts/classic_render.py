"""Render sections of a classic-pipeline film (see dashboard/prompts/classic_contract.md), skipping finished ones.

classic_render.py <project> <cast.blend> <final|stills> <out dir> --blender <exe> [--sections A,B]
Safe to stop and run again: a section whose frames all exist is skipped, and film.py skips single frames."""
import argparse, json, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('project', type=Path)
ap.add_argument('cast', type=Path)
ap.add_argument('mode', choices=['final', 'stills'])
ap.add_argument('out', type=Path)
ap.add_argument('--blender', required=True)
ap.add_argument('--sections', default='')
a = ap.parse_args()
scripts = Path(__file__).resolve().parent
a.project, a.cast = a.project.resolve(), a.cast.resolve()      # Blender runs inside the project folder
timeline = json.loads((a.project / 'timeline.json').read_text(encoding='utf-8'))
want = a.sections.split(',') if a.sections else [s[0] for s in timeline['sections']]
failed = []
for name, first, last in timeline['sections']:
    if name not in want:
        continue
    frames = range(first // 2 + 1, (last - 1) // 2 + 2)
    if a.mode == 'final' and all((a.out / f'{n:06d}.jpg').exists() for n in frames):
        print(f'SECTION {name}: already rendered', flush=True)
        continue
    log = a.project / 'logs' / f'{name}.{a.mode}.log'
    log.parent.mkdir(exist_ok=True)
    print(f'SECTION {name}: rendering', flush=True)
    for attempt in (1, 2):      # Blender's GPU driver can crash now and then, mostly when memory is low
        with log.open('w', encoding='utf-8') as f:
            code = subprocess.run([a.blender, '-b', str(a.cast), '--python-exit-code', '1', '-P', 'film.py', '--',
                                   str(scripts), name, a.mode, str(a.out.resolve())],
                                  cwd=a.project, stdout=f, stderr=subprocess.STDOUT).returncode
        if not code or attempt == 2:
            break
        print(f'SECTION {name}: Blender stopped ({code}), trying once more', flush=True)
    if code:
        lines = log.read_text(encoding='utf-8', errors='replace').splitlines()
        print(f'SECTION {name} FAILED\n' + '\n'.join(lines[-15:]), flush=True)
        failed.append(name)
    else:
        print(f'SECTION {name}: done', flush=True)
sys.exit(1 if failed else 0)
