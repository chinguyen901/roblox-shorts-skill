# Town look (`town-kit/`)

An add-on to `roblox-story-kit/` for "In this town ..." Shorts. The user approved this look on the 13-second sample "Light Bulb Town", so use it for new films of this kind unless they ask for something else. Everything in it was made for this repository; the font is [Montserrat](../town-kit/fonts/OFL.txt) (OFL).

| File | What it does |
|---|---|
| `town.py` | Import in `shots.py`: `street`, `store`, `tree`, `day`, `dark`, `person`, `townie2`, `hero`, `sister`, `baker`, `hair`, `dress`, `bulb`, `step` |
| `setkit.py` | Blocks for the film's own places (`places.py`): see [backgrounds](backgrounds.md) |
| `scenes.py` | Fifteen more backgrounds, one call each: see [backgrounds](backgrounds.md) |
| `town_voice.py` | `script.txt` → Kokoro narration and a time for every word |
| `town_sounds.py` | Synthesised effects (`ding whoosh boom thud pop clink powerdown sparkle`) and an original music bed |
| `town_render.py` | Stills and final frames. Skips finished frames, so it can be stopped and restarted |
| `town_finish.py` | One-word captions and the 1080×1920 MP4 |
| `example/light_bulb/` | The approved sample: script, shots and word times |
| `example/light_bulb_full/` | The one-minute story: 52 shots with night, rain, lightning, a blackout, counted steps and a hand-in-hand line |

## Make a film

Set up the kit first ([story kit](story-kit.md)). Then copy the add-on into the workspace, and copy it again after changing it here:

```powershell
Copy-Item -Recurse -Force town-kit D:\RobloxStories\town
```

Put `script.txt` and `shots.py` in `videos/<slug>/`, starting from the example. From the workspace, with the kit's Python as `PY`:

```sh
$PY town/town_voice.py <slug> --model models/kokoro-v1.0.onnx --voices models/voices-v1.0.bin --ctc <CTC model folder>
blender -b --factory-startup -P town/town_render.py -- <slug> --still 0.5,4,9     # look at these first
blender -b --factory-startup -P town/town_render.py -- <slug>                     # add --width 720 --samples 6 --fast without a graphics card
$PY tools/blend.py <slug> cues
$PY town/town_sounds.py <slug> --quiet 9.9-11.8
$PY tools/mix.py --video <slug> --music-db -13
$PY town/town_finish.py <slug>
```

`town_voice.py` needs `sherpa-onnx`, `soundfile` and a 150 MB speech model; its header names it. The kit's `tts.py` and `voice_run.py` do the same job with Whisper. Ask before downloading either.

## Two to three minutes

The default length is about 150 seconds (about 660 words at this voice), never over 180. Write it in acts: rule, problem, two or three escalations each in a new place, turn, payoff. One shot every 1.5 to 2 seconds. Follow [the monetization rules](monetization.md).

## What made the sample work

- Teach the rule in the first three seconds with several people showing it at once. Then one example per shot, then the narrator as the exception, then a turn.
- Shots change on the word that names the new picture, about one per second. Use a wide, a close-up and an insert in turn.
- Put the glow, the sound and the face change on the same word: `d = w(16)`, then `bulb(..., [(t0, 0), (d, 1.2)])`, `ch.face(d, ...)`, `sfx(d, "ding")`.
- Daylight: `day()` shows a deep blue sky but lights the scene with softer neutral light. Do not light with the sky colour; white clothes turn cyan.
- The sun reaches the shops on the left (x < 0). A character in front of a right-hand shop stands in shade.

## Traps

- Pass the start position to `person(..., loc=...)` as well as to `walk`. Otherwise everybody starts at the origin.
- Raised arms: `armL=(8, 150)` lifts sideways. `armL=(150, 40)` puts the hand in front of the face.
- Check stills at the start and end of each shot, not only in the middle.
- `bulb` keys hold until the next key. Give the first key at `t0`.
- Check a still near the start and near the end of every shot. A pose that is only keyed at the action drifts there from the first frame, so key the resting pose just before it.
- Keep rain away from the camera: a streak within a few units fills the frame. Move the centre of `rain()` ahead of the camera.
- Numbers and other floating text must sit inside the narrow 9:16 frame at the end of the camera move too. Remove one before the next lands on the same side.
- Without a graphics card, `--fast --width 720 --samples 6` gives about 20 frames a minute on 4 cores (90 minutes for one minute of film). Run four processes with interleaved `--shots`. Never give the same shot to two processes at once: both write `part_<shot>.png` and the frames get mixed up. Each process needs about 2 GB of memory.
- Look at `--fast` stills if the film will be rendered with `--fast`.
