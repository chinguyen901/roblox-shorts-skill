# Structure of a film project

This is a working method for a film with several scenes. Follow the user's existing folders and newer instructions first. The story, file names and length are free.

## Folders and versions

- Keep the cast, audio and scenes in separate folders. Put each version of the film in its own folder, for example `Scenes/v01`, `Scenes/v02`. Make a new version as a sibling copy inside the project, so relative paths keep working.
- Before copying or moving a folder, check relative links, manual edits and old file names. After moving, reopen the main file and test the links.
- Write short notes per version: source audio, frame count, length, resolution, approvals and open problems. Treat only a clear message from the user as approval of the final.
- If the user has already asked for a faster voice, record it. That version is already sped up, so do not apply the speed again. Do not run old mixing scripts with fixed line numbers on a new text.

## Sections

Give each scene its own `.blend` file and link the scenes into one main edit that also carries the sound. Keep a table with file name, one-based start frame and what to watch:

| File | Start | Watch |
|---|---:|---|
| 01_Opening.blend | 1 | Separate reactions, first view of the rule |
| 02_Failed_Try.blend | 503 | Step contact, object catch |
| 03_Turn.blend | 1038 | Glances between characters, fog |

For scale: one finished film of 108 seconds had 6,484 frames at 60 fps in 11 sections. The sections ran from 231 to 1,280 frames, with a median of 502.

- Look at the latest state of the section you edit and the cuts on both sides first.
- Let the build script rebuild only the sections named on the command line. Do not regenerate a file that has manual edits.
- Relink the main edit only when needed, then check every linked scene.
- Do not run old one-off text replacement scripts in bulk.

## Rendering

This skill does not include a renderer. Render the scenes with Blender itself: EEVEE for previews, EEVEE or Cycles for the final. Render numbered images, then encode them with FFmpeg as described in [review](review.md). Test a few frames first and tell the user the expected time for the whole film before a long render.

- If you export scene data for another renderer, the exported data goes out of date when a scene is edited by hand. Export the current scene again first. Fog, water, light and captions can look different between renderers.
- When you go from a small preview to the final size, for example from 900 × 1200 to 1080 × 1440, change the render resolution, the FFmpeg input size and every screen-space scale together. Check colour on a few representative frames first.

## Dashboard contract

The local dashboard renders a film of this pipeline when `mix.py`, `film.py` and `timeline.json` follow [this contract](../dashboard/prompts/classic_contract.md). `scripts/classic_render.py` renders the sections, skipping what exists, and `scripts/classic_finish.py` encodes the MP4.

## Things that went wrong before

- A character turns or opens a door and an arm covers the speaker's mouth. Keep the mouth free while they talk.
- Chains or doors move before the lock opens. Start the movement after its physical cause.
- Feet slide or float at landings, in shallow water and on steps. Check contact in world coordinates.
- People in the background hold one pose for the whole shot. Give each one a target to look at, a delay and a final pose.
- Two sound tracks play at once because a linked scene also carries audio.
