---
name: roblox-shorts
description: "Make an original, narrated Roblox-style YouTube Short (2 to 3 minutes, 9:16 by default) in Blender from start to finish, within YouTube's monetization rules. Study reference Shorts frame by frame, write a new story, build an R6 cast with face and outfit atlases, voice it with a local voice model, animate it, check it and deliver an MP4. Use for Roblox-style short films, reference analysis, character or voice samples, motion fixes and before/after comparisons. Not for Roblox Studio game code."
---

# Roblox Shorts

Speak with the user in their own language, English by default. For the film itself, follow the user's choices or the existing project on language, characters, frame size and voice. For a new film with no other instruction, make a town-kit Short: English first-person narration, 9:16, 30 fps, 2 to 3 minutes (about 150 seconds). If the user's reference shows another format, follow the reference.

Every film must follow [the monetization rules](references/monetization.md): read them before writing the story, pass the policy gate before making pictures, and log the approved episode.

Model routing is required: give each step the cheapest model that does it well, following [model routing](references/model-routing.md). To run films from a local dashboard instead of chat, see the README.

## Before you start

- **Paths.** `$S` in these guides is the folder that holds this file, for example `S="$PWD/roblox-shorts"` when the skill folder sits inside the open project folder. The folder may also be called `roblox-shorts-main`. `$PY` is the Python that has the required packages, for example `PY="$PWD/.venv/bin/python"`. Shell variables may not survive between commands, so set them in the same command that uses them.
- **Tools.** On first use, check what is installed against [setup](references/setup.md) and tell the user everything that is missing in one message. Ask before you download or install anything. The rigged R6 model is not included. A boneless R6 `.blend` also works, see [Blender](references/blender.md); use that model's credit, not the Sketchfab one. If its `.glb` is not in the project folder or in Downloads, ask the user to download it. While you wait, carry on with the story and other work that does not need it.
- **System.** This skill has only been run on a Mac with Apple silicon. On Windows or Linux, check font paths, the Blender path and Python commands first, as described in setup.
- **Output.** Write project files into the user's project folder, never into the skill folder. The tools always write to a new folder. Do not overwrite the user's manual edits or an approved version with a generating script. If an optional tool is missing, use existing project files or an equivalent local method.

## Choose the pipeline

The default for every new film is the town pipeline ("In this town/world ..." with fast cuts and one-word captions): use the complete kit in `roblox-story-kit/` and follow [the kit guide](references/story-kit.md) instead of the steps below. Use the look and tools in `town-kit/` on top of it, as described in [the town guide](references/town.md); the user has approved that look. Give every film its own places, designed from its script, as described in [backgrounds](references/backgrounds.md). Keep the steps below for existing projects, films with the user's own R6 model, and 3:4 or 60 fps films.

## Pick up where the project is

- Find the latest working version, the approvals and the sources in the working folder. When the user says "continue", do not redo a finished analysis, cast or voice. For a film with several scenes, use the [project structure](references/project-structure.md).
- If the user asks only for an analysis, a story, a voice sample, a character or a revision, deliver just that. If they ask for a full film, go through all the steps that apply. Keep earlier outputs, and check changed scenes and the cuts next to them in a new version.
- Make the practical choices yourself. Do not ask again about choices that are already approved. If the user wants to review in stages, actually show the picture or sound sample and wait at that stage. Continue independent work that they have allowed.
- If the user sends one open request such as "write the most creative story you can, voice it yourself, surprise me", that covers the whole film. Choose the story, cast, voices and shots yourself and go on to a finished, narrated video. Stop only for a missing tool, a download, or something only the user can decide.

## Make the film

1. **Analysis and story.** Use [story](references/story.md) to choose the right reference group. Turn it into usable notes on the opening, camera, reactions, clue, sound and ending. Write an original story with new events and characters. Keep the traits the user wants fixed on a checklist throughout production.
2. **Cast and motion.** Use [Blender](references/blender.md) and keep the supplied rig intact. Apply new face and outfit atlases to the model. Test scale, accessories, main expressions and silhouette in the real camera view, and show character previews when needed.
3. **Sound and timing.** Use [audio](references/audio.md) with the approved recording or local voices. Keep narration, dialogue, music and effects separate. Build the sentence, action, camera, focus, transition, caption and frame schedule from the times in the final audio. If the voice speed changes, update every time that depends on it.
4. **Scenes.** In Blender, first build the opening and the riskiest physical interaction. Judge the main character, side characters, set and camera together. For every shot, decide who sees what, and which movement that triggers. Keep the approved look. If all scenes are authorised, join the sections and go on to a full-length preview with sound.
5. **Checks and delivery.** Follow [review](references/review.md). Do not wait for the user to list the mistakes: find them, fix them, then check the affected range and the full edit again. For a revision, give before and after pictures at the same timecode. State the real playback speed, resolution, length and remaining limits.
6. **Preview and final.** Keep them apart. In a staged workflow, get approval for the final from the preview with sound. If the user has already authorised the final, go straight on. For a full film, deliver a playable MP4, editable Blender files, audio, captions, the timeline and the source credits together.

Before the user publishes, give them the credit line for the R6 model from [credits](assets/CREDITS.txt) and remind them to check the rights to any music they added.
