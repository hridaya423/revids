import bpy, json, math, sys, pathlib
from mathutils import Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSES = json.loads((ROOT / "blender/typing_coin.json").read_text())
OUT = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
DIST, SPAN = 9.0, 2.7

# (radius, depth behind the face plane), face radius = 1
PROFILE = [(.985, .004), (.998, -.03), (1.018, -.042), (1.038, -.03), (1.046, .004), (1.05, -.02), (1.066, -.027), (1.083, -.007),
           (1.086, .06), (1.068, .072), (1.068, .09), (1.089, .105), (1.089, .175), (1.068, .19), (1.068, .208), (1.085, .225), (1.08, .27), (1.035, .295), (0, .295)]
GROOVES = {4, 9, 13}

def srgb(c):
    return tuple(((v/255)/12.92 if v/255 <= .04045 else (((v/255)+.055)/1.055)**2.4) for v in c) + (1,)

def chrome(name, stops):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    geo = N("ShaderNodeNewGeometry"); dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L(geo.outputs["Normal"], dot.inputs[0]); dot.inputs[1].default_value = Vector((-.45, -.35, .82)).normalized()
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; L(dot.outputs["Value"], mr.inputs[0])
    ramp = N("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = el[i] if i < 2 else el.new(p)
        e.position, e.color = p, srgb(c)
    L(mr.outputs[0], ramp.inputs[0])
    em = N("ShaderNodeEmission"); L(ramp.outputs[0], em.inputs[0])
    o = N("ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])
    return m

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True
scene.render.filter_size = 1.2
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.quality = 94

silver = chrome("silver", [(0, (70,90,60)), (.3, (122,128,120)), (.48, (206,206,208)), (.6, (104,106,108)), (.74, (166,160,170)), (.88, (250,252,244)), (1, (172,182,166))])
dark = chrome("dark", [(0, (30,44,30)), (.55, (52,66,56)), (.85, (110,124,110)), (1, (70,84,72))])
hold = bpy.data.materials.new("hold"); hold.use_nodes = True
nt = hold.node_tree; nt.nodes.clear()
nt.links.new(nt.nodes.new("ShaderNodeHoldout").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])

SEG = 160
def revolve(name, profile, mats, matid, smooth=True):
    V, F, M = [], [], []
    for r, z in profile:
        V += [(r*math.cos(i*math.tau/SEG), z, r*math.sin(i*math.tau/SEG)) for i in range(SEG)]
    for k in range(len(profile)-1):
        for i in range(SEG):
            a, b = k*SEG+i, k*SEG+(i+1) % SEG
            F.append((a, b, b+SEG, a+SEG)); M.append(matid(k))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for m in mats: me.materials.append(m)
    for p, i in zip(me.polygons, M): p.material_index, p.use_smooth = i, smooth
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob

obs = [revolve("rim", PROFILE, [silver, dark], lambda k: 1 if k in GROOVES else 0),
       revolve("face", [(0, .004), (.985, .004)], [hold], lambda k: 0, False)]
cam = bpy.data.cameras.new("c"); cam.sensor_fit = "HORIZONTAL"
co = bpy.data.objects.new("c", cam); scene.collection.objects.link(co); scene.camera = co
co.location = (0, -DIST, 0); co.rotation_euler = (math.pi/2, 0, 0)
B = Matrix(((1,0,0),(0,0,1),(0,-1,0)))
for n, (cx, cy, s, rx, ry, rz) in POSES.items():
    R = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")
    for o in obs: o.matrix_world = (B @ R @ B.transposed()).to_4x4()
    size = int(math.ceil(s*1.5*SPAN/2))*2
    scene.render.resolution_x = scene.render.resolution_y = size
    cam.angle = 2*math.atan(size/(s*1.5)/2/DIST)
    scene.render.filepath = str(OUT / f"coin{n}.webp")
    bpy.ops.render.render(write_still=True)
