# From references to an original story

## Choose the format first

The numbers below come from 24 separate films with 155,158 frames in total. [Measurements per film](measurements.csv) help you choose a source group. Do not steer both groups with one average.

| Trait | Long narrative | Short adventure |
|---|---|---|
| Films (ID) | 01–04, 10–24 | 05–09 |
| Picture | 19 films, 1080 × 1440, 60 fps | 5 films, 1080 × 1920, 60 fps |
| Median length | 120.17 s | 49.02 s |
| Units per second in the automatic transcript | 3.36 | 4.57 |
| Median detected visual section | 3.03 s | 1.48 s |
| Share of nearly still picture | 0.48% | 16.44% |
| First sentence | "In this world" and a physical rule | Personal danger, mistake or warning |
| Captions | White word with a dark outline, below centre | Short phrase at the top, chosen words in red |
| Structure | Rule, exception, change of meaning, personal result | Problem, failed solution, escalation, surprise |

These are traits of the films that were measured. The number of visual sections may differ from the number of cuts. Use the transcript speed as a rough budget and take exact times from the audio file. A finished film can run faster than this group's median. If the chosen voice is approved, do not slow it down.

In the CSV, `nearStillPct` is the share of nearly unchanged frames, `boundaries` counts likely visual breaks, `medianUnitSec` is the median length between them, `meanY` is brightness, `meanS` is saturation, and `fitPct` is the share of frame pairs where camera motion could be estimated. `closestAudio` and `ratio` are the best audio match and its score.

## Analysing new videos

1. Record the files, byte-identical copies, and the video and audio streams. Do not merge copies with the same name automatically if captions, edit or compression differ. For a new reference, run `"$PY" "$S/scripts/review.py" Film.mp4 Analysis01` to extract timestamps, clear changes and previews. See the [review guide](review.md) for this quick scan.
2. In a detailed analysis, number source frames from zero. Use presentation times for variable frame rates. Stop the opening at 0, 0.10, 0.40, 1.00, 1.75, 2.50 and 2.98 seconds. Watch one second of each short action frame by frame. Mark camera cuts, white flashes, fast turns and characters covering the frame separately. Confirm frame-difference candidates by eye.
3. For each example, read time, story function, largest silhouette, gaze direction, weight-bearing foot, object contact, face change, camera scale, light, caption and sound accent together. Follow the far edges of the background to separate actor movement from camera movement. Record lens and camera curves only as estimates.
4. For repeated sound, compare spectral matches at different time offsets, and check accents by ear. Without data, do not state shared music, producer, tool, voice identity or viewer retention as fact. Clearly separate what was measured on every frame, what was watched in samples, and what you suggest yourself.
5. If the user wants a detailed report, give findings per film, timecoded evidence, sample frames, a measurement table, shared patterns and limits.

## Write the story

- Pick a physical rule that is clear at once. Show that people are used to it through a sign, a toy, a traffic rule or an everyday job. When the first three seconds are watched without sound, viewers should see what has changed and wonder why.
- First teach the everyday meaning of an action. Later, tie the same movement to danger or loss. Design how the first clue changes on its second use with two small shots side by side. For example, a lantern that blinks twice short and once long can turn from a family habit into a rescue signal. Give every story its own clue.
- A first-person narrator explains only what they know. Build a concrete goal, an understandable misreading, a reasonable attempt that fails, and a choice solved by the clue seen earlier. Leave room for a reaction or silence just before the big reveal. In the ending, show how the relationship has changed, or widen the scale with the last picture.
- Check the job of the opening, clue, cost, solution and last picture. Keep events and lines original. Do not retell the same story with different names. For a short adventure, reduce this to one problem, two consequences and a final hit.
- If the user asks only for a story, give clean prose. In production, save the voice script with speaker labels as a separate file. For each line, decide what the picture adds to what the narrator says.

## Patterns worth trying

These come from the long narrative films above. The times show where the pattern sat in the film.

- 9–21 s of 140 s. Everyday behaviour explains an unusual world rule.
- 60–81 s of 106 s. Quick failed attempts make room for a slow solution.
- 31–40 s and 73–90 s of 108 s. The same object gains a new meaning the second time it is seen.
- 99–128 s of 128 s. A familiar sound becomes an emotional sign in the last scene.
- 34–51 s of 136 s. A personal habit is later tied to a public warning.

Do not present these films as if you had watched them for the new project.
