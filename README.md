# Roblox Shorts skill for Claude Code

This skill helps Claude make an original, narrated Roblox-style Short on your computer. Claude writes the story, builds the characters in Blender, records the voice, animates the scenes and checks the result.

## What you need

- [Claude Code](https://claude.com/claude-code)
- [Blender](https://www.blender.org/download/), free. Tested with 5.3.1.
- The free character model [Roblox R6 [Rigged]](https://sketchfab.com/3d-models/roblox-r6-rigged-fd308c3375a94116b5958085ee6d77b8). Sketchfab asks for a free account. Choose the GLB format.
- Free tools for voice and video: Python 3.12, FFmpeg, a few Python packages and the Kokoro voice model (about 95 MB). Claude can install these for you. The full list is in [references/setup.md](references/setup.md).

This skill was originally tested only on a Mac with Apple silicon. This fork adds automatic font and Blender path detection for Windows and Linux (still lightly tested). If you use Windows or Linux, tell Claude in your first message.

## Install

1. Make a new, empty folder for your film.
2. Download `roblox-shorts.zip` from the [Releases page](https://github.com/behindthepromptyt-a11y/roblox-shorts/releases/latest), unzip it and put the `roblox-shorts` folder inside your new folder. If you used the green **Code → Download ZIP** button instead, the folder is called `roblox-shorts-main`. That works too.
3. Put the character model (`roblox_r6_rigged.glb`) in the same new folder.
4. Open the new folder in Claude Code.

## Your first message

> Use the Roblox skill in this folder. Write the most creative, most engaging story you can. Voice it yourself. Surprise me.

Claude first tells you which tools are missing and asks before it installs them. To add music, put the file in the folder and tell Claude to keep it quiet under the voice.

## Good to know

- The shadow film in the video used a renderer that Claude wrote for that film. It is not in this skill. Your scenes are rendered by Blender itself, so they will look a bit different. Rendering also takes longer: a simple test scene took about 0.7 seconds per frame at 1080 × 1440 on an M3 Mac, which is over an hour for a film of 108 seconds. Detailed scenes take more.
- Claude cannot hear. Check the voice and the mix with headphones before you publish.
- Voices, music and the character model are not in the download.

## Default format and monetization

New films are 2 to 3 minute 9:16 town Shorts. Every film follows [the monetization rules](references/monetization.md); the dashboard checks each script before producing it. Each film gets [its own backgrounds](references/backgrounds.md), designed from its script.

## Set up a new Windows machine

Clone the repository and double-click `setup.bat`. It lists what is missing, asks once, then installs it: Git, Python 3.12, Blender, FFmpeg, Claude Code, the Python packages, the story kit and both speech models. `setup.bat -check` only reports; `-workspace E:\Films` changes where films are stored. It does not set up the classic 3:4 pipeline, which needs the separate `shorts-studio-v8` project for its voice.

## Local dashboard (Windows)

Double-click `start-dashboard.bat` (or run `python dashboard/server.py`) and open http://127.0.0.1:8766. Type an idea, approve the script, then the stills, then the final video. Renders run on this computer; story and scene code come from headless Claude Code sessions on your own plan, one model per step ([model routing](references/model-routing.md)).

It needs the [story kit](references/story-kit.md) set up, plus `sherpa-onnx` and `soundfile` in the kit's Python and the CTC word-timing model in `<workspace>/models/ctc/` (see `town-kit/town_voice.py`). Films live in the workspace, not in this folder. Paths that differ on your computer go in `dashboard/config.local.json` (keys: see `config()` in `dashboard/util.py`).

## Credits and licences

The scripts and guides in this repository have the [MIT licence](LICENSE). The character model has its own licence, described below.

The character model is "Roblox R6 [Rigged]" by youK197_YT on Sketchfab, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The account was shown as p0x38 in December 2026. You may use it, also commercially, if you do two things:

- **Give credit.** Put this in your video description:
  `Character model: "Roblox R6 [Rigged]" by youK197_YT, CC BY-SA 4.0, modified. https://sketchfab.com/3d-models/roblox-r6-rigged-fd308c3375a94116b5958085ee6d77b8`
- **Share alike.** If you share a changed version of the model, such as the .blend characters this skill builds, use the same licence.

The folder `roblox-story-kit/` is an unmodified copy of [kuorwel/Roblox-shorts-kit](https://github.com/kuorwel/Roblox-shorts-kit) (version 2.2-local) with its own [MIT licence](roblox-story-kit/LICENSE). How to use it: [references/story-kit.md](references/story-kit.md). `town-kit/` adds our own shopping street, characters, sounds and captions, see [references/town.md](references/town.md). Its font, Montserrat, has the [Open Font License](town-kit/fonts/OFL.txt).

The Kokoro voice model has the Apache 2.0 licence. Check the rights to your music yourself.

This project is not affiliated with or endorsed by Roblox Corporation.
