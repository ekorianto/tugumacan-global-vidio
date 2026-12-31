# Pilot Blender: segmen peredam hidrolik Taipei 101 (standar pastel miniatur v6)
# Render headless: blender -b --factory-startup -P scene_peredam.py
import bpy, math, os, sys, time
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/clips/pilot-blender-peredam-20261231")
FPS = 30
FRAMES = int(sys.argv[sys.argv.index("--frames") + 1]) if "--frames" in sys.argv else 150
ENGINE = sys.argv[sys.argv.index("--engine") + 1] if "--engine" in sys.argv else "EEVEE"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(OUT, "frames", "f_")
os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
sc.view_settings.view_transform = 'Standard'

if ENGINE == "EEVEE":
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 1
    sc.eevee.use_shadows = False
elif ENGINE == "WORKBENCH":
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = True
    sc.display.shading.background_type = 'VIEWPORT'
    sc.display.shading.background_color = (0.78, 0.88, 0.90)
else:
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 8
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True

def mat(name, rgb, metallic=0.0, rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

GOLD   = mat("gold",   (0.95, 0.62, 0.18), 0.85, 0.30)
GOLD2  = mat("gold2",  (0.85, 0.50, 0.12), 0.85, 0.38)
STEEL  = mat("steel",  (0.62, 0.68, 0.72), 0.9, 0.28)
DARK   = mat("dark",   (0.16, 0.22, 0.26), 0.6, 0.45)
TEAL   = mat("teal",   (0.13, 0.55, 0.55), 0.1, 0.35)
TEAL_D = mat("teald",  (0.07, 0.36, 0.40), 0.1, 0.4)
CREAM  = mat("cream",  (0.96, 0.90, 0.78), 0.0, 0.6)
CYAN   = mat("cyan",   (0.15, 0.80, 0.85), 0.2, 0.3)
SKIN   = mat("skin",   (0.95, 0.76, 0.60), 0.0, 0.6)
SHIRT  = mat("shirt",  (0.10, 0.65, 0.60), 0.0, 0.6)
PANTS  = mat("pants",  (0.20, 0.25, 0.45), 0.0, 0.6)

def link(obj, material=None, parent=None):
    if material: obj.data.materials.append(material)
    if parent: obj.parent = parent
    return obj

def cube(name, loc, scale, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return link(o, material, parent)

def cyl(name, loc, radius, depth, material, parent=None, rot=(0,0,0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    return link(o, material, parent)

def sphere(name, loc, radius, material, parent=None, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=48, ring_count=32)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    return link(o, material, parent)

def torus(name, loc, major, minor, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=12)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    return link(o, material, parent)

def empty(name, loc=(0,0,0)):
    e = bpy.data.objects.new(name, None); e.location = loc
    bpy.context.collection.objects.link(e); return e

def beam_between(name, p1, p2, radius, material, parent=None):
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2; d = p2 - p1
    o = cyl(name, tuple(mid), radius, d.length, material, parent, verts=12)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return o

# ---- latar: langit pastel + lantai observasi + rangka menara teal ----
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.88, 0.90, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.35

cube("floor", (0, 0, -0.15), (7, 7, 0.15), CREAM)
torus("floor_ring", (0, 0, 0.03), 4.6, 0.05, TEAL)
for sx in (-1, 1):
    for sy in (-1, 1):
        cube("column", (5.8*sx, 5.8*sy, 5.5), (0.28, 0.28, 5.5), TEAL_D)
for z in (9.0, 11.0):
    for sx in (-1, 1):
        cube("beam_x", (5.8*sx, 0, z), (0.18, 5.8, 0.18), TEAL)
        cube("beam_y", (0, 5.8*sx, z), (5.8, 0.18, 0.18), TEAL)
# panel kaca teal transparan belakang
glass = mat("glass", (0.45, 0.80, 0.82), 0.0, 0.1)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
cube("glass_back", (0, 5.8, 5.6), (5.8, 0.05, 5.4), mat("backwall", (0.72, 0.85, 0.86), 0.0, 0.7))

# ---- bola emas + kabel: grup pendulum berayun ----
pivot = empty("pivot", (0, 0, 11.0))
ball_grp = empty("ball_grp", (0, 0, -4.6)); ball_grp.parent = pivot
ball = sphere("ball", (0, 0, 0), 2.2, GOLD, ball_grp)
torus("equator", (0, 0, 0), 2.2, 0.045, GOLD2, ball_grp)
for i in range(5):  # seam pelat horizontal
    z = -1.6 + i * 0.8
    r = math.sqrt(max(2.2**2 - z**2, 0.01))
    torus("seam", (0, 0, z), r, 0.022, GOLD2, ball_grp)
for i in range(8):  # seam vertikal
    a = i * math.pi / 4
    torus("vseam", (0, 0, 0), 2.2, 0.022, GOLD2, ball_grp, rot=(math.pi/2, 0, a))
for i in range(24):  # baut equator
    a = i * math.pi / 12
    sphere("bolt", (2.24*math.cos(a), 2.24*math.sin(a), 0), 0.055, STEEL, ball_grp)
torus("bumper", (0, 0, -1.15), 2.55, 0.09, STEEL, ball_grp)
# kabel dari anchor atas ke bola (ikut pivot)
torus("anchor", (0, 0, 0), 1.1, 0.09, STEEL, pivot)
for i in range(8):
    a = i * math.pi / 4
    beam_between("cable", (1.1*math.cos(a), 1.1*math.sin(a), 0),
                 (1.55*math.cos(a), 1.55*math.sin(a), -3.1), 0.035, DARK, pivot)

# ---- 8 peredam hidrolik: silinder tetap di lantai, piston mengikuti bola ----
dampers = []
for i in range(8):
    a = i * math.pi / 4 + math.pi / 8
    base = Vector((3.1*math.cos(a), 3.1*math.sin(a), 0.35))
    cube("damper_foot", tuple(base + Vector((0,0,-0.2))), (0.42, 0.42, 0.18), DARK)
    # silinder miring ke arah bola
    top_fixed = base + Vector((-0.55*math.cos(a), -0.55*math.sin(a), 1.5))
    beam_between("damper_body", tuple(base), tuple(top_fixed), 0.21, TEAL_D)
    beam_between("damper_collar", tuple(base.lerp(top_fixed, 0.82)), tuple(top_fixed), 0.26, STEEL)
    # piston: silinder dari collar ke titik di bawah bola, dianimasikan per frame
    piston = cyl("piston", (0, 0, 0), 0.11, 1.0, CYAN, verts=16)
    dampers.append((a, top_fixed, piston))

# ---- figur manusia kecil skala ----
def person(x, y, shirt):
    g = empty("person", (x, y, 0))
    cyl("legs", (0, 0, 0.42), 0.16, 0.84, PANTS, g)
    cyl("torso", (0, 0, 1.12), 0.20, 0.62, shirt, g)
    sphere("head", (0, 0, 1.68), 0.19, SKIN, g)
    return g
person(3.9, -2.6, SHIRT); person(-3.9, -2.2, mat("shirt2", (0.95, 0.55, 0.25)))
person(4.1, 1.8, mat("shirt3", (0.85, 0.30, 0.35)))

# railing observasi
torus("rail", (0, 0, 1.05), 4.15, 0.035, STEEL)
for i in range(16):
    a = i * math.pi / 8
    cyl("rail_post", (4.15*math.cos(a), 4.15*math.sin(a), 0.52), 0.03, 1.05, STEEL, verts=8)

# ---- cahaya lembut golden hour ----
def light(name, typ, loc, energy, color=(1, 0.9, 0.75), rot=(0,0,0)):
    d = bpy.data.lights.new(name, typ); d.energy = energy; d.color = color
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o); return o
light("sun", 'SUN', (6, -4, 12), 2.4, rot=(math.radians(52), 0, math.radians(35)))
light("fill", 'AREA', (-7, -6, 7), 450, color=(0.85, 0.93, 1.0), rot=(math.radians(65), 0, math.radians(-40)))

# ---- kamera orbit terkunci ke peredam/bola bawah ----
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 30
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam)
sc.camera = cam
target = empty("cam_target", (0, 0, 3.4))
con = cam.constraints.new('TRACK_TO'); con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'

# ---- animasi: ayunan bola + piston memompa + kamera orbit ----
for f in range(1, FRAMES + 1):
    t = (f - 1) / FPS
    swing = math.radians(4.2) * math.sin(2 * math.pi * t / 3.4)   # periode ayun 3,4 dtk
    pivot.rotation_euler = (swing * 0.45, swing, 0)
    pivot.keyframe_insert("rotation_euler", frame=f)
    # posisi bola dunia (pendulum panjang 4,6)
    bx = 4.6 * math.sin(swing); by = -4.6 * math.sin(swing * 0.45)
    bz = 11.0 - 4.6 * math.cos(swing)
    for a, top_fixed, piston in dampers:
        attach = Vector((bx + 1.7*math.cos(a), by + 1.7*math.sin(a), bz - 1.55))
        d = attach - top_fixed
        piston.location = top_fixed + d / 2
        piston.scale = (1, 1, d.length)
        piston.rotation_mode = 'QUATERNION'
        piston.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
        piston.keyframe_insert("location", frame=f)
        piston.keyframe_insert("scale", frame=f)
        piston.keyframe_insert("rotation_quaternion", frame=f)
    ang = math.radians(-38 + 30 * (f - 1) / (FRAMES - 1))  # orbit 30 derajat
    rad = 12.5 - 1.6 * (f - 1) / (FRAMES - 1)              # dolly masuk pelan
    cam.location = (rad * math.sin(ang), -rad * math.cos(ang), 4.6 + 0.9 * (f - 1) / (FRAMES - 1))
    cam.keyframe_insert("location", frame=f)

t0 = time.time()
bpy.ops.render.render(animation=True)
print(f"RENDER_SECONDS={time.time()-t0:.1f} ENGINE={ENGINE} FRAMES={FRAMES}")
