Check the film's pictures and fix what is wrong. Work only inside this folder.

Read the contact sheets `preview/sheet_*.jpg` (one frame per shot, labelled "section frame"), then only the parts of `film.py` for shots that need work. `_ref/blender.md` has the API.
{notes}
A shot needs work when: the subject is cut off or hidden, a face that matters is not visible, the camera is inside an object, the frame is empty, or the picture does not match its line. Do not restyle shots that already read well. Do not change the sections or their timing unless the user asks.

Fix `film.py`, then write `review.json`: {"fixed": ["section names"], "remaining": ["short note in Vietnamese per problem left"]}. Reply "done".
