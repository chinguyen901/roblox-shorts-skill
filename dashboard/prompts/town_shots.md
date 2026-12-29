Write `shots.py` for the video "{slug}". Work only inside this folder.

Read:
- `script.txt` (the narration) and `audio/words.json` (start time of every word; shot boundaries are word indices into this list)
- `_ref/town.md` (how to build the look, and the traps: obey them)
- `_ref/example_shots.py` (copy its structure and imports exactly)
- `_ref/town.py` (street, people, hair, bulb ... helpers)
- `places.py` if it exists: the places designed for this film, with `places/sheet_*.jpg` showing them. Import them after the town import: `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from places import *`
- `_ref/backgrounds.md` (without a `places.py`: ready backgrounds with `from scenes import *`)
- `_ref/api.txt` (every other function you can call; grep it, do not guess names)

Rules:
- Start with the same header as the example, `V = Video(__file__); story.bind(V)`.
- Shots tile the whole narration with no gap or overlap; the last one ends with None. One shot every 1.5 to 2 seconds, on the word that names the new picture.
- Choose each shot's background from what its words say. With a `places.py`, use every place in it (call it first in the shot, then add people and props); the street only if the story goes there. Without one, at least three places.
- A long film: write helper functions for repeated staging, `Write` the file with the first act, then add the other acts with `Edit`, a few dozen shots at a time.
- Every shot: camera motion, a subject that is readable in a narrow 9:16 frame, `sfx(...)` on hits and reveals. Build the story's props in this file.
- Optional: `QUIET = "9.9-11.8"` (seconds) for tense spans where the music should drop out.
- Original characters and sets only.
- Bare names work only for what `from shotkit import *`, `from rbx.story import *` and `from town import *` export. Everything else needs its module: `acting.`, `W.`, `W2.`, `chars.`, `sets.`, `locs.`, `fx.`.

The server will build every shot in Blender and check the timeline; you cannot run anything. Then reply "done".
