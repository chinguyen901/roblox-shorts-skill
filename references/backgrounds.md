# Backgrounds

## Every film gets its own places (`town-kit/setkit.py`)

Do not reuse stock sets as they are. After the script is approved, write `places.py` in the film's folder: one function per place the story needs (at least 3 for a film of 2 minutes or more), built from the blocks in `setkit.py` (rooms, ground and sky, water, mountains, trees, houses, towers, vehicles, furniture, signs, glowing things) and, for anything else, `block` / `tube` / `ball`.

```python
from setkit import *

def lighthouse_night(when="night"):
    outdoor(when, ground="#5b5f66"); water((0, 60), (200, 90)); tower((-6, 16), h=14)

PLACES = {"lighthouse_night": "rocks, sea, lighthouse"}
```

In `shots.py`: `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from places import *`.

Look at a still of each place before writing shots (the dashboard does this in its "Thiết kế bối cảnh" stage; by hand: `blender -b --factory-startup -P dashboard/blender/place_stills.py -- <workspace> <slug>`, pictures go to `videos/<slug>/places/`). The actors hide whatever is low and straight behind them: put the telling objects beside them or above their heads.

## Ready sets (`town-kit/scenes.py`)

Use them as a base to add the story's own things to, or as a fallback. In `shots.py`, after the `town` import:

```python
from scenes import *
...
forest("sunset")      # one call builds sky, light and set
```

People stand near the origin facing -Y; keep them within |x| < 4 so they stay inside the 9:16 frame, and point the camera towards +Y. `when` is `"day"`, `"sunset"` or `"night"`. Indoor sets have no front wall: keep the camera at y < -2.

| Call | Place | Use it for |
|---|---|---|
| `street()` + `day()` / `dark()` (from `town`) | shopping street | "everyone in this town" openings, crowds |
| `living_room_set` | home, sofa, pictures | family, news at home, gifts |
| `bedroom_set` | bed, wardrobe, lamp | waking up, dreams, secrets |
| `kitchen` | counters, fridge, table | food, mornings, family rules |
| `classroom_set` | board, desks | school, tests, teachers |
| `office` | desks, screens, city window | work, bosses, machines |
| `clinic` | hospital room | being ill, birth, waiting |
| `shop_inside` | shelves, counter | buying, selling, strange items |
| `park` | grass, bench, pond | friendship, waiting, talks |
| `forest` | pine woods, trail | lost, hiding, discoveries |
| `beach` | sand, sea, palms | holidays, things from the sea, goodbyes |
| `snowfield` | snow, cabin, snowman | cold, winter, holidays |
| `desert` | dunes, cacti | long journeys, emptiness, treasure |
| `rooftop` | city skyline | big decisions, looking out |
| `cave` | crystals | hidden places, mystery |
| `moon_base` | moon, dome, Earth | space, far future |

The kit has more: `W.classroom_day`, `W.cockpit`, `W.tv_room`, `W2.flower_shop`, `W2.cabin`, `locs.street_dusk`, `locs.school_bathroom`, `sets.bedroom` (see `_ref/api.txt` or the source).

## Rules

- A film of 2 to 3 minutes uses at least three places, and changes place when the story moves.
- One place per shot: call one set function, then add people and props.
- A shot never inherits from the one before; every shot builds its own set, sky and light.
- A place that several films need can move into `setkit.py` or `scenes.py`; check a still first.
