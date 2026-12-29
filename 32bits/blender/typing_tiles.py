import bpy, bmesh, json, math, sys, pathlib
from mathutils import Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSES = json.loads((ROOT / "blender/typing_tiles.json").read_text())
OUT = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
DIST, DEPTH, CORNER, SPAN = 9.0, 0.45, 0.3, 3.4

def bez(p0, c1, c2, p1, n=10):
    return [tuple((1-t)**3*p0[i] + 3*(1-t)**2*t*c1[i] + 3*(1-t)*t*t*c2[i] + t**3*p1[i] for i in range(2)) for t in (k/n for k in range(1, n+1))]

def path(cmds):
    pts = [cmds[0]]
    for c in cmds[1:]:
        pts += [c] if len(c) == 2 else bez(pts[-1], c[:2], c[2:4], c[4:])
    return pts

# Letter outlines in 600x600 front-face units: (outline, holes...)
GLYPHS = {
    "pr": [
        [[(105,129),(245,129),(320,133,358,176,358,229),(358,301,305,334,208,337),(208,426),(105,425)],
         [(208,209),(235,209),(271,211,271,256,230,257),(208,257)]],
        [[(370,207),(412,182,460,188,520,194),(520,258),(497,256,472,258,464,268),(464,419),(374,417)]],
    ],
    "ae": [
        [[(139,161),(247,161),(345,449),(250,449),(235,418),(150,418),(135,448),(35,446)],
         [(193,283),(214,339),(171,339)]],
        [[(572,345),(575,265,520,213,447,213),(375,213,322,265,322,332),(322,405,378,452,455,450),(500,450,540,440,565,425),(558,375),
          (535,392,500,398,472,392),(455,388,440,378,437,365),(572,362)],
         [(437,313),(440,281,482,279,486,313)]],
    ],
}

def srgb(c):
    return tuple(((v/255)/12.92 if v/255 <= .04045 else (((v/255)+.055)/1.055)**2.4) for v in c) + (1,)

def material(name, stops, direction, gloss=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    geo = N("ShaderNodeNewGeometry"); dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L(geo.outputs["Normal" if direction[0] == "n" else "Position"], dot.inputs[0]); dot.inputs[1].default_value = direction[1]
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = direction[2]
    L(dot.outputs["Value"], mr.inputs[0])
    ramp = N("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = el[i] if i < 2 else el.new(p)
        e.position, e.color = p, srgb(c)
    L(mr.outputs[0], ramp.inputs[0])
    out = ramp.outputs[0]
    if gloss:
        d2 = N("ShaderNodeVectorMath"); d2.operation = "DOT_PRODUCT"; L(geo.outputs["Normal"], d2.inputs[0])
        d2.inputs[1].default_value = Vector(gloss[0]).normalized()
        pw = N("ShaderNodeMath"); pw.operation = "POWER"; L(d2.outputs["Value"], pw.inputs[0]); pw.inputs[1].default_value = gloss[1]
        mix = N("ShaderNodeMix"); mix.data_type = "RGBA"
        L(pw.outputs[0], mix.inputs[0]); L(out, mix.inputs[6]); mix.inputs[7].default_value = srgb(gloss[2]); out = mix.outputs[2]
    em = N("ShaderNodeEmission"); L(out, em.inputs[0])
    o = N("ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])
    return m

def prism(name, loops, y0, y1, bevel, mats, to3d):
    bm = bmesh.new(); edges = []
    for loop in loops:
        vs = [bm.verts.new((*to3d(p)[:1], y0, to3d(p)[1])) for p in loop]
        edges += [bm.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
    faces = [g for g in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)["geom"] if isinstance(g, bmesh.types.BMFace)]
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)["geom"]
    bmesh.ops.translate(bm, verts=[v for v in ext if isinstance(v, bmesh.types.BMVert)], vec=(0, y1-y0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.material_index = 0 if f.normal.y < -.9 else 1
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(50)]
    bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=4, affect="EDGES", profile=.5, clamp_overlap=True)
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = abs(p.normal.y) < .995
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob

def rounded():
    pts, r = [], CORNER
    for cx, cz, a0 in ((1-r, 1-r, 0), (-1+r, 1-r, 90), (-1+r, -1+r, 180), (1-r, -1+r, 270)):
        pts += [(cx + r*math.cos(math.radians(a0 + i*90/12)), cz + r*math.sin(math.radians(a0 + i*90/12))) for i in range(13)]
    return pts

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True
scene.render.filter_size = 1.2
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.quality = 94

face = material("face", [(0, (30,23,111)), (.55, (33,27,112)), (1, (52,46,120))], ("p", (.35, 0, .65), (-.7, .9)))
side = material("side", [(0, (62,48,150)), (.45, (84,70,166)), (1, (100,84,184))], ("n", (.9, -.25, .35), (-.2, 1)), ((.75, -.6, .25), 24, (226,170,200)))
top = material("letter", [(0, (172,165,252)), (1, (182,174,255))], ("p", (0, 0, 1), (-.6, .6)))
wall = material("wall", [(0, (138,128,232)), (.5, (156,148,246)), (1, (188,180,255))], ("n", (-.6, 0, .8), (-1, 1)))

tiles = {}
for key in POSES:
    body = prism(key, [rounded()], -DEPTH/2, DEPTH/2, .07, [face, side], lambda p: p)
    letters = [prism(f"{key}{i}", [path(l) for l in g], -DEPTH/2 - .13, -DEPTH/2 + .03, .016, [top, wall], lambda p: (p[0]/300 - 1, 1 - p[1]/300))
               for i, g in enumerate(GLYPHS[key])]
    tiles[key] = [body, *letters]

cam = bpy.data.cameras.new("c"); cam.sensor_fit = "HORIZONTAL"
co = bpy.data.objects.new("c", cam); scene.collection.objects.link(co); scene.camera = co
co.location = (0, -DIST, 0); co.rotation_euler = (math.pi/2, 0, 0)
B = Matrix(((1,0,0),(0,0,1),(0,-1,0)))
for key, frames in POSES.items():
    for k, obs in tiles.items():
        for o in obs: o.hide_render = k != key
    for n, (cx, cy, s, rx, ry, rz) in frames.items():
        R = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")
        for o in tiles[key]: o.matrix_world = (B @ R @ B.transposed()).to_4x4()
        size = int(math.ceil(s*1.5*SPAN/2))*2
        scene.render.resolution_x = scene.render.resolution_y = size
        cam.angle = 2*math.atan(size/(s*1.5)/2/DIST)
        scene.render.filepath = str(OUT / f"{key}{n}.webp")
        bpy.ops.render.render(write_still=True)
