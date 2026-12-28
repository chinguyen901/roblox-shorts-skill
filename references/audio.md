# Sound, edit and frame plan

## Main recording

When the user supplies a voice or music file, examine it first and separate speech from music. Do not work out the narrator's speed from music alone. In reference speech, time the clear sentences, pauses and accents. Describe the similarity the user wants through tempo, pitch range, articulation and energy. If you cannot verify a voice identity or a provider, do not claim an exact match. If the user asked to approve a voice sample, share a short, real, playable part.

You cannot hear the result yourself. Where these guides say to check by ear, use a transcript, levels and waveforms, then ask the user to listen with headphones before the final.

If there is an approved mix, use it. If the user supplied only speech, build music, effects and ambience on separate channels. To change speed, process the speech with its pitch preserved and keep music independent. Small speed-ups can be combined, for example 1.05 × 1.05 = 1.1025. If earlier steps have already been applied, do not apply them again. Do not cut the last sentence or the tail of the music.

## Local English narrator

`scripts/voice.py` makes English draft voices and line times with Kokoro ONNX. Every line has a role code, a space and the spoken text.

```text
N In this world, the rain falls up.
F Wait, where is my house?
M Look at the clock.
D I can see you!
```

```sh
"$PY" "$S/scripts/voice.py" story.txt "$MODEL" "$VOICES" Audio01 --tempo 1.0 --music music.mp3 --fx effects.wav
```

- It needs NumPy, SciPy, onnxruntime, espeakng_loader and FFmpeg. `MODEL` is a 24 kHz model file with the inputs input_ids, style and speed. `VOICES` is a folder with tokenizer.json and the 256-column float32 .bin voices. The model, voice weights, recordings and music are not part of this package. [Setup](setup.md) shows where to get them. If they are missing, use an existing WAV or a suitable installed provider. Do not depend on temporary folders.
- N is the narrator am_fenrir, F the friend am_puck, M the mother af_heart, D the father am_michael. Use `--roles roles.json` to map a role code to a voice file name without its extension. Speed factors per character are N 1.165, F 1.16, M 1.045, D 0.98. `--tempo` multiplies these. There is a short gap between lines. Check proper names by ear. Split a long line where the speaker would breathe.
- Music and effects are optional. The outputs are `Mix.wav`, `Mix.srt`, `Voice.wav`, `Music.wav` and `FX.wav`. A missing music or effects channel stays silent. If the music is too short, the tool fills the end with silence. If the edit needs it, prepare a loop with a crossfade at a suitable beat. The effects input is a timed channel that starts at zero. Create missing effects separately during production.
- The user chooses the music and checks its licence. A song that is easy to find online is not free to use for that reason alone. The YouTube Audio Library is a safer source.

## Chatterbox instead of Kokoro

If a shorts-studio install already has Chatterbox, use it with no new downloads:

```sh
"$PY" "$S/scripts/voice.py" story.txt Audio01 --chatterbox path/to/shorts-studio/voice_paths.json --roles Voices/roles.json
```

`roles.json` maps each role code to a speaker WAV of about 10 s, relative to that file, or `null` for the built-in voice, for example `{"N": null, "M": "mom.wav", "D": "dad.wav", "F": "friend.wav"}`. Only use recordings the user has rights to, or synthetic ones. Without `--roles` every role uses the built-in voice. The outputs are the same as with Kokoro. The Kokoro speed factors per role are not applied; `--tempo` still is. It is slow on a CPU, so tell the user before a long script.

## Mix

Use a 48 kHz stereo project with clear centred speech, low music and ambience that fits the scene. Pull back other effects when a sound that matters to the story comes back. For an impact, design a short attack, a low body and a tail that fits the space. Irregular metal clicks work for a chain, filtered noise for a wave, and clearly different short and long sounds for a signal. Start each effect at the physical contact. If a syllable is hard to understand, lower the other layers first.

One group of the long films that were measured showed a regular 0.32 s repeat. You can try 93.75 BPM with eighth notes. Measure the real tempo of your own music from its file. At 60 fps, 0.32 s is 19.2 frames. Calculate every beat from the start in absolute seconds. Adding 19 frames again and again makes the beat drift.

## Turn it into frames

```sh
"$PY" "$S/scripts/plan.py" Audio01/Mix.wav Audio01/Mix.srt Plan01 --fps 60 --cues cues.json
```

Use a PCM WAV and an SRT that is in time order and has no overlaps. Without `--cues`, the start of every line becomes a marker. The format below allows several markers at the same second.

```json
[{"time":0,"shot":"01","audio":"rain","action":"The kid flips the umbrella upside down","camera":"Rise from the hand to the sky","focus":"Raindrops","transition":"Opening","graphic":"One word"}]
```

`Frames.csv` has one row per frame, and `check.json` holds the review times. F0 in a source analysis is F1 in Blender. The Blender frame is `1 + round(seconds × fps)` and the last frame is `round(WAV length × fps)`. Keep the frames before and after a cut apart. The SRT works at sentence level. For one-word captions, align the words to the audio, for example with a local Whisper model and word timestamps, and check accents by ear. Add empty words in silent gaps and a border at the last frame + 1. If speech continues into a new scene, keep the active word on its first frame.
