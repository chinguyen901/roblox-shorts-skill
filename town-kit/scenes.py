"""Backgrounds beyond the shopping street, one call each. Import after town:
    from scenes import *
    living_room_set("night"); forest("day"); office(); ...
Every set is built around the origin: people stand near (0, 0, 0) facing -Y, the camera looks towards +Y.
Keep people within |x| < 7 and -4 < y < 5. `when` is "day", "sunset" or "night" (outdoor sets and windows).
Indoor sets have no front wall, so the camera can stand anywhere with y < -2.
SCENES lists what exists; see references/backgrounds.md for which story uses which."""
import math, random
from shotkit import *
from town import look, rough, day, ambient, strip_emit

__all__ = ["SCENES", "sky_for", "living_room_set", "bedroom_set", "kitchen", "classroom_set", "office", "clinic", "shop_inside",
           "park", "forest", "beach", "snowfield", "desert", "rooftop", "cave", "moon_base"]


def M(color, rough_=.75, spec=.2):
    return mat(f"sc_{color}_{rough_}", hexc(color), rough_, spec=spec)


def B(c, n, size, pos, color, bev=.06, rot=(0, 0, 0), **kw):
    return box(n, size, pos, M(color, **kw), bev, rot=rot, coll=c)


def C(c, n, r, h, pos, color, verts=24, r2=None, rot=(0, 0, 0)):
    return cyl(n, r, h, pos, M(color), verts, coll=c, r2=r2, rot=rot)


def O(c, n, r, pos, color, scale=(1, 1, 1)):
    return sphere(n, r, pos, M(color), scale, coll=c, seg=20)


def glow(c, n, size, pos, color, strength=3.0):
    m, _ = strip_emit(f"em_{n}", hexc(color), strength)
    return box(n, size, pos, m, .03, coll=c)


def sky_for(when="day"):
    """Outdoor light. Night keeps faces readable with a cool moon and a soft front fill."""
    if when == "night":
        W.sky(top=hexc("#040921"), bottom=hexc("#16285c"), strength=.8); ambient((.55, .65, 1.0), .16)
        light("moon", "SUN", rot=(50, 0, -35), energy=.9, color=(.55, .7, 1), size=3)
        light("fill_n", "AREA", (0, -9, 7), 260, (.75, .82, 1), 6, rot=(62, 0, 0))
    elif when == "sunset":
        W.sky(top=hexc("#3a2a78"), bottom=hexc("#ff9a4d"), strength=.9); ambient((1.0, .78, .68), .4)
        W.sun(strength=2.6, rot=(70, 0, 46))
    else:
        day()


def _room(c, wall, floor, trim="#f3f1ea", depth=8.0, half=11.0, when="day"):
    """Floor, back and side walls, warm room light. Call first in every indoor set."""
    look()
    W.sky(top=hexc("#1b2030"), bottom=hexc("#2a3148"), strength=.5); ambient((.95, .92, .88), .45)
    B(c, "rm_floor", (half * 2 + 2, depth + 34, .4), (0, depth / 2 - 16, -.2), floor, 0)
    B(c, "rm_back", (half * 2 + 2, .4, 24), (0, depth, 12), wall, 0)
    for s in (-1, 1):
        B(c, f"rm_side{s}", (.4, depth + 34, 24), (s * (half + .2), depth / 2 - 16, 12), wall, 0)
        B(c, f"rm_sks{s}", (.2, depth + 30, .6), (s * half, depth / 2 - 15, .3), trim, 0)
    B(c, "rm_skirt", (half * 2, .2, .6), (0, depth - .3, .3), trim, 0)
    light("rm_key", "AREA", (-4, -6, 11), 900 if when != "night" else 260, (1, .93, .82), 5, rot=(48, 0, -28))
    light("rm_fill", "AREA", (6, -4, 7), 300 if when != "night" else 90, (.85, .9, 1), 5, rot=(60, 0, 45))


def _window(c, n, x, z, w, h, when, y=7.75):
    col = {"day": "#8fd0ff", "sunset": "#ffab66", "night": "#14224a"}[when]
    B(c, n + "f", (w + .5, .2, h + .5), (x, y, z), "#f6f4ee")
    glow(c, n + "g", (w, .1, h), (x, y - .14, z), col, 1.1 if when != "night" else .5)
    B(c, n + "v", (.16, .1, h), (x, y - .22, z), "#f6f4ee", 0); B(c, n + "h", (w, .1, .16), (x, y - .22, z), "#f6f4ee", 0)


def _lamp(c, n, x, y, z=0.0, on=True):
    C(c, n + "base", .5, .16, (x, y, z + .08), "#2b2f36"); C(c, n + "pole", .09, 3.6, (x, y, z + 1.9), "#2b2f36")
    m, _ = strip_emit("em_" + n, hexc("#ffd98a"), 2.4 if on else 0)
    cyl(n + "shade", .85, 1.0, (x, y, z + 4.0), m, 20, coll=c, r2=.5)
    if on:
        light(n + "L", "POINT", (x, y - .4, z + 3.8), 180, (1, .8, .5), .6, coll=c)


def living_room_set(when="day"):
    """Home: sofa, TV stand, rug, framed pictures, window."""
    c = collection("SET"); _room(c, "#e8c9a0", "#8a5a38", when=when)
    _window(c, "win", -5.5, 8.5, 4, 4.2, when)
    B(c, "rug", (10, 6, .06), (0, .6, .04), "#b8413c")
    B(c, "sofa_seat", (8, 2.4, 1.3), (0, 5.4, .9), "#2f6fb0", .25); B(c, "sofa_back", (8, .9, 3), (0, 6.6, 2.1), "#2a639e", .3)
    for s in (-1, 1):
        B(c, f"sofa_arm{s}", (1, 2.6, 2.2), (s * 4.4, 5.5, 1.3), "#2a639e", .3)
        B(c, f"cush{s}", (1.6, .7, 1.4), (s * 2.6, 5.9, 2.2), "#f2b01e", .3)
    for i, (x, z, col) in enumerate(((1.5, 9, "#4fae6a"), (4.6, 8.2, "#f06a8c"), (7.4, 9.4, "#5aa9e6"))):
        B(c, f"pic{i}", (2.2, .2, 2.6), (x, 7.7, z), "#3b2616"); B(c, f"art{i}", (1.8, .1, 2.2), (x, 7.55, z), col, 0)
    _lamp(c, "lamp", 7.4, 5.6, on=when != "day")
    B(c, "shelf", (2.6, 1.2, 4), (-8.8, 6.8, 2), "#6b4226")
    for k in range(9):
        B(c, f"bk{k}", (.22, .8, 1.0 + .2 * (k % 3)), (-9.8 + k * .26, 6.1, 4.6 + .1 * (k % 3)), ["#c22a24", "#1f3f9a", "#157a3c", "#f2b01e"][k % 4], .02)


def bedroom_set(when="night"):
    """Bed, wardrobe, desk lamp, window: waking up, dreams, secrets at night."""
    c = collection("SET"); _room(c, "#9db3d6" if when != "night" else "#4a5478", "#7b5233", when=when)
    _window(c, "win", 3.8, 8, 4.2, 4.4, when)
    B(c, "bed", (5, 6.4, 1.1), (-3.3, 4.3, .8), "#6b4226", .15); B(c, "sheet", (4.7, 5.8, .5), (-3.3, 4.1, 1.55), "#f4f4f2", .2)
    B(c, "blanket", (4.85, 3.8, .34), (-3.3, 2.9, 1.9), "#c22a24", .2); B(c, "pillow", (3, 1.3, .6), (-3.3, 6.3, 2.0), "#ffffff", .3)
    B(c, "head", (5.2, .4, 3.6), (-3.3, 7.6, 1.8), "#55341e", .15)
    B(c, "ward", (3.4, 1.6, 9), (8.6, 6.6, 4.5), "#8a5a38", .1); B(c, "ward_gap", (.08, .1, 8.4), (8.6, 5.75, 4.5), "#3b2616", 0)
    B(c, "stand", (1.6, 1.4, 1.8), (-.6, 6.8, .9), "#6b4226", .1)
    _lamp(c, "night", -.6, 6.8, 1.8, on=True) if when == "night" else None
    for k, x in enumerate((1.2, 2.2, 6.2)):
        B(c, f"post{k}", (.9, .1, 1.2), (x, 7.7, 4.2 + k % 2), ["#f2b01e", "#19a77a", "#7a3fc0"][k], 0)


def kitchen(when="day"):
    """Counters, fridge, table: food, mornings, family."""
    c = collection("SET"); _room(c, "#f1e3b6", "#d9d4c8", when=when)
    for i in range(12):
        for j in range(4):
            if (i + j) % 2:
                B(c, f"til{i}_{j}", (1.8, 1.8, .03), (-10 + i * 1.8, -4 + j * 1.8 * 1.6, .02), "#3f6fb0", 0)
    _window(c, "win", 0, 8.6, 5, 3.6, when)
    for i, x in enumerate((-6.6, -3.3, 0, 3.3)):
        B(c, f"cab{i}", (3.1, 1.8, 3), (x, 6.9, 1.5), "#2e8b74", .08); B(c, f"knob{i}", (.7, .12, .14), (x, 5.95, 2.3), "#e9e9e9", .02)
        B(c, f"up{i}", (3.1, 1.3, 2.4), (x, 7.2, 12.4), "#2e8b74", .08)
    B(c, "counter", (13.2, 2, .25), (-1.65, 6.85, 3.12), "#5b4636", .04)
    B(c, "fridge", (3.2, 2, 8), (6.3, 6.6, 4), "#e7ecef", .25); B(c, "fr_h", (.18, .2, 2), (5.1, 5.5, 5), "#8b959e", .05)
    C(c, "pot", .8, .9, (-3.3, 6.6, 3.7), "#c22a24"); C(c, "kettle", .5, 1.1, (1.6, 6.6, 3.8), "#c0c6cc", r2=.25)
    B(c, "table", (6, 2.8, .3), (-5.2, 1.8, 2.3), "#a86a44", .1)
    for s in (-1, 1):
        for t in (-1, 1):
            B(c, f"leg{s}{t}", (.3, .3, 2.2), (-5.2 + s * 2.7, 1.8 + t * 1.1, 1.1), "#6b4226", .03)
    for k in range(3):
        O(c, f"fruit{k}", .35, (-5.8 + k * .6, 1.8, 2.8), ["#e0561e", "#c8d22a", "#c22a24"][k])


def classroom_set(when="day"):
    """Green board, desks, teacher's desk: school stories."""
    c = collection("SET"); _room(c, "#cfe3c4", "#b5855a", when=when)
    B(c, "board_f", (12.6, .25, 6.6), (0, 7.75, 6.6), "#8a5a38"); B(c, "board", (12, .1, 6), (0, 7.56, 6.6), "#1d4d38", 0)
    for k, (x, z, w) in enumerate(((-3, 8.2, 4), (-2, 7.2, 5), (3, 5.6, 3))):
        B(c, f"chalk{k}", (w, .03, .14), (x, 7.48, z), "#e8efe9", 0)
    _window(c, "win", -8.8, 8, 3, 4.6, when); _window(c, "win2", 8.8, 8, 3, 4.6, when)
    for i, x in enumerate((-7.2, -3.8, 3.8, 7.2)):
        for j, y in enumerate((-1.0, 3.2)):
            n = f"d{i}{j}"
            B(c, n, (2.6, 1.6, .2), (x, y, 2.2), "#d9a45b", .05)
            for s in (-1, 1):
                B(c, n + f"l{s}", (.16, 1.2, 2.1), (x + s * 1.1, y, 1.05), "#4b5058", .02)
            B(c, n + "book", (.9, .7, .18), (x - .4, y, 2.42), ["#c22a24", "#1f3f9a"][(i + j) % 2], .02)
    B(c, "tdesk", (4.6, 1.6, 2.6), (6.6, 6.2, 1.3), "#8a5a38", .1); O(c, "apple", .34, (5.4, 6.0, 2.95), "#c22a24")


def office(when="day"):
    """Desks with monitors, shelves, city window: work, bosses, deadlines."""
    c = collection("SET"); _room(c, "#cdd3dd", "#59606e", when=when)
    _window(c, "win", 0, 8, 12, 6.5, when)
    r = random.Random(7)
    for k in range(9):
        h = r.uniform(1.5, 4.5)
        B(c, f"sky{k}", (1.1, .06, h), (-5.2 + k * 1.3, 7.48, 4.8 + h / 2), "#3d4c70" if when != "night" else "#0d142c", 0)
    for i, x in enumerate((-4.6, 4.6, 0.0)):
        y = 3.8 if i < 2 else 6.2; n = f"od{i}"
        B(c, n, (3.8, 1.8, .2), (x, y, 2.4), "#e9e2cf", .05)
        for s in (-1, 1):
            B(c, n + f"l{s}", (.2, 1.4, 2.3), (x + s * 1.7, y, 1.15), "#3a3f49", .02)
        B(c, n + "mon", (2.0, .18, 1.35), (x, y + .3, 3.5), "#15181f", .05); glow(c, n + "scr", (1.75, .04, 1.1), (x, y + .19, 3.5), "#57b6ff", 1.4)
        B(c, n + "pap", (.8, .6, .12), (x - 1.1, y - .4, 2.57), "#ffffff", 0)
    C(c, "potp", .7, 1.3, (9.4, 6.6, .65), "#b5613a", r2=.9)
    for k in range(7):
        O(c, f"leaf{k}", .7, (9.4 + math.sin(k) * .6, 6.6 + math.cos(k) * .4, 1.9 + k * .35), "#2f7d3a", (1, .7, 1.2))


def clinic(when="day"):
    """Hospital or doctor's room: bed, curtain, monitor, red cross. For calm story scenes, not medical advice."""
    c = collection("SET"); _room(c, "#dcefee", "#b9c9cc", trim="#7fb9b4", when=when)
    _window(c, "win", -6.5, 8, 4, 4, when)
    B(c, "cross_v", (.7, .12, 2.4), (3, 7.7, 9.6), "#d3202a", .02); B(c, "cross_h", (2.4, .12, .7), (3, 7.68, 9.6), "#d3202a", .02)
    B(c, "bed", (6.2, 2.8, .7), (-3.4, 5.2, 1.6), "#e8e8ea", .15); B(c, "frame", (6.4, 3, .3), (-3.4, 5.2, 1.1), "#8b959e", .05)
    B(c, "pill", (1.4, 2.2, .5), (-5.6, 5.2, 2.2), "#ffffff", .25); B(c, "blank", (3.6, 2.9, .35), (-2.4, 5.2, 2.05), "#57a7c9", .15)
    for s in (-1, 1):
        for t in (-1, 1):
            B(c, f"bl{s}{t}", (.2, .2, 1.1), (-3.4 + s * 2.9, 5.2 + t * 1.2, .55), "#6d7781", .02)
    C(c, "iv", .07, 6.5, (.6, 5.6, 3.25), "#8b959e"); B(c, "ivbag", (.7, .2, 1.1), (.6, 5.5, 5.9), "#bfe3ff", .1)
    B(c, "mon", (2.2, .5, 1.6), (4.6, 7.0, 4.6), "#20242c", .1); glow(c, "beat", (1.8, .05, .12), (4.6, 6.7, 4.6), "#46ff8a", 2.5)
    for k in range(9):
        B(c, f"cur{k}", (.75, .3 + .2 * (k % 2), 9), (6.6 + k * .55, 6.6, 4.8), "#7fc4c0", .1)


def shop_inside(when="day"):
    """Shelves full of goods and a counter: buying, selling, strange items."""
    c = collection("SET"); _room(c, "#f3d9a4", "#a9693f", when=when)
    cols = ["#c22a24", "#1f3f9a", "#157a3c", "#f2b01e", "#7a3fc0", "#ef7f1a", "#19a7c0"]
    r = random.Random(3)
    for k in range(5):
        z = 3.2 + k * 2.1
        B(c, f"sh{k}", (19, 1.1, .2), (0, 7.1, z), "#6b4226", .03)
        x, i = -9.0, 0
        while x < 9:
            w, h = r.uniform(.5, 1.2), r.uniform(.7, 1.6)
            B(c, f"g{k}_{i}", (w, .8, h), (x + w / 2, 7.0, z + .1 + h / 2), r.choice(cols), .12)
            x += w + .25; i += 1
    B(c, "counter", (6.5, 1.8, 3), (-6.4, 3.4, 1.5), "#8a5a38", .12); B(c, "top", (6.9, 2.1, .25), (-6.4, 3.4, 3.1), "#3b2616", .05)
    B(c, "till", (1.4, 1, .9), (-7.6, 3.4, 3.7), "#2b2f36", .12)
    glow(c, "sign", (5, .1, 1.1), (4.4, 6.4, 13.6), "#ff5fa8", 2.0)


def _ground(c, color, noise=True, half=90):
    m = rough("g_" + color, hexc(color), 2.5, .22) if noise else M(color)
    box("ground", (half * 2, half * 2.4, .4), (0, half * .6, -.2), m, 0, coll=c)


def _pine(c, i, x, y, s):
    C(c, f"pt{i}", .4 * s, 3 * s, (x, y, 1.5 * s), "#3b2616", 8)
    for j in range(4):
        C(c, f"pn{i}_{j}", (3.1 - j * .6) * s, 2.8 * s, (x, y, (3.4 + j * 1.9) * s), ("#17452a", "#1f5631")[j % 2], 9, r2=.1)


def _round_tree(c, i, x, y, s):
    C(c, f"rt{i}", .45 * s, 4 * s, (x, y, 2 * s), "#5a3a22", 10)
    for j, (dx, dz, rr) in enumerate(((0, 5.6, 2.4), (-1.5, 4.6, 1.6), (1.5, 4.8, 1.7))):
        O(c, f"rc{i}_{j}", rr * s, (x + dx * s, y, dz * s), ("#3f9a3a", "#2f8432", "#4cab44")[j])


def park(when="day"):
    """Grass, path, bench, round trees, pond: friends, waiting, quiet talks."""
    c = collection("SET"); look(); sky_for(when); _ground(c, "#4c9a35")
    B(c, "path", (6, 140, .1), (0, 45, .03), "#cdb489", 0)
    for s in (-1, 1):
        B(c, f"seat{s}", (4, 1.3, .25), (s * 5.2, 5, 1.6), "#a86a44", .05); B(c, f"bk{s}", (4, .25, 1.4), (s * 5.2, 5.7, 2.6), "#a86a44", .05)
        for t in (-1, 1):
            B(c, f"bl{s}{t}", (.3, 1.1, 1.6), (s * 5.2 + t * 1.7, 5.1, .8), "#2b2f36", .03)
    C(c, "pond", 6, .1, (-13, 16, .05), "#3f97dc", 40)
    r = random.Random(11)
    for i in range(34):
        s = -1 if i % 2 else 1
        _round_tree(c, i, s * r.uniform(11, 34), r.uniform(9, 75), r.uniform(.9, 1.6))
    for i in range(46):
        x, y = r.choice((-1, 1)) * r.uniform(3.8, 16), r.uniform(-2, 30)
        O(c, f"fl{i}", .16, (x, y, .2), r.choice(["#ffffff", "#ffd84a", "#ff6fa8", "#c58bff"]))


def forest(when="day"):
    """Deep pine woods with a narrow trail: being lost, hiding, discoveries."""
    c = collection("SET"); look(); sky_for(when); _ground(c, "#2b5a24")
    B(c, "trail", (4.5, 120, .08), (0, 40, .03), "#6e5433", 0)
    r = random.Random(5); i = 0
    for row in range(16):
        for s in (-1, 1):
            for k in range(3):
                _pine(c, i, s * (7.5 + k * 6 + r.uniform(-2, 2)), 2 + row * 5 + r.uniform(-2, 2), r.uniform(.9, 1.8)); i += 1
    for k in range(11):
        _pine(c, i, -30 + k * 6, 84 + r.uniform(-3, 3), 2.2); i += 1
    for k in range(14):
        O(c, f"rock{k}", r.uniform(.3, .9), (r.choice((-1, 1)) * r.uniform(3.2, 7), r.uniform(-1, 24), .2), "#7b7f83", (1.2, 1, .7))


def beach(when="day"):
    """Sand, sea, palms: holidays, bottles from the sea, goodbyes."""
    c = collection("SET"); look(); sky_for(when)
    box("sand", (180, 60, .4), (0, -8, -.2), rough("sand", hexc("#e3c586"), 3, .12), 0, coll=c)
    box("sea", (260, 200, .3), (0, 122, -.3), M("#1f7fc4", .2, .6), 0, coll=c)
    for k in range(7):
        B(c, f"foam{k}", (10 - k % 3 * 2, .5, .05), (-24 + k * 8, 22.6 + (k % 2) * 2.4, -.1), "#f2fbff", .02)
    for n, (x, y) in enumerate(((-6, 11), (7, 15), (-12, 20))):
        for j in range(6):
            C(c, f"trk{n}_{j}", .5 - j * .03, 1.5, (x + .12 * j * j * .5, y, .7 + j * 1.4), "#8a5a38", 10)
        tx = x + .06 * 25
        for k in range(7):
            a = k * math.tau / 7
            O(c, f"frond{n}_{k}", 1.0, (tx + math.cos(a) * 2.0, y + math.sin(a) * 2.0, 8.9), "#2f8432", (2.4, .55, .18)).rotation_euler = (0, .25, a)
    C(c, "umb_p", .12, 5, (5.2, 6.5, 2.5), "#e9e9e9"); C(c, "umb", 3, 1.2, (5.2, 6.5, 5.2), "#d92a22", 12, r2=.1)
    B(c, "towel", (3, 4.6, .06), (6.6, 4.5, .04), "#2f9ad8", 0); O(c, "ball", .7, (-5, 3.5, .7), "#ef7f1a")


def snowfield(when="day"):
    """Snow, white-capped pines, a cabin and a snowman: winter, cold, holidays."""
    c = collection("SET"); look(); sky_for(when); _ground(c, "#dfe9f5", half=90)
    r = random.Random(9)
    for i in range(30):
        s = -1 if i % 2 else 1
        x, y, k = s * r.uniform(9, 36), r.uniform(12, 80), r.uniform(.9, 1.7)
        _pine(c, i, x, y, k); C(c, f"cap{i}", 1.0 * k, 1.1 * k, (x, y, 9.6 * k), "#ffffff", 9, r2=.05)
    B(c, "cab", (8, 6, 5), (-11, 14, 2.5), "#8a5a38", .1)
    for s in (-1, 1):
        B(c, f"roof{s}", (5.2, 6.6, .5), (-11 + s * 2.2, 14, 6.0), "#f4f8ff", .1, rot=(0, s * 32, 0))
    glow(c, "cwin", (1.8, .1, 1.6), (-9.2, 10.9, 2.8), "#ffcf6a", 2.2); B(c, "cdoor", (1.6, .15, 3), (-12.4, 10.95, 1.5), "#4a2d18", .05)
    for k, (rr, z) in enumerate(((1.5, 1.3), (1.05, 3.4), (.72, 4.9))):
        O(c, f"sm{k}", rr, (7.4, 6, z), "#ffffff")
    C(c, "nose", .14, .8, (7.4, 5.1, 4.95), "#ef7f1a", r2=.02, rot=(90, 0, 0)); C(c, "smhat", .6, .9, (7.4, 6, 5.9), "#15171c")


def desert(when="day"):
    """Dunes, cacti, flat rocks: long journeys, emptiness, treasure."""
    c = collection("SET"); look(); sky_for(when); _ground(c, "#d99f55")
    r = random.Random(2)
    for i in range(16):
        O(c, f"dune{i}", r.uniform(9, 18), (r.uniform(-60, 60), r.uniform(34, 95), -4), "#e2ab60", (1.6, 1, .5))
    for n, (x, y, s) in enumerate(((-8.5, 9, 1.0), (9.5, 14, 1.3), (-17, 24, 1.6), (15, 30, 1.2))):
        C(c, f"cac{n}", .75 * s, 7 * s, (x, y, 3.5 * s), "#2f7d3a", 12)
        for side, z in ((-1, 3.2), (1, 4.4)):
            C(c, f"arm{n}{side}", .45 * s, 1.8 * s, (x + side * 1.2 * s, y, z * s), "#2f7d3a", 10, rot=(0, 90, 0))
            C(c, f"up{n}{side}", .45 * s, 2.4 * s, (x + side * 2.0 * s, y, (z + 1.1) * s), "#2f7d3a", 10)
    for k in range(10):
        O(c, f"rk{k}", r.uniform(.4, 1.1), (r.choice((-1, 1)) * r.uniform(4.5, 16), r.uniform(0, 26), .2), "#a8713f", (1.3, 1, .55))


def rooftop(when="night"):
    """Roof edge over a city skyline: secrets, big decisions, looking out."""
    c = collection("SET"); look(); sky_for(when)
    B(c, "roof", (26, 40, .5), (0, -10, -.25), "#4b5058", 0)
    B(c, "edge", (26, .9, 1.6), (0, 10, .8), "#8b8f96", .08); B(c, "cap", (26.4, 1.2, .25), (0, 10, 1.72), "#c3c7cc", .05)
    B(c, "hut", (4.6, 4, 5), (-9, 6, 2.5), "#7a6a5a", .1); B(c, "hdoor", (1.6, .1, 3.2), (-9, 3.95, 1.6), "#3b2616", .03)
    C(c, "tank", 1.8, 3.4, (9.4, 6.5, 3.6), "#8a5a38", 16); C(c, "tcap", 2.0, 1.0, (9.4, 6.5, 5.8), "#5a3a22", 16, r2=.1)
    r = random.Random(8)
    lit, _ = strip_emit("em_city", hexc("#ffd27a"), 2.2 if when == "night" else .25)
    for i in range(28):
        x, y, w, h = -48 + i * 3.6 + r.uniform(-1, 1), r.uniform(28, 62), r.uniform(3.5, 6), r.uniform(5, 24)
        B(c, f"bld{i}", (w, 3, h + 20), (x, y, h / 2 - 10), r.choice(["#2c3350", "#3a3f63", "#453657", "#27405a"]), 0)
        for k in range(int(h / 2)):
            if r.random() < .6:
                box(f"wl{i}_{k}", (w * .55, .1, .45), (x, y - 1.6, k * 2 + .8), lit, 0, coll=c)


def cave(when="night"):
    """Rock cavern with glowing crystals: hidden places, mystery."""
    c = collection("SET"); look()
    W.sky(top=hexc("#05040a"), bottom=hexc("#0b0a14"), strength=.4); ambient((.7, .65, 1.0), .5)
    _ground(c, "#4a4252", half=40)
    r = random.Random(13)
    for i in range(130):
        a = r.uniform(-1.9, 1.9)
        x, y, z = math.sin(a) * r.uniform(13, 19), math.cos(a) * r.uniform(12, 20), r.uniform(0, 22)
        O(c, f"rk{i}", r.uniform(2.4, 4.8), (x, y, z), r.choice(["#6a5d78", "#7d6b86", "#5a5168"]), (1, 1, r.uniform(.7, 1.4)))
    for i in range(22):
        x, y = r.choice((-1, 1)) * r.uniform(4.5, 10), r.uniform(1, 11)
        m, _ = strip_emit(f"em_cr{i % 3}_{i}", hexc(["#57e6ff", "#c58bff", "#6dffa8"][i % 3]), 2.6)
        cyl(f"cry{i}", r.uniform(.2, .5), r.uniform(1, 3), (x, y, .8), m, 6, coll=c, r2=.02, rot=(r.uniform(-25, 25), r.uniform(-25, 25), 0))
    for k, x in enumerate((-6, 6)):
        light(f"cg{k}", "POINT", (x, 4, 2.5), 320, (.45, .85, 1) if k else (.8, .55, 1), 1.0, coll=c)
    light("cfill", "AREA", (0, -9, 8), 380, (.8, .8, 1), 6, rot=(60, 0, 0))


def moon_base(when="night"):
    """Grey moon ground, dome, Earth in a star sky: space and far-future stories."""
    c = collection("SET"); look(); W.space_world(); ambient((.75, .8, 1.0), .22)
    light("sun_s", "SUN", rot=(52, 0, 38), energy=3.2, color=(1, .97, .92), size=1)
    _ground(c, "#8d9096", half=70)
    r = random.Random(17)
    for i in range(26):
        x, y, s = r.uniform(-34, 34), r.uniform(7, 55), r.uniform(.8, 3)
        C(c, f"cr{i}", s, .25, (x, y, .08), "#6b6e75", 20); C(c, f"cri{i}", s * .7, .28, (x, y, .1), "#56595f", 20)
    O(c, "dome", 5, (-10, 17, 0), "#e8ebf0"); glow(c, "dwin", (2.4, .2, 1.4), (-9, 12.2, 2.2), "#57b6ff", 2.2)
    C(c, "mast", .15, 8, (9, 12, 4), "#c0c6cc"); C(c, "dish", 1.8, .5, (9, 12, 8.2), "#e8ebf0", 20, r2=.4, rot=(55, 0, 20))
    O(c, "earth", 6, (15, 62, 27), "#1f6fd0")
    for k, (dx, dz, s) in enumerate(((-2, 2, 2.2), (2, -1, 1.8), (-.5, -3, 1.3))):
        O(c, f"land{k}", s, (15 + dx, 57, 27 + dz), "#2f9a4a", (1.2, .5, 1))


SCENES = {
    "living_room_set": "home: sofa, pictures, window", "bedroom_set": "bed, wardrobe, night lamp", "kitchen": "counters, fridge, table",
    "classroom_set": "green board and desks", "office": "desks, screens, city window", "clinic": "hospital room",
    "shop_inside": "shelves and counter", "park": "grass, bench, pond, trees", "forest": "pine woods and trail",
    "beach": "sand, sea, palms", "snowfield": "snow, cabin, snowman", "desert": "dunes and cacti",
    "rooftop": "city skyline", "cave": "glowing crystals", "moon_base": "moon, dome, Earth"}
