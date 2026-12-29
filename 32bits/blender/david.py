import bpy, sys, math, mathutils

args = sys.argv[sys.argv.index("--") + 1:]
stl, outdir, samples, res = args[0], args[1], int(args[2]), int(args[3])
poses = [tuple(float(v) for v in p.split(",")) for p in args[4:]]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=stl)
obj = bpy.context.selected_objects[0]
bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
obj.location = (0, 0, 0)
size = max(obj.dimensions)
obj.scale = (2 / size,) * 3
bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)

mat = bpy.data.materials.new("plaster")
mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.72, 0.72, 0.72, 1)
b.inputs["Roughness"].default_value = 0.75
obj.data.materials.clear()
obj.data.materials.append(mat)

scene = bpy.context.scene
cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
cam.ortho_scale = 3.0
co = bpy.data.objects.new("cam", cam)
co.location = (0, -6, 0)
co.rotation_euler = (math.radians(90), 0, 0)
scene.collection.objects.link(co)
scene.camera = co

def sun(direction, strength, angle):
    light = bpy.data.lights.new("sun", "SUN")
    light.energy, light.angle = strength, math.radians(angle)
    o = bpy.data.objects.new("sun", light)
    o.rotation_euler = mathutils.Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(o)

sun((0.35, -0.75, 0.6), 3.0, 25)
sun((-0.8, -0.5, 0.1), 0.6, 60)
world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 0.22
scene.world = world

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.samples = samples
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = res
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.color_mode = "RGBA"

for i, (yaw, pitch, roll) in enumerate(poses):
    obj.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    scene.render.filepath = f"{outdir}/p{i:02d}.png"
    bpy.ops.render.render(write_still=True)
