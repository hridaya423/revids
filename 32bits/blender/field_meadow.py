"""blender -b -P field_meadow.py -- field_flowers.json outdir [samples]
Renders grassA/grass/grassC (three wind phases of one meadow) and flower (foreground, lens blur) as PNG."""
import bpy, json, math, os, random, sys
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:]
data, out = json.load(open(args[0])), os.path.abspath(args[1])
SAMPLES = int(args[2]) if len(args) > 2 else 96
ONLY = args[3].split(",") if len(args) > 3 else ["grassA", "grass", "grassC", "flower"]
F, CX, VH, CAMH = 1400.0, 780.0, -170.0, 1.2
HZ = [(-200, 36), (0, 38), (240, 40), (500, 62), (700, 78), (900, 92), (1100, 112), (1300, 130), (1560, 140), (1800, 144)]

def horizon(u):
    for (a, p), (b, q) in zip(HZ, HZ[1:]):
        if u <= b: return p + (q - p) * max(0, u - a) / (b - a)
    return HZ[-1][1]

def lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4) for v in c) + (1,)

PALETTE = [(200, 84, 128), (178, 98, 134), (208, 172, 186), (206, 204, 210), (218, 118, 70), (178, 16, 92), (104, 138, 204), (128, 80, 158), (120, 18, 66)]
WEIGHTS = [0.22, 0.11, 0.16, 0.28, 0.09, 0.1, 0.025, 0.005, 0.01]
MEASURED = [[(176, 60, 118), (196, 112, 158)], [(160, 100, 150), (192, 146, 180)], [(188, 168, 196)], [(190, 190, 196)], [(186, 112, 76), (190, 140, 116)], [(150, 40, 100)], [(110, 140, 190)], [(128, 90, 160)], [(130, 26, 76)]]

def pick(rgb):
    return PALETTE[min(range(len(PALETTE)), key=lambda i: min(sum((a - b) ** 2 for a, b in zip(rgb, m)) for m in MEASURED[i]))]

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices: d.use = True
    s.cycles.device = "GPU"
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 8
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.72, 1.0, 1)
    bg.inputs["Strength"].default_value = 0.72
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 6.0; sun.color = (1.0, 0.93, 0.8); sun.angle = 0.05
    o = bpy.data.objects.new("sun", sun); s.collection.objects.link(o)
    o.rotation_euler = Vector((-0.66, 0.22, 0.6)).to_track_quat("Z", "Y").to_euler()
    return s

def material(name, haze=True, kind="petal", glow=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def math_(op, a, b=None):
        n = node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mix(a, b, fac, blend="MIX"):
        n = node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for sock, v in ((n.inputs["Factor"], fac), (n.inputs["A"], a), (n.inputs["B"], b)):
            if isinstance(v, (int, float, tuple)): sock.default_value = v
            else: L.new(v, sock)
        return n.outputs["Result"]
    uv = node("ShaderNodeSeparateXYZ"); L.new(node("ShaderNodeTexCoord").outputs["UV"], uv.inputs[0])
    info = node("ShaderNodeObjectInfo")
    if kind == "petal":
        u = uv.outputs["X"]
        deep = mix(info.outputs["Color"], info.outputs["Color"], 1.0, "MULTIPLY")
        base = mix(deep, info.outputs["Color"], math_("POWER", u, 0.8))
        base = mix(base, (1, 0.93, 0.97, 1), math_("MULTIPLY", math_("POWER", u, 3), 0.22))
        vein = math_("MULTIPLY", math_("ABSOLUTE", math_("SINE", math_("MULTIPLY", uv.outputs["Y"], 22))), 0.22)
        col = mix(base, deep, vein)
        trans, rough = 0.42, 0.6
    elif kind == "centre":
        col = mix((0.85, 0.42, 0.01, 1), (1.0, 0.75, 0.05, 1), info.outputs["Random"])
        trans, rough = 0.0, 0.7
    elif kind == "stem":
        col, trans, rough = lin((112, 156, 66)), 0.3, 0.6
    else:
        ramp = node("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = 0.0, lin((10, 34, 6))
        e[1].position, e[1].color = 1.0, lin((206, 232, 100))
        for at, c in ((0.3, (36, 92, 34)), (0.65, (100, 172, 60))):
            ramp.color_ramp.elements.new(at).color = lin(c)
        hsv = math_("ADD", math_("MULTIPLY", uv.outputs["X"], 0.95), math_("MULTIPLY", info.outputs["Random"], 0.22))
        L.new(math_("SUBTRACT", hsv, 0.08), ramp.inputs["Fac"])
        col = mix(ramp.outputs["Color"], info.outputs["Color"], 1.0, "MULTIPLY")
        trans, rough = 0.42, 0.38
    bsdf = node("ShaderNodeBsdfPrincipled")
    if isinstance(col, tuple): col = mix(col, col, 0.0)
    L.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    shader = bsdf.outputs[0]
    if trans:
        t = node("ShaderNodeBsdfTranslucent"); L.new(col, t.inputs["Color"])
        ms = node("ShaderNodeMixShader"); ms.inputs[0].default_value = trans
        L.new(shader, ms.inputs[1]); L.new(t.outputs[0], ms.inputs[2]); shader = ms.outputs[0]
        em = node("ShaderNodeEmission"); L.new(col, em.inputs["Color"])
        em.inputs["Strength"].default_value = glow if kind == "petal" else 0.035
        ad = node("ShaderNodeAddShader"); L.new(shader, ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); shader = ad.outputs[0]
    if haze:
        depth = node("ShaderNodeCameraData").outputs["View Z Depth"]
        fac = math_("MULTIPLY", math_("DIVIDE", math_("SUBTRACT", depth, 3.2), 4.6), 0.42)
        fac = math_("MINIMUM", math_("MAXIMUM", fac, 0.0), 0.45)
        em = node("ShaderNodeEmission"); em.inputs["Color"].default_value = lin((170, 208, 240))
        ms = node("ShaderNodeMixShader"); L.new(fac, ms.inputs[0]); L.new(shader, ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); shader = ms.outputs[0]
    L.new(shader, node("ShaderNodeOutputMaterial").inputs["Surface"])
    return m

def mesh(name, verts, faces, uvs, mats, slots):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    i = 0
    for f in faces:
        for v in f:
            layer.data[i].uv = uvs[v]; i += 1
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", slots)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    return me

def flower_mesh(seed, mats):
    r = random.Random(seed)
    V, Fc, UV, S = [], [], [], []
    def grid(nu, nv, fn, slot):
        base = len(V)
        for i in range(nu + 1):
            for j in range(nv + 1):
                p, uv = fn(i / nu, j / nv); V.append(p); UV.append(uv)
        for i in range(nu):
            for j in range(nv):
                a = base + i * (nv + 1) + j
                Fc.append((a, a + nv + 1, a + nv + 2, a + 1)); S.append(slot)
    cup = r.uniform(-0.15, 0.42)
    lost = r.randrange(8) if r.random() < 0.3 else -1
    for k in range(8):
        if k == lost: continue
        ang = k * math.pi / 4 + r.uniform(-0.14, 0.14)
        length, half, lift = r.uniform(0.82, 1.12), r.uniform(0.26, 0.34), (k % 2) * 0.03 + r.uniform(-0.09, 0.12)
        twist, droop = r.uniform(-0.45, 0.45), r.uniform(-0.3, 0.14)
        def petal(u, t, ang=ang, length=length, half=half, lift=lift, twist=twist, droop=droop):
            v = t * 2 - 1
            w = half * (0.14 + 0.86 * math.sin(math.pi * min(1, u * 0.68 + 0.03)) ** 1.3)
            tip = 1 - 0.24 * u ** 7 * (0.5 - 0.5 * math.cos(v * math.pi * 3)) - 0.1 * u ** 4 * v * v
            x = 0.1 + u * length * tip * 0.92
            y = v * w
            z = lift + cup * x * x + droop * x ** 3 + 0.04 * math.cos(v * math.pi * 3) * u + twist * y * u
            return (x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang), z), (u, t)
        grid(9, 9, petal, 0)
    def dome(u, t):
        a, rr = t * 2 * math.pi, u * 0.14
        bump = 0.025 * math.sin(a * 9 + u * 17) * u
        return (rr * math.cos(a), rr * math.sin(a), 0.1 * (1 - u * u) + 0.02 + bump), (u, t)
    grid(4, 14, dome, 1)
    def sepal(u, t):
        a, rr = t * 2 * math.pi, 0.03 + 0.14 * math.sin(math.pi * u * 0.8)
        return (rr * math.cos(a), rr * math.sin(a), -0.24 + 0.22 * u), (0.4, t)
    grid(3, 10, sepal, 2)
    return mesh(f"flower{seed}", V, Fc, UV, mats, S)

def clump_mesh(seed, mat, blades=15, length=(0.11, 0.23), width=0.0098, spread=0.028):
    r = random.Random(seed)
    V, Fc, UV, S = [], [], [], []
    for _ in range(blades):
        x0, y0 = r.gauss(0, spread), r.gauss(0, spread)
        L = r.uniform(*length)
        az = r.gauss(0.1, 0.55) if r.random() < 0.82 else r.uniform(0, 6.3)
        lean = r.uniform(0.18, 0.72)
        d = Vector((math.cos(az), math.sin(az), 0))
        side = Vector((-d.y, d.x, 0)) * 0.5 + Vector((0.8, -0.55, 0)) * 0.7
        side.normalize()
        shade = r.random()
        base = len(V)
        p = Vector((x0, y0, 0))
        n = 7
        for i in range(n + 1):
            u = i / n
            th = lean * (0.45 + 1.1 * u ** 1.6)
            if i: p = p + (d * math.sin(th) + Vector((0, 0, math.cos(th)))) * (L / n)
            w = width * (1 - u ** 2.4) * 0.5 * (0.7 + 0.6 * shade) + 0.0004
            for j, sgn in enumerate((-1, 0, 1)):
                q = p + side * (w * sgn)
                if not sgn: q = q + Vector((0, -0.25 * w, 0))
                V.append(tuple(q)); UV.append((min(1, u * 0.82 + shade * 0.22), j / 2))
        for i in range(n):
            a = base + i * 3
            Fc.append((a, a + 1, a + 4, a + 3)); Fc.append((a + 1, a + 2, a + 5, a + 4)); S += [0, 0]
    return mesh(f"clump{seed}", V, Fc, UV, [mat], S)

def stem_mesh(seed, mat):
    r = random.Random(seed)
    V, Fc, UV = [], [], []
    bx, by = r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12)
    for i in range(9):
        u = i / 8
        for j in range(5):
            a = j / 4 * 2 * math.pi
            k = 0.0036 - 0.0014 * u
            V.append((bx * u * (1 - u) * 2 + k * math.cos(a), by * u * (1 - u) * 2 + k * math.sin(a), u)); UV.append((0.4, j / 4))
    for i in range(8):
        for j in range(4):
            a = i * 5 + j
            Fc.append((a, a + 1, a + 6, a + 5))
    return mesh(f"stem{seed}", V, Fc, UV, [mat], [0] * len(Fc))

def add(me, loc, scale, rot, color=(255, 255, 255)):
    o = bpy.data.objects.new("i", me)
    o.location = loc; o.scale = (scale,) * 3
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot
    o.color = lin(color)
    bpy.context.scene.collection.objects.link(o)
    return o

def camera(s, w, h, f, cx, vh, camh, res, dof=None):
    c = bpy.data.cameras.new("c"); c.sensor_width = 36; c.sensor_fit = "HORIZONTAL"; c.lens = f / w * 36
    c.shift_x = (w / 2 - cx) / w
    c.shift_y = -(h / 2 - vh) / w
    o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o
    o.location = (0, 0, camh); o.rotation_euler = (math.pi / 2, 0, 0)
    s.render.resolution_x, s.render.resolution_y = res
    if dof:
        c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = c.lens / (dof[1] * 1000)

def pose(r):
    q = r.random()
    if q < 0.3: return r.uniform(0.62, 0.9)
    if q < 0.72: return r.uniform(0.28, 0.6)
    if q < 0.88: return r.uniform(0.06, 0.24)
    return -r.uniform(0.25, 0.75)

def orient(pos, camh, ratio, ang, r):
    t = (Vector((0, 0, camh)) - pos).normalized()
    right = Vector((1, 0, 0)); up = right.cross(-t).normalized()
    if up.z < 0: up = -up
    mx, my = -math.sin(ang), math.cos(ang)
    m = (right * mx - up * my).normalized()
    if m.z < 0: m = -m
    th = math.acos(max(-0.85, min(1, ratio)))
    n = (t * math.cos(th) + m * math.sin(th)).normalized()
    return n.to_track_quat("Z", "Y") @ Matrix.Rotation(r.uniform(0, 6.3), 3, "Z").to_quaternion()

def meadow(name, phase):
    s = reset()
    r = random.Random(11)
    mats = [material("petal"), material("centre", kind="centre"), material("stem", kind="stem")]
    flowers = [flower_mesh(i, mats) for i in range(14)]
    stems = [stem_mesh(i, mats[2]) for i in range(6)]
    grass = material("grass", kind="grass")
    clumps = [clump_mesh(100 + i, grass) for i in range(16)]
    camera(s, 1560, 430, F, CX, VH, CAMH, (2340, 645))
    ymax = lambda u: (CAMH - 0.17) * F / (horizon(u) + 12 - VH)
    sway = lambda x, y: math.sin(phase * 2.1 + x * 2.3 + y * 1.4)
    near, far = (CAMH - 0.05) * F / (500 - VH), 8.4
    count = 0
    while count < 21000:
        y = math.sqrt(r.uniform(near ** 2, far ** 2))
        u = r.uniform(-140, 1700)
        x = (u - CX) * y / F
        if y > ymax(u) + r.uniform(-0.1, 0.25) * (r.random() < 0.3): continue
        count += 1
        tall = math.sin(x * 7.3 + y * 3.1) * math.sin(x * 2.9 - y * 6.7)
        shade = 0.55 * math.sin(x * 4.1 - y * 2.3) * math.sin(x * 1.7 + y * 3.9) + 0.45 * tall
        rot = Matrix.Rotation(0.16 * sway(x, y) + 0.14 * tall, 3, "Y").to_quaternion() @ Matrix.Rotation(r.uniform(-0.4, 0.4), 3, "Z").to_quaternion()
        light = int(255 * max(0.64, min(1, 0.92 + 0.42 * shade)))
        add(clumps[r.randrange(len(clumps))], (x, y, -0.01), r.uniform(0.75, 1.1) * (1 + 0.28 * tall), rot, (light,) * 3)

    def bloom(u, v, d, col, z=None, ratio=None):
        z = r.uniform(0.21, 0.3) if z is None else z
        y = min((CAMH - z) * F / (v - VH), ymax(u) + 0.1)
        x = (u - CX) * y / F
        x += 0.013 * sway(x, y); zz = z + 0.005 * math.sin(phase * 2.1 + x * 7)
        pos = Vector((x, y, zz))
        rad = d * (0.73 - 0.13 * max(0, min(1, (v - horizon(u) - 40) / 200))) * y / F
        rot = orient(pos, CAMH, pose(r) if ratio is None else ratio, r.uniform(-0.9, 0.9) + 0.14 * sway(x * 3, y), r)
        jitter = tuple(max(0, min(255, c * r.uniform(0.9, 1.08))) for c in col)
        add(flowers[r.randrange(len(flowers))], pos, rad, rot, jitter)
        lean = Vector((r.uniform(-0.05, 0.02), r.uniform(-0.02, 0.02), 0))
        foot = Vector((x, y, -0.01)) + lean
        stem = add(stems[r.randrange(len(stems))], foot, 1.0, (pos - foot).to_track_quat("Z", "Y"))
        stem.scale = (min(1.3, rad / 0.04),) * 2 + ((pos - foot).length,)

    data_ = [(u, v, d, ar, ang, *((225, 225, 230) if r.random() < 0.13 else (R, G, B))) for u, v, d, ar, ang, R, G, B in data]
    size = lambda v: 20 + 28 * max(0, min(1, (v - 40) / 390))
    for u, v, d, ar, ang, R, G, B in data_:
        depth = v - horizon(u)
        if depth > 30 and r.random() < 0.24: continue
        bloom(u, max(v, horizon(u) + 6), min(d, 1.15 * size(v)) * r.uniform(0.85, 1.1), pick((R, G, B)))
    colour = lambda: r.choices(PALETTE, WEIGHTS)[0]

    def patches(n, u0, u1, v0, v1, members, spread, shrink=1.0):
        for _ in range(n):
            u = r.uniform(u0, u1); v = horizon(u) + r.uniform(v0, v1); col = colour()
            for _ in range(r.randint(*members)):
                a, b = u + r.gauss(0, spread), v + r.gauss(0, spread * 0.45)
                b = max(b, horizon(a) + 4)
                bloom(a, b, size(b) * shrink * r.uniform(0.7, 1.15), col if r.random() < 0.55 else colour())

    patches(42, -100, 1660, 6, 42, (2, 8), 20, 0.9)
    patches(30, -100, 1660, 45, 120, (2, 6), 20)
    patches(9, -120, 120, 60, 380, (3, 7), 30)
    patches(9, 1430, 1680, 30, 300, (3, 7), 30)
    patches(16, 500, 1450, 230, 345, (3, 7), 30)
    for u, v, col in ((250, 330, (164, 22, 90)), (400, 300, (206, 204, 210)), (640, 368, (164, 22, 90)), (800, 350, (178, 98, 134)), (930, 378, (164, 22, 90)), (470, 385, (218, 214, 218))):
        for _ in range(r.randint(3, 6)):
            bloom(u + r.gauss(0, 34), v + r.gauss(0, 15), r.uniform(30, 42), col)
    for _ in range(75):
        u = r.uniform(-100, 1660)
        bloom(u, horizon(u) - r.uniform(-4, 14), r.uniform(13, 21), colour(), z=r.uniform(0.3, 0.37), ratio=r.uniform(0.1, 0.6))
    gm = bpy.data.materials.new("soil"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin((44, 92, 18))
    pts = [(u, ymax(u) - 0.12) for u in range(-200, 1801, 100)]
    V = [((u - CX) * y / F, y, -0.012) for u, y in pts] + [((u - CX) * 2.0 / F, 2.0, -0.012) for u, _ in pts]
    n = len(pts)
    me = bpy.data.meshes.new("soil"); me.from_pydata(V, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); me.materials.append(gm)
    s.collection.objects.link(bpy.data.objects.new("soil", me))
    s.render.filepath = f"{out}/{name}.png"
    bpy.ops.render.render(write_still=True)

def foreground():
    s = reset()
    r = random.Random(5)
    mats = [material("petal", False, glow=0.62), material("petal", False, glow=0.4), material("stem", False, "stem")]
    flowers = [flower_mesh(i, mats) for i in (1, 3, 4, 6, 8, 9, 11, 13)]
    stem = stem_mesh(2, mats[2])
    grass = material("grass", False, "grass")
    clumps = [clump_mesh(200 + i, grass, 20, (0.05, 0.12), 0.0085, 0.014) for i in range(8)]
    camera(s, 600, 380, F, 300, 190, 0.0, (900, 570), dof=(4.0, 0.025))
    at = lambda u, v, depth: Vector(((u - 300) * depth / F, depth, -(v - 190) * depth / F))
    def place(u, v, rad, col, depth, normal, spin, mesh_index=None):
        pos = at(u, v, depth)
        q = Vector(normal).normalized().to_track_quat("Z", "Y") @ Matrix.Rotation(spin, 3, "Z").to_quaternion()
        add(flowers[r.randrange(8) if mesh_index is None else mesh_index], pos, rad * depth / F, q, col)
        foot = at(u - 30, v + 210, depth + 0.02)
        o = add(stem, foot, 1.0, (pos - foot).to_track_quat("Z", "Y"))
        o.scale = (0.5, 0.5, (pos - foot).length)
    place(368, 232, 142, (198, 64, 144), 0.9, (-0.14, -0.62, 0.77), 0.2, 6)
    place(352, 248, 102, (170, 44, 126), 0.94, (0.45, -0.55, 0.7), 0.9, 5)
    place(505, 262, 64, (150, 12, 80), 1.0, (0.35, -0.2, 0.9), 0.4)
    place(184, 222, 92, (206, 170, 204), 0.97, (-0.45, -0.6, 0.65), 0.1)
    place(96, 262, 62, (222, 214, 228), 1.05, (0.2, -0.45, 0.87), 1.1)
    place(266, 286, 62, (226, 220, 234), 0.95, (-0.1, -0.7, 0.7), 0.5)
    place(8, 80, 82, (164, 30, 98), 0.86, (0.55, -0.45, 0.7), 0.7)
    place(40, 160, 34, (206, 164, 190), 1.3, (0.1, -0.5, 0.85), 0.2)
    place(232, 345, 46, (190, 84, 142), 1.1, (-0.3, -0.5, 0.8), 0.3)
    place(404, 348, 36, (204, 150, 180), 1.2, (0.2, -0.4, 0.9), 1.3)
    place(70, 318, 40, (198, 112, 90), 1.15, (-0.2, -0.6, 0.75), 0.1)
    place(150, 312, 34, (176, 120, 170), 1.2, (0.4, -0.5, 0.75), 0.6)
    for _ in range(230):
        u = r.uniform(-50, 330); depth = r.uniform(0.86, 1.3)
        v = r.uniform(352 + max(0, u - 100) * 0.3, 480) if r.random() < 0.85 else r.uniform(290, 370) - max(0, u - 100) * -0.3
        light = int(r.uniform(70, 235))
        add(clumps[r.randrange(8)], at(u, v, depth), 1.0, Matrix.Rotation(r.uniform(-0.3, 0.45), 3, "Y").to_quaternion(), (light,) * 3)
    s.render.filepath = f"{out}/flower.png"
    bpy.ops.render.render(write_still=True)

for name, phase in (("grassA", 0), ("grass", 1), ("grassC", 2)):
    if name in ONLY: meadow(name, phase)
if "flower" in ONLY: foreground()
