# Quality control and delivery

First mark the intended cuts and contacts. Test risky turns, prop grabs, hugs, the camera cutting through a face and fast push-ins with a short clip. Then process the whole film at real speed with the same audio. If resources are limited, lower the preview resolution or the samples. Do not fake motion by repeating frames.

## Full scan

```sh
"$PY" "$S/scripts/review.py" New.mp4 Review01 --plan Plan01/check.json --mix Audio01/Mix.wav --old Old.mp4
```

The plan, old video and source mix options are independent of each other. The program uses FFmpeg, ffprobe, NumPy and Pillow. Keep the relative path between the video and the output folder. `Review.html` opens the local video. Click a picture to move both versions to that time. The players run separately. Use the left and right arrow keys to step. The JPEG samples help you check the rounding of the browser's seek. The speed button affects the first video.

- `measurements.csv` holds brightness, contrast and absolute change between neighbouring frames, taken from a reduced copy of the full picture. `report.json` holds the strongest change candidates, still ranges, PTS, audio and check results. Pictures are saved every 2.4 seconds and on both sides of markers and suspicious changes. Really look at them. Also view the first, last, fast-action and risky contact frames at full resolution.
- If there is a warning, the program exits with code 2. Look into a different fps or frame count, missing audio and timestamps. If you expect the same mix, check drops in the per-second mono correlation. Do not use the correlation test for a different mix. A low difference can be a hold pose, and a high one can be a caption or a flash. No single measurement proves natural movement or complete lip sync.
- Camera movement can hide a frozen actor. For every visible character, check head and arm direction against the body, and how expression and gaze respond to the event. If everyone sways at the same time, change the delays and the reason for the movement. Look for foot sliding, floating, a wrong face in between, jumping objects, in-between face codes, turns in the wrong direction and broken attachments.
- Check without sound, with sound and at half speed. Listen to speech under music, effects at contact, and the last word at the end of the video. Look at speed peaks outside intended cuts. Fix a problem at its source and scan the new video again.

## Before and after

If both versions have the same edit at 60 fps and the mix is a 48 kHz stereo 16-bit PCM WAV, use this tool. It needs OpenCV, Pillow, NumPy and FFmpeg. Use `--font` to choose a local font instead of Arial Bold.

```sh
printf '%s' '[[1,121,"First reaction"],[181,301,"Turn"]]' > ranges.json
"$PY" "$S/scripts/compare.py" Old.mp4 New.mp4 Mix.wav ranges.json Comparison.mp4
```

The start is one-based and included. The end is excluded. Choose ranges that fit the film's length. The old version is on the left, the new one on the right. If the timing changed, line up the matching events separately first. Do not present moments that do not match as the same timecode.

## Encoding

Number the rendered images from 1 and encode them in ascending order with the final audio:

```sh
ffmpeg -framerate 60 -start_number 1 -i Render/%06d.png -i Audio01/Mix.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Film.mp4
```

## Delivery

Show the preview in the chat as a playable MP4. Link the short comparison, the review page with times and frame numbers, and the main Blender file next to it. Describe a few concrete changes. Do not state a result that was not measured. In a staged workflow, ask the user which moment to change, or for approval of the final. In the final, keep the approved framing, and compare the look first if the render engine changes. Check sync at the start and end. H.264, yuv420p, AAC and faststart make a compatible delivery. Reopen the project file and check linked scenes, audio paths, packed textures and the first and last frames. Keep the source credits. Publishing needs a separate instruction from the user.
