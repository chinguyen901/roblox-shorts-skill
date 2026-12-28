"""Light Bulb Town: an original sample short. Uses town.py for the street, people and bulbs."""
from shotkit import *
from rbx import story
from rbx.story import *
sys.path.insert(0, os.path.join(STUDIO, "town")); from town import *
V = Video(__file__); story.bind(V)
w = V.w


# ------------------------------------------------------------------ shots
@S(1, 0, 7, "HOOK: the whole street walks at us, a glowing bulb over every head")
def s01(t0, t1):
    day(); street()
    for i, (x, y) in enumerate(((-1.9, 2.5), (2.3, 4.5), (-5.6, 9), (6.2, 11), (.9, 14), (-2.9, 18))):
        ch = townie2(i, t0, t1, expr=("joy", "happy", "grin")[i % 3], loc=(x, y + 4, 0))
        ch.walk(t0, t1 + .2, (x, y + 4, 0), (x, y - 2.2, 0), rate=2.2 + .15 * i, swing=36, arm=34, start_phase=i)
        bulb(ch, [(t0, 1 if i == 0 else 0), (t0 + .25 + .17 * i, .9)], power=60, s=.85)
    c = Cam()
    c.push(t0, t1, (0, 5, 4.2), 19, 12.5, yaw=-14, yaw1=5, pitch=13, pitch1=5, lens=21, lens1=23, fstop=11)
    sfx(t0 + .05, "whoosh"); sfx(t0 + .25, "ding", .5); sfx(t0 + .8, "ding", .5)


@S(2, 7, 12, "a light bulb over their head: tilt up from the face to the bulb")
def s02(t0, t1):
    day(); street()
    ch = townie2(0, t0, t1, expr="happy"); bulb(ch, [(t0, 0), (t0 + .5, 1)])
    ch.act(t0 + .15, "point", armR=(150, 12), head=(0, -14, 0))
    c = Cam()
    c.key(t0, (1.6, -8.2, 4.2), (0, 0, 4.0), lens=26, focus=(0, 0, 4.6), fstop=6); c.key(t1, (.5, -6.4, 4.6), (0, 0, 5.7), lens=26, focus=(0, 0, 5.6), fstop=6)
    sfx(t0 + .5, "ding"); sfx(t0, "whoosh", .6)


@S(3, 12, 17, "get an idea, and DING")
def s03(t0, t1):
    day(); street(); d = w(16)
    ch = townie2(1, t0, t1, expr="sus"); ch.act(t0, "think"); bulb(ch, [(t0, 0), (d, 1.2)])
    ch.face(d, "gasp"); ch.act(d, "cheer", settle=.2, armL=(8, 150), armR=(8, 150))
    c = Cam(); c.push(t0, t1, (0, 0, 5.0), 9.5, 7.0, yaw=16, yaw1=4, pitch=2, lens=26, fstop=6)
    sfx(d, "ding", 1.3); sfx(d, "pop", .7)


@S(4, 17, 20, "it lights up: extreme close-up")
def s04(t0, t1):
    day(); street()
    ch = townie2(1, t0, t1, expr="joy"); bulb(ch, [(t0, 1.3)])
    c = Cam(); c.push(t0, t1, (0, 0, 6.2), 5.2, 3.6, yaw=-12, yaw1=6, pitch=-6, lens=27, fstop=4, roll=-5)
    sfx(t0, "whoosh", .7)


@S(5, 20, 26, "the baker gets ten a day: bulb flashing over a cake")
def s05(t0, t1):
    day(); street(); loc = (-8.8, 27, 0)
    b = baker(t0, t1, loc, rot=62); cake(b); b.pose(t0, armL=(62, -10), armR=(62, -10))
    ks = []
    for k in range(6):
        ks += [(t0 + .1 + k * .2, 1.1), (t0 + .2 + k * .2, .0)]; sfx(t0 + .1 + k * .2, "ding", .75)
        b.pose(t0 + .1 + k * .2, hipz=.18); b.pose(t0 + .2 + k * .2, hipz=0)
        b.face(t0 + .1 + k * .2, ("joy", "gasp", "grin")[k % 3])
    bulb(b, ks, z=2.55, power=160)
    c = Cam(); c.push(t0, t1, (-8.8, 27, 4.6), 12.5, 10.0, yaw=72, yaw1=56, pitch=1, lens=25, fstop=8)


@S(6, 26, 30, "my sister needs sunglasses: the brightest bulb in town")
def s06(t0, t1):
    day(); street()
    z = sister(t0, t1, "grin"); z.act(t0 + .1, "idle", armL=(30, 45), armR=(30, 45)); bulb(z, [(t0, 1.0), (t0 + .4, 2.2)], s=1.3, power=480)
    h = hero(t0, t1, "worried", (-2.7, 1.3, 0), rot=0); h.act(t0 + .4, "recoil", armL=(120, -20)); bulb(h, [(t0, 0)], dead=True)
    h.face(t0 + .4, "scared")
    c = Cam(); c.push(t0, t1, (-.7, 0, 4.4), 11, 8.4, yaw=16, yaw1=4, pitch=-1, lens=24, fstop=8)
    sfx(t0 + .4, "ding", 1.0); sfx(t0 + .4, "boom", .5)


@S(7, 30, 33, "Me? A dead grey bulb")
def s07(t0, t1):
    day(); street()
    h = hero(t0, t1, "bored"); bulb(h, [(t0, 0)], dead=True); h.look(t0 + .35, 0, -16); h.face(t0 + .35, "lookup")
    c = Cam(); c.push(t0, t1, (0, 0, 5.3), 8.6, 6.8, yaw=-10, yaw1=0, pitch=0, lens=25, fstop=6)
    sfx(t0, "thud", .9)


@S(8, 33, 36, "never turned on: he jumps and smacks it")
def s08(t0, t1):
    day(); street()
    h = hero(t0, t1, "determined"); e = bulb(h, [(t0, 0)], dead=True)
    for k in range(3):
        a = t0 + k * .22
        h.pose(a, armR=(120, 10), armL=(120, 10)); h.pose(a + .1, armR=(172, -6), armL=(172, -6), head=(0, -8, 0))
        for ff, ry in ((a + .06, 0), (a + .1, .35), (a + .16, -.2), (a + .21, 0)):
            e.rotation_euler[1] = ry; e.keyframe_insert("rotation_euler", frame=F(ff))
        sfx(a + .1, "clink", .8)
    c = Cam(); c.push(t0, t1, (0, 0, 4.9), 9.4, 8.2, yaw=22, yaw1=12, pitch=-4, lens=25, fstop=6)


@S(9, 36, 38, "not once: sad close-up")
def s09(t0, t1):
    day(); street()
    h = hero(t0, t1, "worried"); h.act(t0, "slump", torso=(0, 5, 0), head=(0, 6, 0)); bulb(h, [(t0, 0)], dead=True)
    c = Cam(); c.push(t0, t1, (0, -.3, 4.75), 5.0, 4.1, yaw=5, pitch=1, lens=25, fstop=4)


@S(10, 38, 46, "last night the whole town went dark: windows die down the street")
def s10(t0, t1):
    off = w(43); cache = {}
    def night(nm):
        if nm == "lamp": key_ = "lamp"
        else: key_ = "row" + nm.split("w")[0].split("shop")[0][-1]
        if key_ not in cache:
            m, em = strip_emit("nw_" + key_, hexc("#ffb93a"), 0)
            next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*hexc("#0c1c46"), 1)
            k = 0 if key_ == "lamp" else int(key_[3:]) if key_[3:].isdigit() else 0
            step(em, [(t0, 1.5), (off + .02 + (8 - k) * .055, 0)]); cache[key_] = m
        return cache[key_]
    dark(.2); street(night)
    for i, (x, y) in enumerate(((-3.0, 9), (2.9, 11), (-4.8, 15), (5, 17))):
        ch = townie2(i, t0, t1, expr="happy", loc=(x, y, 0), rot=(-15, 20, 30, -25)[i])
        bulb(ch, [(t0, 1), (off + .42 + .04 * i, 0)], power=300); ch.face(off + .5, "shock"); ch.act(off + .5, "shock", armL=(10, 60), armR=(10, 60))
    h = hero(t0, t1, "happy", (0, 4.5, 0), rot=180); bulb(h, [(t0, 0)], dead=True)
    L = light("glow", "AREA", (0, 26, 14), 9000, (1, .72, .35), 24, target=(0, 20, 0)); step(L.data, [(t0, 9000), (off + .25, 3500), (off + .45, 0)], "energy")
    c = Cam(); c.push(t0, t1, (0, 14, 5.0), 24, 19.5, yaw=-8, yaw1=4, pitch=12, pitch1=7, lens=24, fstop=11)
    sfx(off + .05, "powerdown", 1.1); sfx(off + .45, "thud", .8)


@S(11, 46, 50, "guess whose bulb: hero in the dark, a flicker")
def s11(t0, t1):
    dark(.2); street(lambda nm: mat("deadwin", hexc("#0c1c46"), .2))
    light("rim", "AREA", (4, 4, 9), 420, (.4, .6, 1), 5, target=(0, 0, 4)); light("fill", "AREA", (-4, -8, 7), 170, (.45, .6, 1), 6, target=(0, 0, 4))
    h = hero(t0, t1, "worried"); ks = [(t0, 0)]
    for a in (.38, .58, .74, .86): ks += [(t0 + a, .35), (t0 + a + .06, 0)]; sfx(t0 + a, "clink", .5)
    bulb(h, ks, power=300); h.look(t0 + .4, 0, -16); h.face(t0 + .4, "lookup")
    c = Cam(); c.push(t0, t1, (0, 0, 5.3), 8.2, 6.2, yaw=9, yaw1=0, pitch=0, lens=25, fstop=6)


@S(12, 50, None, "DING: his bulb lights the whole street, everyone turns")
def s12(t0, t1):
    d = w(51); dark(.2); street(lambda nm: mat("deadwin", hexc("#0c1c46"), .2))
    light("rim", "AREA", (4, 4, 9), 420, (.4, .6, 1), 5, target=(0, 0, 4))
    h = hero(t0, t1, "lookup"); bulb(h, [(t0, 0), (d, 2.2)], s=1.25, power=1500)
    h.face(d, "gasp"); h.act(d, "shock", armL=(10, 60), armR=(10, 60)); h.face(d + .45, "joy"); h.act(d + .45, "cheer", armL=(8, 152), armR=(8, 152), head=(0, -6, 0))
    for i, (x, y) in enumerate(((-3.6, 3), (3.7, 3.6), (-6, 7), (6.2, 8))):
        ch = townie2(i, t0, t1, expr="scared", loc=(x, y, 0), rot=(35, -35, 30, -30)[i]); bulb(ch, [(t0, 0)])
        ch.face(d + .15 + .05 * i, "gasp"); ch.act(d + .1, "shock", armL=(10, 60), armR=(10, 60)); ch.face(d + .8, "joy"); ch.act(d + .75 + .08 * i, "cheer", armL=(8, 150), armR=(8, 150))
    ff = light("face", "AREA", (0, -9, 6), 0, (1, .82, .55), 5, target=(0, 0, 4)); step(ff.data, [(t0, 60), (d, 700)], "energy")
    g = light("town", "POINT", (0, -1.5, 12), 0, (1, .72, .34), 3); step(g.data, [(t0, 0), (d, 6500)], "energy")
    c = Cam()
    c.key(t0, (.3, -6.6, 4.8), (0, 0, 5.3), lens=25, focus=(0, 0, 5), fstop=8); c.key(d + .05, (.2, -6.9, 4.8), (0, 0, 5.3), lens=25, focus=(0, 0, 5), fstop=8)
    c.key(d + .55, (1.2, -13.5, 5.2), (0, 0, 4.6), lens=24, focus=(0, 0, 5), fstop=11, ease="EASE_OUT"); c.key(t1, (-1.0, -14.6, 5.8), (0, 0, 4.7), lens=24, focus=(0, 0, 5), fstop=11)
    sfx(d, "ding", 1.5); sfx(d, "boom", .9); sfx(d + .1, "whoosh", .8); sfx(d + .45, "sparkle", .9)
