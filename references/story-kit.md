# Roblox Shorts Kit (`roblox-story-kit/`)

A complete, unmodified copy of [kuorwel/Roblox-shorts-kit](https://github.com/kuorwel/Roblox-shorts-kit), version 2.2-local, commit `2560eb63354bde16f31b01a2658259a12058494f`, MIT licence ([LICENSE](../roblox-story-kit/LICENSE)). Use it for "In this town/world ..." Shorts: 9:16, 60–120 s, a cut about every second and one-word captions.

Follow [its SKILL.md](../roblox-story-kit/SKILL.md) for the whole film. It has its own characters, sets, camera, effects, captions and render tools. Do not mix them with `cast.py` or `motion.py`: the rigs differ, and the kit runs at 30 fps while `motion.py` is written for 60.

Leave the copy unmodified so it can be updated from upstream. Story-specific sets and props go in the workspace, in `videos/<slug>/shots.py`. The shared town look is a separate add-on, see [town](town.md).

## Set up on Windows (PowerShell, from this repository)

Setup installs Python packages and downloads models, so ask the user first. It creates the workspace (here `D:\RobloxStories`, the user has more room on D:) and `~\.roblox-story-kit.json`.

```powershell
Copy-Item -Recurse roblox-story-kit "$HOME\.claude\skills\roblox-story-kit"
# Optional: reuse Kokoro files that are already on the computer (saves about 340 MB)
New-Item -ItemType Directory -Force D:\RobloxStories\models
Copy-Item D:\ShortsStudio\kokoro\kokoro-v1.0.onnx, D:\ShortsStudio\kokoro\voices-v1.0.bin D:\RobloxStories\models
py -3.12 "$HOME\.claude\skills\roblox-story-kit\setup.py" D:\RobloxStories --no-music
```

- Use `--no-music`. Without it, setup downloads a commercial song from YouTube that the user may not have the right to publish. Put music the user has rights to in `D:\RobloxStories\music`.
- The first `voice_run.py` downloads a speech recognition model of about 1.5 GB.
- Setup ends with a test frame and prints `READY`, or says what is missing.
- Sound effects are not included; missing ones are skipped. [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) (CC0) has clicks. Prepare each file with `tools/sfxprep.py`.

To use Chatterbox instead of Kokoro, make the recording with `scripts/voice.py ... --chatterbox` and pass its `Voice.wav` to `tools/voice_run.py --voice`. This combination has not been tested.

## What the kit does not have

Its built-in town is made of simple box houses. Use the street in [town](town.md), or import [City Kit Commercial](https://opengameart.org/content/city-kit-commercial) and [City Kit Suburban](https://kenney.nl/assets/city-kit-suburban) (both CC0). Story props, such as a dial on a belt, roller skates or a greyhound, must be built for each film.
