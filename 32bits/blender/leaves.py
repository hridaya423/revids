"""blender -b -P leaves.py -- OUTDIR [layer,...]
Cut-out plant layers for frames 202-222, laid out in source pixels of frame 215 and rendered at 1.5x over X -160..1440, Y -90..810."""
import bpy, math, random, sys, pathlib
from mathutils import Vector, noise

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = pathlib.Path(ARGS[0]).resolve()
ONLY = ARGS[1].split(",") if len(ARGS) > 1 else None
SUN = Vector((-0.45, 0.6, 0.66)).normalized()

TONES = {
    "yellow": [(62, 82, 12), (158, 172, 24), (226, 232, 48), (252, 250, 140)],
    "olive": [(24, 40, 14), (72, 98, 26), (136, 156, 34), (210, 214, 80)],
    "dark": [(12, 20, 20), (30, 48, 30), (60, 86, 34), (128, 148, 56)],
    "navy": [(14, 18, 42), (36, 48, 88), (70, 98, 150), (176, 208, 232)],
    "blue": [(24, 26, 74), (58, 68, 142), (102, 126, 196), (188, 208, 244)],
    "cyan": [(30, 128, 158), (60, 184, 206), (112, 224, 236), (190, 248, 248)],
    "black": [(8, 12, 18), (18, 28, 28), (38, 56, 32), (100, 120, 46)],
    "white": [(150, 170, 180), (214, 226, 228), (248, 252, 250), (255, 255, 255)],
    "red": [(60, 20, 24), (128, 54, 40), (190, 108, 66), (240, 190, 140)],
    "stem": [(52, 66, 14), (128, 142, 30), (194, 200, 56), (240, 240, 130)],
    "twig": [(12, 16, 36), (36, 40, 72), (80, 90, 130), (170, 190, 220)],
}


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def ramp(tone, t):
    stops = TONES[tone]
    t = min(max(t, 0), 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return [stops[i][k] + (stops[i + 1][k] - stops[i][k]) * (t - i) for k in range(3)]


def fbm(x, y, z=0.0):
    return noise.fractal(Vector((x, y, z)), 0.9, 2.0, 4)


def world(x, y, z):
    return Vector((x, -y, z))


MATERIAL = None


def material():
    global MATERIAL
    if MATERIAL is None:
        MATERIAL = bpy.data.materials.new("paint")
        MATERIAL.use_nodes = True
        nt = MATERIAL.node_tree
        nt.nodes.clear()
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "c"
        emit = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(attr.outputs["Color"], emit.inputs["Color"])
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return MATERIAL


def mesh(layer, verts, faces, cols):
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], faces)
    a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols):
        a.data[i].color = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
    me.materials.append(material())
    ob = bpy.data.objects.new("m", me)
    layer.objects.link(ob)


def grid(layer, nu, nv, point, colour):
    verts = [point(i / nu, j / nv * 2 - 1) for i in range(nu + 1) for j in range(nv + 1)]
    cols = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            k = i * (nv + 1) + j
            du = verts[min(i + 1, nu) * (nv + 1) + j] - verts[max(i - 1, 0) * (nv + 1) + j]
            dv = verts[i * (nv + 1) + min(j + 1, nv)] - verts[i * (nv + 1) + max(j - 1, 0)]
            n = du.cross(dv)
            n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
            if n.z < 0:
                n = -n
            cols.append(colour(i / nu, j / nv * 2 - 1, n, verts[k]))
    faces = []
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + nv + 1, a + nv + 2, a + 1))
    mesh(layer, verts, faces, cols)


def leaf(layer, base, tip, width, tone, bend=0.12, curl=0.5, z=0, seed=1, lit=0.0, rim=0.0, tear=0.04, veins=9, broad=0.0):
    r = random.Random(seed)
    b, t = Vector(base), Vector(tip)
    axis = t - b
    length = axis.length
    side = Vector((-axis.y, axis.x)).normalized()
    mid = (b + t) / 2 + side * bend * length
    twist = r.uniform(-0.5, 0.5)
    phase = r.uniform(0, 50)

    def spine(u):
        return b * (1 - u) ** 2 + mid * 2 * u * (1 - u) + t * u * u

    def half(u, v):
        p = math.sin(math.pi * min(u * 0.94 + 0.03, 1) ** (0.8 - broad * 0.3)) ** (0.85 - broad * 0.4)
        p *= 1 - max(0, u - 0.8) ** 2 * 6 if u > 0.8 else 1
        return width / 2 * max(p, 0.015) * (1 + tear * fbm(u * 11 + phase, v * 3) * abs(v) * 2)

    def point(u, v):
        d = (spine(min(u + 0.01, 1)) - spine(max(u - 0.01, 0))).normalized()
        s = Vector((-d.y, d.x))
        h = half(u, v)
        p = spine(u) + s * v * h
        zz = z + curl * h * (abs(v) ** 1.4) + twist * v * h * u + width * 0.16 * math.sin(u * math.pi * 1.6 + phase)
        zz += width * 0.035 * fbm(u * 5 + phase, v * 2.5) - width * 0.05 * math.exp(-(v * 9) ** 2)
        return world(p.x, p.y, zz)

    def colour(u, v, n, co):
        f = 0.5 + 1.15 * (n.dot(SUN) - SUN.z) + lit
        f += 0.11 * fbm(co.x / 23 + phase, co.y / 23) + 0.05 * fbm(co.x / 4, co.y / 4, phase)
        f += 0.07 * (1 if v * twist > 0 else -1) + 0.1 * (u - 0.5)
        lane = (u * veins - abs(v) ** 0.8 * 1.6 + (0.35 if v > 0 else 0)) % 1
        vein = max(0, 1 - abs(lane - 0.5) / 0.09) * (1 - abs(v)) ** 0.3 * (abs(v) < 0.92)
        rib = math.exp(-(v * width / 2 / max(1.4, width * 0.022) * (1 + u * 1.5)) ** 2)
        f += 0.17 * vein + 0.34 * rib
        if tone == "cyan":
            f = 0.62 + (f - 0.6) * 0.24 + 0.09 * vein + 0.13 * rib
        if rim and abs(v) > 1 - rim * (1 + 0.8 * fbm(u * 25 + phase, v)) and 0.02 < u < 0.98:
            return (236, 252, 252)
        return ramp(tone, f)

    grid(layer, max(40, int(length / 2.2)), max(14, int(width / 2.2)), point, colour)


def tube(layer, pts, r0, r1, tone, z=0, seed=1):
    pts = [Vector(p) for p in pts]

    def spine(u):
        n = len(pts) - 1
        i = min(int(u * n), n - 1)
        f = u * n - i
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
        return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)

    def point(u, v):
        d = (spine(min(u + 0.01, 1)) - spine(max(u - 0.01, 0))).normalized()
        s = Vector((-d.y, d.x))
        rad = (r0 + (r1 - r0) * u) * (1 + 0.12 * fbm(u * 30 + seed, 0))
        a = v * math.pi / 2
        p = spine(u) + s * math.sin(a) * rad
        return world(p.x, p.y, z + math.cos(a) * rad)

    def colour(u, v, n, co):
        return ramp(tone, 0.42 + 0.75 * (n.dot(SUN) - SUN.z) + 0.12 * fbm(co.x / 6 + seed, co.y / 6))

    length = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    grid(layer, max(12, int(length / 4)), 10, point, colour)


def bud(layer, base, tip, width, tone, z=0, seed=1, lit=0.0):
    r = random.Random(seed)
    b, t = Vector(base), Vector(tip)
    d = t - b
    s = Vector((-d.y, d.x)).normalized()

    def point(u, v):
        h = width / 2 * max(math.sin(math.pi * (0.04 + 0.92 * u ** 0.85)) ** 0.7, 0.05)
        a = v * math.pi / 2
        p = b + d * u + s * math.sin(a) * h
        return world(p.x, p.y, z + math.cos(a) * h)

    def colour(u, v, n, co):
        f = 0.36 + lit + 0.55 * (n.dot(SUN) - SUN.z) + 0.55 * max(0, n.dot(SUN)) ** 10 + 0.14 * fbm(co.x / 7 + seed, co.y / 7)
        return ramp(tone, f)

    grid(layer, 18, 14, point, colour)


def budsprig(layer, x, y, ang, size, count, z=0, seed=1, tone="navy", stalk="twig"):
    r = random.Random(seed)
    for k in range(count):
        a = ang + r.uniform(-1.5, 1.5)
        reach = size * r.uniform(0.5, 1.7)
        ex, ey = x + math.cos(a) * reach, y + math.sin(a) * reach
        tube(layer, [(x, y), ((x + ex) / 2 + r.uniform(-4, 4), (y + ey) / 2 + r.uniform(-4, 4)), (ex, ey)], size * 0.07, size * 0.045, stalk, z + k * 0.3, seed + k)
        b = a + r.uniform(-0.6, 0.6)
        ln = size * r.uniform(0.75, 1.25)
        bud(layer, (ex, ey), (ex + math.cos(b) * ln, ey + math.sin(b) * ln), ln * r.uniform(0.42, 0.6), tone, z + 2 + k, seed * 31 + k, r.uniform(-0.1, 0.16))


def lupin(layer, base, top, width, z=0, seed=1):
    r = random.Random(seed)
    b, t = Vector(base), Vector(top)
    d = t - b
    s = Vector((-d.y, d.x)).normalized()
    tube(layer, [base, tuple(b + d * 0.5 + s * width * 0.08), top], width * 0.07, width * 0.02, "twig", z, seed)
    n = int(d.length / width * 34)
    for k in range(n):
        u = (k + r.random()) / n
        sx = r.uniform(-1, 1)
        spread = width / 2 * (1 - u * 0.78)
        p = b + d * u + s * sx * spread + s * width * 0.08 * math.sin(u * 7 + seed)
        out = s * sx * 0.8 + d.normalized() * r.uniform(-0.1, 0.8)
        out.normalize()
        ln = width * r.uniform(0.15, 0.25) * (1 - u * 0.5)
        e = p + out * ln
        bud(layer, tuple(p), tuple(e), ln * 0.62, "blue" if r.random() < 0.7 else "navy", z + 3 + (1 - abs(sx)) * 8 + r.random() * 3, seed * 77 + k, r.uniform(-0.12, 0.3))


def palmate(layer, centre, tips, width, tone, z=0, seed=1, lit=0.0):
    r = random.Random(seed)
    for k, tip in enumerate(tips):
        leaf(layer, centre, tip, width * r.uniform(0.82, 1.15), tone, r.uniform(-0.07, 0.07), r.uniform(0.3, 0.9), z + r.uniform(0, 6), seed * 13 + k, lit + r.uniform(-0.12, 0.12), veins=7)
    bud(layer, (centre[0] - 6, centre[1]), (centre[0] + 6, centre[1]), 12, "stem", z + 14, seed)


def flowers(layer, cx, cy, rx, ry, count, z=0, seed=1):
    r = random.Random(seed)
    for k in range(count):
        x, y = cx + r.gauss(0, rx / 2), cy + r.gauss(0, ry / 2)
        a0 = r.uniform(0, 6.3)
        size = r.uniform(10, 24)
        for p in range(5):
            a = a0 + p * 1.2566 + r.uniform(-0.2, 0.2)
            leaf(layer, (x, y), (x + math.cos(a) * size, y + math.sin(a) * size), size * 0.62, "white", r.uniform(-0.1, 0.1), 0.6, z + k * 0.2, seed * 7 + k * 5 + p, r.uniform(-0.1, 0.35), veins=3, broad=0.6)
        bud(layer, (x - 2, y), (x + 3, y + 1), 5, "red", z + k * 0.2 + 8, seed + k, 0.2)


def torn(layer, pts, tone, z, seed, weave=0.04, rim=5):
    r = random.Random(seed)
    ring = []
    for i, a in enumerate(pts):
        a, b = Vector(a), Vector(pts[(i + 1) % len(pts)])
        n = max(1, int((b - a).length / 9))
        for k in range(n):
            p = a.lerp(b, k / n)
            ring.append(p + Vector((fbm(p.x / 17 + seed, p.y / 17), fbm(p.x / 17, p.y / 17 + seed))) * 9)
    c = sum(ring, Vector((0, 0))) / len(ring)

    def point(u, v):
        f = (v + 1) / 2 * len(ring)
        i = int(f) % len(ring)
        p = ring[i].lerp(ring[(i + 1) % len(ring)], f - int(f))
        q = c.lerp(p, u)
        return world(q.x, q.y, z + 6 * fbm(q.x / 60 + seed, q.y / 60))

    def colour(u, v, n, co):
        edge = (1 - u) * (ring[int((v + 1) / 2 * len(ring)) % len(ring)] - c).length
        if rim and edge < rim * (0.8 + 0.7 * fbm(co.x / 8, co.y / 8)):
            return (240, 252, 252)
        f = 0.6 + 0.2 * fbm(co.x / 90 + seed, co.y / 90) + weave * (math.sin(co.x * 1.9) * math.sin(co.y * 0.35) + fbm(co.x / 3, co.y / 3))
        return ramp(tone, f)

    grid(layer, 80, len(ring) * 2, point, colour)


def backdrop(layer):
    def point(u, v):
        return world(-160 + 1600 * u, -90 + 900 * (v + 1) / 2, -300)

    def colour(u, v, n, co):
        x, y = co.x, -co.y
        f = 0.64 + 0.16 * fbm(x / 210, y / 210, 3) + 0.08 * fbm(x / 45 + 9, y / 130)
        f += 0.05 * math.sin(x * 1.45) * (0.5 + fbm(x / 70, y / 70)) + 0.035 * fbm(x / 3.5, y / 3.5)
        return ramp("cyan", f)

    grid(layer, 640, 360, point, colour)


def layer(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def build():
    back = layer("back")
    backdrop(back)
    big = [
        ((-90, 130), (330, -40), 200, -0.1), ((60, 330), (470, 20), 190, 0.14), ((300, 260), (420, -90), 150, 0.08),
        ((780, 330), (430, -80), 210, 0.1), ((640, 380), (700, -90), 170, -0.12), ((1010, 460), (840, -80), 190, 0.1),
        ((920, 300), (1420, 40), 190, -0.12), ((870, 420), (1400, 380), 170, 0.08), ((1380, 640), (960, 380), 190, 0.1),
        ((720, 800), (360, 300), 220, -0.08), ((760, 800), (1060, 330), 180, 0.1), ((300, 820), (170, 330), 160, 0.12),
        ((1250, 820), (900, 520), 150, -0.1),
    ]
    for i, (a, b, w, bend) in enumerate(big):
        leaf(back, a, b, w, "cyan", bend, 0.35, -200 + i * 6, 40 + i, (-0.02, 0.05, 0.01)[i % 3] + 0.08, rim=0, tear=0.03, veins=8)
    torn(back, [(-180, 455), (10, 432), (100, 418), (190, 478), (215, 552), (150, 640), (60, 735), (-180, 760)], "white", -90, 3, 0.1, 0)
    torn(back, [(70, 462), (150, 440), (240, 500), (190, 540), (100, 520)], "white", -89, 24, 0.15, 0)

    tl = layer("tl")
    tube(tl, [(-60, 20), (20, 55), (90, 62), (175, 100), (215, 110)], 6, 3, "twig", 0, 2)
    tube(tl, [(40, 58), (70, 20), (60, -30)], 4, 2, "twig", 1, 3)
    for i, (x, y, a, n) in enumerate([(20, 8, -0.3, 8), (95, 30, -0.8, 6), (55, 72, 1.2, 8), (120, 72, 0.9, 6), (-5, 60, 0.4, 7), (185, 80, -1.6, 5), (115, 130, 2.0, 5)]):
        budsprig(tl, x, y, a, 19, n, 2 + i, 130 + i)
    for i, (x, y, a, n) in enumerate([(5, 30, -2.4, 7), (48, 42, -1.2, 9), (84, 66, 0.3, 8), (30, 75, 2.6, 6), (66, 100, 1.6, 5), (175, 100, -1.0, 7), (196, 108, 0.7, 7), (148, 82, -2.2, 3)]):
        budsprig(tl, x, y, a, 23, n, 6 + i, 100 + i)

    for i, (x, y, a, n) in enumerate([(8, 84, 2.3, 6), (60, 18, -1.9, 7), (135, 60, -0.9, 6), (100, 100, 1.4, 6), (30, 130, 2.9, 5)]):
        budsprig(tl, x, y, a, 26, n, 20 + i, 160 + i)
    for i, (a, t, w) in enumerate([((70, 60), (-30, 10), 40), ((90, 70), (150, 5), 34), ((40, 90), (-40, 150), 38)]):
        leaf(tl, a, t, w, "twig", 0.12, 0.6, -4 - i, 170 + i, broad=0.4)

    bl = layer("bl")
    tube(bl, [(-70, 225), (15, 245), (65, 280), (110, 325), (160, 385), (215, 455), (290, 540), (345, 610), (430, 665), (520, 695), (600, 712)], 11, 9, "red", 0, 5)
    tube(bl, [(330, 596), (360, 628), (430, 665), (520, 697), (590, 710)], 13, 8, "stem", 6, 6)
    for i, (x, y, a, n, sz) in enumerate([(30, 215, -2.0, 4, 30), (62, 268, -0.9, 4, 34), (108, 318, 0.5, 6, 32), (135, 350, 1.3, 4, 30), (90, 395, 2.9, 5, 46), (165, 392, 0.2, 4, 40), (215, 455, -0.6, 7, 28), (200, 500, 2.4, 7, 30)]):
        budsprig(bl, x, y, a, sz, n, 12 + i * 2, 200 + i, "navy", "red")
    for i, (x, y, a, n, sz) in enumerate([(15, 300, 2.6, 5, 42), (75, 340, 2.0, 6, 44), (130, 420, 2.4, 6, 46), (60, 450, 1.9, 5, 48), (185, 420, 0.4, 6, 38), (150, 300, -0.8, 5, 34), (245, 520, 0.9, 6, 34), (160, 545, 2.8, 6, 36)]):
        budsprig(bl, x, y, a, sz, n, 30 + i * 2, 260 + i, "navy", "red")
    for i, (a, t, w) in enumerate([((80, 330), (-30, 390), 50), ((150, 400), (70, 505), 56), ((60, 270), (130, 200), 40), ((200, 460), (285, 420), 44), ((130, 380), (225, 340), 36)]):
        leaf(bl, a, t, w, "twig", (0.1, -0.12)[i % 2], 0.6, -12 - i, 270 + i, 0.05, broad=0.35)
    lupin(bl, (110, 640), (235, 455), 62, 4, 11)
    tube(bl, [(60, 640), (130, 570), (170, 520), (190, 470)], 4, 2, "red", 2, 7)
    for i, (x, y, a) in enumerate([(130, 562, -0.6), (165, 520, -1.3), (110, 590, 3.6)]):
        budsprig(bl, x, y, a, 17, 6, 8 + i, 230 + i, "twig", "red")
    leaf(bl, (205, 760), (150, 545), 82, "yellow", 0.09, 0.5, 20, 21, 0.02)
    leaf(bl, (232, 770), (292, 540), 74, "yellow", -0.05, 0.4, 16, 22, -0.08)
    leaf(bl, (190, 770), (40, 640), 66, "olive", 0.14, 0.6, 12, 23)
    leaf(bl, (170, 760), (-40, 715), 60, "yellow", -0.1, 0.6, 22, 24, -0.05)
    flowers(bl, 55, 610, 110, 80, 62, 30, 31)
    flowers(bl, 8, 690, 30, 30, 6, 30, 32)

    b = layer("b")
    for i, (x, y, tx, ty, w) in enumerate([(300, 740, 340, 620, 54), (455, 740, 490, 620, 48), (600, 760, 585, 600, 52), (740, 730, 780, 610, 58), (905, 750, 850, 640, 46), (210, 750, 250, 650, 44)]):
        lupin(b, (x, y), (tx, ty), w, -20 + i, 70 + i)
    for i, (x, y, a) in enumerate([(345, 668, -1.2), (640, 700, -2.0), (770, 680, -0.7), (900, 690, -2.4)]):
        budsprig(b, x, y, a, 17, 7, -4, 250 + i)
    lupin(b, (370, 730), (415, 565), 66, 0, 41)
    lupin(b, (650, 790), (660, 520), 96, 2, 42)
    lupin(b, (770, 760), (715, 575), 64, 1, 43)
    lupin(b, (560, 760), (520, 590), 56, -2, 44)
    lupin(b, (830, 720), (880, 560), 50, -3, 45)
    for i, (a, t, w, tone) in enumerate([
        ((470, 790), (300, 612), 58, "stem"), ((455, 770), (452, 560), 50, "yellow"), ((520, 790), (560, 585), 62, "yellow"),
        ((490, 780), (372, 640), 34, "dark"), ((610, 800), (540, 640), 48, "olive"), ((590, 760), (700, 660), 30, "dark"),
        ((720, 800), (600, 690), 44, "olive"), ((380, 790), (330, 648), 46, "olive"), ((640, 780), (652, 640), 36, "yellow"),
    ]):
        leaf(b, a, t, w, tone, (0.1, -0.12, 0.06)[i % 3], 0.6, 16 + i * 3, 300 + i)

    for i, (a, t, w, tone) in enumerate([
        ((150, 830), (30, 590), 92, "yellow"), ((250, 840), (400, 590), 70, "yellow"), ((420, 850), (300, 630), 60, "olive"),
        ((420, 830), (610, 640), 80, "yellow"), ((650, 850), (500, 610), 66, "yellow"), ((690, 830), (850, 620), 84, "yellow"),
        ((900, 850), (760, 640), 70, "olive"), ((950, 820), (1110, 610), 76, "yellow"),
    ]):
        leaf(b, a, t, w, tone, (0.12, -0.1, 0.07)[i % 3], 0.55, 44 + i * 3, 340 + i, 0.04)

    br = layer("br")
    for i, (a, t, w, tone) in enumerate([
        ((1010, 790), (975, 500), 74, "olive"), ((900, 640), (1100, 520), 30, "dark"), ((1090, 730), (1040, 540), 46, "dark"),
        ((960, 760), (840, 640), 46, "olive"),
    ]):
        leaf(br, a, t, w, tone, (0.08, -0.1)[i % 2], 0.6, i * 3, 400 + i)
    palmate(br, (872, 674), [(800, 556), (860, 540), (942, 560), (988, 625), (968, 714), (800, 728), (750, 640), (755, 697)], 46, "yellow", 14, 51)
    palmate(br, (1010, 735), [(935, 640), (1000, 610), (1075, 645), (1105, 715), (925, 710)], 40, "olive", 8, 52)
    budsprig(br, 1062, 590, 2.6, 22, 7, 5, 410)
    tube(br, [(955, 790), (965, 690), (940, 620), (925, 560)], 8, 4, "red", 4, 8)

    tr = layer("tr")
    for i, (a, t, w, tone, bend) in enumerate([
        ((1390, 60), (1085, 250), 100, "dark", 0.1), ((1330, -40), (1105, 190), 62, "yellow", -0.08),
        ((1180, -60), (1075, 110), 60, "yellow", 0.05), ((1400, 120), (1160, 190), 80, "olive", -0.14),
        ((1380, 250), (1095, 335), 70, "olive", 0.12), ((1400, 330), (1085, 455), 84, "dark", -0.06),
        ((1360, 420), (1130, 385), 46, "yellow", 0.09), ((1420, 440), (1140, 520), 74, "yellow", 0.1),
        ((1390, 560), (1090, 460), 64, "olive", 0.08), ((1380, 640), (1120, 600), 56, "yellow", -0.1),
        ((1330, 730), (1150, 640), 60, "olive", 0.1), ((1280, 180), (1190, 370), 56, "dark", 0.16),
        ((1330, 500), (1180, 660), 66, "dark", -0.1), ((1350, 300), (1230, 560), 90, "dark", 0.05),
    ]):
        leaf(tr, a, t, w * 1.08, "dark" if i in (3, 4, 8, 10) else tone, bend, 0.55, (i * 7) % 23, 500 + i, -0.08 if a[0] > 1280 else 0)
    palmate(tr, (1150, 415), [(1060, 345), (1105, 325), (1045, 420), (1085, 495), (1215, 345), (1200, 500)], 42, "olive", 24, 55, -0.04)
    budsprig(tr, 1110, 222, 2.7, 21, 9, 30, 510)
    budsprig(tr, 1125, 250, 1.2, 18, 5, 30, 511)
    tube(tr, [(1270, 300), (1170, 250), (1110, 222), (1062, 215)], 5, 2.5, "red", 28, 9)

    r = random.Random(77)
    for i, (x, y) in enumerate([
        (1150, 40), (1235, 95), (1180, 150), (1275, 200), (1140, 260), (1230, 290), (1170, 340), (1270, 370), (1125, 420),
        (1220, 440), (1160, 500), (1265, 520), (1115, 560), (1210, 590), (1150, 650), (1275, 660), (1090, 690), (1215, 720),
    ]):
        for k in range(3):
            ang = r.uniform(-0.55, 0.75) + (math.pi if k else 0) + (k - 1) * 0.3
            ln = r.uniform(130, 215)
            cx, cy = x + r.uniform(-25, 45), y + r.uniform(-30, 30)
            a = (cx - math.cos(ang) * ln * 0.45, cy - math.sin(ang) * ln * 0.45)
            leaf(tr, a, (a[0] + math.cos(ang) * ln, a[1] + math.sin(ang) * ln), r.uniform(56, 96), ("black", "black", "dark", "olive")[r.randrange(4)],
                 r.uniform(-0.12, 0.12), 0.55, -40 + r.uniform(0, 34), 700 + i * 3 + k, r.uniform(-0.08, 0.06), broad=0.3)

    t = layer("t")
    for i, (a, b2, w, tone, bend) in enumerate([
        ((840, -130), (730, 122), 66, "yellow", 0.1), ((900, -110), (790, 40), 44, "yellow", -0.08),
        ((760, -100), (712, 150), 30, "yellow", 0.06), ((800, -70), (775, 120), 26, "yellow", -0.1),
    ]):
        leaf(t, a, b2, w, tone, bend, 0.45, i * 4, 600 + i, 0.1)
    palmate(t, (985, 6), [(832, 60), (893, 108), (935, 140), (975, 150), (1035, 118), (1075, 70), (880, -40)], 44, "dark", 14, 61, 0.07)
    leaf(t, (940, 150), (770, 80), 40, "dark", 0.1, 0.6, 2, 611)
    leaf(t, (1010, 40), (1100, 135), 40, "olive", -0.1, 0.6, 3, 612)
    leaf(t, (870, -20), (858, 118), 34, "olive", 0.08, 0.6, 8, 613)
    lupin(t, (1040, 190), (1015, 40), 46, -8, 62)
    budsprig(t, 850, -5, 0.4, 16, 8, 24, 620)


def pieces():
    """Plants inside the torn pieces, laid out on frame 220."""
    p = layer("p")
    tube(p, [(-40, 290), (30, 345), (100, 420), (170, 500), (215, 590), (300, 680), (390, 750)], 12, 10, "red", 6, 5)
    tube(p, [(205, 585), (290, 672), (390, 752)], 13, 9, "stem", 12, 6)
    for i, (x, y, a, n, sz) in enumerate([
        (45, 330, -1.4, 6, 34), (95, 385, -0.3, 6, 38), (20, 400, 2.6, 5, 40), (140, 455, -0.5, 7, 34), (90, 470, 2.0, 6, 36),
        (200, 560, 2.7, 6, 34), (25, 540, 0.3, 6, 36), (180, 640, 1.8, 5, 30), (100, 205, -2.0, 4, 26), (1100, 215, 0.6, 7, 24), (1135, 195, -1.0, 6, 22),
    ]):
        budsprig(p, x, y, a, sz, n, 16 + i * 2, 800 + i, "navy", "red")
    for i, (base, top, w) in enumerate([
        ((215, 500), (262, 355), 58), ((95, 130), (118, 15), 52), ((330, 740), (350, 545), 84), ((700, 790), (710, 570), 110),
        ((775, 780), (790, 610), 74), ((650, 760), (660, 640), 56), ((850, 770), (905, 630), 50), ((1010, 160), (1045, -20), 60),
        ((990, 640), (975, 530), 46), ((60, 760), (90, 620), 70),
    ]):
        lupin(p, base, top, w, 20 + i, 830 + i)
    for i, (a, t, w, tone) in enumerate([
        ((120, 790), (30, 660), 70, "yellow"), ((200, 790), (110, 600), 62, "yellow"), ((300, 790), (240, 640), 52, "olive"),
        ((420, 770), (295, 625), 56, "stem"), ((470, 780), (395, 560), 56, "yellow"), ((500, 790), (470, 600), 48, "yellow"),
        ((520, 800), (575, 650), 40, "olive"), ((640, 800), (600, 660), 40, "black"), ((830, 800), (900, 640), 60, "yellow"),
        ((1000, 700), (1215, 640), 56, "yellow"), ((1020, 640), (1270, 540), 70, "olive"), ((1040, 560), (1250, 505), 46, "black"),
        ((1010, 500), (1125, 425), 40, "yellow"), ((1130, 750), (1090, 545), 74, "yellow"), ((1230, 760), (1180, 560), 66, "olive"),
        ((1105, 360), (1180, 150), 62, "yellow"), ((1190, 340), (1140, 90), 50, "olive"), ((1290, 330), (1150, 230), 56, "black"),
        ((940, 190), (1040, -30), 40, "yellow"), ((620, -90), (655, 60), 34, "yellow"), ((1290, 470), (1130, 330), 60, "black"),
    ]):
        leaf(p, a, t, w, tone, (0.11, -0.1, 0.07)[i % 3], 0.3, (i * 5) % 17, 860 + i, 0.03)
    for i, (a, t, w, tone) in enumerate([
        ((1000, 505), (1275, 500), 40, "yellow"), ((1010, 585), (1280, 615), 46, "black"), ((990, 660), (1260, 575), 38, "stem"),
        ((1030, 455), (1240, 640), 44, "olive"), ((60, 700), (260, 690), 50, "yellow"), ((20, 640), (170, 720), 44, "olive"),
        ((180, 730), (420, 640), 42, "yellow"), ((560, 760), (720, 690), 40, "yellow"), ((900, 740), (780, 660), 42, "olive"),
        ((1200, 100), (1110, 320), 48, "yellow"),
    ]):
        leaf(p, a, t, w, tone, (-0.08, 0.1)[i % 2], 0.3, 18 + (i * 3) % 11, 900 + i)
    for i, (x, y, a, n) in enumerate([(60, 355, 0.8, 8), (130, 420, -1.4, 7), (70, 440, 2.4, 7), (1090, 190, 2.0, 6), (260, 650, -2.0, 6), (120, 690, -0.7, 6)]):
        budsprig(p, x, y, a, 30, n, 28 + i, 930 + i, "navy", "red")


def render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type != "CPU"
        sc.cycles.device = "GPU"
    except TypeError:
        pass
    sc.cycles.samples = 24
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.filter_width = 1.2
    sc.cycles.transparent_max_bounces = 4
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 2400, 1350
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    cam.ortho_scale = 1600
    cam.clip_end = 5000
    ob = bpy.data.objects.new("c", cam)
    ob.location = (640, -360, 1500)
    sc.collection.objects.link(ob)
    sc.camera = ob
    for c in sc.collection.children:
        if ONLY and c.name not in ONLY:
            continue
        for other in sc.collection.children:
            other.hide_render = other != c
        sc.render.filepath = str(OUT / f"{c.name}.png")
        bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
build()
pieces()
render()
