# Files of a classic-pipeline film (dashboard contract)

## mix.py — `python mix.py` from the project folder
- Reads `story.txt` and `AudioNN/` (`Voice.wav`, `Mix.srt`; the folder name is in your task).
- Writes `AudioNN/Film_Mix.wav` (48 kHz stereo), `captions.ass` (PlayResX 1080, PlayResY 1440) and `timeline.json`:
  `{"fps": 60, "frames": 7792, "lines": [[first, last, role, text], …], "sections": [["A_name", first, last], …]}`
- Sections are contiguous, start at frame 1, end at `frames`, and each is 3–20 seconds long. Names: letters, digits, `_`.

## film.py
`blender -b Cast.blend --python-exit-code 1 -P film.py -- <skill scripts dir> <section> <stills|final> <out dir>`
- `sys.path.insert(0, <skill scripts dir>); import motion`.
- Builds only the requested section, with keyframes at 60 fps inside that section's frame range.
- `final`: 1080×1440 JPEG, every second frame of the section, named `%06d.jpg` with number `(f - 1) // 2 + 1`
  (30 fps, numbered across the whole film). Skip a file that already exists. Render to `tmp_<section>.jpg`,
  then `os.replace`, so a stopped render leaves no broken frame.
- `stills`: 360×480, the middle frame of every shot of the section, named `<section>_%06d.jpg` (60 fps frame number).
- Print `DONE <section>` at the end.
