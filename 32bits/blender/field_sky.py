"""blender -b -P field_sky.py -- out.png [samples]
Volumetric cumulus clouds in the sky plate's framing (1620x640, rendered at 1.5x), transparent behind."""
import bpy, bmesh, math, os, random, sys
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out, samples = os.path.abspath(args[0]), int(args[1]) if len(args) > 1 else 128

# name: (flat base y, density, displacement, [(x, y, radius)]) in sky-plate pixels
CLOUDS = {
    "big": (368, 7.0, 0.2, [(957, 94, 62), (903, 116, 52), (895, 162, 52), (945, 165, 55), (855, 188, 38), (1003, 80, 42), (868, 140, 34), (975, 140, 66), (1040, 160, 55), (1137, 182, 56), (1185, 215, 40), (1095, 200, 62),
                            (1000, 225, 90), (905, 252, 74), (1185, 305, 50), (1140, 292, 70), (1215, 335, 30), (1070, 295, 85), (975, 290, 88), (880, 305, 68),
                            (800, 298, 58), (750, 325, 48), (712, 335, 32), (682, 345, 20), (835, 340, 40), (1010, 335, 55), (1110, 340, 45)]),
    "left": (362, 7.0, 0.16, [(303, 256, 42), (325, 246, 32), (270, 296, 46), (348, 288, 44), (385, 322, 36), (228, 322, 34), (190, 345, 22), (300, 322, 46), (408, 345, 18), (255, 335, 32), (340, 335, 36)]),
    "wisp": (220, 9.0, 0.09, [(1240, 208, 15), (1268, 201, 21), (1298, 194, 28), (1335, 185, 33), (1368, 181, 28), (1398, 188, 33), (1432, 195, 28), (1464, 204, 21), (1492, 210, 13), (1290, 208, 22), (1325, 208, 24), (1362, 207, 26), (1400, 208, 25), (1440, 209, 20)]),
    "low": (575, 7.0, 0.18, [(1428, 492, 36), (1455, 466, 30), (1488, 505, 38), (1532, 512, 36), (1580, 520, 44), (1625, 515, 40), (1470, 545, 55), (1540, 550, 55), (1600, 552, 55), (1420, 540, 36)]),
}

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices: d.use = True
s.cycles.device = "GPU"
s.cycles.samples = samples
s.cycles.use_denoising = True
s.cycles.max_bounces = 12
s.cycles.volume_bounces = 10
s.cycles.volume_step_rate = 0.5
s.render.film_transparent = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA"
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = 2430, 960
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.58, 1.0, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.75

def link(o):
    s.collection.objects.link(o); return o

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 5.0; sun.color = (1.0, 0.95, 0.88)
link(bpy.data.objects.new("sun", sun)).rotation_euler = Vector((-0.62, -0.42, 0.66)).to_track_quat("Z", "Y").to_euler()
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 16.2
o = link(bpy.data.objects.new("c", cam)); o.location = (0, -20, 0); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o

r = random.Random(4)
for name, (base, density, disp, balls) in CLOUDS.items():
    bm = bmesh.new()
    def ball(c, rad):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rad, matrix=Matrix.Translation(c))
    for x, y, rad in balls:
        c = Vector(((x - 810) / 100, r.uniform(-0.45, 0.45) * rad / 100, (320 - y) / 100))
        ball(c, rad / 100)
        for _ in range(9):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1) - 0.4, abs(r.gauss(0, 1)) * 0.8)).normalized()
            ball(c + d * rad / 100 * r.uniform(0.72, 0.95), rad / 100 * r.uniform(0.2, 0.42))
    floor = (320 - base) / 100
    for v in bm.verts:
        if v.co.z < floor: v.co.z = floor + (v.co.z - floor) * 0.05
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    src = link(bpy.data.objects.new(name + "-mesh", me))
    remesh = src.modifiers.new("r", "REMESH"); remesh.mode = "VOXEL"; remesh.voxel_size = 0.04
    for size, strength in ((0.55, disp), (0.18, disp * 0.45)):
        tex = bpy.data.textures.new(f"{name}{size}", "CLOUDS"); tex.noise_scale = size; tex.noise_depth = 3
        m = src.modifiers.new("d", "DISPLACE"); m.texture = tex; m.strength = strength; m.mid_level = 0.5; m.texture_coords = "GLOBAL"
    src.hide_render = True
    vol = bpy.data.volumes.new(name)
    v = link(bpy.data.objects.new(name, vol))
    m = v.modifiers.new("m", "MESH_TO_VOLUME"); m.object = src; m.density = 1.0; m.resolution_mode = "VOXEL_SIZE"; m.voxel_size = 0.025
    tex = bpy.data.textures.new(name + "v", "CLOUDS"); tex.noise_scale = 0.22; tex.noise_depth = 2; tex.cloud_type = "COLOR"
    d = v.modifiers.new("w", "VOLUME_DISPLACE"); d.texture = tex; d.strength = disp * 0.5; d.texture_map_mode = "GLOBAL"
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    N.clear()
    pv = N.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.99, 0.99, 0.995, 1)
    pv.inputs["Density"].default_value = density
    pv.inputs["Anisotropy"].default_value = 0.2
    L.new(pv.outputs[0], N.new("ShaderNodeOutputMaterial").inputs["Volume"])
    vol.materials.append(mat)
s.render.filepath = out
bpy.ops.render.render(write_still=True)
