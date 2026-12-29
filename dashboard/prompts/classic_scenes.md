Make the Blender scenes for this film. Work only inside this folder.

Read `_ref/contract.md` (the files the server expects: follow it exactly), `story.txt`, `{audio}/Mix.srt`, `_ref/blender.md` (cast, expressions, motion and camera API) and `_ref/motion.py`. If `_ref/example_film.py` and `_ref/example_mix.py` exist, copy their structure and helpers and write new content; do not reuse their story, sets or shots.

Write `mix.py` (reads `{audio}/`, writes `{audio}/Film_Mix.wav`, `timeline.json`, `captions.ass`; music and effects are synthesised by you, nothing downloaded) and `film.py` (one function per section).
Characters available in the cast: see `_ref/blender.md`. Original sets and props only. The server runs both files; you cannot. Reply "done".
