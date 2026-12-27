# Setup

Check what is already there before installing. Ask the user first, and list everything that is missing in one message.

## What each part needs

| Tool | Needed for | Tested with |
|---|---|---|
| Blender | Cast, scenes, rendering | 5.3.1 |
| Python 3 | All scripts | 3.12 |
| NumPy, Pillow | Cast textures, review page | 2.2.0, 12.2.0 |
| SciPy, onnxruntime, espeakng-loader | Voices (`voice.py`) | 1.16.3, 1.32.0, 0.2.4 |
| OpenCV (`opencv-python`) | Before/after video (`compare.py`) | 4.13.0 |
| FFmpeg with ffprobe | Voices, review, encoding | 9.0.2 |
| Kokoro voice model, about 95 MB | Voices | See below |
| Roblox R6 [Rigged] model, `.glb` | Cast | See below |

`plan.py` needs only standard Python.

## Mac

Blender is a free download from blender.org. The scripts expect it at `/Applications/Blender.app`. With Homebrew, the rest is:

```sh
brew install ffmpeg python@3.12
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy scipy pillow opencv-python onnxruntime espeakng-loader
```

After that, use `PY="$PWD/.venv/bin/python"` in the commands of these guides.

## Voice model

[Kokoro-82M, ONNX version](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX), Apache 2.0. `voice.py` expects `tokenizer.json` and the voice files in one folder:

```sh
mkdir -p Voices
base="https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main"
curl -fL "$base/onnx/model_quantized.onnx" -o Voices/kokoro.onnx
curl -fL "$base/tokenizer.json" -o Voices/tokenizer.json
for v in am_fenrir am_puck af_heart am_michael; do curl -fL "$base/voices/$v.bin" -o "Voices/$v.bin"; done
```

Then `MODEL=Voices/kokoro.onnx` and `VOICES=Voices`.

## R6 model

The user downloads [Roblox R6 [Rigged]](https://sketchfab.com/3d-models/roblox-r6-rigged-fd308c3375a94116b5958085ee6d77b8) from Sketchfab in GLB format and puts the file in the project folder. Sketchfab asks for a free account. The bone and mesh names in the scripts belong to this exact model. Its licence and credit are in [credits](../assets/CREDITS.txt).

## Windows and Linux

Fonts and the Blender path are now found automatically on Windows (Arial Bold in `C:/Windows/Fonts`, Blender in `C:/Program Files/Blender Foundation/Blender*/`). Still not fully tested, so check:

- If Blender is somewhere else, pass `--blender` with the full path to `cast.py`.
- If a font is missing, pass `--font` to `compare.py`, or edit `BOLD` in `assets/source/faces.py`.
- On Windows, set up Python with `py -3.12 -m venv .venv`, then `.venv\Scripts\python.exe -m pip install numpy scipy pillow opencv-python onnxruntime espeakng-loader`, and use `PY=".venv/Scripts/python.exe"`. Install FFmpeg with `winget install ffmpeg`.
- The shell snippets in these guides are bash. Use Git Bash or WSL, or translate them to PowerShell.
