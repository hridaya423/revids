"""The summer room, built from measurements of the source frames.
usage: blender -b -P room.py -- <pass> <texdir> <out.png> [samples] [scale]
passes: a (frame 172 camera), c (frame 178), b0 (frame 186, no lily), flower (lily and pot alone, 186), bare (pot, leaves and bud alone), bloom (open flower head alone), closed (closed bloom alone, 178)."""
import bpy, json, math, random, sys, pathlib
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
ARGS = sys.argv[sys.argv.index("--") + 1:]
PASS, TEX, OUT = ARGS[0], pathlib.Path(ARGS[1]).resolve(), ARGS[2]
SAMPLES = int(ARGS[3]) if len(ARGS) > 3 else 256
SCALE = float(ARGS[4]) if len(ARGS) > 4 else 1.5
CAMS = json.loads((HERE / "room_cams.json").read_text())
F, WALL, DESK = CAMS["f"], CAMS["wall"], CAMS["desk"]
STATE = {"a": "a", "c": "c", "b0": "b", "b": "b", "flower": "b", "bare": "b", "bloom": "b", "closed": "c"}[PASS]
FRAME = {"a": "172", "c": "178", "b": "186"}
BOX = {"a": (-100, -20, 1700, 940), "c": (0, 0, 1500, 880), "b0": (-60, -20, 1620, 920), "b": (-60, -20, 1620, 920), "flower": (500, 150, 530, 610), "bare": (500, 150, 530, 610), "bloom": (500, 150, 530, 610), "closed": (0, 0, 1500, 880)}[PASS]
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def lin(c):
    return tuple((v / 255 / 12.92) if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4 for v in c[:3]) + (1.0,)

def W(u, v, y, s="a"):
    """World point seen at source pixel (u, v) of the given camera, at depth y."""
    cam = CAMS["cams"][FRAME[s]]
    (cx, cy, cz), (px, py) = cam["pos"], cam["pp"]
    return Vector((cx + (u - px) * (y - cy) / F, y, cz - (v - py) * (y - cy) / F))

def on_desk(u, v, z=0.0, s="a"):
    cam = CAMS["cams"][FRAME[s]]
    y = cam["pos"][1] + (cam["pos"][2] - (DESK + z)) * F / (v - cam["pp"][1])
    return W(u, v, y, s)

def px(n, y, s="a"):
    """World length of n source pixels at depth y."""
    return n * (y - CAMS["cams"][FRAME[s]]["pos"][1]) / F

MATS = {}
def mat(color, rough=0.6, emit=0.0, tex=None, trans=0.0, alpha=1.0, metal=0.0, spec=0.3, key=None):
    k = key or (color, rough, emit, tex, trans, alpha, metal, spec)
    if k in MATS:
        return MATS[k]
    m = bpy.data.materials.new(str(len(MATS))); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = lin(color)
    b.inputs["Emission Strength"].default_value = emit
    color_out = None
    if tex:
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(TEX / tex), check_existing=True)
        t.extension = "EXTEND"
        L(t.outputs["Color"], b.inputs["Base Color"]); L(t.outputs["Color"], b.inputs["Emission Color"])
        color_out = t.outputs["Color"]
    if trans:
        tr = N("ShaderNodeBsdfTranslucent")
        if color_out: L(color_out, tr.inputs["Color"])
        else: tr.inputs["Color"].default_value = lin(color)
        mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = trans
        L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
        L(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    MATS[k] = m
    return m

GROUP = []
def link(o):
    scene.collection.objects.link(o)
    GROUP.append(o)
    return o

def shaded(m):
    """Multiply a desk-level material by the painted window shadows, mapped in world x/y."""
    if m.get("shaded"):
        return m
    m["shaded"] = True
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    geo = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); mp.vector_type = "POINT"
    mp.inputs["Location"].default_value = (0.5, -1.0 / 1.8, 0)
    mp.inputs["Scale"].default_value = (1 / 2.4, 1 / 1.8, 1)
    L(geo.outputs["Position"], mp.inputs["Vector"])
    t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(TEX / "deskshade.png"), check_existing=True); t.extension = "EXTEND"
    L(mp.outputs["Vector"], t.inputs["Vector"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    if src: L(src, mx.inputs["A"])
    else: mx.inputs["A"].default_value = b.inputs["Base Color"].default_value
    L(t.outputs["Color"], mx.inputs["B"])
    L(mx.outputs["Result"], b.inputs["Base Color"])
    return m

def mesh(verts, faces, m, smooth=False, uvs=None):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs:
        layer = me.uv_layers.new()
        i = 0
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    return link(bpy.data.objects.new("o", me))

def bevel(o, w, seg=3):
    md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = seg; md.limit_method = "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = True
    o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o

def box(c, size, m, bev=0.004, rot=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(v, f, m)
    o.location = c; o.rotation_euler = rot
    return bevel(o, bev) if bev else o

def span(u0, u1, v0, v1, y0, y1, m, s="a", bev=0.004):
    """Box whose front face covers the image rectangle at depth y0 and reaches back to y1."""
    a, b = W(u0, v1, y0, s), W(u1, v0, y0, s)
    return box(((a.x + b.x) / 2, (y0 + y1) / 2, (a.z + b.z) / 2), (b.x - a.x, y1 - y0, b.z - a.z), m, bev)

def lathe(profile, center, m, seg=48, smooth=True, uv=False, tilt=(0, 0, 0)):
    verts, faces, uvs = [], [], []
    n = len(profile)
    zs = [p[1] for p in profile]; z0, z1 = min(zs), max(zs)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg - math.pi / 2 - math.pi
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((i / seg, (z - z0) / (z1 - z0 or 1)))
    for i in range(seg):
        for j in range(n - 1):
            k = i * n + j
            faces.append((k, k + n, k + n + 1, k + 1))
    o = mesh(verts, faces, m, smooth, uvs if uv else None)
    o.location = center; o.rotation_euler = tilt
    return o

def bez(p, t):
    a, b, c, d = p
    u = 1 - t
    return a * u ** 3 + b * 3 * u * u * t + c * 3 * u * t * t + d * t ** 3

def tube(pts, r, m, smooth_path=True, taper=None, res=6):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER" if smooth_path else "POLY")
    if smooth_path:
        sp.bezier_points.add(len(pts) - 1)
        for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
            bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
            if taper: bp.radius = taper[i]
    else:
        sp.points.add(len(pts) - 1)
        for bp, p in zip(sp.points, pts):
            bp.co = (*p, 1)
    cu.materials.append(m)
    return link(bpy.data.objects.new("t", cu))

def ball(c, r, m, scale=(1, 1, 1), rot=(0, 0, 0), sub=3):
    import bmesh
    me = bpy.data.meshes.new("s"); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = link(bpy.data.objects.new("s", me)); o.location = c; o.scale = scale; o.rotation_euler = rot
    return o

def blade(ctrl, width, m, cup=0.25, rib=0.0, ruffle=0.0, profile=None, nu=14, nv=36, face=None):
    """Curved leaf or petal along a cubic bezier, facing the camera."""
    cam = Vector(CAMS["cams"][FRAME[STATE]]["pos"])
    profile = profile or (lambda t: max(0.0, math.sin(math.pi * min(1, t ** 0.75))) ** 0.8 * (1 - 0.15 * t) + 0.12 * (1 - t))
    verts, faces, uvs = [], [], []
    prev_side = None
    for j in range(nv + 1):
        t = j / nv
        p = bez(ctrl, t)
        tan = (bez(ctrl, min(1, t + 0.01)) - bez(ctrl, max(0, t - 0.01))).normalized()
        view = face if face else (cam - p).normalized()
        side = tan.cross(view)
        if side.length < 0.25 and prev_side is not None:
            side = prev_side
        side.normalize()
        if prev_side is not None and side.dot(prev_side) < 0:
            side.negate()
        prev_side = side
        normal = side.cross(tan).normalized()
        if normal.dot(view) < 0:
            normal.negate()
        w = width * profile(t)
        for i in range(nu + 1):
            s = i / nu * 2 - 1
            h = cup * w * abs(s) ** 1.7 - rib * width * math.exp(-(s / 0.09) ** 2) * (1 - t)
            h += ruffle * width * (math.sin(t * 19 + s * 3) + 0.5 * math.sin(t * 37 + s * 5 + width * 900)) * abs(s) ** 3
            h += 0.035 * width * math.cos(s * math.pi * 5) * math.sin(math.pi * t)
            verts.append(p + side * (s * w) + normal * h)
            uvs.append((i / nu, t))
    for j in range(nv):
        for i in range(nu):
            k = j * (nu + 1) + i
            faces.append((k, k + 1, k + nu + 2, k + nu + 1))
    o = mesh(verts, faces, m, True, uvs)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.0009; md.offset = 0
    return o

def sheet(corners, m, lift=0.0, curl=0.0, n=16, thick=0.0006):
    """Paper on four world corners (top-left, top-right, bottom-right, bottom-left)."""
    a, b, c, d = (Vector(p) for p in corners)
    normal = (b - a).cross(d - a).normalized()
    if normal.dot(Vector((0, -0.4, 1))) < 0:
        normal.negate()
    verts, faces, uvs = [], [], []
    for j in range(n + 1):
        t = j / n
        for i in range(n + 1):
            s = i / n
            p = (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t
            p = p + normal * (lift + curl * ((2 * s - 1) ** 2 * 0.7 + (2 * t - 1) ** 2 * 0.3))
            verts.append(p); uvs.append((s, 1 - t))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            faces.append((k, k + 1, k + n + 2, k + n + 1))
    o = mesh(verts, faces, m, True, uvs)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = thick; md.offset = 0
    return o

def disc(c, r, depth, m, axis="y", seg=64, bev=0.003):
    o = lathe([(0, -depth / 2), (r, -depth / 2), (r, depth / 2), (0, depth / 2)], c, m, seg, False)
    if axis == "y":
        o.rotation_euler = (math.pi / 2, 0, 0)
    return bevel(o, bev) if bev else o

CUTS = ("flower", "bare", "bloom", "closed")
SHELF = (243, 238, 232)
METAL = (196, 190, 188)

def wall():
    base, dark, hi = (232, 134, 90), (208, 112, 74), (236, 142, 96)
    left, right, top, sill = W(487, 0, WALL).x, W(965, 0, WALL).x, W(0, -40, WALL).z, W(0, 418, WALL).z
    def panel(x0, x1, z0, z1):
        x = x0
        i = 0
        while x < x1 - 0.001:
            w = min(0.115, x1 - x)
            box((x + w / 2, WALL + 0.03, (z0 + z1) / 2), (w - 0.004, 0.05, z1 - z0), mat((base, hi, base, (226, 128, 86))[i % 4], 0.75), 0.006)
            x += w; i += 1
        box(((x0 + x1) / 2, WALL + 0.055, (z0 + z1) / 2), (x1 - x0, 0.01, z1 - z0), mat(dark, 0.8), 0)
    panel(-3.0, left, -2.4, 1.6)
    panel(right, 3.2, -2.4, 1.6)
    panel(left, right, -2.4, sill)
    panel(left, right, top, 1.6)
    span(-260, 10, -200, 560, WALL - 0.1, WALL, mat((236, 220, 200), 0.85), bev=0.01)

def window():
    y = WALL - 0.035
    trim = mat((246, 241, 232), 0.5, 0.06)
    span(487, 530, -80, 398, y, WALL + 0.06, trim, bev=0.01)
    span(950, 992, -80, 398, y, WALL + 0.06, trim, bev=0.01)
    span(487, 992, -80, -45, y, WALL + 0.06, trim, bev=0.01)
    span(476, 1010, 396, 416, WALL - 0.13, WALL + 0.06, trim, bev=0.008)
    span(492, 1000, 416, 433, WALL - 0.05, WALL, trim, bev=0.006)
    span(530, 537, -60, 396, WALL + 0.02, WALL + 0.05, trim)
    sash = mat((238, 236, 228), 0.5, 0.08)
    span(540, 549, -60, 392, WALL + 0.07, WALL + 0.09, sash)
    span(562, 570, 172, 392, WALL - 0.02, WALL + 0.0, sash)
    for v in (168, 378):
        span(537, 572, v, v + 8, WALL - 0.02, WALL + 0.0, sash)

def outdoors():
    y = 7.0
    m = mat((255, 255, 255), 1, tex="sky.png", key="sky")
    nt = m.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(nt.nodes["Image Texture"].outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.24
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    a, b, c, d = W(360, -200, y), W(1120, -200, y), W(1120, 470, y), W(360, 470, y)
    mesh([a, b, c, d], [(0, 1, 2, 3)], m, uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])
    def glow(color, strength, key):
        m = bpy.data.materials.new(key); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
        e = N("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); e.inputs["Strength"].default_value = strength
        o = N("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
        return m
    hills = [glow((200, 240, 188), 1.24, "h0"), glow((146, 210, 132), 1.14, "h1"), glow((234, 252, 226), 1.28, "h2")]
    for u, v, ru, rv, k, dy in [(600, 290, 150, 140, 0, 0.3), (725, 265, 120, 110, 2, 0.5), (850, 280, 170, 125, 0, 0.2), (660, 405, 200, 95, 1, -0.1), (900, 400, 180, 110, 1, -0.2), (980, 250, 100, 140, 2, 0.4)]:
        d = y - 0.6 + dy
        p = W(u, v, d)
        ball(p, 1.0, hills[k], (px(ru, d), 0.15, px(rv, d)), sub=4)
    greens = [glow(c, s, "f%d" % i) for i, (c, s) in enumerate([((104, 160, 74), 1.0), ((140, 192, 84), 1.05), ((184, 220, 96), 1.12), ((214, 242, 126), 1.22), ((80, 132, 64), 0.95)])]
    def foliage(u, v, ru, rv, d, n, cols, size):
        for _ in range(n):
            a, r = random.uniform(0, 6.283), math.sqrt(random.random())
            p = W(u + math.cos(a) * r * ru, v + math.sin(a) * r * rv, d + random.uniform(-0.2, 0.2))
            s = px(size, d) * random.uniform(0.6, 1.3)
            ang = random.uniform(-0.9, 0.9)
            dirv = Vector((math.cos(ang), random.uniform(-0.3, 0.3), math.sin(ang))) * s
            side = Vector((-dirv.z, 0, dirv.x)) * 0.45
            mesh([p - dirv, p + side, p + dirv, p - side], [(0, 1, 2, 3)], greens[random.choice(cols)])
    foliage(556, 30, 52, 80, 4.6, 80, (1, 2, 0), 17)
    foliage(548, 140, 36, 50, 4.5, 40, (0, 1, 2), 14)
    foliage(650, 14, 72, 48, 4.8, 65, (2, 3, 1), 16)
    foliage(722, 30, 40, 40, 4.9, 30, (1, 2), 13)
    foliage(815, 72, 52, 40, 5.0, 60, (3, 2), 17)
    foliage(860, 30, 45, 52, 5.1, 40, (3, 2), 15)
    foliage(585, 330, 55, 60, 5.6, 90, (0, 1), 13)
    foliage(735, -2, 55, 28, 4.7, 45, (0, 1, 4), 15)
    foliage(668, 62, 30, 34, 4.7, 24, (0, 1), 12)
    foliage(790, 22, 45, 30, 4.7, 34, (1, 2), 14)
    foliage(890, 18, 40, 50, 4.8, 36, (2, 3), 15)
    foliage(838, 112, 34, 26, 4.9, 22, (2, 3), 12)
    for u, v, ru, rv, cols in [(640, 345, 48, 22, (1, 0)), (700, 368, 60, 18, (0, 4)), (775, 322, 30, 26, (1, 2)), (820, 352, 48, 24, (0, 1)), (890, 330, 40, 36, (1, 0)), (935, 372, 50, 30, (4, 0)), (605, 385, 60, 22, (0, 4)), (745, 385, 90, 16, (1, 2)), (868, 262, 30, 40, (2, 3)), (668, 292, 20, 14, (2, 3))]:
        foliage(u, v, ru, rv, 6.0, int(ru * rv / 14), cols, 8)
    streak = glow((240, 252, 204), 1.25, "streak")
    for u0, v0, u1, v1, w in [(800, 190, 660, 330, 12), (850, 200, 730, 370, 19), (905, 230, 820, 390, 10), (760, 210, 660, 290, 7), (745, 250, 690, 390, 8)]:
        a, b = W(u0, v0, 6.25), W(u1, v1, 6.25)
        side = Vector((px(w, 6.25), 0, 0))
        mesh([a, a + side * 0.3, b + side, b - side], [(0, 1, 2, 3)], streak)

def curtain():
    def cloth(u0, u1, y, m, folds, amp, flare):
        nu, nv = 90, 40
        verts, faces = [], []
        for j in range(nv + 1):
            t = j / nv
            v = -90 + t * 525
            for i in range(nu + 1):
                s = i / nu
                u = u0 + (u1 - u0) * s - flare * t * (1 - s) ** 2 + 6 * math.sin(t * 5 + s * 4)
                p = W(u, v, y + amp * math.sin(s * folds * 6.283 + 0.6 * math.sin(t * 3)) * (0.5 + 0.6 * t))
                verts.append(p)
        for j in range(nv):
            for i in range(nu):
                k = j * (nu + 1) + i
                faces.append((k, k + 1, k + nu + 2, k + nu + 1))
        mesh(verts, faces, m, True)
    def sheer(color, emit, alpha, key):
        m = bpy.data.materials.new(key); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        e = N("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); e.inputs["Strength"].default_value = emit
        d = N("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = lin(color)
        add = N("ShaderNodeAddShader"); L(e.outputs[0], add.inputs[0]); L(d.outputs[0], add.inputs[1])
        tr = N("ShaderNodeBsdfTransparent")
        mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
        L(tr.outputs[0], mx.inputs[1]); L(add.outputs[0], mx.inputs[2])
        o = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], o.inputs[0])
        return m
    cloth(884, 1046, WALL - 0.16, sheer((246, 224, 226), 0.34, 0.76, "c1"), 5, 0.035, 42)
    cloth(858, 912, WALL - 0.1, sheer((255, 242, 242), 0.45, 0.35, "c2"), 2, 0.02, 24)

def books(u, v_base, y, items, depth=0.15):
    """Upright books standing on a shelf: (width px, height px, colour, lean degrees)."""
    for w, h, col, lean in items:
        a = W(u, v_base, y)
        bw, bh = px(w, y), px(h, y)
        c = a + Vector((bw / 2, depth / 2 + 0.01, bh / 2))
        rot = (0, math.radians(lean), 0)
        box(c, (bw * 0.93, depth, bh), mat(col, 0.55), 0.004, rot)
        for k, t in ((0.62, 0.34), (0.25, 0.06)):
            box(c + Vector((0, -depth / 2 - 0.001, bh * (k - 0.5))), (bw * 0.3, 0.002, bh * t), mat((246, 232, 216), 0.6), 0, rot)
        u += w

def leaf_shape(p, direction, size, m, normal=Vector((0, -1, 0.3))):
    d = direction.normalized() * size
    side = d.cross(normal).normalized() * size * 0.45
    n = normal.normalized() * size * 0.16
    pts = [p, p + d * 0.3 + side + n, p + d * 0.72 + side * 0.72 + n, p + d * 1.15, p + d * 0.72 - side * 0.72 + n, p + d * 0.3 - side + n, p + d * 0.35, p + d * 0.75]
    mesh(pts, [(0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (7, 3, 4), (6, 7, 4, 5), (0, 6, 5)], m, False)

def vine(u, v, y):
    greens = [mat(c, 0.55, 0.05) for c in ((76, 152, 58), (112, 180, 66), (60, 124, 50), (142, 196, 78))]
    def clump(cu, cv, ru, rv, n, s):
        for _ in range(n):
            a, r = random.uniform(0, 6.283), math.sqrt(random.random())
            p = W(cu + math.cos(a) * r * ru, cv + math.sin(a) * r * rv, y - 0.03 + random.uniform(-0.07, 0.05))
            d = Vector((math.cos(a) * 0.8 + random.uniform(-0.4, 0.4), random.uniform(-0.5, 0.2), math.sin(-a) * 0.6 - 0.35))
            leaf_shape(p, d, px(s, y) * random.uniform(0.7, 1.25), random.choice(greens))
    lathe([(0, 0), (px(17, y), 0), (px(23, y), px(34, y)), (px(20, y), px(34, y))], W(u, v, y), mat((235, 228, 218), 0.5))
    clump(u - 2, v - 45, 40, 24, 75, 17)
    clump(u + 25, v - 30, 28, 20, 30, 15)
    for path in ([(u - 10, v - 30), (u - 30, v + 5), (u - 34, v + 50), (u - 40, v + 95)], [(u - 18, v - 25), (u - 25, v + 30), (u - 14, v + 70)]):
        pts = [W(a, b, y - 0.09) for a, b in path]
        tube(pts, 0.004, greens[2])
        for i in range(len(pts) - 1):
            for k in range(4):
                p = pts[i].lerp(pts[i + 1], k / 4)
                d = Vector((random.choice((-1, 1)) * random.uniform(0.5, 1), -0.3, random.uniform(-0.8, 0.1)))
                leaf_shape(p, d, px(random.uniform(13, 19), y), random.choice(greens))

def shelf(u0, u1, v_top, y, brackets, thick=14):
    span(u0, u1, v_top, v_top + thick, y, WALL, mat(SHELF, 0.45, 0.04), bev=0.008)
    for u in brackets:
        span(u - 4, u + 4, v_top + thick, v_top + thick + 56, WALL - 0.035, WALL - 0.02, mat(METAL, 0.35, metal=0.4))
        tube([W(u, v_top + thick + 46, WALL - 0.035), W(u, v_top + thick, y + 0.05)], 0.008, mat(METAL, 0.35, metal=0.4), False)

def shelves():
    y = WALL - 0.22
    shelf(-90, 208, 104, y, (66, 168))
    shelf(-90, 215, 267, y, (75, 173))
    shelf(201, 452, 34, y, (277, 408), 15)
    O, Ye, Pi, Wh, Gr, Bl = (226, 92, 48), (240, 186, 46), (222, 44, 122), (238, 232, 220), (58, 148, 96), (96, 92, 200)
    books(10, 105, y, [(24, 82, O, 0), (13, 80, Bl, 0), (10, 76, Ye, 0), (30, 84, Ye, 9)])
    books(-82, 105, y, [(22, 70, Wh, 0), (26, 78, Gr, 0), (20, 66, Pi, 0)])
    books(42, 267, y, [(23, 92, Ye, 0), (17, 86, Pi, 0), (22, 90, O, 0), (18, 84, Wh, 0), (15, 86, Gr, 0), (17, 80, O, 0), (34, 92, (204, 76, 44), 0)])
    books(226, 34, y, [(20, 70, O, 0), (12, 66, Wh, 0), (22, 76, Ye, 0), (11, 66, Gr, 0), (25, 72, Pi, 0)])
    lathe([(0, 0), (px(12, y), 0), (px(17, y), px(24, y)), (px(14, y), px(24, y))], W(412, 34, y + 0.08), mat((214, 110, 62), 0.6))
    vine(160, 103, y)
    ry = WALL - 0.2
    shelf(1062, 1330, 346, ry, (1100, 1262), 16)
    books(1078, 346, ry, [(34, 84, (222, 84, 46), 0), (14, 78, Ye, 0), (24, 86, Wh, 0), (11, 80, Gr, 0), (20, 82, Pi, 0)])
    lathe([(0, 0), (px(19, ry), 0), (px(27, ry), px(40, ry)), (px(23, ry), px(40, ry))], W(1232, 345, ry + 0.07), mat((240, 236, 230), 0.4))
    g = [mat((66, 132, 62), 0.6), mat((98, 160, 72), 0.6)]
    for _ in range(80):
        a, el = random.uniform(0, 6.283), random.uniform(0.1, 1.4)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        leaf_shape(W(1232, 302, ry + 0.07) + d * px(13, ry), d, px(16, ry), random.choice(g))

def clock():
    y = WALL - 0.05
    c = W(1120, 179, y)
    r = px(63, y)
    disc(c, r, 0.05, mat((248, 244, 240), 0.35, 0.2), bev=0.012)
    tube([c + Vector((math.cos(a / 48 * 6.283) * r * 0.95, -0.028, math.sin(a / 48 * 6.283) * r * 0.95)) for a in range(49)], r * 0.07, mat((226, 222, 218), 0.3))
    dark = mat((74, 62, 62), 0.6)
    for i in range(12):
        a = i / 12 * 6.283
        big = i % 3 == 0
        d = Vector((math.sin(a), 0, math.cos(a)))
        box(c + d * r * (0.74 if big else 0.77) + Vector((0, -0.028, 0)), (r * (0.055 if big else 0.035), 0.002, r * (0.17 if big else 0.1)), dark, 0, (0, a, 0))
    if STATE == "b":
        for a, ln, w in ((-0.4, 0.46, 0.06), (1.0, 0.68, 0.04), (3.3, 0.7, 0.012)):
            d = Vector((math.sin(a), 0, math.cos(a)))
            box(c + d * r * ln / 2 + Vector((0, -0.034, 0)), (r * w, 0.002, r * ln), dark, 0, (0, a, 0))
        disc(c + Vector((0, -0.038, 0)), r * 0.07, 0.008, mat((190, 70, 60), 0.4), bev=0)

def quad_on_wall(u0, u1, v0, v1, y, m, rot=0.0):
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    ca, sa = math.cos(rot), math.sin(rot)
    pts = [W(cu + (a - cu) * ca - (b - cv) * sa, cv + (a - cu) * sa + (b - cv) * ca, y) for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    return mesh(pts, [(0, 1, 2, 3)], m, uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])

def pinboard():
    y = WALL - 0.035
    span(240, 468, 92, 278, y, WALL, mat((226, 164, 106), 0.9), bev=0.002)
    fr = mat((243, 238, 228), 0.45, 0.05)
    for a in ((236, 472, 88, 99), (236, 472, 271, 282), (236, 247, 88, 282), (461, 472, 88, 282)):
        span(*a, y - 0.018, WALL, fr, bev=0.005)
    for _ in range(260):
        ball(W(random.uniform(250, 458), random.uniform(102, 268), y), 0.004, mat(random.choice([(206, 140, 88), (240, 186, 130)]), 0.9), (1, 0.2, 1), sub=1)
    quad_on_wall(261, 327, 112, 190, y - 0.006, mat((246, 192, 44), 0.7, 0.05), -0.04)
    disc(W(338, 116, y - 0.008), px(20, y), 0.004, mat((246, 186, 50), 0.7), bev=0)
    quad_on_wall(344, 393, 111, 174, y - 0.01, mat((255, 255, 255), 0.6, 0.05, tex="photo_a.png"), 0.07)
    quad_on_wall(401, 450, 119, 181, y - 0.01, mat((255, 255, 255), 0.6, 0.05, tex="photo_b.png"), 0.09)
    quad_on_wall(262, 309, 213, 256, y - 0.01, mat((228, 70, 150), 0.7, 0.05), -0.07)
    quad_on_wall(314, 362, 196, 257, y - 0.008, mat((255, 255, 255), 0.7, tex="notes.png"), 0.06)
    quad_on_wall(392, 428, 243, 260, y - 0.009, mat((150, 214, 70), 0.7, 0.05), -0.2)
    for u, v, c in ((292, 119, (214, 52, 60)), (368, 114, (60, 150, 120)), (426, 123, (214, 52, 60)), (285, 215, (240, 200, 60))):
        ball(W(u, v, y - 0.022), px(5, y), mat(c, 0.3))

def poster():
    y = WALL - 0.012
    quad_on_wall(1206, 1298, -12, 218, y, mat((255, 255, 255), 0.7, tex="poster.png"), 0.01)

def lamp():
    y = 2.72
    pole = mat((188, 180, 176), 0.3, metal=0.5)
    j = W(238, 275, y)
    tube([W(268, 372, y + 0.02), j], px(5, y), pole, False)
    tube([j, W(372, 180, y - 0.02)], px(5, y), pole, False)
    tube([W(268, 372, y + 0.02), W(280, 470, 2.5)], px(4, y), pole, False)
    ball(j, px(10, y), mat((214, 208, 202), 0.35, metal=0.2))
    apex, mouth = W(358, 170, y - 0.02), W(398, 236, y - 0.075)
    d = (mouth - apex)
    ln = d.length
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    lathe([(0, 0), (px(14, y), 0.005), (px(19, y), ln * 0.18), (px(47, y), ln)], apex, mat((236, 232, 230), 0.45, 0.16), tilt=q)
    lathe([(0, ln * 0.55), (px(29, y), ln * 0.6), (px(46, y), ln * 0.995)], apex, mat((252, 242, 214), 0.6, 0.3), tilt=q)
    ball(apex, px(13, y), mat((232, 228, 224), 0.45, 0.14), (1, 1, 0.8))

def laptop():
    y = 2.30
    alu = mat((192, 190, 204), 0.32, metal=0.55)
    corners = [W(259, 355, y + 0.05), W(477, 348, y + 0.05), W(479, 481, y), W(261, 490, y)]
    n = (corners[1] - corners[0]).cross(corners[3] - corners[0]).normalized()
    if n.y > 0: n.negate()
    def plate(pts, th, m):
        v = [p - n * th for p in pts] + pts
        o = mesh(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
        bevel(o, 0.004)
    plate(corners, 0.012, alu)
    inner = [W(264, 360, y + 0.048), W(471, 353, y + 0.048), W(473, 476, y + 0.002), W(266, 484, y + 0.002)]
    sm = mat((255, 255, 255), 0.25, 0.0, tex="screen.png", key="screen")
    nt = sm.node_tree
    nt.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
    for l in list(nt.links):
        if l.to_socket.name == "Base Color": nt.links.remove(l)
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.12
    nt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05
    mesh([p + n * 0.002 for p in inner], [(0, 1, 2, 3)], sm, uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])
    base = [on_desk(264, 492, 0.02), on_desk(482, 482, 0.02), on_desk(488, 519, 0.02), on_desk(246, 535, 0.02)]
    v = base + [p - Vector((0, 0, 0.018)) for p in base]
    bevel(mesh(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], alu), 0.006)
    keys = [on_desk(275, 495, 0.0215), on_desk(470, 488, 0.0215), on_desk(474, 510, 0.0215), on_desk(268, 517, 0.0215)]
    mesh(keys, [(0, 1, 2, 3)], mat((70, 66, 110), 0.5))
    for j in range(4):
        for i in range(14):
            s0, s1, t0, t1 = (i + 0.12) / 14, (i + 0.88) / 14, (j + 0.15) / 4, (j + 0.85) / 4
            q = lambda s, t: (keys[0].lerp(keys[1], s)).lerp(keys[3].lerp(keys[2], s), t) + Vector((0, 0, 0.0008))
            mesh([q(s0, t0), q(s1, t0), q(s1, t1), q(s0, t1)], [(0, 1, 2, 3)], mat((116, 112, 160), 0.5))
    if STATE != "a":
        pts = [W(430, 346, y + 0.02), W(477, 344, y + 0.02), W(480, 383, y - 0.01), W(432, 386, y - 0.01)]
        mesh(pts, [(0, 1, 2, 3)], mat((172, 222, 88), 0.7, 0.08))
        tube([W(440, 362, y - 0.02), W(470, 360, y - 0.02)], 0.002, mat((90, 130, 60), 0.7), False)

def dishes():
    c = on_desk(150, 588)
    r, h = px(40, c.y), px(90, c.y)
    white = mat((238, 236, 234), 0.18, spec=0.5)
    lathe([(0, 0.004), (r * 0.9, 0), (r, 0.012), (r, h), (r * 0.9, h), (r * 0.88, 0.02), (0, 0.02)], c, white)
    handle = [c + Vector((-r * 0.95, 0, h * 0.78)), c + Vector((-r * 1.6, 0, h * 0.72)), c + Vector((-r * 1.62, 0, h * 0.35)), c + Vector((-r * 0.95, 0, h * 0.22))]
    tube(handle, r * 0.13, white)
    c = on_desk(911, 515)
    r, h = px(30, c.y), px(74, c.y)
    lathe([(0, 0.003), (r, 0), (r, h), (r * 0.92, h), (r * 0.9, 0.01)], c, mat((196, 196, 204), 0.3, metal=0.75))
    for u, v, col in [(872, 388, (214, 46, 104)), (894, 392, (60, 150, 90)), (906, 380, (222, 84, 46)), (918, 384, (240, 182, 40)), (930, 394, (240, 182, 40)), (946, 392, (104, 78, 190)), (884, 405, (222, 84, 46))]:
        tip = W(u, v, c.y - 0.01 + random.uniform(-0.03, 0.03))
        foot = c + Vector(((tip.x - c.x) * 0.3, random.uniform(-0.02, 0.02), 0.02))
        pencil(foot, tip, px(4.6, c.y), col)

def pencil(a, b, r, col, rubber=False):
    d = (b - a).normalized()
    wood = b - d * r * 4.5
    tube([a, wood], r, mat(col, 0.35), False, res=2)
    q = d.to_track_quat("Z", "Y").to_euler()
    lathe([(r, 0), (r * 0.3, r * 3.4)], wood, mat((232, 190, 140), 0.7), 8, False, tilt=q)
    lathe([(r * 0.3, 0), (0, r * 1.2)], wood + d * r * 3.4, mat(col, 0.5), 8, False, tilt=q)
    if rubber:
        tube([a - d * r * 3, a], r * 1.04, mat((232, 110, 130), 0.6), False)
        tube([a - d * r * 0.3, a + d * r * 2], r * 1.12, mat((200, 196, 196), 0.25, metal=0.8), False)

def lay(u0, v0, u1, v1, r, col, rubber=True, z=None):
    if STATE == "b" and z is None:
        z = r
    pencil(on_desk(u0, v0, z or r), on_desk(u1, v1, z or r), r, col, rubber)

def books_flat():
    def book(corners, z0, th, cover):
        pts = [on_desk(u, v, z0 + th) for u, v in corners]
        low = [p - Vector((0, 0, th)) for p in pts]
        bevel(mesh(pts + low, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat(cover, 0.5)), 0.004)
        a, b = pts[3].lerp(low[3], 0.22), pts[2].lerp(low[2], 0.22)
        c, d = pts[2].lerp(low[2], 0.78), pts[3].lerp(low[3], 0.78)
        o = Vector((0, -0.003, 0))
        mesh([a.lerp(b, 0.1) + o, b + o, c + o, d.lerp(c, 0.1) + o], [(0, 1, 2, 3)], mat((244, 238, 226), 0.8))
    y = 2.22
    def stack(u0, u1, v0, v1, col, tilt):
        a, b = W(u0, v1, y), W(u1, v0, y)
        c = Vector(((a.x + b.x) / 2, y + 0.09, (a.z + b.z) / 2))
        box(c, (b.x - a.x, 0.18, b.z - a.z), mat(col, 0.5), 0.006, (0, 0, tilt))
        box(c + Vector((0.008, -0.004, 0)), ((b.x - a.x) * 0.9, 0.178, (b.z - a.z) * 0.6), mat((242, 236, 224), 0.8), 0.001, (0, 0, tilt))
    stack(940, 1108, 490, 517, (72, 140, 92), 0.04)
    stack(944, 1096, 464, 490, (232, 228, 218), -0.03)
    stack(940, 1094, 438, 464, (226, 82, 56), 0.05)
    top = W(1010, 438, y + 0.05)
    box(top + Vector((0.02, 0, 0.006)), (px(100, y), 0.12, 0.012), mat((232, 100, 70), 0.5), 0.003, (0, 0, 0.12))
    def page(quad, z, u0, u1, m, lift):
        a, b, c, d = (on_desk(u, v, z) for u, v in quad)
        n = 24
        verts, uvs = [], []
        for j in range(2):
            for i in range(n + 1):
                t = u0 + (u1 - u0) * i / n
                p = a.lerp(b, t) if j == 0 else d.lerp(c, t)
                hump = lift * math.sin(math.pi * min(1, abs(t - 0.5) * 2) ** 0.55) * (1 - 0.6 * abs(t - 0.5) * 2)
                verts.append(p + Vector((0, 0, hump))); uvs.append((t, 1 - j))
        mesh(verts, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m, True, uvs)
    cover = [(980, 503), (1150, 505), (1168, 582), (966, 570)]
    page(cover, 0.008, 0, 1, mat((196, 128, 82), 0.55), 0)
    pages = [(990, 506), (1142, 508), (1157, 574), (980, 562)]
    for k, z in enumerate((0.012, 0.016)):
        page(pages, z, 0, 1, mat((232, 222, 196), 0.8), 0.012 + 0.002 * k)
    page(pages, 0.022, 0, 1, mat((255, 255, 255), 0.7, 0.06, tex="book.png", key="book"), 0.016)

def headphones():
    y = 2.5
    cream = mat((250, 242, 226), 0.3, 0.1, spec=0.5)
    coral = mat((238, 82, 56), 0.45, 0.08)
    band = [W(*p, y) for p in [(960, 398), (966, 352), (998, 320), (1032, 311), (1064, 328), (1076, 366), (1070, 396)]]
    tube(band, px(10, y), cream)
    tube([W(u, v, y - 0.03) for u, v in [(975, 348), (1002, 327), (1032, 320), (1056, 334), (1067, 358)]], px(4.5, y), coral)
    def cup(u, v, yaw, shell, ring):
        c = W(u, v, y - 0.02)
        q = Vector((math.sin(yaw), -math.cos(yaw), 0)).to_track_quat("Z", "Y").to_euler()
        lathe([(0, -0.045), (px(26, y), -0.04), (px(34, y), -0.012), (px(32, y), 0.008), (0, 0.008)], c, shell, tilt=q)
        lathe([(px(31, y), 0.008), (px(33, y), 0.024), (px(27, y), 0.038), (px(17, y), 0.036), (px(13, y), 0.018)], c, ring, tilt=q)
        lathe([(px(13, y), 0.018), (0, 0.016)], c, mat((138, 52, 44), 0.7), tilt=q)
    cup(970, 414, 1.05, cream, coral)
    cup(1056, 404, -0.45, cream, coral)

def plants():
    greens = [mat((255, 255, 255), 0.5, 0.0, tex="leaf.png", key="leafA")] + [mat(c, 0.55, 0.0) for c in ((64, 122, 52), (98, 158, 58), (44, 94, 46))]
    y = 2.36
    lathe([(0, 0), (px(30, y), 0), (px(44, y), px(62, y)), (px(40, y), px(62, y))], W(52, 600, y), mat((70, 56, 52), 0.5))
    for tu, tv, mu, mv, w in [(8, 372, 30, 440, 13), (60, 345, 55, 440, 14), (110, 335, 66, 430, 13), (172, 372, 95, 430, 15), (245, 440, 150, 440, 15), (292, 505, 180, 470, 13), (222, 405, 120, 430, 12), (130, 410, 80, 460, 14),
                              (-40, 420, 0, 450, 14), (-55, 500, 0, 470, 12), (25, 330, 40, 420, 10), (205, 540, 140, 505, 12), (185, 462, 115, 455, 13), (90, 388, 60, 470, 15), (240, 560, 150, 500, 10)]:
        d = random.uniform(-0.1, 0.08)
        base = W(52 + random.uniform(-15, 15), 545, y)
        ctrl = [base, W(mu, mv + 40, y + d * 0.5), W(mu + (tu - mu) * 0.35, mv - 25, y + d), W(tu, tv, y + d)]
        blade(ctrl, px(w, y), random.choice(greens), cup=0.5, profile=lambda t: max(0.02, (1 - t) ** 0.55 * min(1, 0.45 + t * 2.2)))
    y = 2.4
    lathe([(0, 0), (px(36, y), 0), (px(52, y), px(72, y)), (px(59, y), px(76, y)), (px(58, y), px(92, y)), (px(50, y), px(90, y))], W(1196, 602, y), mat((188, 92, 62), 0.75))
    for i in range(60):
        a, el = random.uniform(0, 6.283), random.uniform(0.05, 1.35)
        ln = random.uniform(55, 92)
        tu, tv = 1196 + math.cos(a) * math.cos(el) * ln, 514 - math.sin(el) * ln * 0.75 + max(0, math.sin(a)) * 6
        base = W(1196 + random.uniform(-14, 14), 515, y)
        tip = W(tu, tv, y + math.sin(a) * math.cos(el) * 0.11)
        blade([base, base.lerp(tip, 0.3) + Vector((0, 0, 0.04)), base.lerp(tip, 0.7) + Vector((0, 0, 0.03)), tip], px(9.5, y), random.choice(greens), cup=0.6)
    y = WALL - 0.1
    lathe([(0, 0), (px(9, y), 0), (px(13, y), px(25, y)), (px(14, y), px(29, y)), (px(10, y), px(29, y))], W(541, 397, y), mat((198, 102, 64), 0.7))
    for _ in range(40):
        a, el = random.uniform(0, 6.283), random.uniform(0.3, 1.5)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        leaf_shape(W(541, 366, y), d, px(random.uniform(14, 26), y), random.choice(greens[1:]))

def desk():
    wood, white = mat((214, 178, 138), 0.55), mat((220, 217, 217), 0.3)
    def slab(corners, z0, z1, m, bev=0.008):
        pts = [Vector((p.x, p.y, DESK + z1)) for p in corners]
        low = [Vector((p.x, p.y, DESK + z0)) for p in corners]
        bevel(mesh(pts + low, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m), bev)
    fl, fr = on_desk(84, 668), on_desk(1262, 672)
    bl, br = on_desk(262, 494, 0), on_desk(1140, 494, 0)
    back = 2.5
    ext = lambda f, b: f.lerp(b, (back - f.y) / (b.y - f.y))
    top = [ext(fl, bl), ext(fr, br), fr, fl]
    slab(top, -0.03, 0.0, shaded(mat((220, 217, 217), 0.3, key="desktop")))
    def inset(m, shrink, z0, z1):
        pts = [Vector((top[3].x + shrink, top[3].y + 0.012, 0)), Vector((top[2].x - shrink, top[2].y + 0.012, 0))]
        pts = [pts[0] + Vector((0, 0.02, 0)), pts[1] + Vector((0, 0.02, 0)), pts[1], pts[0]]
        slab(pts, z0, z1, m, 0.003)
    inset(wood, 0.012, -0.058, -0.03)
    inset(white, 0.06, -0.19, -0.058)
    for x in (top[3].x + 0.1, top[2].x - 0.1):
        box((x, top[3].y + 0.07, DESK - 0.55), (0.055, 0.055, 0.72), white, 0.008)
    for x in (top[0].x + 0.12, top[1].x - 0.12):
        box((x, back - 0.08, DESK - 0.55), (0.055, 0.055, 0.72), wood, 0.008)
    span(1150, 1420, 590, 640, 2.35, 2.75, mat((208, 170, 128), 0.6), bev=0.01)
    box((0, WALL - 0.02, -1.95), (7, 0.05, 0.7), mat((214, 108, 66), 0.8), 0)
    box((0.9, 2.2, -1.95), (5, 3, 0.04), mat((196, 156, 116), 0.6), 0)

def cutting_mat():
    pts = [on_desk(418, 515, 0.003), on_desk(929, 524, 0.003), on_desk(960, 648, 0.003), on_desk(345, 613, 0.003)]
    sheet(pts, shaded(mat((255, 255, 255), 0.55, tex="mat.png")), thick=0.004)

def paper_px(quad, tex, y=None, z=0.006, curl=0.004, state=None):
    s = state or STATE
    pts = [W(u, v, y, s) if y else on_desk(u, v, z, s) for u, v in quad] if not isinstance(y, (list, tuple)) else [W(u, v, d, s) for (u, v), d in zip(quad, y)]
    key = ("paper", tex, s)
    m = mat((255, 255, 255), 0.8, 0.0, tex=tex, key=key)
    nt = m.node_tree
    if "Grey" not in nt.nodes:
        g = nt.nodes.new("ShaderNodeMix"); g.name = "Grey"; g.data_type = "RGBA"; g.blend_type = "MULTIPLY"
        g.inputs["Factor"].default_value = 1
        g.inputs["B"].default_value = lin((184, 183, 188) if s == "b" else (232, 231, 232))
        nt.links.new(nt.nodes["Image Texture"].outputs["Color"], g.inputs["A"])
        nt.links.new(g.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        nt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    sheet(pts, shaded(m) if s != "b" else m, curl=curl)

def mouse(c, size, q):
    white = mat((242, 240, 240), 0.14, spec=0.6)
    ball(c, 1.0, white, size, q)

def desk_items():
    s = STATE
    cable = mat((226, 84, 52), 0.4)
    red = mat((224, 72, 46), 0.35)
    if s == "a":
        paper_px([(212, 522), (306, 520), (293, 546), (196, 548)], "notes.png", z=0.005)
        paper_px([(190, 575), (352, 573), (322, 628), (150, 630)], "story.png", z=0.006, curl=0.006)
        paper_px([(950, 570), (1122, 577), (1150, 625), (978, 616)], "ideas.png", z=0.006, curl=0.008)
        paper_px([(436, 616), (583, 622), (568, 655), (415, 648)], "notes.png", z=0.008, curl=0.006)
        paper_px([(716, 610), (880, 606), (906, 652), (730, 656)], "key.png", z=0.008, curl=0.008)
        c = on_desk(477, 545, 0.028)
        mouse(c, (px(31, c.y), px(52, c.y), 0.027), (0.08, 0, 0.72))
        tube([on_desk(u, v, z) for u, v, z in [(459, 512, 0.05), (446, 496, 0.042), (458, 488, 0.02), (492, 490, 0.006), (542, 489, 0.006)]], 0.006, cable)
        ball(on_desk(462, 517, 0.052), 1.0, cable, (0.007, 0.016, 0.006), (0, 0, 0.72))
    elif s == "c":
        paper_px([(212, 523), (316, 520), (302, 550), (198, 553)], "notes.png", z=0.03, curl=0.012)
        paper_px([(188, 578), (360, 572), (326, 632), (150, 640)], "story.png", z=0.02, curl=0.012)
        paper_px([(955, 571), (1128, 563), (1186, 624), (998, 632)], "ideas.png", z=0.03, curl=0.014)
        paper_px([(440, 614), (590, 622), (570, 660), (418, 650)], "notes.png", z=0.02, curl=0.01)
        paper_px([(722, 610), (890, 600), (924, 654), (744, 664)], "key.png", z=0.03, curl=0.014)
        c = on_desk(478, 545, 0.075, "a")
        mouse(c, (0.042, 0.062, 0.03), (0.35, 0.1, 0.75))
        tube([on_desk(u, v, z, "a") for u, v, z in [(465, 517, 0.1), (452, 500, 0.05), (470, 492, 0.01), (505, 493, 0.006), (540, 489, 0.006)]], 0.005, cable)
    else:
        paper_px([(x, y + (68 if PASS == "b0" else 0)) for x, y in ((-28, 324), (158, 352), (130, 456), (-42, 430))], "key.png", [1.72, 1.76, 1.72, 1.68], curl=0.01)
        paper_px([(-36, 526), (268, 552), (250, 656), (-50, 628)], "story.png", [1.68, 1.72, 1.62, 1.6], curl=0.012)
        paper_px([(1052, 502 + (26 if PASS == "b0" else 0)), (1318, 462 + (40 if PASS == "b0" else 0)), (1330, 640), (1146, 660)], "ideas.png", [1.74, 1.8, 1.72, 1.64], curl=0.04)
        paper_px([(916, 662), (1240, 626), (1298, 724), (952, 740)], "key.png", [1.66, 1.7, 1.56, 1.52], curl=0.025)
        paper_px([(306, 690), (556, 696), (548, 742), (296, 736)], "notes.png", [1.6] * 4, curl=0.01)
        y = 1.72
        c = W(262, 510, y, "b")
        q = (math.radians(68), 0.0, math.radians(-6))
        mouse(c, (px(52, y, "b"), px(76, y, "b"), px(34, y, "b")), q)
        ball(W(262, 452, y - 0.07, "b"), 1.0, cable, (px(8, y, "b"), px(10, y, "b"), px(22, y, "b")))
        tube([W(u, v, d, "b") for u, v, d in [(262, 438, y - 0.05), (258, 400, y - 0.02), (275, 408, y), (322, 428, y + 0.08), (385, 462, y + 0.2), (410, 505, y + 0.3), (400, 540, y + 0.4)]], px(5.5, y, "b"), cable)
        clip = [(884, 432), (893, 428), (912, 470), (904, 476), (896, 468), (882, 436), (887, 434), (905, 468)]
        tube([W(u, v, 1.75, "b") for u, v in clip], px(2.6, 1.75, "b"), mat((226, 170, 60), 0.25, metal=0.7), False)
    pink, green, yellow = (214, 40, 108), (66, 158, 100), (240, 190, 40)
    if s != "b":
        lay(457, 610, 570, 573, 0.0085, pink)
        lay(327, 657, 432, 604, 0.0075, green)
        lay(815, 501, 930, 527, 0.007, (226, 84, 46))
    else:
        pencil(W(908, 354, 1.78, "b"), W(1068, 468, 2.05, "b"), px(7, 1.8, "b"), (210, 70, 50), True)
        lay(457, 610, 570, 573, 0.0085, pink)
    lay(636, 597, 775, 609, 0.0075, yellow)
    lay(690, 629, 640, 630, 0.0045, (232, 100, 70), False)
    lay(165, 633, 262, 620, 0.006, (236, 236, 232), False)
    path = [(562, 610), (584, 603), (588, 606), (566, 615), (561, 612), (564, 608), (582, 605)]
    tube([on_desk(u, v, 0.006) for u, v in path], 0.0025, mat((226, 226, 230), 0.2, metal=0.9), False)
    tube([on_desk(u, v, 0.006) for u, v in [(958, 634), (984, 628), (987, 632), (962, 638), (958, 634)]], 0.003, mat((232, 90, 140), 0.3))
    tube([on_desk(u, v, 0.006) for u, v in [(776, 514), (800, 523), (798, 526), (775, 518), (776, 514)]], 0.003, mat((226, 176, 60), 0.25, metal=0.7))
    bx = on_desk(720, 517, 0.014)
    box(bx, (px(42, bx.y), 0.035, 0.026), mat((84, 76, 196), 0.4), 0.005, (0, 0, 0.25))
    box(bx + Vector((px(24, bx.y), 0.006, 0)), (px(10, bx.y), 0.036, 0.022), mat((238, 236, 232), 0.5), 0.003, (0, 0, 0.25))
    bx = on_desk(1184, 588, 0.012)
    box(bx, (px(34, bx.y), 0.03, 0.024), mat((226, 222, 220), 0.4), 0.004, (0, 0, -0.3))
    crimson, dot = mat((206, 26, 76), 0.25), mat((252, 236, 236), 0.3)
    strand = [(752, 556), (762, 544), (786, 539), (806, 546), (822, 558), (842, 558), (858, 564), (852, 576), (828, 578), (806, 570), (786, 564), (768, 570), (756, 564)]
    pts = [on_desk(u, v, 0.01) for u, v in strand]
    step, walk = 0.0115, 0.0
    total = sum((q - p).length for p, q in zip(pts, pts[1:]))
    n = 0
    while walk < total:
        rest = walk
        for p, q in zip(pts, pts[1:]):
            if rest <= (q - p).length:
                c = p.lerp(q, rest / (q - p).length)
                break
            rest -= (q - p).length
        ball(c, 0.0068, crimson)
        for off in ((-0.003, -0.004, 0.0046), (0.0035, -0.002, 0.005)) if n % 2 == 0 else ((0.0, -0.005, 0.0045),):
            ball(c + Vector(off), 0.0019, dot, sub=1)
        walk += step; n += 1
    def loop(cu, cv, ru, rv, rot, m, r, dots):
        ca, sa = math.cos(rot), math.sin(rot)
        tube([on_desk(cu + math.cos(a / 24 * 6.283) * ru * ca - math.sin(a / 24 * 6.283) * rv * sa, cv + math.cos(a / 24 * 6.283) * ru * sa + math.sin(a / 24 * 6.283) * rv * ca, 0.012) for a in range(25)], r, m, False)
    steel = mat((196, 198, 206), 0.22, metal=0.9)
    def scissor_blade(a, b):
        pa, pb = on_desk(*a, 0.012), on_desk(*b, 0.01)
        side = (pb - pa).cross(Vector((0, 0, 1))).normalized() * 0.008
        mesh([pa + side, pb, pa - side], [(0, 1, 2)], steel)
    tube([on_desk(u, v, 0.008) for u, v in [(856, 556), (880, 540), (906, 528)]], 0.0028, steel)
    loop(1204, 632, 34, 13, 0.05, red, 0.008, False)
    loop(1224, 656, 36, 13, 0.25, red, 0.008, False)
    scissor_blade((1176, 641), (1092, 657))
    scissor_blade((1188, 660), (1100, 674))

def pot_and_leaves():
    y = 1.976
    base = W(651, 565, y)
    r, h = px(52.5, y), px(95, y)
    saucer = mat((240, 236, 240), 0.2, spec=0.5)
    start = len(GROUP)
    global saucer_object
    saucer_object = lathe([(0, -0.004), (px(62, y), -0.004), (px(67, y), 0.008), (px(63, y), 0.012), (0, 0.008)], Vector((base.x, y, DESK + 0.008)), saucer)
    base = Vector((base.x, y, DESK + 0.018))
    prof = [(0, 0.001), (r * 0.66, 0), (r * 0.8, h * 0.05), (r * 0.87, h * 0.18), (r * 0.95, h * 0.55), (r, h * 0.9), (r * 1.045, h * 0.93), (r * 1.05, h), (r * 0.95, h * 1.015), (r * 0.91, h * 0.97), (r * 0.9, h * 0.86)]
    lathe(prof, base, mat((255, 255, 255), 0.16, 0.02, tex="pot.png", spec=0.5), 72, True, True)
    soil = base + Vector((0, 0, h * 0.9))
    disc(soil, r * 0.91, 0.006, mat((56, 38, 30), 1.0), "z", bev=0)
    for _ in range(420):
        a, q = random.uniform(0, 6.283), math.sqrt(random.random()) * r * 0.86
        ball(soil + Vector((math.cos(a) * q, math.sin(a) * q, random.uniform(0.002, 0.008))), random.uniform(0.002, 0.0052),
             mat(random.choice([(70, 48, 36), (48, 34, 28), (106, 76, 54), (36, 26, 22), (150, 120, 96)]), 0.8), sub=1)
    leafm = mat((255, 255, 255), 0.4, 0.16, tex="leaf.png", trans=0.3, key="lily-leaf")
    def leaf(pts, w):
        ctrl = [W(u, v, y + d, "b") for u, v, d in pts]
        blade(ctrl, px(w, y, "b"), leafm, cup=0.42, rib=0.12, profile=lambda t: max(0.015, math.sin(math.pi * min(1, t ** 0.7 * 0.96 + 0.04)) ** 0.75 * (1 - 0.3 * t)))
    leaf([(645, 508, 0), (606, 455, -0.03), (540, 436, -0.04), (469, 458, -0.03)], 17)
    leaf([(648, 500, 0.01), (622, 446, 0.03), (580, 404, 0.04), (528, 397, 0.04)], 13)
    leaf([(653, 510, -0.01), (642, 462, -0.04), (625, 418, -0.04), (655, 368, -0.02)], 34)
    leaf([(650, 505, 0), (625, 450, -0.01), (610, 405, 0), (606, 345, 0.02)], 16)
    leaf([(664, 505, 0), (690, 452, -0.03), (740, 438, -0.04), (815, 460, -0.02)], 17)
    leaf([(662, 498, 0.01), (675, 440, 0.04), (722, 396, 0.04), (775, 394, 0.05)], 15)
    leaf([(640, 510, -0.02), (600, 478, -0.06), (560, 488, -0.08), (522, 532, -0.08)], 13)
    leaf([(660, 512, -0.02), (690, 488, -0.06), (722, 496, -0.07), (762, 522, -0.06)], 11)
    leaf([(652, 505, 0.02), (664, 450, 0.05), (690, 420, 0.06), (706, 388, 0.06)], 13)
    stem = mat((150, 176, 96), 0.45, 0.03)
    tube([W(u, v, y + d, "b") for u, v, d in [(648, 520, 0), (640, 450, -0.005), (632, 395, -0.01), (620, 340, 0.0), (612, 305, 0.01)]], px(9.0, y, "b"), stem)
    if PASS in ("a", "c"):
        tube([W(642, 470, y - 0.005, "b")] + [W(*via(180, u, v), 1.93, "c") for u, v in ((642, 412), (634, 362))], px(7.0, 1.93, "c"), stem)
    stalk = mat((170, 194, 122), 0.45, 0.05)
    if PASS != "a":
        tube([W(u, v, y + d, "b") for u, v, d in [(668, 515, -0.01), (706, 455, -0.03), (752, 385, -0.03), (792, 316, -0.02)]], px(7.0, y, "b"), stalk)
    return GROUP[start:]

def bud_b():
    y = 1.956
    a, b = W(789, 320, y, "b"), W(878, 176, y - 0.02, "b")
    d = b - a
    ln = d.length
    q = d.normalized().to_track_quat("Z", "Y").to_euler()
    R = px(35, y, "b")
    seg, n = 60, 30
    verts, faces, uvs = [], [], []
    for i in range(seg + 1):
        th = i / seg * 6.283
        for j in range(n + 1):
            t = j / n
            rad = R * max(0.02, math.sin(math.pi * min(1, 0.06 + t * 0.94) ** 0.95) ** 0.8) * (1 - 0.25 * t) * (1 + 0.11 * math.cos(3 * th + t * 1.2) + 0.03 * math.cos(9 * th))
            if t < 0.15:
                rad = max(rad, px(7, y, "b"))
            verts.append((rad * math.cos(th), rad * math.sin(th), ln * t)); uvs.append((i / seg, t))
    for i in range(seg):
        for j in range(n):
            k = i * (n + 1) + j
            faces.append((k, k + n + 1, k + n + 2, k + 1))
    o = mesh(verts, faces, mat((255, 255, 255), 0.45, 0.1, tex="bud.png", trans=0.2), True, uvs)
    for k in range(3):
        th = k * 2.094 + 0.35
        pts = [a + q.to_matrix() @ Vector((math.cos(th + t * 0.4) * R * 1.06 * math.sin(math.pi * (0.06 + t * 0.94) ** 0.95) ** 0.8 * (1 - 0.25 * t), math.sin(th + t * 0.4) * R * 1.06 * math.sin(math.pi * (0.06 + t * 0.94) ** 0.95) ** 0.8 * (1 - 0.25 * t), ln * t)) for t in (0.12, 0.3, 0.5, 0.7, 0.85, 0.96)]
        tube(pts, px(1.3, y, "b"), mat((214, 226, 180), 0.5, 0.15))
    o.location = a; o.rotation_euler = q

def petal_material():
    if PASS == "closed":
        return mat((255, 255, 255), 0.45, 0.06, tex="petal.png", trans=0.5, key="petal", spec=0.3)
    return mat((255, 255, 255), 0.45, 0.34, tex="petal.png", trans=0.56, key="petal", spec=0.3)

def petal(pts, width, s, y0, ruffle=0.03, cup=0.3, shape=None):
    ctrl = [W(u, v, y0 + d, s) for u, v, d in pts]
    cam = Vector(CAMS["cams"][FRAME[s]]["pos"])
    blade(ctrl, px(width, y0, s), petal_material(), cup=cup, rib=0.09, ruffle=ruffle, nu=30, nv=48,
          face=(cam - ctrl[1]).normalized(),
          profile=shape or (lambda t: max(0.012, (0.26 + 0.74 * math.sin(math.pi * min(1, (t / 0.56) * 0.5) if t < 0.56 else math.pi * (0.5 + 0.5 * (t - 0.56) / 0.44))) ** 1.0 if t < 0.56 else max(0.012, math.cos((t - 0.56) / 0.44 * math.pi / 2) ** 0.85))))

def via(frame, u, v):
    """Where source pixel (u, v) of an in-between frame lands in the source pixels of its plate camera."""
    g = json.loads((TEX / "grids.json").read_text())[str(frame)]
    x, y = u * 1.5 / 120, v * 1.5 / 120
    i, j = min(int(x), 15), min(int(y), 8)
    s, t = x - i, y - j
    at = lambda a, b, k: g[(b * 17 + a) * 2 + k]
    px_, py_ = ((at(i, j, k) * (1 - s) + at(i + 1, j, k) * s) * (1 - t) + (at(i, j + 1, k) * (1 - s) + at(i + 1, j + 1, k) * s) * t for k in (0, 1))
    return px_ - 110, py_ - 80

def stamen(base, mid, tip, angle, length, width, y, dy):
    fil = mat((196, 214, 140), 0.45, 0.15)
    a, m, b = W(*base, y - 0.02, "b"), W(*mid, y + dy * 0.6, "b"), W(*tip, y + dy, "b")
    tube([a, m, b], px(2.6, y, "b"), fil, taper=[1.5, 1.0, 0.8])
    d = Vector((math.cos(angle), 0, -math.sin(angle)))
    anther = mat((144, 52, 40), 0.55, 0.08, spec=0.3)
    c = b + Vector((0, -0.006, 0))
    half = px(length / 2 - width / 2, y, "b")
    tube([c - d * half, c, c + d * half], px(width / 2, y, "b"), anther, taper=[0.85, 1.05, 0.85])
    for e, k in ((-1, 0.85), (1, 0.85)):
        ball(c + d * half * e, px(width / 2, y, "b") * k, anther)
    for _ in range(90):
        t = random.uniform(-1, 1)
        ang = random.uniform(0, 6.283)
        side = Vector((math.sin(angle), 0, math.cos(angle)))
        off = side * math.cos(ang) * px(width / 2, y, "b") + Vector((0, -1, 0)) * abs(math.sin(ang)) * px(width / 2, y, "b")
        ball(c + d * half * t + off * 0.95, px(1.0, y, "b"), mat(random.choice([(160, 68, 46), (120, 44, 34), (178, 92, 58)]), 0.9), sub=1)

BLOOM = {
    186: {
        "petals": [
            (80, 0.04, [(618, 335, 0.035), (590, 270, 0.06), (584, 150, 0.075), (598, 93, 0.045)]),
            (47, 0.07, [(608, 330, 0.025), (545, 290, 0.04), (490, 190, 0.05), (440, 150, 0.015)]),
            (46, 0.075, [(625, 330, 0.03), (690, 265, 0.045), (740, 180, 0.04), (818, 184, -0.005)]),
            (58, 0.095, [(605, 335, 0.0), (545, 280, -0.03), (470, 245, -0.07), (388, 322, -0.04)]),
            (52, 0.1, [(628, 335, 0.0), (675, 290, -0.03), (722, 268, -0.055), (786, 308, -0.02)]),
            (50, 0.07, [(624, 335, -0.01), (592, 338, -0.075), (548, 358, -0.11), (544, 446, -0.07)])],
        "stamens": [
            ((612, 310), (575, 252), (539, 221), 0.2, 37, 17, -0.055), ((614, 308), (604, 250), (598, 194), 0.62, 47, 18, -0.045),
            ((620, 312), (642, 260), (666, 209), 0.5, 56, 19, -0.04), ((622, 318), (640, 275), (667, 252), 0.15, 38, 14, -0.02),
            ((610, 318), (582, 285), (541, 272), -0.03, 56, 20, -0.085), ((616, 320), (612, 300), (612, 285), 1.32, 62, 17, -0.1)],
        "cone": [(620, 343), (617, 320), (612, 300)], "pistil": [(615, 325), (609, 280), (609, 240), (611, 217)],
    },
    183: {
        "petals": [
            (66, 0.04, [(622, 345, 0.035), (590, 285, 0.06), (578, 165, 0.07), (598, 108, 0.045)]),
            (40, 0.07, [(612, 340, 0.025), (560, 295, 0.04), (515, 200, 0.05), (478, 160, 0.015)]),
            (42, 0.075, [(628, 340, 0.03), (680, 285, 0.045), (718, 195, 0.04), (790, 188, -0.005)]),
            (46, 0.095, [(610, 345, 0.0), (558, 292, -0.03), (500, 255, -0.065), (428, 295, -0.04)]),
            (44, 0.1, [(630, 345, 0.0), (668, 300, -0.03), (700, 262, -0.05), (744, 278, -0.02)]),
            (42, 0.07, [(626, 345, -0.01), (592, 335, -0.07), (545, 345, -0.1), (558, 406, -0.07)])],
        "stamens": [
            ((616, 325), (584, 266), (552, 238), 0.25, 31, 15, -0.055), ((616, 322), (608, 262), (603, 213), 0.65, 39, 16, -0.045),
            ((624, 325), (642, 272), (657, 227), 0.52, 47, 17, -0.04), ((626, 330), (642, 292), (659, 264), 0.15, 33, 13, -0.02),
            ((612, 332), (588, 298), (556, 280), -0.08, 47, 18, -0.08), ((618, 332), (616, 312), (614, 291), 1.28, 52, 16, -0.095)],
        "cone": [(622, 355), (620, 335), (616, 315)], "pistil": [(618, 338), (610, 296), (610, 256), (612, 234)],
    },
}

def bloom(frame):
    y = 1.93
    move = (lambda u, v: (u, v)) if frame == 186 else (lambda u, v: via(frame, u, v))
    zoom = 1.0 if frame == 186 else 1.08
    spec = BLOOM[frame]
    for width, ruffle, pts in spec["petals"]:
        petal([(*move(u, v), d) for u, v, d in pts], width * zoom, "b", y, ruffle)
    cone = mat((204, 214, 136), 0.5, 0.12)
    tube([W(*move(u, v), y - 0.005 * i, "b") for i, (u, v) in enumerate(spec["cone"])], px(11 * zoom, y, "b"), cone, taper=[0.9, 1.0, 0.45])
    for base, mid, tip, angle, length, width, dy in spec["stamens"]:
        stamen(move(*base), move(*mid), move(*tip), angle, length * zoom, width * zoom, y, dy)
    pistil = mat((206, 218, 148), 0.4, 0.15)
    pts = [W(*move(u, v), y + d, "b") for (u, v), d in zip(spec["pistil"], (0, -0.05, -0.07, -0.075))]
    tube(pts, px(6 * zoom, y, "b"), pistil, taper=[1.3, 1.0, 0.95, 1.2])
    u, v = move(*spec["pistil"][-1])
    for du, dv in ((-8, -4), (9, -6), (0, -13)):
        ball(W(u + du * zoom, v + dv * zoom, y - 0.078, "b"), px(9 * zoom, y, "b"), pistil, (1, 1, 0.75))

def closed_bloom():
    y = 1.93
    at = lambda u, v: via(180, u, v)
    base = (634, 368)
    narrow = 0.9
    funnel = lambda t: 0.14 + 0.86 * (t / 0.74) ** 1.5 if t < 0.74 else max(0.012, math.cos((t - 0.74) / 0.26 * math.pi / 2) ** 0.9)
    for tip, w, d, twist in [((548, 190), 22, 0.005, -6), ((603, 165), 30, 0.035, -4), ((678, 212), 22, 0.02, 8), ((666, 252), 20, -0.03, 10),
                             ((522, 250), 25, -0.035, -10), ((590, 270), 30, -0.05, -20), ((650, 262), 24, -0.045, 14)]:
        dx, dy = (tip[0] - base[0]) * narrow, tip[1] - base[1]
        ln = math.hypot(dx, dy)
        def along(t, pinch, side):
            return (base[0] + dx * t * pinch - dy / ln * side, base[1] + dy * t + dx / ln * side)
        petal([(*at(*base), 0), (*at(*along(0.36, 0.45, twist)), d * 1.2), (*at(*along(0.68, 0.72, twist * 0.6)), d * 1.3), (*at(*tip), d * 0.7)], w * 0.92, "c", y, 0.03, cup=0.65, shape=funnel)
    for u, v in ((584, 262), (608, 246), (638, 250)):
        ball(W(*at(u, v), y - 0.045, "c"), 1.0, mat((140, 58, 46), 0.8), (px(6, y, "c"), px(6, y, "c"), px(14, y, "c")), (0, -0.35, 0))
    ball(W(*at(610, 262), y - 0.045, "c"), px(10, y, "c"), mat((206, 218, 148), 0.4, 0.1))
    tube([W(*at(u, v), y, "c") for u, v in [(645, 430), (638, 398), (632, 372)]], px(6, y, "c"), mat((150, 180, 100), 0.45, 0.03))

def camera():
    cam = CAMS["cams"][FRAME[STATE]]
    x0, y0, w, h = BOX
    ppx, ppy = cam["pp"][0] + 110 - x0, cam["pp"][1] + 80 - y0
    data = bpy.data.cameras.new("c")
    data.sensor_fit = "HORIZONTAL"; data.sensor_width = 36
    data.lens = F * 36 / w
    data.shift_x = (w / 2 - ppx) / w
    data.shift_y = (ppy - h / 2) / w
    data.dof.use_dof = True
    focus = 1.96 - cam["pos"][1]
    data.dof.focus_distance = focus
    data.dof.aperture_fstop = {"a": 1.05, "c": 1.15, "b": 1.5}[STATE] * (1.8 if PASS in CUTS else 1)
    o = bpy.data.objects.new("cam", data); scene.collection.objects.link(o)
    o.location = cam["pos"]; o.rotation_euler = (math.pi / 2, 0, 0)
    scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = round(w * SCALE), round(h * SCALE)

def lights():
    wd = bpy.data.worlds.new("w"); scene.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = lin((230, 224, 234))
    bg.inputs["Strength"].default_value = 0.55
    def sun(direction, strength, color, angle):
        l = bpy.data.lights.new("s", "SUN"); l.energy = strength; l.color = color; l.angle = angle
        o = bpy.data.objects.new("s", l); scene.collection.objects.link(o)
        o.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    def area(p, target, power, size, color):
        l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.size = size; l.color = color
        o = bpy.data.objects.new("a", l); scene.collection.objects.link(o)
        o.location = p; o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
    sun((-0.55, 0.3, -0.62), 3.0, (1.0, 0.95, 0.9), math.radians(1.0))
    area((0.55, 2.85, 0.35), (-0.1, 1.6, -0.7), 24, 0.6, (1.0, 0.95, 0.9))
    area((-1.4, 0.4, 0.5), (0.0, 2.2, -0.6), 3, 1.6, (0.96, 0.9, 1.0))
    area((1.2, 1.0, 0.6), (0.2, 2.6, -0.4), 4, 1.0, (1.0, 0.94, 0.92))

def render():
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 24
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.38
    scene.render.film_transparent = PASS in CUTS
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

wall(); window(); outdoors(); curtain(); shelves(); clock(); pinboard(); poster(); lamp(); laptop(); dishes(); books_flat(); headphones(); plants(); desk(); cutting_mat(); desk_items()
flower_start = len(GROUP)
pot_and_leaves()
if PASS in ("flower", "bare"):
    bud_b()
if PASS == "bloom":
    flower_start = len(GROUP)
    bloom(183)
if PASS == "flower":
    bloom(186)
if PASS == "closed":
    flower_start = len(GROUP)
    closed_bloom()
hero = set(GROUP[flower_start:])
if PASS in ("b0", "b"):
    for o in list(hero)[:]:
        if o is not saucer_object:
            o.visible_camera = False
if PASS in CUTS:
    for o in GROUP:
        if o not in hero:
            o.visible_camera = False
camera(); lights()
render()
