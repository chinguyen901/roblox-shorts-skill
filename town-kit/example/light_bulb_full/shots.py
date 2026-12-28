"""Light Bulb Town, the full one-minute story."""
from shotkit import *
from rbx import story
from rbx.story import *
sys.path.insert(0, os.path.join(STUDIO, "town")); from town import *
V = Video(__file__); story.bind(V)
w = V.w
UP = dict(armL=(8, 150), armR=(8, 150)); OUT = dict(armL=(10, 60), armR=(10, 60)); HOLD = dict(armL=(4, 66), armR=(4, 66))


# ------------------------------------------------------------------ helpers
def lit(nm): return mat("litwin", hexc("#0c1c46"), .3, emit=hexc("#ffb93a"), estr=1.5)
def dead(nm): return mat("deadwin", hexc("#0c1c46"), .2)


def night(windows=True, lvl=.2, n=9):
    dark(lvl); street(lit if windows else dead, n=n)
    if windows: light("glow", "AREA", (0, 26, 14), 8000, (1, .72, .35), 24, target=(0, 20, 0))


def keyl(p, k=1.0, front=(-3, -8, 4)):
    """Soft moon key and rim around a point, so faces read in the dark."""
    p = Vector(p)
    light("rim", "AREA", tuple(p + Vector((4, 5, 6))), 420 * k, (.4, .6, 1), 5, target=tuple(p)); light("fill", "AREA", tuple(p + Vector(front)), 260 * k, (.5, .64, 1), 6, target=tuple(p))


def wcam(t0, t1, p, d0, d1, yaw0=0, yaw1=0, pitch=2, lens=25, **kw):
    c = Cam(); c.push(t0, t1, p, d0, d1, yaw=yaw0, yaw1=yaw1, pitch=pitch, lens=lens, fstop=8, **kw); return c


def shades(ch):
    k = mat("shade", hexc("#08090c"), .08)
    for s in (-1, 1): box(f"{ch.name}sg{s}", (.5, .1, .34), (s * .29, -.64, .13), k, .07, parent=ch.head, coll=ch.coll)
    box(ch.name + "sgb", (.9, .06, .08), (0, -.63, .24), k, .02, parent=ch.head, coll=ch.coll)


def teacher2(t0, t1, expr="happy", loc=(0, 0, 0), rot=0):
    ch = person("MsLee", "#1c9a8f", "#2a2f3c", "#4a2414", "long", facekind="girl", expr=expr, loc=loc, rot=rot, t0=t0, t1=t1, sleeves="long", vneck="#f4f4f4", extras=("glasses",))
    return ch


def num(txt, loc, t, size=2.2, rot=(90, 0, 0), until=None):
    m = mat("numglow", hexc("#ffd84a"), .4, emit=hexc("#ffc21e"), estr=2.2)
    o = text("num" + txt, txt, loc, size, m, rot=rot, extrude=.08)
    for f, s in ((F(t) - 1, .001), (F(t) + 2, 1.25), (F(t) + 5, 1.0)): o.scale = (s,) * 3; o.keyframe_insert("scale", frame=f)
    if until:
        for f, s in ((F(until), 1.0), (F(until) + 2, .001)): o.scale = (s,) * 3; o.keyframe_insert("scale", frame=f)


def rain(t0, t1, c=(0, 24, 0), n=420, span=(30, 44, 24)):
    r = random.Random(7); vs, fs = [], []
    for i in range(n):
        x, y, z = (r.uniform(-.5, .5) * span[0] + c[0], r.uniform(-.5, .5) * span[1] + c[1], r.uniform(0, 2) * span[2]); k = len(vs)
        vs += [(x - .018, y, z), (x + .018, y, z), (x + .06, y, z + 1.3), (x + .024, y, z + 1.3)]; fs.append((k, k + 1, k + 2, k + 3))
    me = D.meshes.new("rain"); me.from_pydata(vs, [], fs); me.materials.append(mat("rain", hexc("#9fc0ee"), .4, emit=hexc("#7fa6e0"), estr=.7))
    o = D.objects.new("rain", me); bpy.context.scene.collection.objects.link(o)
    o.location.z = 0; o.keyframe_insert("location", frame=F(t0)); o.location.z = -span[2] * min(1, (t1 - t0) / .75); o.keyframe_insert("location", frame=F(t1))
    for fc in core.fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"


def flash(ts, loc=(0, -6, 26), e=60000):
    l = light("flash", "AREA", loc, 0, (.8, .88, 1), 20, target=(0, 14, 0)); ks = []
    for t in ts: ks += [(t, e), (t + .07, e * .15), (t + .12, e * .7), (t + .2, 0)]
    step(l.data, [(ts[0] - .5, 0)] + ks, "energy")


def shiver(ch, t0, t1, a=2.2):
    t, k = t0, 0
    while t < t1: ch.pose(t, torso=(a * (1 if k % 2 else -1), 6, 0), interp="LINEAR"); t += 1 / 15; k += 1


def crowd_night(t0, t1, spots, expr="scared", keys=((0, 0),), power=0):
    out = []
    for i, (x, y, r) in enumerate(spots):
        ch = townie2(i, t0, t1, expr=expr, loc=(x, y, 0), rot=r); bulb(ch, [(t0, v) if n == 0 else (t, v) for n, (t, v) in enumerate(keys)], power=power); out.append(ch)
    return out


# ------------------------------------------------------------------ 1. the rule
@S(1, 0, 7, "HOOK: the whole street walks at us, a bulb over every head")
def s01(t0, t1):
    day(); street()
    for i, (x, y) in enumerate(((-1.9, 2.5), (2.3, 4.5), (-5.6, 9), (6.2, 11), (.9, 14), (-2.9, 18))):
        ch = townie2(i, t0, t1, expr=("joy", "happy", "grin")[i % 3], loc=(x, y + 4, 0))
        ch.walk(t0, t1 + .2, (x, y + 4, 0), (x, y - 2.2, 0), rate=2.2 + .15 * i, swing=36, arm=34, start_phase=i)
        bulb(ch, [(t0, 1 if i == 0 else 0), (t0 + .25 + .17 * i, .9)], power=60, s=.85)
    c = Cam(); c.push(t0, t1, (0, 5, 4.2), 19, 12.5, yaw=-14, yaw1=5, pitch=13, pitch1=5, lens=21, lens1=23, fstop=11)
    sfx(t0 + .05, "whoosh"); sfx(t0 + .25, "ding", .5); sfx(t0 + .8, "ding", .5)


@S(2, 7, 12, "tilt up from the face to the bulb")
def s02(t0, t1):
    day(); street()
    ch = townie2(0, t0, t1, expr="happy"); bulb(ch, [(t0, 0), (t0 + .5, 1)]); ch.act(t0 + .15, "point", armR=(150, 12), head=(0, -14, 0))
    c = Cam(); c.key(t0, (1.6, -8.2, 4.2), (0, 0, 4.0), lens=26); c.key(t1, (.5, -6.4, 4.6), (0, 0, 5.7), lens=26)
    sfx(t0 + .5, "ding"); sfx(t0, "whoosh", .6)


@S(3, 12, 17, "get an idea, and DING")
def s03(t0, t1):
    day(); street(); d = w(16)
    ch = townie2(1, t0, t1, expr="sus"); ch.act(t0, "think"); bulb(ch, [(t0, 0), (d, 1.2)]); ch.face(d, "gasp"); ch.act(d, "cheer", settle=.2, **UP)
    wcam(t0, t1, (0, 0, 5.0), 9.5, 7.0, 16, 4); sfx(d, "ding", 1.3); sfx(d, "pop", .7)


@S(4, 17, 20, "it lights up: bulb close-up")
def s04(t0, t1):
    day(); street()
    ch = townie2(1, t0, t1, expr="joy"); bulb(ch, [(t0, 1.3)]); wcam(t0, t1, (0, 0, 6.2), 5.2, 3.6, -12, 6, -6, 27, roll=-5); sfx(t0, "whoosh", .7)


def baker_day(t0, t1, n=6, yaw=(72, 56)):
    day(); street(); loc = (-8.8, 27, 0); b = baker(t0, t1, loc, rot=62); cake(b); b.pose(t0, armL=(62, -10), armR=(62, -10)); ks = [(t0, 0)]
    for k in range(n):
        a = t0 + .1 + k * .2; ks += [(a, 1.1), (a + .1, 0)]; sfx(a, "ding", .7); b.pose(a, hipz=.18); b.pose(a + .1, hipz=0); b.face(a, ("joy", "gasp", "grin")[k % 3])
    bulb(b, ks, z=2.55, power=160); wcam(t0, t1, (-8.8, 27, 4.6), 12.5, 10, *yaw, 1)


@S(5, 20, 26, "the baker gets ten a day")
def s05(t0, t1): baker_day(t0, t1, 5)


@S(6, 26, 30, "my teacher, about to sneeze")
def s06(t0, t1):
    day(); street(); h = teacher2(t0, t1, "smile", (0, 2, 0)); bulb(h, [(t0, 0)]); h.act(t0, "hold", armL=(70, -10), armR=(70, -10))
    box("book", (1.5, .2, 1.1), (0, -1.75, .5), mat("bookc", hexc("#c22a24"), .6), .04, parent=h.hip, coll=h.coll); h.face(t0 + .55, "sleepy"); h.look(t0 + .5, 0, -16)
    wcam(t0, t1, (0, 2, 4.4), 10.5, 8.6, -18, -8)


@S(7, 30, 34, "ah... CHOO: ding")
def s07(t0, t1):
    day(); street(); d = w(33) + .05; h = teacher2(t0, t1, "yawn", (0, 2, 0)); bulb(h, [(t0, 0), (d, 1.4)])
    h.pose(t0, head=(0, -14, 0), torso=(0, -8, 0), armL=(60, 20), armR=(60, 20)); h.pose(d - .1, head=(0, -24, 0), torso=(0, -14, 0)); h.pose(d, head=(0, 24, 0), torso=(0, 24, 0), hipz=.2); h.pose(d + .25, head=(0, -4, 0), torso=(0, 0, 0), hipz=0)
    h.face(d - .02, "shout"); h.face(d + .28, "joy")
    for k in range(9):
        o = box(f"pg{k}", (.8, .03, 1.0), (0, -.5, 3), mat("paper", hexc("#f7f5ee"), .7), 0); r = random.Random(k)
        for ff, p in ((F(d) - 1, (0, 1.5, 2.6)), (F(d), (0, .8, 3)), (F(d) + 16, (r.uniform(-5, 5), r.uniform(-6, -1), r.uniform(3, 8)))): o.location = p; o.rotation_euler = (r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-3, 3)); o.scale = ((.001,) * 3 if ff < F(d) else (1, 1, 1)); o.keyframe_insert("scale", frame=ff); o.keyframe_insert("location", frame=ff); o.keyframe_insert("rotation_euler", frame=ff)
    wcam(t0, t1, (0, 2, 4.8), 8.6, 9.6, 6, 2); sfx(d, "ding", 1.2); sfx(d, "pop", 1.1); sfx(d - .05, "whoosh", .8)


@S(8, 34, 39, "little sister Zoe skips up the street")
def s08(t0, t1):
    day(); street(); z = sister(t0, t1, "joy", (.6, 9, 0)); z.walk(t0, t1, (.6, 9, 0), (0, 1.5, 0), rate=3.0, swing=40, arm=40, bob=.4); bulb(z, [(t0, 1.4)], s=1.15, power=200)
    for i, (x, y, r) in enumerate(((-5, 8, 60), (5.4, 6, -60))):
        ch = townie2(i + 2, t0, t1, expr="scared", loc=(x, y, 0), rot=r); bulb(ch, [(t0, 0)]); ch.act(t0 + .2, "shock", armL=(120, -10), armR=(120, -10))
    c = Cam(); c.key(t0, (-1.5, -5, 3.2), (.6, 9, 4.2), lens=24); c.key(t1, (1.0, -9, 4.2), (0, 1.5, 4.6), lens=25); sfx(t0, "whoosh", .7); sfx(t0 + .3, "sparkle", .6)


@S(9, 39, 45, "so bright she wears sunglasses")
def s09(t0, t1):
    day(); street()
    z = sister(t0, t1, "grin"); z.act(t0 + .1, "idle", armL=(30, 45), armR=(30, 45)); bulb(z, [(t0, 1.0), (w(41), 2.2)], s=1.3, power=480)
    h = hero(t0, t1, "worried", (-2.7, 1.3, 0)); h.act(w(41), "recoil", armL=(120, -20)); bulb(h, [(t0, 0)], dead=True); h.face(w(41), "scared")
    wcam(t0, t1, (-.7, 0, 4.4), 11, 7.6, 16, 3, -1, 24); sfx(w(41), "ding"); sfx(w(41), "boom", .5)


# ------------------------------------------------------------------ 2. me
@S(10, 45, 46, "Me?")
def s10(t0, t1):
    day(); street(); h = hero(t0, t1, "gasp"); h.act(t0, "point", armR=(60, -50), armL=(0, 6)); bulb(h, [(t0, 0)], dead=True); wcam(t0, t1, (0, -.2, 4.7), 7.4, 6.4, 8, 3, 1); sfx(t0, "thud", .7)


@S(11, 46, 51, "never turned on: the dead bulb")
def s11(t0, t1):
    day(); street(); h = hero(t0, t1, "bored"); bulb(h, [(t0, 0)], dead=True); h.look(t0 + .35, 0, -16); h.face(t0 + .35, "lookup")
    c = Cam(); c.key(t0, (-1.2, -7.6, 4.6), (0, 0, 4.7), lens=25); c.key(t1, (.4, -5.2, 5.0), (0, 0, 6.0), lens=26)


@S(12, 51, 53, "not once")
def s12(t0, t1):
    day(); street(); h = hero(t0, t1, "worried"); h.act(t0, "slump", torso=(0, 5, 0), head=(0, 6, 0)); bulb(h, [(t0, 0)], dead=True); wcam(t0, t1, (0, -.3, 4.75), 5.0, 4.1, 5, 0, 1)


@S(13, 53, 56, "I tried everything")
def s13(t0, t1):
    day(); street(); h = hero(t0, t1, "determined"); bulb(h, [(t0, 0)], dead=True); h.act(t0 + .1, "fists", armL=(70, 30), armR=(70, 30)); wcam(t0, t1, (0, 0, 4.2), 11.5, 9.0, -24, -12, -9, 23); sfx(t0, "whoosh", .8)


@S(14, 56, 59, "I shook it")
def s14(t0, t1):
    day(); street(); h = hero(t0, t1, "angry"); e = bulb(h, [(t0, 0)], dead=True); h.pose(t0, armL=(172, -8), armR=(172, -8)); t, k = t0, 0
    while t < t1:
        s = 1 if k % 2 else -1; e.rotation_euler[1] = .35 * s; e.location.x = .16 * s; e.keyframe_insert("rotation_euler", frame=F(t)); e.keyframe_insert("location", frame=F(t)); h.pose(t, head=(8 * s, -6, 6 * s)); sfx(t, "clink", .7); t += .1; k += 1
    wcam(t0, t1, (0, 0, 5.3), 7.6, 7.0, 14, 8, -2)


@S(15, 59, 63, "I plugged it in: zap")
def s15(t0, t1):
    day(); street(); h = hero(t0, t1, "grin"); bulb(h, [(t0, 0)], dead=True); d = w(61); y = mat("cord", hexc("#f28a12"), .5)
    pts = [(0, .4, 5.9), (1.2, 1.2, 5.2), (2.2, 1.6, 3.4), (3.0, 1.8, 1.6), (3.6, 1.8, 2.2)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = Vector(a), Vector(b); o = cyl(f"cord{i}", .09, (b - a).length + .1, tuple((a + b) / 2), y, 10); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    box("post", (1.4, .8, 3.4), (3.9, 2.2, 1.7), mat("post", hexc("#8a9099"), .6), .06); box("plate", (.8, .1, .9), (3.75, 1.78, 2.3), mat("trim", hexc("#f3f1ea"), .6), .04)
    h.face(d, "panic"); shiver(h, d, t1, 9); h.pose(d, armL=(20, 80), armR=(20, 80), legL=(0, 12), legR=(0, 12)); m, em = strip_emit("zap", hexc("#7fd4ff"), 6); r = random.Random(2); par = empty("zaps", (0, 0, 0))
    for k in range(12):
        a = r.uniform(0, 6.28); box(f"z{k}", (.07, .07, .9), (math.sin(a) * 1.9, -.6, 3.4 + math.cos(a) * 2.6), m, 0, rot=(0, math.degrees(a) + r.uniform(-50, 50), 0), parent=par)
    step(par, [(t0, (.001,) * 3)] + [(d + .06 * k, (1,) * 3 if k % 2 == 0 else (.001,) * 3) for k in range(8)], "scale")
    wcam(t0, t1, (.9, 0, 4.2), 10.5, 9.2, 10, 2, 1, 24); sfx(d, "pop", 1.2); sfx(d + .1, "clink", 1); sfx(d + .2, "clink", 1)


def candle(h, e, t0, off=None):
    cyl("cndl", .13, .7, (0, 0, 1.2), mat("wax", hexc("#fbf3df"), .6), 14, parent=e, coll=h.coll); m, em = strip_emit("flame", hexc("#ff9a1e"), 5); f = sphere("flame", .13, (0, 0, 1.75), m, (1, 1, 1.9), parent=e, coll=h.coll, seg=12)
    step(f, [(t0, (1, 1, 1.9))] + ([(off, (.001,) * 3)] if off else []), "scale")


@S(16, 63, 70, "a candle on it")
def s16(t0, t1):
    day(); street(); h = hero(t0, t1, "smile"); e = bulb(h, [(t0, 0)], dead=True); candle(h, e, t0); h.look(t0 + .2, 0, -14); h.pose(t0, armL=(8, 40), armR=(8, 40)); h.face(w(67), "grin")
    c = Cam(); c.key(t0, (1.4, -7.8, 4.8), (0, 0, 5.0), lens=25); c.key(t1, (-.4, -6.0, 5.4), (0, 0, 6.0), lens=25)


@S(17, 70, 71, "nothing: the candle dies")
def s17(t0, t1):
    day(); street(); d = t0 + .25; h = hero(t0, t1, "grin"); e = bulb(h, [(t0, 0)], dead=True); candle(h, e, t0, d); h.face(d, "bored"); h.act(d, "slump", torso=(0, 8, 0), head=(0, 10, 0))
    for k in range(4):
        s = sphere(f"smk{k}", .22, (0, 0, 7.9), mat("smoke", hexc("#b9bec6"), 1)); 
        for ff, z, sc in ((F(d) - 1 + k * 2, 7.9, .001), (F(d) + 3 + k * 2, 8.2, .8), (F(t1), 9.2 + k * .3, 1.3)): s.location = (.15 * (-1) ** k, 0, z); s.scale = (sc,) * 3; s.keyframe_insert("location", frame=ff); s.keyframe_insert("scale", frame=ff)
    wcam(t0, t1, (0, 0, 5.6), 8.4, 7.6, 0, -4, 0); sfx(d, "thud", 1)


# ------------------------------------------------------------------ 3. counting steps
@S(18, 71, 76, "at night everybody walks home")
def s18(t0, t1):
    night()
    for i, (x, y) in enumerate(((-3.4, 4), (2.8, 6), (-5.4, 12), (5.4, 14), (-.6, 18), (2.5, 24))):
        ch = townie2(i, t0, t1, expr="happy", loc=(x, y, 0), rot=180); ch.walk(t0, t1 + .2, (x, y, 0), (x, y + 5, 0), rate=2.0, start_phase=i); bulb(ch, [(t0, 1)], power=260)
    c = Cam(); c.push(t0, t1, (0, 13, 4.5), 22, 19, yaw=-10, yaw1=4, pitch=15, pitch1=9, lens=24, fstop=11); sfx(t0, "whoosh", .5)


@S(19, 76, 80, "by their own light")
def s19(t0, t1):
    night(); keyl((0, 8, 4), .5); light("face", "AREA", (1.5, 0, 5), 420, (1, .82, .55), 5, target=(0, 8.5, 4.4)); ch = townie2(0, t0, t1, expr="smile", loc=(0, 10, 0)); ch.walk(t0, t1 + .2, (0, 10, 0), (0, 7, 0), rate=2.0); bulb(ch, [(t0, 1.2)], power=420)
    c = Cam(); c.key(t0, (2.6, .5, 4.6), (0, 10, 5.2), lens=26); c.key(t1, (2.0, -1.2, 4.6), (0, 7, 5.2), lens=26)


@S(20, 80, 86, "I walk home in the dark")
def s20(t0, t1):
    night(False); keyl((0, 6, 4), 1.1); h = hero(t0, t1, "bored", (0, 9, 0)); h.walk(t0, t1 + .1, (0, 9, 0), (0, 5.4, 0), rate=1.8); bulb(h, [(t0, 0)], dead=True)
    c = Cam(); c.key(t0, (-3.2, -4.0, 5.0), (0, 9, 4.6), lens=25); c.key(t1, (-1.4, -4.4, 4.4), (0, 5.4, 4.8), lens=25); sfx(t0 + .3, "thud", .4); sfx(t0 + .6, "thud", .4)


def feet(t0, t1, labels, y0=6, size=1.5, dx=1.75):
    night(False); keyl((0, 3, 1.5), 1.5, (-3, -7, 3)); h = hero(t0, t1, "determined", (0, y0, 0)); n = len(labels); st = (t1 - t0) / n
    h.walk(t0, t1, (0, y0, 0), (0, y0 - 1.6 * n * .8, 0), rate=1 / st / 2, swing=34)
    bulb(h, [(t0, 0)], dead=True)
    for k, (t, l) in enumerate(labels): num(l, ((-dx, dx)[k % 2], y0 - 1.6 - (k + .5) * 1.28, 1.0), t, size, until=labels[k + 1][0] if k + 1 < n else None); sfx(t, "thud", .8); sfx(t, "clink", .35)
    c = Cam(); c.key(t0, (1.0, y0 - 8.6, 1.5), (0, y0, 2.3), lens=21); c.key(t1, (-.5, y0 - 1.28 * n - 7.6, 1.3), (0, y0 - 1.28 * n, 2.3), lens=21)
    return h


@S(21, 86, 91, "so I count my steps: feet and numbers")
def s21(t0, t1):
    st = (t1 - t0) / 4; feet(t0, t1, [(t0 + .05 + st * k, str(k + 1)) for k in range(4)]);


@S(22, 91, 95, "forty to the bakery")
def s22(t0, t1):
    night(False); keyl((-9, 27, 4), 1.4, (8, -3, 3)); h = hero(t0, t1, "smile", (-9, 22, 0)); h.walk(t0, t1 + .1, (-9, 23, 0), (-9, 27, 0), rate=2.0); bulb(h, [(t0, 0)], dead=True); light("sgn", "AREA", (-8, 27, 9), 260, (1, .85, .6), 3, target=(-13, 28, 6.6))
    num("40", (-10.4, 31, 8.6), w(91) + .1, 2.6, rot=(90, 0, 62)); wcam(t0, t1, (-9.4, 28, 4.9), 14, 12.5, 66, 56, 2, 23); sfx(w(91) + .1, "pop", .8)


@S(23, 95, 100, "ninety to my front door")
def s23(t0, t1):
    dark(.2); look(); c = collection("TOWN"); sid = mat("siding", hexc("#c9c2a6"), .8)
    box("yard", (60, 40, .4), (0, 0, -.25), rough("lawn", hexc("#2f6b22"), 3), 0, coll=c); box("path", (4, 20, .1), (0, -6, 0), rough("walk", hexc("#a9abad"), 2, .08), .02, coll=c)
    for k in range(16): box(f"sd{k}", (24, .5, .86), (0, 5, .45 + k * .9), sid, .05, coll=c)
    box("dfr", (4.0, .4, 7.4), (0, 4.6, 3.6), mat("trim", hexc("#f3f1ea"), .6), .06, coll=c); box("dr", (3.2, .4, 6.6), (0, 4.45, 3.3), mat("reddoor", hexc("#b3261e"), .5), .06, coll=c); sphere("knob", .2, (1.2, 4.1, 3.1), mat("gold", hexc("#e0b040"), .3, .7), coll=c); box("mat", (3.4, 1.4, .12), (0, 3.2, .08), mat("dmat", hexc("#6b4a2a"), 1), .03, coll=c)
    for s in (-1, 1): box(f"wf{s}", (3.6, .3, 3.8), (s * 6.4, 4.6, 4.6), mat("trim"), .05, coll=c); box(f"wg{s}", (3.0, .3, 3.2), (s * 6.4, 4.5, 4.6), dead(0), 0, coll=c)
    keyl((0, 2, 4), 1.4); h = hero(t0, t1, "happy", (0, -3, 0), 180); h.walk(t0, t0 + .8, (0, -2.4, 0), (0, 1.6, 0), rate=2.4); h.pose(t0 + 1.0, rot=180); h.pose(t0 + 1.2, rot=20); h.act(t0 + 1.2, "cheer", **UP); h.face(t0 + 1.1, "joy"); bulb(h, [(t0, 0)], dead=True)
    num("90", (0, 4.0, 9.3), w(95) + .1, 2.4); wcam(t0, t1, (0, 2, 5.0), 15, 12, -12, -4, 3, 23); sfx(w(95) + .1, "pop", .8); sfx(w(99), "thud", .7)


# ------------------------------------------------------------------ 4. the storm
@S(24, 100, 106, "last night, a storm hit")
def s24(t0, t1):
    night(); rain(t0, t1); light("face", "AREA", (0, -5, 6), 900, (1, .82, .55), 9, target=(0, 8, 4))
    for i, ch in enumerate(crowd_night(t0, t1, ((-3.2, 6, 10), (3.0, 7, -10), (-5.6, 12, 25), (5.8, 13, -25)), "lookup", [(t0, .9)], 240)): ch.look(t0 + .3 + .08 * i, 0, -16); ch.face(t0 + .7, "worried")
    c = Cam(); c.push(t0, t1, (0, 9, 5.5), 20, 15.5, yaw=10, yaw1=-3, pitch=6, pitch1=2, lens=23, fstop=11, roll=3); sfx(t0, "whoosh", 1); sfx(t0 + .6, "whoosh", .8); flash([w(104)], e=22000)


@S(25, 106, 107, "BOOM: lightning over the street")
def s25(t0, t1):
    night(); rain(t0, t1); flash([t0, t0 + .28]); m, em = strip_emit("bolt", hexc("#dff0ff"), 9); b = poly_extrude("boltm", [(x * 11, y * 11) for x, y in chars.BOLT], .3, (1, 46, 24), m, rot=(90, 0, 0)); step(b, [(t0, (1, 1, 1)), (t0 + .16, (.001,) * 3), (t0 + .24, (-1, 1, 1)), (t0 + .38, (.001,) * 3)], "scale")
    for ch in crowd_night(t0, t1, ((-3.2, 6, 10), (3.0, 7, -10)), "terror", [(t0, .9)], 240): ch.act(t0, "shock", **OUT)
    wcam(t0, t1, (0, 10, 9), 19, 18, 0, 0, -4, 20).handheld(3); sfx(t0, "boom", 1.6); sfx(t0, "thud", 1.2)


@S(26, 107, 111, "every window goes out, down the street")
def s26(t0, t1):
    off = t0 + .15; cache = {}
    def fade(nm):
        k = 0 if nm == "lamp" else int(nm.split("w")[0].split("shop")[0][-1])
        if k not in cache:
            m, em = strip_emit(f"nw{k}", hexc("#ffb93a"), 0); next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*hexc("#0c1c46"), 1); step(em, [(t0, 1.5), (off + (8 - k) * .09, 0)]); cache[k] = m
        return cache[k]
    dark(.2); street(fade); rain(t0, t1); L = light("glow", "AREA", (0, 26, 14), 8000, (1, .72, .35), 24, target=(0, 20, 0)); step(L.data, [(t0, 8000), (off + .3, 4000), (off + .6, 1200), (off + .75, 0)], "energy")
    for ch in crowd_night(t0, t1, ((-3.0, 9, 170), (2.9, 11, 190)), "shock", [(t0, .9)], 260): ch.act(t0 + .2, "shock", **OUT)
    c = Cam(); c.push(t0, t1, (0, 18, 6.5), 26, 22, yaw=-6, yaw1=3, pitch=10, pitch1=8, lens=24, fstop=11); sfx(off, "powerdown", 1.2)


@S(27, 111, 114, "then every bulb: pop, pop, pop")
def s27(t0, t1):
    night(False); rain(t0, t1, (0, 22, 0)); keyl((0, 3, 4), .9)
    for i, (x, y) in enumerate(((-2.7, 3), (0.1, 4.6), (2.9, 3))):
        ch = townie2(i, t0, t1, expr="worried", loc=(x, y, 0)); a = t0 + .22 + i * .2; bulb(ch, [(t0, 1), (a, 0)], power=300); ch.face(a, "scared"); ch.look(a, 0, -14); sfx(a, "pop", 1.2)
    wcam(t0, t1, (0, 3, 5.0), 13.5, 12, 4, -3, 0, 23)


@S(28, 114, 121, "nobody gets ideas when they're scared")
def s28(t0, t1):
    night(False); rain(t0, t1, (0, 22, 0)); keyl((0, 0, 4), 1.1); ch = townie2(1, t0, t1, expr="scared"); ks = [(t0, 0)]
    for a in (.35, .6, .8, 1.25): ks += [(t0 + a, .4), (t0 + a + .06, 0)]; sfx(t0 + a, "clink", .6)
    bulb(ch, ks, power=300); ch.pose(t0, armL=(105, -30), armR=(105, -30)); shiver(ch, t0, t1); ch.face(w(118), "terror"); wcam(t0, t1, (0, 0, 5.0), 8.8, 6.2, 12, 0, 0)


@S(29, 121, 123, "people froze")
def s29(t0, t1):
    night(False); rain(t0, t1); keyl((0, 7, 4), 1.3)
    for i, ch in enumerate(crowd_night(t0, t1, ((-3.4, 5, 0), (.2, 7, 0), (3.6, 5, 0), (-5.8, 10, 0), (5.9, 11, 0)), "terror")): ch.pose(t0, legL=(28, 0), legR=(-20, 0), armL=(-30, 20), armR=(60, 10))
    wcam(t0, t1, (0, 6, 4.4), 17, 15.8, -8, -4, 3, 22); sfx(t0 + .1, "thud", 1)


@S(30, 123, 128, "the baker hugged his cake")
def s30(t0, t1):
    night(False); rain(t0, t1, (-6, 22, 0)); p = (-8.8, 27, 0); keyl((-8.8, 27, 4), 1.5, (8, -4, 3)); b = baker(t0, t1, p, 62); b.face(t0, "scared"); cake(b); bulb(b, [(t0, 0)], z=2.55); b.pose(t0, armL=(60, 4), armR=(60, 4)); b.pose(w(125), armL=(66, -26), armR=(66, -26), head=(0, 14, 0)); b.pose(t1, armL=(66, -30), armR=(66, -30)); shiver(b, w(125) + .1, t1, 1.6); b.face(w(125), "cry")
    wcam(t0, t1, (-8.8, 27, 4.4), 10.8, 8.2, 66, 58, 1)


# ------------------------------------------------------------------ 5. forty steps
@S(31, 128, 134, "then I heard Zoe, crying")
def s31(t0, t1):
    night(False); rain(t0, t1, (0, 22, 0)); keyl((0, 0, 4), 1.1); h = hero(t0, t1, "worried"); bulb(h, [(t0, 0)], dead=True); d = w(131); h.act(d, "think", armR=(120, 34), armL=(0, 5), head=(-14, 0, 12)); h.face(d, "gasp"); h.face(w(133), "worried"); wcam(t0, t1, (0, -.2, 4.8), 7.6, 5.4, -14, -4, 1)


@S(32, 134, 138, "somewhere down the street: far, small, alone")
def s32(t0, t1):
    night(False, .16); rain(t0, t1); h = hero(t0, t1, "worried", (3.1, 1, 0), 165); bulb(h, [(t0, 0)], dead=True); keyl((3, 1, 4), .7); z = sister(t0, t1, "cry", (-8.5, 27, 0), 20, shades=False); bulb(z, [(t0, 0)]); z.act(t0, "hands_face"); shiver(z, t0, t1)
    light("spot", "SPOT", (-6, 23, 13), 9000, (.6, .74, 1), .5, target=(-8.5, 27, 2), spot=40); c = Cam(); c.key(t0, (1.2, -9.5, 5.6), (-2.2, 12, 4.0), lens=23); c.key(t1, (-.2, -3.5, 5.0), (-6.2, 22, 3.4), lens=27)


@S(33, 138, 143, "nobody could see: arms out, bumping")
def s33(t0, t1):
    night(False); rain(t0, t1); keyl((0, 5, 4), 1.3)
    for i, (x, y, dx) in enumerate(((-4.2, 4, 2.3), (4.2, 4.4, -2.3), (-5, 10, 4), (5.4, 11, -3))):
        ch = townie2(i, t0, t1, expr="scared", loc=(x, y, 0)); ch.walk(t0, t1, (x, y, 0), (x + dx, y - .8, 0), rate=1.8, swing=18); bulb(ch, [(t0, 0)])
        t = t0
        while t < t1: ch.pose(t, armL=(85 + 8 * math.sin(t * 9 + i), 6), armR=(85 - 8 * math.sin(t * 9 + i), 6)); t += .12
    wcam(t0, t1, (0, 4.5, 4.2), 15, 13, 8, 0, 3, 23); sfx(t1 - .15, "thud", 1)


@S(34, 143, 149, "I didn't need to see: eyes closed")
def s34(t0, t1):
    night(False); rain(t0, t1, (0, 22, 0)); keyl((0, 0, 4), 1.2); h = hero(t0, t1, "worried"); bulb(h, [(t0, 0)], dead=True); h.face(w(146), "relief"); h.face(w(148) + .1, "determined"); h.act(w(148), "fists", armL=(30, 14), armR=(30, 14)); wcam(t0, t1, (0, -.3, 4.75), 6.6, 4.3, 7, 0, 0)


@S(35, 149, 152, "I just counted: first steps")
def s35(t0, t1):
    st = (t1 - t0) / 3; feet(t0, t1, [(t0 + .04 + st * k, str(k + 1)) for k in range(3)], dx=1.4); rain(t0, t1);


@S(36, 152, 156, "ten, twenty, thirty, forty")
def s36(t0, t1):
    night(False); rain(t0, t1, (0, 36, 0)); h = hero(t0, t1, "determined", (0, 0, 0), 180); bulb(h, [(t0, 0)], dead=True); h.walk(t0, t1, (0, 1, 0), (-1.5, 22, 0), rate=4.0, swing=46, arm=50, bob=.25)
    light("rimr", "AREA", (3, -5, 9), 900, (.5, .65, 1), 6, target=(0, 8, 3)); light("rim2", "AREA", (3, 12, 10), 900, (.45, .6, 1), 8, target=(-1, 18, 2))
    ks = (152, 153, 154, 155)
    for i, k in enumerate(ks):
        hy = 1 + 21 * (w(k) - t0) / (t1 - t0); num(str(10 * (i + 1)), ((2.9, -3.1, 2.6, -4.1)[i], hy + 9, 6.2), w(k), 2.5, until=w(ks[i + 1]) + .12 if i < 3 else None); sfx(w(k), "thud", 1); sfx(w(k), "ding", .25)
    c = Cam(); c.key(t0, (.5, -9, 5.6), (0, 6, 4), lens=22); c.key(t1, (0, 9.5, 5.6), (-1.5, 26, 4), lens=22)


@S(37, 156, 158, "the bakery sign")
def s37(t0, t1):
    night(False); rain(t0, t1, (-6, 22, 0)); light("sgn", "AREA", (-7, 26, 9), 420, (1, .85, .6), 3, target=(-13, 28, 6.6)); h = hero(t0, t1, "gasp", (-9.6, 23.4, 0), 120); bulb(h, [(t0, 0)], dead=True); keyl((-9.6, 24, 4), 1.1, (8, -4, 3)); c = Cam(); c.key(t0, (4.0, 19, 4.6), (-10.6, 25.3, 5.4), lens=23); c.key(t1, (2.2, 20, 4.6), (-10.8, 25.6, 5.2), lens=24); sfx(t0, "whoosh", .7)


def under(t0, t1, zexpr, hexpr, zrot=0, windows=False, k=1.3):
    """Zoe and Max side by side under the bakery awning, on the left pavement, facing the road."""
    night(windows); keyl((-9, 27, 4), k, (8, -4, 3)); z = sister(t0, t1, zexpr, (-9.4, 29.4, 0), 70 + zrot, shades=False); h = hero(t0, t1, hexpr, (-9.4, 24.2, 0), 70); return z, h


@S(38, 158, 162, "and there she was")
def s38(t0, t1):
    night(False); keyl((-9.4, 28, 3), 1.5, (8, -4, 3)); z = sister(t0, t1, "cry", (-9.6, 28, -.9), 66, shades=False); z.pose(t0, legL=(80, 6), legR=(80, 6), armL=(110, -22), armR=(110, -22), head=(0, 10, 0)); shiver(z, t0, t1, 1.8); bulb(z, [(t0, 0)]); z.look(t0 + .45, -14, -12); z.face(t0 + .45, "worried"); z.pose(t0 + .7, armL=(40, 0), armR=(40, 0)); wcam(t0, t1, (-9.6, 28, 3.4), 10.5, 8.0, 74, 62, 5)


@S(39, 162, 168, "Zoe, take my hand")
def s39(t0, t1):
    z, h = under(t0, t1, "worried", "smile"); bulb(z, [(t0, 0)]); bulb(h, [(t0, 0)], dead=True); h.look(t0, 40, 0); z.look(t0, -40, 0); h.act(w(165), "idle", armL=(6, 70), armR=(0, 5)); z.act(w(166), "idle", armR=(6, 70), armL=(0, 5)); z.face(w(167), "smile"); sfx(w(167), "pop", .6)
    wcam(t0, t1, (-9.4, 26.8, 4.0), 14.5, 11.5, 76, 68, 2, 24)


@S(40, 168, 173, "and then I thought... wait")
def s40(t0, t1):
    z, h = under(t0, t1, "worried", "neutral"); bulb(z, [(t0, 0)]); bulb(h, [(t0, 0)], dead=True); h.pose(t0, armL=(6, 70)); h.face(w(172), "gasp"); h.look(w(172), -16, -6); wcam(t0, t1, (-9.4, 24.2, 4.8), 7.4, 5.4, 78, 70, 0)


@S(41, 173, 179, "what if everybody takes a hand: he sees the frozen crowd")
def s41(t0, t1):
    night(False); keyl((0, 12, 4), 1.4); h = hero(t0, t1, "gasp", (-4.2, 21, 0), 0); bulb(h, [(t0, 0), (t0 + .9, .3), (t0 + .96, 0), (t0 + 1.25, .45), (t0 + 1.32, 0)], power=300); h.look(t0, 6, 0); h.act(w(175), "point", armR=(92, 10)); h.face(w(175), "determined"); h.face(w(178), "gasp"); sfx(t0 + .9, "clink", .7); sfx(t0 + 1.25, "clink", .9)
    keyl((-4.2, 21, 4), 1.0); c = Cam(); c.key(t0, (-1.6, 9, 5.2), (-4.2, 21, 5.0), lens=23); c.key(t1, (-3.6, 14.6, 5.0), (-4.2, 21, 5.6), lens=26)


@S(42, 179, 183, "DING")
def s42(t0, t1):
    d = t0; night(False); light("rim", "AREA", (0, 5, 9), 420, (.4, .6, 1), 5, target=(0, 0, 4)); h = hero(t0, t1, "gasp"); bulb(h, [(t0 - .1, 0), (d, 2.2)], s=1.25, power=1500); h.act(d, "shock", **OUT); h.look(w(181), 0, -20); h.face(w(181), "lookup")
    ff = light("face", "AREA", (0, -9, 6), 700, (1, .82, .55), 5, target=(0, 0, 4)); g = light("town", "POINT", (0, -1.5, 12), 6500, (1, .72, .34), 3)
    c = Cam(); c.key(t0, (.2, -5.6, 5.0), (0, 0, 5.6), lens=25); c.key(d + .5, (1.2, -10.5, 5.0), (0, 0, 5.2), lens=24, ease="EASE_OUT"); c.key(t1, (.6, -11.2, 5.0), (0, 0, 5.3), lens=24); sfx(d, "ding", 1.6); sfx(d, "boom", 1); sfx(d + .1, "whoosh", .8); sfx(d + .5, "sparkle", 1)


@S(43, 183, 188, "it was mine. My bulb!")
def s43(t0, t1):
    night(False); h = hero(t0, t1, "gasp"); bulb(h, [(t0 - .5, 2.0)], s=1.25, power=900); light("face", "AREA", (0, -9, 6), 600, (1, .82, .55), 5, target=(0, 0, 4)); h.look(t0, 0, -14); h.face(w(186), "joy"); h.act(w(186), "cheer", **UP); h.jump(w(187), .9, .4); h.pose(w(187) + .55, **UP)
    c = Cam(); c.key(t0, (-.8, -4.6, 6.0), (0, 0, 6.8), lens=26); c.key(w(186), (-.4, -6.6, 5.2), (0, 0, 5.8), lens=25); c.key(t1, (.4, -8.6, 4.8), (0, 0, 5.2), lens=24); sfx(w(187), "whoosh", .7)


@S(44, 188, 194, "Zoe squeezed my hand, and ding")
def s44(t0, t1):
    d = w(193); z, h = under(t0, t1, "happy", "joy", k=1.0); h.pose(t0, armL=(6, 70)); z.pose(t0, armR=(6, 70)); bulb(h, [(t0 - .5, 1.6)], power=700); bulb(z, [(t0, 0), (d, 2.0)], s=1.2, power=700); z.look(t0, -36, 0); h.look(t0, 36, 0); light("face", "AREA", (-1, 25, 6), 420, (1, .82, .55), 5, target=(-9.4, 26.5, 4)); z.face(d, "joy"); z.pose(d, hipz=.3); z.pose(d + .15, hipz=0); wcam(t0, t1, (-9.4, 26.6, 4.8), 16.5, 14.6, 76, 68, 1, 24); sfx(d, "ding", 1.4); sfx(d, "pop", .7)


@S(45, 194, 197, "hers came back")
def s45(t0, t1):
    night(False); keyl((0, 0, 4), .8); z = sister(t0, t1, "joy", shades=False); bulb(z, [(t0 - .5, 2.2)], s=1.25, power=600); light("face", "AREA", (0, -9, 6), 450, (1, .82, .55), 5, target=(0, 0, 4)); z.act(t0, "cheer", **UP); wcam(t0, t1, (0, 0, 4.9), 8.8, 7.2, -10, 2, -1); sfx(t0, "sparkle", .8)


@S(46, 197, 201, "the baker, ding")
def s46(t0, t1):
    d = w(200); night(False); keyl((0, 0, 4), .9); b = baker(t0, t1); b.face(t0, "worried"); bulb(b, [(t0, 0), (d, 1.8)], z=2.55, power=700); h = sister(t0, t1, "joy", (5.4, 0, 0), shades=True); bulb(h, [(t0 - .5, 1.6)], s=1.1, power=500); h.pose(t0, armR=(4, 66)); b.pose(t0, armL=(4, 20)); b.pose(t0 + .25, armL=(4, 66)); b.face(d, "joy"); b.pose(d, hipz=.3); b.pose(d + .15, hipz=0); light("face", "AREA", (0, -9, 6), 300, (1, .82, .55), 5, target=(0, 0, 4)); wcam(t0, t1, (1.2, 0, 4.8), 11, 9.4, -6, 2, 0, 24); sfx(d, "ding", 1.3)


@S(47, 201, 205, "my teacher, ding")
def s47(t0, t1):
    d = w(204); night(False); keyl((0, 0, 4), .9); m = teacher2(t0, t1, "worried"); bulb(m, [(t0, 0), (d, 1.8)], power=700); b = baker(t0, t1, (5.5, 0, 0)); b.face(t0, "joy"); bulb(b, [(t0 - .5, 1.5)], z=2.55, power=500); b.pose(t0, armR=(4, 66)); m.pose(t0, armL=(4, 20)); m.pose(t0 + .25, armL=(4, 66)); m.face(d, "joy"); m.pose(d, hipz=.3); m.pose(d + .15, hipz=0); light("face", "AREA", (0, -9, 6), 300, (1, .82, .55), 5, target=(0, 0, 4)); wcam(t0, t1, (1.0, 0, 4.7), 10.4, 8.8, 8, 0, 0, 24); sfx(d, "ding", 1.3)


def line(t0, t1, on, y0=8, x=-1.0, rot=90):
    """Everybody hand in hand along the road, facing the shops on the right or the camera on that side."""
    who = [lambda **k: hero(t0, t1, "joy", **k), lambda **k: sister(t0, t1, "joy", **k), lambda **k: baker(t0, t1, **k), lambda **k: teacher2(t0, t1, "happy", **k)] + [(lambda i: lambda **k: townie2(i, t0, t1, expr="worried", **k))(i) for i in range(6)]
    for i, mk in enumerate(who):
        ch = mk(loc=(x, y0 + i * 5.75, 0), rot=rot); ch.pose(t0, **HOLD); a = on(i); bulb(ch, [(t0 - .5, 1.3)] if a <= t0 else [(t0, 0), (a, 1.4)], z=2.55 if i == 2 else 2.0, power=420)
        if a > t0: ch.face(a, "joy"); ch.pose(a, hipz=.35); ch.pose(a + .15, hipz=0); sfx(a, "ding", .9)


@S(48, 205, 211, "one hand at a time: the line lights up")
def s48(t0, t1):
    night(False); st = (t1 - t0 - .1) / 5; line(t0, t1, lambda i: t0 - 1 if i < 4 else t0 + .08 + (i - 4) * st, x=-5.2, rot=62); light("mf", "AREA", (7, 34, 12), 1800, (.7, .76, 1), 14, target=(-5, 38, 3))
    c = Cam(); c.key(t0, (6.0, 19, 5.4), (-5.2, 29, 4.8), lens=20, interp="LINEAR"); c.key(t1, (6.0, 38, 5.4), (-5.2, 50, 4.8), lens=20, interp="LINEAR")


@S(49, 211, 216, "all the way down the street: windows come back")
def s49(t0, t1):
    cache = {}
    def back(nm):
        k = 0 if nm == "lamp" else int(nm.split("w")[0].split("shop")[0][-1])
        if k not in cache:
            m, em = strip_emit(f"nb{k}", hexc("#ffb93a"), 0); next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*hexc("#0c1c46"), 1); step(em, [(t0, 0), (t0 + .15 + k * .09, 1.5)]); cache[k] = m
        return cache[k]
    dark(.2); street(back); line(t0, t1, lambda i: t0 - 1, y0=6, x=0, rot=30); L = light("glow", "AREA", (0, 26, 16), 0, (1, .72, .35), 26, target=(0, 22, 0)); step(L.data, [(t0, 1500), (t0 + .3, 5000), (t0 + .6, 9000)], "energy")
    c = Cam(); c.key(t0, (5.5, -7, 6.5), (0, 9, 5), lens=22); c.key(t1, (7.0, -13, 15), (0, 22, 4), lens=23); sfx(t0, "whoosh", 1); sfx(t0 + .3, "sparkle", 1.2)


# ------------------------------------------------------------------ 6. the button
@S(50, 216, 224, "the baker still gets ten a day")
def s50(t0, t1): baker_day(t0, t1, 8, (54, 74))


@S(51, 224, 227, "I've had one")
def s51(t0, t1):
    day(); street(); h = hero(t0, t1, "smug"); bulb(h, [(t0 - .5, 1.3)], s=1.1, power=200); h.pose(t0, armL=(-20, 34), armR=(-20, 34)); h.face(w(226), "grin"); wcam(t0, t1, (0, 0, 4.9), 8.6, 7.2, -14, -4, -4)


@S(52, 227, None, "guess who needs the sunglasses now")
def s52(t0, t1):
    day(); street(); d = w(232); h = hero(t0, t1, "grin"); shades(h); bulb(h, [(t0 - .5, 1.4), (d, 2.6)], s=1.35, power=520); h.pose(t0, armL=(0, 6), armR=(0, 6)); h.pose(d - .1, armL=(0, 6), armR=(0, 6)); h.act(d, "cheer", **UP); h.face(d, "joy")
    z = sister(t0, t1, "happy", (3.3, 1.0, 0), -14, shades=False); bulb(z, [(t0 - .5, 1.2)], s=1.05, power=150); z.face(d, "joy"); z.act(d, "recoil", armR=(120, -14), armL=(20, 30))
    for i, (x, y, r) in enumerate(((-5.2, 5, 20), (6.6, 7, -20), (-3, 10, 0))):
        ch = townie2(i, t0, t1, expr="happy", loc=(x, y, 0), rot=r); bulb(ch, [(t0 - .5, 1)], power=80, s=.9); ch.act(d + .1 + .08 * i, "cheer", **UP); ch.face(d + .1, "joy")
    c = Cam(); c.key(t0, (-.8, -5.6, 4.7), (0, 0, 4.9), lens=26); c.key(d, (-.3, -6.6, 4.7), (.3, 0, 5.0), lens=25); c.key(d + .6, (.8, -13, 5.2), (.7, 0, 4.8), lens=23, ease="EASE_OUT"); c.key(t1, (1.4, -14.6, 5.6), (.7, 0, 4.8), lens=23)
    sfx(d, "ding", 1.5); sfx(d, "boom", .6); sfx(d + .1, "sparkle", 1); sfx(d, "whoosh", .8)
