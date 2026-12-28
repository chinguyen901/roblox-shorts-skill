# R6 cast, acting and camera

## Cast

If the project already has a cast, append the matching `R6 • Name` collection from its .blend file. If you use the same character twice, check that the armature, action and face driver point to the right copy. Do not bring over the cast file's extra lights and studio collection.

To build the cast from scratch, use the matching R6 model that the user downloaded, usually called `roblox_r6_rigged.glb`, with this tool. Tested with Blender 5.3.1, Python 3.12, NumPy, Pillow and Arial Bold on macOS.

```sh
"$PY" "$S/scripts/cast.py" roblox_r6_rigged.glb Cast01 --solo
```

A boneless one-mesh R6 `.blend` with the vertex groups Torso, Head, Left Arm, Right Arm, Left Leg and Right Leg works in place of the GLB: `cast.py rig.blend Cast01`. `scripts/convert_rig.py` adds the six bones, splits off the head and writes `Source/model.glb`. The Sketchfab credit does not apply to such a model, so pass its own with `--credit "..."`.

Use `--blender` to set the Blender executable. `--solo` also writes six single-character files. The tool creates a new folder with face sheets, outfit atlases, a packed .blend file and credits. It does not change the original GLB. It checks the face drivers and bones of all six rigs. The names are Kid, Mom, Dad, Friend, Captain and Passenger.

These six are a template. When a story needs other characters, copy `assets/source` into the project and adapt names, skin, expressions, outfits, hair, accessories, height and bone mapping there. Give every film its own look. Do not apply the old mapping to a new GLB before you have measured its bone names, rest axis, scale, UVs and vertex groups. The [credits](../assets/CREDITS.txt) apply only to this rig.

- Keep the original UV map. The outfit atlas on the `CastUV` map is 2048 × 1536, with three rows for torso, arms and legs. Check the front, back, side and top/bottom faces for seams and direction. The face atlas is 3072 × 2560, 6 columns × 5 rows. The UV origin of cell K is `(K%6/6, (4-K//6)/5)`.
- `Expression` on `Name | RIG` must be a whole number. Set only this channel to CONSTANT before and after sampling curves. Otherwise unrelated faces flash between two codes. Mouth and gaze share one texture. In dialogue, choose the centres of emphasis and do not lose a look that matters to the story.
- Hats, hair and glasses belong to the head, coats to the torso, and carried objects to the correct arm. Under studio and scene light, look from the front, side and back, in close-up, and with the characters next to each other. Reopen the file and confirm that textures are packed and poses work.

| Code | Expression | Code | Expression | Code | Expression |
|---|---|---|---|---|---|
|0|Neutral|10|Scream|20|Look left|
|1|Smile|11|Sad|21|Look right|
|2|Joy|12|Teary eyes|22|Look up|
|3|Laugh|13|Crying|23|Look down|
|4|Curious|14|Tears of joy|24|Talk A|
|5|Suspicious|15|Angry|25|Talk E|
|6|Surprised|16|Determined|26|Talk O|
|7|Shocked|17|Straining|27|Talk M|
|8|Worried|18|Eyes closed|28|Call out|
|9|Scared|19|Wink|29|Relief|

## Motion tools

Import `scripts/motion.py` from inside Blender. It is written for 60 fps, clean action channels and the R6 layout above. `life` keeps a copy of the existing motion and rebuilds that rig's action. Do not run it directly on the user's original animation. In this example, `skill_dir` is the full path of the skill folder. The scene must already contain a perspective camera and the cast.

```python
import bpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(skill_dir)/"scripts"))
import motion as m
s = bpy.context.scene
s.render.fps, s.render.fps_base = 60, 1
s.frame_start, s.frame_end = 1, 150
s.camera.data.type = "PERSP"
m.begin(s.camera, 1, 150, seed=7, impacts=[(72,.009)])
for f,x in [(1,0),(50,.3),(98,.6),(150,.8)]:
    m.camkey(f,(x,-5,2),(0,0,1.05),38)
m.animateCam()
for i,name in enumerate(["Kid","Mom"]):
    o=bpy.data.objects[name+" | RIG"]
    x=1.25*(i-.5)
    m.run(o,1,61,(x,1.5,0),(x,0,0),0,4,4)
    m.act(o,72+8*i,x,0,0,12,6,(-15,1,4),(-20,-30))
    m.act(o,149,x,0,0,22,12)
    m.life(o,i,protected=[(70,94)])
s.frame_set(1)
```

- In `act`, z is the ground height. Body direction and bone angles are in degrees, and arms are listed right, then left. `run` starts the root path, the opposite arm swing and the leg angle. On stairs and turns, adjust the path step by step. `face(o,(frame,code),...)` adds expression keys. Apply `life` once to every actor, each with a different index. It reduces added motion in the `protected` ranges. For fixed sitting poses and special contacts, use `plant=False` if needed. Keep the raw poses.
- R6 has no separate elbows, knees or fingers. Tell the action through body lean, shoulders and hips. While a foot is on the ground, track its contact point in world coordinates. Vertical ground correction does not fix horizontal sliding. If feet slide, tie root speed to step length. In jumps, turn off the grounding help.
- Give every movement preparation, force, contact, delayed reaction and settling. A first try for a walk: F0 contact, F8 load, F16 passing, F24 opposite contact. In surprise, move the eyes first, then the head, then the shoulders. Delay the arms a little without losing the gaze target. Turn through the shortest arc at the ±180° border. Keep quaternion signs consistent.
- For every visible side character, write the target of attention, the event that triggers the reaction, and the final pose. While one steps back, let another turn their head. In a crowd, vary height, direction, delay and arm rhythm. A simple breathing loop does not replace a reaction to the event. In emotional pauses, leave room for eyes and silence.
- When a character grabs an object, turn its world transform into local space with the inverse of the arm transform. In later frames, apply it to the current arm. Move light, body and glow together. On release, keep the world transform. Chains, hooks, doors, balls and similar objects must not start moving before their physical cause.

## Framing and set

`camkey` takes camera position, target, lens and an optional roll angle. `animateCam` treats keys on consecutive frames as a cut. Within a shot it smooths position and aim separately. In fast moves, slow down as you approach the target. Add a short, damped shake only after real impacts. For a locked shot, use direct keys that add no micro movement.

Separate the foreground from the distant silhouette. Keep the face of the character in focus readable. Balance a cold atmosphere with a warm window or lantern. Tie contact shadows, footprints, water ripples, fog density and reactions in the set to the movement. Do not lose an important clue under fog and text. Fix captions to the image area and keep their scale when the lens changes. Link the section files into the main Blender edit. Check that the same sound does not play twice, once in the main edit and once in a linked scene, and reopen the joined file.
