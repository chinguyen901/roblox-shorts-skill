Check the film's pictures and fix what is wrong. Work only inside this folder.

Read the contact sheets `preview/sheet_*.jpg` (one frame from the middle of each shot, labelled with the shot number), then only the parts of `shots.py` for shots that need work. `_ref/town.md` lists the usual traps; `_ref/api.txt` lists the functions.
{notes}
A shot needs work when: the subject is cut off or hidden, the face is not visible when it matters, the camera is inside an object, the frame is empty or nearly one colour, or the picture does not show what its words say. Do not restyle shots that already read well. Never change the number of shots or their word ranges unless the user asks.

A problem that comes from a place itself (in every shot there) is fixed in `places.py`.

Fix `shots.py`, then write `review.json`: {"fixed": [shot numbers], "remaining": ["short note in Vietnamese per problem left"]}. Reply "done".
