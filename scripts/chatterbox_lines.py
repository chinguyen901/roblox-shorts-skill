"""Chatterbox worker for voice.py: one WAV per script line, model loaded once. Runs inside the Chatterbox venv.

python chatterbox_lines.py <shorts-studio scripts folder> <job.json>

job.json: [{"text": "...", "ref": "speaker.wav" or null, "out": "line.wav", "seed": 7}, ...]
The Windows loader fix and the speech-to-text check come from tts_chatterbox.py in that folder.
"""
import json, os, sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

sys.path.insert(0, sys.argv[1])
import tts_chatterbox as studio

if os.name == 'nt':
    studio.read_weights_without_mmap()   # must run before chatterbox is imported
from chatterbox.tts import ChatterboxTTS

jobs = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
model = ChatterboxTTS.from_pretrained(device='cuda' if torch.cuda.is_available() else 'cpu')
builtin = model.conds   # generate() replaces conds when given a speaker file
ear = studio.checker()
for i, job in enumerate(jobs, 1):
    if Path(job['out']).exists():   # kept from a run that crashed part-way
        continue
    kw = dict(exaggeration=.6, cfg_weight=.45, temperature=.8)
    if job['ref']:
        kw['audio_prompt_path'] = job['ref']
    else:   # a previous line's speaker must not carry over to the built-in voice
        model.conds = builtin
    best, share = None, -1.
    for take in range(4):   # redo a garbled take with another seed, keep the clearest
        torch.manual_seed(job['seed'] + 1000 * take)
        y = model.generate(job['text'], **kw).squeeze(0).detach().cpu().numpy().astype(np.float32)
        got = studio.heard_share(ear, y, model.sr, job['text']) if ear else 1.
        if got > share:
            best, share = y, got
        if share >= .85:
            break
    sf.write(job['out'] + '.part', best, model.sr, format='WAV', subtype='FLOAT')
    os.replace(job['out'] + '.part', job['out'])
    print(f'[{i}/{len(jobs)}] {job["text"][:60]}', flush=True)
    if share < .85:
        print(f'  CHECK BY EAR (heard {share:.0%}):', job['text'], flush=True)
