"""Town look for "In this town ..." Shorts: a shopping street, day and night light, block people with
lock hair, and a bulb prop. An add-on to roblox-story-kit; the kit itself stays unmodified.

In videos/<slug>/shots.py:
    from shotkit import *
    from rbx import story
    from rbx.story import *
    sys.path.insert(0, os.path.join(STUDIO, "town")); from town import *
    V = Video(__file__); story.bind(V); w = V.w
The street runs along +Y with shops at x = +-13, pavement at |x| 7.5-13.5 and a zebra crossing at y = 5.
People face -Y, towards a camera with yaw 0. The sun lights the shops on the left (x < 0)."""
import math, random
import bpy
from mathutils import Vector
from shotkit import *


# ------------------------------------------------------------------ look
def look():
    vs = bpy.context.scene.view_settings
    vs.view_transform = "Standard"
    try: vs.look = "Medium High Contrast"
    except TypeError: vs.look = "None"
    ee = bpy.context.scene.eevee
    ee.use_raytracing = False


def rough(name, color, scale=9.0, amount=0.35):
    """Colour with a fine noise break-up (asphalt, grass, concrete)."""
    m = mat(name, color, 0.95, spec=0.1)
    nt = m.node_tree
    if nt.nodes.get("nz"): return m
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.name = "nz"
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3
    r = nt.nodes.new("ShaderNodeValToRGB")
    lo = tuple(c * (1 - amount) for c in color); hi = tuple(min(1, c * (1 + amount)) for c in color)
    r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (*lo, 1)
    r.color_ramp.elements[1].position = .65; r.color_ramp.elements[1].color = (*hi, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs[0]); nt.links.new(nz.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m


def strip_emit(name, color, v0):
    m = D.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = .25
    b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = v0
    return m, b.inputs["Emission Strength"]


def step(sock, keys, attr="default_value"):
    """Key a value that holds until the next key."""
    for t, v in keys:
        setattr(sock, attr, v); sock.keyframe_insert(attr, frame=F(t))
    ad = sock.id_data.animation_data
    for fc in core.fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"


# ------------------------------------------------------------------ street
WALLS = ["#d9a21e", "#7fa87a", "#b5332c", "#d79aa0", "#3f6fb0", "#e9e2cf", "#c9662e", "#6f9fb5"]
AWN = ["#1f3f9a", "#157a3c", "#c22a24", "#1f3f9a", "#e08a1e", "#157a3c"]
SHOPS = ["CANDY", "BAKERY", "BOOKS", "TOYS", "FLOWERS", "PIZZA", "SHOES", "MUSIC"]


def store(k, side, y, wid=12, night=None):
    c = collection("TOWN"); n = f"st{side}{k}"
    x = side * 19; fx_ = side * 13.0           # building centre, street face
    H = [15, 17, 14, 16][k % 4]
    white = mat("trim", hexc("#f3f1ea"), .6)
    glass = mat("glass", hexc("#123f9c"), .15)
    out = -side
    box(n + "b", (12, wid - .1, H), (x, y, H / 2), mat("wall" + str(k % 8), hexc(WALLS[(k * 3 + (side > 0) * 2) % 8]), .8), .05, coll=c)
    box(n + "corn", (12.9, wid + .1, .9), (x, y, H), white, .08, coll=c)
    box(n + "mid", (.5, wid, .35), (fx_ + out * .2, y, 7.6), white, .04, coll=c)
    box(n + "sign", (.4, wid - .8, 1.5), (fx_ + out * .2, y, 6.6), mat("signbar", hexc("#17202c"), .5), .04, coll=c)
    text(n + "txt", SHOPS[(k + (side > 0) * 1) % 8], (fx_ + out * .45, y, 6.6), 1.15, white, rot=(90, 0, -90 if side > 0 else 90), coll=c)
    def pane(nm, yy, zz, ww, hh):
        gm = glass
        if night is not None:
            gm = night(nm)
        box(nm + "f", (.3, ww + .5, hh + .5), (fx_ + out * .1, yy, zz), white, .04, coll=c)
        box(nm + "g", (.3, ww, hh), (fx_ + out * .2, yy, zz), gm, 0, coll=c)
        box(nm + "m", (.3, .14, hh), (fx_ + out * .28, yy, zz), white, 0, coll=c)
    for j in (-1, 0, 1):
        pane(f"{n}w{j}", y + j * wid * .29, 11, 1.7, 3.2)
    pane(n + "shop1", y - wid * .22, 2.9, 4.2, 3.6)
    box(n + "door", (.35, 2.4, 4.9), (fx_ + out * .15, y + wid * .27, 2.45), mat("door", hexc("#16306e"), .4), .05, coll=c)
    ca = hexc(AWN[(k + (side > 0)) % 6])
    N = 8
    for j in range(N):
        m = mat("awn" + str((k + (side > 0)) % 6), ca, .7) if (j % 2 or k % 3) else white
        box(f"{n}aw{j}", (3.0, (wid - 1) / N, .16), (fx_ + out * 1.35, y - (wid - 1) / 2 + (j + .5) * (wid - 1) / N, 5.3), m, 0,
            rot=(0, side * -24, 0), coll=c)


def tree(i, x, y, s=1.0):
    c = collection("TOWN"); r = random.Random(i)
    cyl(f"tr{i}", .45 * s, 5 * s, (x, y, 2.5 * s), mat("trunk", hexc("#3b2616"), .9), 8, coll=c)
    for j in range(7):
        z = (3.2 + j * 2.5) * s; rr = (4.4 - j * .56) * s
        o = cyl(f"tr{i}_{j}", rr, 3.6 * s, (x, y, z + 1.4 * s), mat("pine" + str(j % 2), hexc(("#17452a", "#1f5631")[j % 2]), 1, spec=0.05), 9, coll=c, r2=.15)
        o.rotation_euler = (r.uniform(-.07, .07), r.uniform(-.07, .07), r.uniform(0, 6))
        for p in o.data.polygons: p.use_smooth = False


def street(night=None, n=9, skip=0):
    c = collection("TOWN")
    look()
    box("lawn", (260, 320, .4), (0, 100, -.45), rough("lawn", hexc("#2f6b22"), 3), 0, coll=c)
    box("road", (15, 300, .3), (0, 100, -.32), rough("road", hexc("#3a3f49"), 6, .3), 0, coll=c)
    for s in (-1, 1):
        box(f"walk{s}", (6, 300, .4), (s * 10.5, 100, -.2), rough("walk", hexc("#a9abad"), 2, .08), .05, coll=c)
        for j in range(24):
            box(f"crk{s}{j}", (6, .08, .02), (s * 10.5, -30 + j * 6, .01), mat("crack", hexc("#77797c"), .9), 0, coll=c)
    for j in range(20):
        box(f"dash{j}", (.4, 3.2, .04), (0, -20 + j * 7.5, -.14), mat("dash", hexc("#f2c412"), .7), 0, coll=c)
    for j in range(8):
        box(f"zeb{j}", (1.05, 4.6, .04), (-6.3 + j * 1.8, 5, -.13), mat("zebra", hexc("#ecebe6"), .7), 0, coll=c)
    for k in range(n):
        for s in (-1, 1):
            store(k, s, 16 + k * 12, night=night)
    for j in range(5):
        for s in (-1, 1):
            x, y = s * 8.2, 12 + j * 24
            bl = mat("lamp_black", hexc("#111418"), .5)
            cyl(f"lp{s}{j}", .16, 9.5, (x, y, 4.7), bl, 10, coll=c); box(f"lpa{s}{j}", (1.9, .2, .2), (x - s * .8, y, 9.4), bl, .02, coll=c)
            box(f"lph{s}{j}", (1.1, .7, .5), (x - s * 1.6, y, 9.2), (night("lamp") if night else mat("lampw", hexc("#f2f2ec"), .5)), .06, coll=c)
    r = random.Random(4); i = 0
    for s in (-1, 1):
        for j in range(12):
            tree(i, s * r.uniform(31, 40), 8 + j * 10 + r.uniform(-3, 3), r.uniform(1.0, 1.55)); i += 1
        for j in range(3):
            tree(i, s * r.uniform(16, 24), -4 - j * 9, r.uniform(.8, 1.1)); i += 1
    for j in range(9):
        tree(i, -40 + j * 10, 138 + r.uniform(-4, 4), 1.8); i += 1


def day():
    W.sky(top=hexc("#0636a8"), bottom=hexc("#3f97dc"), strength=.95); ambient((.80, .86, 1.0), .42)
    W.sun(strength=3.1, rot=(46, 0, 38))


def ambient(col, k):
    """Camera sees the blue sky, but the scene is lit by a softer neutral light."""
    nt = bpy.context.scene.world.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    old = out.inputs[0].links[0].from_socket
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = k
    lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(old, mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])


def dark(level=.16):
    W.sky(top=hexc("#050a22"), bottom=hexc("#122350"), strength=level * 4)
    light("moonlight", "SUN", rot=(50, 0, -35), energy=.35, color=(.45, .6, 1), size=3)


# ------------------------------------------------------------------ people
def lock(ch, i, base, d, ln, r, M):
    d = Vector(d).normalized(); b = Vector(base) + d * ln * .32
    o = sphere(f"{ch.name}_lk{i}", 1, b, M, (r, r * .62, ln * .55), parent=ch.head, coll=ch.coll, seg=14)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")


def hair(ch, color, style="swoop", seed=1):
    M = mat(ch.name + "_h2", hexc(color), .55, spec=.35); M2 = mat(ch.name + "_h3", tuple(c * .72 for c in hexc(color)), .6, spec=.3)
    r = random.Random(seed)
    sphere(ch.name + "_scalp", .73, (0, .1, .3), M2, (1, 1, .8), parent=ch.head, coll=ch.coll, seg=24)
    i = 0
    up = style == "spiky"
    rings = ((13, .30, 166, .72, .60), (12, .56, 128, .66, .50), (8, .74, 44 if up else 98, .8 if up else .6, .30), (4, .86, 14 if up else 75, .8 if up else .5, .10))
    for ring, (nn, z, tilt, ln, rad) in enumerate(rings):
        for k in range(nn):
            a = math.radians(-180 + 360 * (k + .5 * (ring % 2)) / nn + r.uniform(-7, 7))
            if ring == 0 and math.cos(a) > .35: continue
            tl = math.radians(tilt + r.uniform(-8, 8)); sw = a + (.0 if up else .35)
            dr = (math.sin(sw) * math.sin(tl), -math.cos(sw) * math.sin(tl), math.cos(tl))
            lock(ch, i, (math.sin(a) * rad, .08 - math.cos(a) * rad, z), dr, ln * r.uniform(.9, 1.15), .25, M if i % 3 else M2); i += 1
    for k in range(9):                                               # dense fringe above the brows
        x = -.56 + k * .14
        lock(ch, 50 + k, (x, -.56 + abs(x) * .5, .66), (.45 if not up else x * .8, -.22, -.55), .5, .17, M if k % 2 else M2)
    if style == "pigtails":
        for s in (-1, 1):
            sphere(f"{ch.name}_tie{s}", .15, (s * .72, .12, .38), mat("tie", hexc("#ff3fa0"), .4), parent=ch.head, coll=ch.coll, seg=12)
            for k in range(4):
                lock(ch, 70 + k + 10 * (s > 0), (s * (.8 + k * .05), .12, .34 - k * .12), (s * .55, .05 * k, -1), .85 - k * .1, .24, M if k % 2 else M2)
    if style == "long":
        for k in range(9):
            a = math.radians(70 + k * 27.5)
            lock(ch, 70 + k, (math.sin(a) * .6, .08 - math.cos(a) * .6, .2), (math.sin(a) * .15, .1, -1), 1.5, .27, M if k % 2 else M2)


def dress(ch, belt="#15171c", shoes="#f4f4f2", pocket=None):
    box(ch.name + "_belt", (2.06, 1.06, .26), (0, 0, .13), mat("belt" + belt, hexc(belt), .5), .04, parent=ch.hip, coll=ch.coll)
    for s, p in ((1, ch.hpL), (-1, ch.hpR)):
        box(f"{ch.name}_shoe{s}", (1.03, 1.12, .34), (0, -.03, -1.84), mat("shoe" + shoes, hexc(shoes), .5), .06, parent=p, coll=ch.coll)
    if pocket:
        box(ch.name + "_pock", (.5, .04, .5), (.45, -.52, 1.35), mat("pk" + pocket, hexc(pocket), .6), .02, parent=ch.hip, coll=ch.coll)


def bulb(ch, keys=((0, 0),), z=2.0, s=1.0, dead=False, power=260):
    """Bulb floating over the head. keys = (time, brightness 0..1+)."""
    n = ch.name + "_bulb"
    e = empty(n, (0, 0, z), ch.head, ch.coll); e.scale = (s,) * 3
    glow = hexc("#ffc52e")
    m, em = strip_emit(n + "_m", hexc("#8d97a3") if dead else glow, 0)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*hexc("#a3aab2" if dead else "#f3e3a8"), 1); b.inputs["Emission Color"].default_value = (*glow, 1)
    sphere(n + "_g", .52, (0, 0, .32), m, (1, 1, 1.05), parent=e, coll=ch.coll, seg=28)
    cyl(n + "_n", .25, .42, (0, 0, -.2), m, 20, parent=e, coll=ch.coll, r2=.45)
    br = mat("brass", hexc("#8f9aa8"), .3, .7)
    for k in range(3): cyl(f"{n}_s{k}", .27, .1, (0, 0, -.44 - k * .13), br, 20, bev=.03, parent=e, coll=ch.coll)
    cyl(n + "_tip", .14, .12, (0, 0, -.86), mat("tip", hexc("#22252b"), .4), 14, parent=e, coll=ch.coll)
    if dead:
        for k in range(5):                         # little cobweb / cracks
            a = -.9 + k * .45
            box(f"{n}_c{k}", (.03, .03, .5), (math.sin(a) * .26, -.47, .32 + math.cos(a) * .24), mat("crackd", hexc("#3a3f47"), .8), 0, rot=(0, math.degrees(a), 0), parent=e, coll=ch.coll)
    lo = light(n + "_L", "POINT", (0, 0, 0), 0, (1, .74, .3), .5, coll=ch.coll); lo.parent = e; lo.location = (0, -.3, .3)
    rm, rem = strip_emit(n + "_r", hexc("#ffd84a"), 5)
    rays = empty(n + "_rays", (0, 0, .32), e, ch.coll)
    for k in range(10):
        a = k * math.tau / 10
        box(f"{n}_ry{k}", (.09, .09, .42), (math.sin(a) * 1.0, 0, math.cos(a) * 1.0), rm, .03, rot=(0, math.degrees(a), 0), parent=rays, coll=ch.coll)
    step(em, [(t, v * 3.2) for t, v in keys]); step(lo.data, [(t, v * power) for t, v in keys], "energy")
    for i, (t, v) in enumerate(keys):              # rays pop out on every ding
        f = F(t); end = F(keys[i + 1][0]) - 1 if i + 1 < len(keys) else 10 ** 9   # a pop never runs into the next key
        for ff, sc in (((f - 1, .001), (f, .6), (f + 3, 1.25 * min(v, 1.5)), (f + 7, 1.0 * min(v, 1.5))) if v > .5 else ((f, .001),)):
            if ff < max(end, f + 1): rays.scale = (sc,) * 3; rays.keyframe_insert("scale", frame=ff)
        if v > .5 and end < 10 ** 9: rays.keyframe_insert("scale", frame=max(end, f))
    return e


def person(name, color, pants, hcol, style, skin="#eac59b", facekind="plain", expr="happy", loc=(0, 0, 0), rot=0, t0=0, t1=1, hr=True, **kw):
    ch = chars.Char(name, skin=skin, shirt=color, pants=pants, hair="none", face=facekind, loc=loc, rot=rot, **kw)
    if hr: hair(ch, hcol, style, seed=len(name) + ord(name[0]))
    dress(ch)
    ch.pose(t0, armL=(0, 4), armR=(0, 4), loc=loc, rot=rot); ch.face(t0, expr); ch.breathe(.7); ch.blink(t0, t1)
    return ch


def hero(t0, t1, expr, loc=(0, 0, 0), rot=0):
    ch = person("Max", "#e8e8e6", "#12a583", "#5a1f12", "spiky", facekind="hero", expr=expr, loc=loc, rot=rot, t0=t0, t1=t1)
    box("chest", (2.04, 1.04, .42), (0, 0, 1.12), mat("chest", hexc("#1f63c9"), .6), .04, parent=ch.hip, coll=ch.coll)
    return ch


def sister(t0, t1, expr="happy", loc=(0, 0, 0), rot=0, shades=True):
    ch = person("Zoe", "#f05fb0", "#ffffff", "#e6a92a", "pigtails", facekind="girl", expr=expr, loc=loc, rot=rot, t0=t0, t1=t1, scale=.88)
    if shades:
        k = mat("shade", hexc("#08090c"), .08)
        for s in (-1, 1): box(f"sg{s}", (.5, .1, .34), (s * .29, -.64, .13), k, .07, parent=ch.head, coll=ch.coll)
        box("sgb", (.9, .06, .08), (0, -.63, .24), k, .02, parent=ch.head, coll=ch.coll)
    return ch


def baker(t0, t1, loc=(0, 0, 0), rot=0):
    ch = person("Baker", "#f7f7f5", "#2b2d33", "#2a1a12", "swoop", skin="#8d5a3a", facekind="mustache", expr="happy", loc=loc, rot=rot, t0=t0, t1=t1, hr=False, sleeves="long")
    wh = mat("chef", hexc("#fbfbf8"), .8)
    cyl("hatb", .68, .5, (0, 0, .62), wh, 28, parent=ch.head, coll=ch.coll)
    for k in range(6): sphere(f"hp{k}", .42, (math.sin(k * 1.047) * .4, math.cos(k * 1.047) * .4, 1.05), wh, parent=ch.head, coll=ch.coll, seg=16)
    sphere("hpc", .5, (0, 0, 1.2), wh, parent=ch.head, coll=ch.coll, seg=16)
    box("apron", (1.5, .06, 1.7), (0, -.54, .75), mat("apron", hexc("#d8322c"), .7), .03, parent=ch.hip, coll=ch.coll)
    return ch


def cake(ch):
    e = empty("cake", (0, -2.3, .35), ch.hip, ch.coll)
    box("tray", (2.3, 1.7, .12), (0, 0, 0), mat("tray", hexc("#8a4f22"), .6), .03, parent=e, coll=ch.coll)
    for k, (r, c) in enumerate(((.8, "#fff4e6"), (.58, "#ff8fc0"), (.36, "#fff4e6"))):
        cyl(f"ck{k}", r, .42, (0, 0, .28 + k * .42), mat("ck" + c, hexc(c), .6), 28, bev=.06, parent=e, coll=ch.coll)
    sphere("cherry", .15, (0, 0, 1.5), mat("cherry", hexc("#d3121c"), .2), parent=e, coll=ch.coll, seg=14)


CROWD = [("Ann", "#f2b01e", "#2c56b8", "#7a5a34", "long", "#eac59b"), ("Bo", "#d92a22", "#1f3f9a", "#17120f", "swoop", "#eac59b"),
         ("Cy", "#ef7f1a", "#5a3418", "#1a1310", "swoop", "#8d5a3a"), ("Di", "#7a3fc0", "#33363f", "#b4431f", "long", "#f3d3b0"),
         ("Ed", "#2f9ad8", "#2a2d35", "#caa24a", "swoop", "#c98e5e"), ("Flo", "#19a77a", "#e9e6dc", "#2a1a12", "pigtails", "#8d5a3a")]


def townie2(i, t0, t1, **kw):
    n, s, p, h, st, sk = CROWD[i % 6]
    return person(n, s, p, h, st, skin=sk, facekind="girl" if st != "swoop" else "plain", t0=t0, t1=t1, **kw)
