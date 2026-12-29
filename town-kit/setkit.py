"""Building blocks for places made for one story. A film's places.py does:
    from setkit import *
    def lighthouse_night(when="night"):
        '''Rocks, sea and a lighthouse.'''
        outdoor(when, ground="#5b5f66"); water((0, 60), (200, 90)); tower((-9, 16), h=20); scatter(rock, (-16, 16), (2, 24), n=20)
    PLACES = {"lighthouse_night": "rocks, sea, lighthouse"}
Axes: people stand near (0, 0, 0) facing -Y, the camera looks towards +Y, z is up. A person is about 6 units tall and
the 9:16 frame shows about |x| < 5 at the actors, so keep the middle clear (|x| < 4.5, y < 3) and put what tells the
story right behind them (y 5..18). The actors hide whatever is low and straight behind them: put the telling things
beside them (3.5 < |x| < 7), above their heads (z 7..13) or big enough to stick out; wider things go further back.
`pos` is (x, y) on the ground; add a third number to lift it. `when` is "day", "sunset" or "night"."""
import math, random
from shotkit import *
from town import look, rough, day, dark, ambient, strip_emit, street
from scenes import *
from scenes import M, B, C, O, glow, _room, _window, _lamp, _pine, _round_tree, _ground

__all__ = [
    # light and ground
    "outdoor", "indoor", "space", "cavern", "underwater",
    # shapes
    "block", "tube", "cone", "ball", "neon", "lamp_light", "sign", "scatter",
    # furniture
    "table", "chair", "stool", "shelves", "counter", "bed", "sofa", "screen", "window", "door", "picture", "lamp",
    "curtain", "crate", "barrel", "books",
    # nature
    "tree", "bush", "rock", "flowers", "mountains", "water", "path", "fence", "cloud", "campfire",
    # town and structures
    "house", "building", "skyline", "tower", "tent", "column", "arch", "stairs", "wall", "bars", "stage_floor",
    # vehicles
    "car", "bus", "boat", "rocket",
    # ready places and lights from scenes / town, to build on
    "street", "day", "dark", "look", "rough", "ambient", "sky_for"] + [n for n in SCENES]

_N = [0]


def _n(kind):
    _N[0] += 1
    return f"sk_{kind}{_N[0]}"


def _c():
    return collection("SET")


def _p(pos):
    return (pos[0], pos[1], pos[2] if len(pos) > 2 else 0.0)


# ------------------------------------------------------------------ light and ground
def outdoor(when="day", ground="#4c9a35", noise=True):
    look(); sky_for(when); _ground(_c(), ground, noise)


def indoor(when="day", wall="#e8c9a0", floor="#8a5a38", trim="#f3f1ea"):
    """Floor, back wall (at y = 8) and side walls (x = +-11). No front wall: camera at y < -2."""
    _room(_c(), wall, floor, trim, when=when)


def space(floor=None):
    """Star sky. floor = colour of the ground, or None for open space / a ship you build yourself."""
    look(); W.space_world(); ambient((.75, .8, 1.0), .25)
    light("sun_s", "SUN", rot=(52, 0, 38), energy=3.0, color=(1, .97, .92), size=1)
    if floor:
        _ground(_c(), floor, half=70)


def cavern(floor="#4a4252", glow_color="#c58bff"):
    """Dark underground with soft fill: caves, mines, sewers, basements."""
    look(); W.sky(top=hexc("#05040a"), bottom=hexc("#0b0a14"), strength=.4); ambient((.8, .75, 1.0), .55)
    _ground(_c(), floor, half=40)
    r = random.Random(31)
    for _ in range(90):                                  # rock wall all around the back
        a = r.uniform(-1.9, 1.9)
        ball(r.uniform(2.2, 4.4), (math.sin(a) * r.uniform(13, 18), math.cos(a) * r.uniform(12, 19), r.uniform(0, 20)),
             r.choice(("#6a5d78", "#7d6b86", "#5a5168")), (1, 1, r.uniform(.7, 1.4)))
    light(_n("fill"), "AREA", (0, -9, 8), 420, (.85, .85, 1), 6, rot=(60, 0, 0))
    light(_n("glow"), "POINT", (0, 9, 4), 500, hexc(glow_color), 1.5, coll=_c())


def underwater(floor="#c9b37a"):
    look(); W.sky(top=hexc("#0d6f9a"), bottom=hexc("#04243f"), strength=.9); ambient((.5, .85, 1.0), .5)
    _ground(_c(), floor, half=60)
    light(_n("sun"), "SUN", rot=(25, 0, 20), energy=2.2, color=(.6, .9, 1), size=4)
    r = random.Random(21)
    for _ in range(40):
        ball(r.uniform(.08, .28), (r.uniform(-12, 12), r.uniform(3, 30), r.uniform(1, 14)), "#bfeaff")


# ------------------------------------------------------------------ shapes
def block(size, pos, color, bevel=.06, rot=(0, 0, 0)):
    """Box of size (x, y, z) centred at pos = (x, y, z)."""
    return B(_c(), _n("b"), size, pos, color, bevel, rot=rot)


def tube(r, h, pos, color, r2=None, rot=(0, 0, 0), sides=24):
    return C(_c(), _n("t"), r, h, pos, color, sides, r2=r2, rot=rot)


def cone(r, h, pos, color, sides=24):
    return C(_c(), _n("k"), r, h, pos, color, sides, r2=.02)


def ball(r, pos, color, scale=(1, 1, 1)):
    return O(_c(), _n("o"), r, pos, color, scale)


def neon(size, pos, color, strength=2.5):
    """A glowing box: screens, windows, signs, magic."""
    return glow(_c(), _n("g"), size, pos, color, strength)


def lamp_light(pos, color="#ffd98a", power=200):
    return light(_n("l"), "POINT", pos, power, hexc(color), .6, coll=_c())


def sign(words, pos, size=1.0, color="#ffffff", back="#17202c"):
    """Readable board facing the camera, centred at pos = (x, y, z). Keep it short."""
    x, y, z = pos
    block((len(words) * size * .72 + size, .25, size * 1.8), (x, y, z), back)
    text(_n("s"), words, (x, y - .16, z), size, M(color), coll=_c())


def scatter(fn, x, y, n=20, keep=4.5, seed=1):
    """Call fn((x, y)) n times at random spots in the x and y ranges, leaving |x| < keep free in front."""
    r = random.Random(seed)
    done = 0
    for _ in range(n * 5):
        px, py = r.uniform(*x), r.uniform(*y)
        if abs(px) < keep and py < 8:
            continue
        fn((px, py))
        done += 1
        if done == n:
            return


# ------------------------------------------------------------------ furniture
def table(pos, w=5, d=2.6, color="#a86a44", h=2.3):
    x, y, z = _p(pos)
    block((w, d, .28), (x, y, z + h), color, .08)
    for s in (-1, 1):
        for t in (-1, 1):
            block((.26, .26, h), (x + s * (w / 2 - .25), y + t * (d / 2 - .25), z + h / 2), color, .03)


def chair(pos, color="#a86a44"):
    x, y, z = _p(pos)
    block((1.5, 1.4, .22), (x, y, z + 1.45), color); block((1.5, .22, 1.9), (x, y + .62, z + 2.45), color)
    for s in (-1, 1):
        for t in (-1, 1):
            block((.18, .18, 1.4), (x + s * .62, y + t * .55, z + .7), color, .02)


def stool(pos, color="#8a5a38"):
    x, y, z = _p(pos)
    tube(.7, .25, (x, y, z + 1.6), color); tube(.14, 1.6, (x, y, z + .8), "#4b5058")


def shelves(pos, w=8, rows=4, seed=3, colors=("#c22a24", "#1f3f9a", "#157a3c", "#f2b01e", "#7a3fc0", "#ef7f1a")):
    """Shelf unit full of goods; pos = its centre on the floor."""
    x, y, z = _p(pos)
    r = random.Random(seed)
    for s in (-1, 1):
        block((.25, 1.2, rows * 2.1 + .4), (x + s * w / 2, y, z + rows * 1.05), "#6b4226", .03)
    for k in range(rows):
        sz = z + .3 + k * 2.1
        block((w, 1.2, .18), (x, y, sz), "#6b4226", .03)
        px = -w / 2 + .3
        while px < w / 2 - 1.0:
            ww, hh = r.uniform(.4, 1.0), r.uniform(.6, 1.5)
            block((ww, .8, hh), (x + px + ww / 2, y - .1, sz + .1 + hh / 2), r.choice(colors), .1)
            px += ww + .2


def counter(pos, w=6, color="#8a5a38"):
    x, y, z = _p(pos)
    block((w, 1.8, 2.9), (x, y, z + 1.45), color, .12); block((w + .4, 2.1, .25), (x, y, z + 3.0), "#3b2616", .05)


def bed(pos, color="#c22a24"):
    x, y, z = _p(pos)
    block((4.2, 6, 1.0), (x, y, z + .7), "#6b4226", .15); block((3.9, 5.5, .45), (x, y - .1, z + 1.4), "#f4f4f2", .2)
    block((4.05, 3.4, .32), (x, y - 1.2, z + 1.72), color, .2); block((2.6, 1.2, .55), (x, y + 2.1, z + 1.85), "#ffffff", .3)


def sofa(pos, color="#2f6fb0", w=7):
    x, y, z = _p(pos)
    block((w, 2.2, 1.2), (x, y, z + .85), color, .25); block((w, .8, 2.8), (x, y + 1.1, z + 2.0), color, .3)
    for s in (-1, 1):
        block((.9, 2.4, 2.1), (x + s * (w / 2 + .35), y, z + 1.2), color, .3)


def screen(pos, w=4, h=2.4, color="#57b6ff"):
    x, y, z = pos
    block((w + .3, .25, h + .3), (x, y, z), "#15181f"); neon((w, .06, h), (x, y - .16, z), color, 1.3)


def window(x, z, w=4, h=4, when="day"):
    """Window on the back wall of indoor()."""
    _window(_c(), _n("w"), x, z, w, h, when)


def door(pos, color="#6b4226"):
    x, y, z = _p(pos)
    block((3.4, .3, 7.4), (x, y, z + 3.7), "#f3f1ea"); block((2.9, .2, 7.0), (x, y - .15, z + 3.5), color)
    ball(.18, (x + .95, y - .35, z + 3.4), "#f2c94c")


def picture(pos, w=2.2, h=2.6, color="#5aa9e6"):
    x, y, z = pos
    block((w + .4, .2, h + .4), (x, y, z), "#3b2616"); block((w, .1, h), (x, y - .14, z), color, 0)


def lamp(pos, on=True):
    x, y, z = _p(pos)
    _lamp(_c(), _n("lp"), x, y, z, on)


def curtain(pos, w=6, h=9, color="#b3202c"):
    x, y, z = _p(pos)
    for k in range(int(w / .55)):
        block((.7, .3 + .25 * (k % 2), h), (x - w / 2 + k * .55, y, z + h / 2), color, .12)


def crate(pos, s=1.6, color="#b07a3f"):
    x, y, z = _p(pos)
    block((s, s, s), (x, y, z + s / 2), color, .08); block((s * 1.04, s * 1.04, s * .12), (x, y, z + s / 2), "#8a5a38", .02)


def barrel(pos, color="#8a5a38"):
    x, y, z = _p(pos)
    tube(.8, 2.0, (x, y, z + 1.0), color)
    for h in (.4, 1.6):
        tube(.85, .16, (x, y, z + h), "#4b5058")


def books(pos, n=8, seed=2):
    x, y, z = _p(pos)
    r = random.Random(seed)
    for k in range(n):
        h = r.uniform(.8, 1.3)
        block((.22, .8, h), (x + k * .26, y, z + h / 2), r.choice(("#c22a24", "#1f3f9a", "#157a3c", "#f2b01e")), .02)


# ------------------------------------------------------------------ nature
def tree(pos, s=1.0, kind="round"):
    """kind: round, pine, palm, dead."""
    x, y, z = _p(pos)
    if kind == "pine":
        _pine(_c(), _n("tp"), x, y, s)
    elif kind == "round":
        _round_tree(_c(), _n("tr"), x, y, s)
    elif kind == "palm":
        for j in range(6):
            tube((.5 - j * .03) * s, 1.5 * s, (x + .06 * j * j * s, y, z + (.7 + j * 1.4) * s), "#8a5a38", sides=10)
        for k in range(7):
            a = k * math.tau / 7
            ball(s, (x + 1.5 * s + math.cos(a) * 2 * s, y + math.sin(a) * 2 * s, z + 8.9 * s), "#2f8432", (2.4, .55, .18)).rotation_euler = (0, .25, a)
    else:
        tube(.45 * s, 6 * s, (x, y, z + 3 * s), "#4a3b30", r2=.2 * s, sides=9)
        for side, h, a in ((-1, 3.8, 50), (1, 4.8, 40), (-1, 5.6, 30)):
            tube(.2 * s, 2.6 * s, (x + side * .9 * s, y, z + h * s + .7 * s), "#4a3b30", r2=.05, rot=(0, side * a, 0), sides=8)


def bush(pos, s=1.0, color="#2f8432"):
    x, y, z = _p(pos)
    for dx, rr in ((0, .9), (-.8, .6), (.8, .65)):
        ball(rr * s, (x + dx * s, y, z + rr * s * .8), color)


def rock(pos, s=1.0, color="#7b7f83"):
    x, y, z = _p(pos)
    ball(.8 * s, (x, y, z + .3 * s), color, (1.3, 1, .7))


def flowers(pos, n=12, spread=2.0, seed=4):
    x, y, z = _p(pos)
    r = random.Random(seed)
    for _ in range(n):
        ball(.16, (x + r.uniform(-spread, spread), y + r.uniform(-spread, spread), z + .2),
             r.choice(("#ffffff", "#ffd84a", "#ff6fa8", "#c58bff")))


def mountains(y=80, color="#56708f", snow=True, seed=6):
    r = random.Random(seed)
    for k in range(7):
        x, s = -60 + k * 20 + r.uniform(-4, 4), r.uniform(.8, 1.4)
        cone(16 * s, 24 * s, (x, y + r.uniform(-6, 6), 12 * s - 1), color, 7)
        if snow:
            cone(5.4 * s, 8.1 * s, (x, y - 8, 20 * s - 1), "#f4f8ff", 7)


def water(pos=(0, 60), size=(200, 90), color="#1f7fc4"):
    """Flat water, centre at pos = (x, y)."""
    box(_n("wat"), (size[0], size[1], .2), (pos[0], pos[1], -.03), mat("sk_water" + color, hexc(color), .15, spec=.6), 0, coll=_c())


def path(width=5, color="#cdb489"):
    block((width, 140, .1), (0, 45, .03), color, 0)


def fence(y=9, x0=-20, x1=20, color="#e9e2cf", h=2.2):
    for k in range(int((x1 - x0) / 1.4) + 1):
        block((.28, .2, h), (x0 + k * 1.4, y, h / 2), color, .03)
    for z in (h * .35, h * .75):
        block((x1 - x0, .14, .22), ((x0 + x1) / 2, y, z), color, .02)


def cloud(pos, s=1.0, color="#ffffff"):
    x, y, z = pos
    for dx, rr in ((0, 2.2), (-2.2, 1.5), (2.2, 1.6)):
        ball(rr * s, (x + dx * s, y, z), color, (1.2, .8, .8))


def campfire(pos):
    x, y, z = _p(pos)
    for a in (0, 60, 120):
        tube(.18, 2.0, (x, y, z + .2), "#5a3a22", rot=(90, 0, a), sides=8)
    for rr, h, col in ((.7, 1.6, "#ff7a1a"), (.42, 1.1, "#ffd23a")):
        flame, _ = strip_emit(_n("em_fire"), hexc(col), 3.0)
        cyl(_n("fl"), rr, h, (x, y, z + .3 + h / 2), flame, 9, coll=_c(), r2=.02)
    lamp_light((x, y - 1, z + 2), "#ff9a3a", 260)


# ------------------------------------------------------------------ town and structures
def house(pos, color="#d99a5b", roof="#8a3b2c", w=7):
    x, y, z = _p(pos)
    block((w, 5, 6), (x, y, z + 3), color, .1)
    for s in (-1, 1):
        block((w * .62, 5.6, .5), (x + s * w * .27, y, z + 7.1), roof, .08, rot=(0, s * 34, 0))
    door((x - w * .22, y - 2.55, z - .8))
    neon((1.6, .1, 1.6), (x + w * .24, y - 2.56, z + 3.4), "#ffe2a0", .8)


def building(pos, w=7, h=18, color="#3f5478", lit="#ffd27a", when="day"):
    x, y, z = _p(pos)
    block((w, 5, h), (x, y, z + h / 2), color, .08)
    r = random.Random(int(x * 7 + y))
    glass, _ = strip_emit(_n("em_b"), hexc(lit), 2.0 if when == "night" else .3)
    for k in range(int(h / 2.4) - 1):
        for j in range(int(w / 1.8)):
            if r.random() < .75:
                box(_n("bw"), (1.0, .1, 1.3), (x - w / 2 + 1.1 + j * 1.8, y - 2.55, z + 2 + k * 2.4), glass, 0, coll=_c())


def skyline(y=45, when="night", seed=8):
    r = random.Random(seed)
    for i in range(16):
        building((-52 + i * 7 + r.uniform(-1, 1), y + r.uniform(-5, 9)), r.uniform(4.5, 6.5), r.uniform(8, 28),
                 r.choice(("#2c3350", "#3a3f63", "#453657", "#27405a")), when=when)


def tower(pos, h=18, color="#f1ede4", band="#c22a24", light_color="#ffe58a"):
    """Lighthouse, watchtower, clock tower base."""
    x, y, z = _p(pos)
    tube(2.6, h, (x, y, z + h / 2), color, r2=1.7)
    tube(2.3, 1.6, (x, y, z + h * .45), band, r2=2.15)
    neon((2.6, 2.6, 1.8), (x, y, z + h + .9), light_color, 2.0); cone(2.4, 2.0, (x, y, z + h + 2.8), band)


def tent(pos, color="#d9512c", s=1.0):
    x, y, z = _p(pos)
    cone(3.4 * s, 4.6 * s, (x, y, z + 2.3 * s), color, 6); block((1.4 * s, .2, 2.0 * s), (x, y - 3.0 * s, z + .9 * s), "#2b1a12")


def column(pos, h=10, color="#e8e2d2"):
    x, y, z = _p(pos)
    tube(.7, h, (x, y, z + h / 2), color)
    for zz in (z + .25, z + h):
        block((2.0, 2.0, .5), (x, y, zz), color)


def arch(pos, w=8, h=9, color="#8b8f96"):
    x, y, z = _p(pos)
    for s in (-1, 1):
        block((1.6, 1.8, h), (x + s * w / 2, y, z + h / 2), color, .15)
    block((w + 1.6, 1.8, 1.6), (x, y, z + h + .8), color, .15)


def stairs(pos, steps=8, w=6, color="#9a9ea6"):
    """Going up and away from the camera."""
    x, y, z = _p(pos)
    for k in range(steps):
        block((w, 1.2, .6 * (k + 1)), (x, y + k * 1.2, z + .3 * (k + 1)), color, .05)


def wall(x, y, w, h, color="#b5332c"):
    block((w, .6, h), (x, y, h / 2), color, .05)


def bars(x, y, w=8, h=8, color="#4b5058"):
    """Cage or prison bars."""
    for k in range(int(w / .9) + 1):
        tube(.1, h, (x - w / 2 + k * .9, y, h / 2), color, sides=8)
    block((w + .3, .3, .3), (x, y, h), color)


def stage_floor(color="#8a5a38", curtain_color="#b3202c"):
    """A show stage with curtains and spot lights; call after indoor() or outdoor()."""
    block((18, 9, .5), (0, 4, -.2), color)
    for s in (-1, 1):
        curtain((s * 6, 7), 3.5, 14, curtain_color)
        light(_n("spot"), "SPOT", (s * 6, -5, 11), 900, (1, .95, .85), .5, rot=(52, 0, s * 38), coll=_c(), spot=40)


# ------------------------------------------------------------------ vehicles (side on, along x)
def _wheels(x, y, z, dx, r=.9):
    for s in (-1, 1):
        for t in (-1, 1):
            tube(r, .5, (x + s * dx, y + t * 1.35, z + r), "#15171c", rot=(90, 0, 0))


def car(pos, color="#d92a22"):
    x, y, z = _p(pos)
    block((6.4, 2.8, 1.5), (x, y, z + 1.55), color, .35); block((3.4, 2.6, 1.4), (x - .3, y, z + 2.9), color, .5)
    block((2.8, 2.66, .9), (x - .3, y, z + 2.95), "#9fd4ff", .2); _wheels(x, y, z, 2.1)


def bus(pos, color="#f2b01e"):
    x, y, z = _p(pos)
    block((12, 3, 4.6), (x, y, z + 3.2), color, .4)
    for k in range(5):
        block((1.7, 3.06, 1.6), (x - 4.4 + k * 2.1, y, z + 4.1), "#9fd4ff", .15)
    _wheels(x, y, z, 4.0, 1.0)


def boat(pos, color="#c22a24", sail=True):
    x, y, z = _p(pos)
    block((6, 2.6, 1.2), (x, y, z + .5), color, .5); block((4.6, 2.2, .3), (x, y, z + 1.2), "#b07a3f")
    if sail:
        tube(.14, 6, (x, y, z + 4.2), "#5a3a22", sides=8); cone(2.0, 4.4, (x + 1.1, y, z + 4.4), "#f4f4f2", 3)


def rocket(pos, color="#e8ebf0", trim="#d92a22"):
    x, y, z = _p(pos)
    tube(2.0, 10, (x, y, z + 6.5), color); cone(2.0, 3.6, (x, y, z + 13.3), trim)
    ball(.9, (x, y - 1.8, z + 8.5), "#57b6ff")
    for s in (-1, 1):
        block((1.6, .4, 3.6), (x + s * 2.4, y, z + 2.2), trim, .2, rot=(0, s * -18, 0))
    tube(1.4, 1.2, (x, y, z + 1.0), "#4b5058", r2=1.0)
