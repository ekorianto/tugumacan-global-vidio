# Pilot Blender DETAIL: segmen peredam Taipei 101, teknik Layout 3D GSSI
# Realisme dari tekstur prosedural/material/pencahayaan, bukan tambah mesh membabi buta:
# panel louver/seam/sekrup/label, panel kontrol layar menyala+tombol+lampu indikator,
# kain/metal brushed/worn paint, roughness/metalness per material, figur wajah/pose.
# Render: blender -b --factory-startup -P scene_peredam_detail.py -- --frames 150 --shadow 1
import bpy, math, os, sys, time
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/clips/pilot-blender-detail-20261231")
FPS = 30
def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
FRAMES = int(arg("--frames", "150"))
SHADOW = arg("--shadow", "1") == "1"
TAA = int(arg("--taa", "1"))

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
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = TAA
sc.eevee.use_shadows = SHADOW
try:
    sc.eevee.shadow_ray_count = 1
    sc.eevee.shadow_step_count = 4
except Exception:
    pass

# ---------- material dasar + tekstur prosedural (teknik GSSI) ----------
def base_mat(name, rgb, metallic=0.0, rough=0.45, emission=None, estr=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = estr
    m.diffuse_color = (*rgb, 1)
    return m

def tex_coord(nt, scale=(1, 1, 1)):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    return mp

def add_bump(nt, height_out, bsdf, strength=0.25, distance=0.02):
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = distance
    nt.links.new(height_out, bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])

def gold_plate_mat():
    """Pelat baja emas: brick texture = seam pelat + variasi warna per pelat + bump."""
    m = base_mat("gold_plate", (0.95, 0.62, 0.18), 0.85, 0.32)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (1.4, 1.4, 2.2))
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.inputs['Color1'].default_value = (0.98, 0.66, 0.20, 1)
    brick.inputs['Color2'].default_value = (0.88, 0.54, 0.14, 1)
    brick.inputs['Mortar'].default_value = (0.45, 0.30, 0.10, 1)
    brick.inputs['Scale'].default_value = 1.15
    brick.inputs['Mortar Size'].default_value = 0.02
    brick.inputs['Brick Width'].default_value = 0.95
    brick.inputs['Row Height'].default_value = 0.48
    nt.links.new(mp.outputs['Vector'], brick.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 6.0
    noise.inputs['Detail'].default_value = 4.0
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 0.22
    nt.links.new(brick.outputs['Color'], mix.inputs['Color1'])
    nt.links.new(noise.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    add_bump(nt, brick.outputs['Fac'], bsdf, 0.6, 0.03)
    # roughness bervariasi (worn): noise -> ramp -> roughness
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.22, 0.22, 0.22, 1)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1)
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    return m

def brushed_steel_mat(name="brushed_steel", tint=(0.62, 0.68, 0.72)):
    """Metal brushed: noise direntangkan vertikal jadi garis halus + bump tipis."""
    m = base_mat(name, tint, 0.9, 0.30)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (40.0, 40.0, 1.5))
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 6.0
    noise.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.20, 0.20, 0.20, 1)
    ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    add_bump(nt, noise.outputs['Fac'], bsdf, 0.15, 0.005)
    return m

def worn_paint_mat(name, rgb, worn=(0.16, 0.20, 0.22)):
    """Cat mesin worn: noise besar mengikis cat ke warna dasar gelap di tepi acak."""
    m = base_mat(name, rgb, 0.35, 0.42)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (2.5, 2.5, 2.5))
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5.0
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.75
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.62
    ramp.color_ramp.elements[0].color = (*rgb, 1)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*worn, 1)
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    add_bump(nt, noise.outputs['Fac'], bsdf, 0.2, 0.01)
    return m

def floor_tile_mat():
    """Lantai observasi: ubin checker krem/teal muda + nat + kilap poles."""
    m = base_mat("floor_tile", (0.94, 0.89, 0.78), 0.05, 0.28)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (0.55, 0.55, 0.55))
    chk = nt.nodes.new('ShaderNodeTexChecker')
    chk.inputs['Color1'].default_value = (0.96, 0.91, 0.80, 1)
    chk.inputs['Color2'].default_value = (0.82, 0.88, 0.86, 1)
    chk.inputs['Scale'].default_value = 5.0
    nt.links.new(mp.outputs['Vector'], chk.inputs['Vector'])
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.inputs['Color1'].default_value = (1, 1, 1, 1)
    brick.inputs['Color2'].default_value = (1, 1, 1, 1)
    brick.inputs['Mortar'].default_value = (0.55, 0.58, 0.55, 1)
    brick.inputs['Scale'].default_value = 2.5
    brick.inputs['Mortar Size'].default_value = 0.008
    brick.inputs['Brick Width'].default_value = 0.5
    brick.inputs['Row Height'].default_value = 0.5
    brick.offset = 0.0
    nt.links.new(mp.outputs['Vector'], brick.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1.0
    nt.links.new(chk.outputs['Color'], mix.inputs['Color1'])
    nt.links.new(brick.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    add_bump(nt, brick.outputs['Fac'], bsdf, 0.4, 0.01)
    return m

def hazard_mat():
    """Strip peringatan kuning-hitam di kaki peredam (wave texture diagonal)."""
    m = base_mat("hazard", (0.95, 0.75, 0.10), 0.1, 0.5)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (3.0, 3.0, 3.0))
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(45))
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.inputs['Scale'].default_value = 1.6
    wave.inputs['Distortion'].default_value = 0.0
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.95, 0.75, 0.10, 1)
    ramp.color_ramp.elements[1].position = 0.51
    ramp.color_ramp.elements[1].color = (0.08, 0.09, 0.10, 1)
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return m

def screen_mat():
    """Layar panel kontrol menyala: gelombang grafik cyan di latar gelap, emissive."""
    m = base_mat("screen", (0.02, 0.10, 0.14), 0.0, 0.25,
                 emission=(0.10, 0.75, 0.85), estr=1.6)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (1.0, 1.0, 1.0))
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = 7.0
    wave.inputs['Distortion'].default_value = 2.5
    wave.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.01, 0.06, 0.10, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.15, 0.95, 1.0, 1)
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return m

def vest_mat(name, rgb):
    """Rompi/kain: wave stripes reflektif + noise anyaman kain."""
    m = base_mat(name, rgb, 0.0, 0.65)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (1.0, 1.0, 3.0))
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'
    wave.inputs['Scale'].default_value = 1.1
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (*rgb, 1)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (0.78, 0.82, 0.82, 1)
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 60.0
    add_bump(nt, noise.outputs['Fac'], bsdf, 0.12, 0.003)
    return m

def city_window_mat():
    """Gedung kota di luar jendela: jendela menyala acak dari brick+noise, emissive."""
    m = base_mat("city", (0.35, 0.48, 0.55), 0.1, 0.6,
                 emission=(1.0, 0.85, 0.55), estr=0.7)
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coord(nt, (1.2, 1.2, 1.2))
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.inputs['Color1'].default_value = (1.0, 0.86, 0.58, 1)
    brick.inputs['Color2'].default_value = (0.30, 0.42, 0.50, 1)
    brick.inputs['Mortar'].default_value = (0.22, 0.32, 0.40, 1)
    brick.inputs['Scale'].default_value = 6.0
    brick.inputs['Mortar Size'].default_value = 0.03
    brick.inputs['Brick Width'].default_value = 0.22
    brick.inputs['Row Height'].default_value = 0.16
    brick.inputs['Bias'].default_value = -0.25
    nt.links.new(mp.outputs['Vector'], brick.inputs['Vector'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Emission Color'])
    return m

GOLD   = gold_plate_mat()
GOLD2  = worn_paint_mat("gold_seam", (0.82, 0.48, 0.12), worn=(0.50, 0.32, 0.10))
STEEL  = brushed_steel_mat()
CHROME = brushed_steel_mat("chrome_piston", (0.80, 0.86, 0.90))
DARK   = worn_paint_mat("dark_metal", (0.18, 0.24, 0.28))
TEAL   = worn_paint_mat("teal_paint", (0.10, 0.52, 0.52))
TEAL_D = worn_paint_mat("teal_dark", (0.06, 0.34, 0.38))
CREAM  = base_mat("cream", (0.96, 0.90, 0.78), 0.0, 0.6)
CYAN   = base_mat("cyan_glow", (0.15, 0.80, 0.85), 0.2, 0.3, emission=(0.1, 0.7, 0.8), estr=0.8)
RUBBER = base_mat("rubber_seal", (0.05, 0.06, 0.07), 0.0, 0.85)
RED    = base_mat("red_label", (0.85, 0.16, 0.14), 0.1, 0.45)
WHITE  = base_mat("white_label", (0.97, 0.97, 0.95), 0.0, 0.5)
FLOOR  = floor_tile_mat()
HAZARD = hazard_mat()
SCREEN = screen_mat()
CITY   = city_window_mat()
SKIN   = base_mat("skin", (0.95, 0.74, 0.58), 0.0, 0.55)
SKIN2  = base_mat("skin2", (0.80, 0.58, 0.42), 0.0, 0.55)
HAIR   = base_mat("hair", (0.10, 0.08, 0.07), 0.0, 0.7)
PANTS  = vest_mat("pants_fabric", (0.20, 0.26, 0.46))
SHOE   = base_mat("shoe", (0.12, 0.12, 0.14), 0.0, 0.6)

# ---------- helper geometri ----------
def link(obj, material=None, parent=None):
    if material: obj.data.materials.append(material)
    if parent: obj.parent = parent
    return obj

def cube(name, loc, scale, material, parent=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = o.modifiers.new("bev", 'BEVEL'); mod.width = bevel; mod.segments = 2
    return link(o, material, parent)

def cyl(name, loc, radius, depth, material, parent=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    return link(o, material, parent)

def sphere(name, loc, radius, material, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=48, ring_count=32)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    return link(o, material, parent)

def torus(name, loc, major, minor, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=12)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    return link(o, material, parent)

def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.location = loc
    bpy.context.collection.objects.link(e); return e

def beam_between(name, p1, p2, radius, material, parent=None, verts=16):
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2; d = p2 - p1
    o = cyl(name, tuple(mid), radius, d.length, material, parent, verts=verts)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

def hose(name, points, radius, material):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(material)
    return o

# ---- latar: langit pastel golden hour + lantai ubin + rangka + jendela kota ----
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.87, 0.88, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.32

cube("floor", (0, 0, -0.15), (7.5, 7.5, 0.15), FLOOR)
torus("floor_ring", (0, 0, 0.03), 4.6, 0.05, TEAL)
cyl("hazard_ring", (0, 0, 0.012), 3.85, 0.024, HAZARD, verts=64)
cyl("inner_disc", (0, 0, 0.02), 3.45, 0.03, FLOOR, verts=64)

for sx in (-1, 1):
    for sy in (-1, 1):
        cube("column", (5.8*sx, 5.8*sy, 5.5), (0.30, 0.30, 5.5), TEAL_D, bevel=0.03)
        for z in (2.2, 5.5, 8.8):  # seam panel kolom + sekrup
            cube("column_seam", (5.8*sx, 5.8*sy, z), (0.325, 0.325, 0.045), STEEL)
for z in (9.0, 11.0):
    for sx in (-1, 1):
        cube("beam_x", (5.8*sx, 0, z), (0.18, 5.8, 0.18), TEAL)
        cube("beam_y", (0, 5.8*sx, z), (5.8, 0.18, 0.18), TEAL)
# dinding belakang: mullion jendela + kota mini menyala di luar
for i in range(7):
    x = -5.4 + i * 1.8
    cube("mullion_v", (x, 5.78, 5.6), (0.055, 0.07, 5.4), TEAL_D)
for z in (2.4, 5.6, 8.8):
    cube("mullion_h", (0, 5.78, z), (5.8, 0.07, 0.055), TEAL_D)
import random
random.seed(7)
for i in range(14):
    x = -9.5 + i * 1.45 + random.uniform(-0.2, 0.2)
    h = random.uniform(2.2, 6.5)
    cube("city_bldg", (x, 9.5 + random.uniform(0, 2.5), h / 2),
         (random.uniform(0.45, 0.7), 0.6, h / 2), CITY)

# ---- bola emas pelat + kabel: grup pendulum ----
pivot = empty("pivot", (0, 0, 11.0))
ball_grp = empty("ball_grp", (0, 0, -4.6)); ball_grp.parent = pivot
ball = sphere("ball", (0, 0, 0), 2.2, GOLD, ball_grp)
torus("equator", (0, 0, 0), 2.2, 0.05, GOLD2, ball_grp)
for i in range(5):
    z = -1.6 + i * 0.8
    r = math.sqrt(max(2.2**2 - z**2, 0.01))
    torus("seam", (0, 0, z), r, 0.024, GOLD2, ball_grp)
for i in range(8):
    a = i * math.pi / 4
    torus("vseam", (0, 0, 0), 2.2, 0.024, GOLD2, ball_grp, rot=(math.pi/2, 0, a))
for i in range(24):  # baut equator heksagonal
    a = i * math.pi / 12
    cyl("bolt", (2.25*math.cos(a), 2.25*math.sin(a), 0), 0.06, 0.07, STEEL, ball_grp,
        rot=(math.pi/2, 0, -a), verts=6)
torus("bumper", (0, 0, -1.15), 2.55, 0.09, STEEL, ball_grp)
torus("anchor", (0, 0, 0), 1.1, 0.10, STEEL, pivot)
cyl("anchor_hub", (0, 0, 0.25), 0.34, 0.5, DARK, pivot)
for i in range(8):
    a = i * math.pi / 4
    beam_between("cable", (1.1*math.cos(a), 1.1*math.sin(a), 0),
                 (1.55*math.cos(a), 1.55*math.sin(a), -3.1), 0.035, DARK, pivot, verts=10)
    sphere("cable_socket", (1.55*math.cos(a), 1.55*math.sin(a), -3.1), 0.09, STEEL, pivot)

# ---- 8 peredam hidrolik detail ----
dampers = []
for i in range(8):
    a = i * math.pi / 4 + math.pi / 8
    ca, sa = math.cos(a), math.sin(a)
    base = Vector((3.1*ca, 3.1*sa, 0.35))
    cube("damper_foot", tuple(base + Vector((0, 0, -0.2))), (0.46, 0.46, 0.18), DARK, bevel=0.03)
    for dx in (-0.32, 0.32):  # baut kaki
        for dy in (-0.32, 0.32):
            cyl("foot_bolt", tuple(base + Vector((dx, dy, -0.08))), 0.045, 0.09, STEEL, verts=6)
    top_fixed = base + Vector((-0.55*ca, -0.55*sa, 1.5))
    beam_between("damper_body", tuple(base), tuple(top_fixed), 0.22, TEAL_D, verts=28)
    # ring penguat + seal karet + collar baja di ujung silinder
    for t, r, m in ((0.25, 0.245, TEAL), (0.55, 0.245, TEAL), (0.80, 0.26, RUBBER), (0.92, 0.27, STEEL)):
        p = base.lerp(top_fixed, t)
        ring = beam_between("damper_ring", tuple(base.lerp(top_fixed, t - 0.035)),
                            tuple(base.lerp(top_fixed, t + 0.035)), r, m, verts=28)
    # label peringatan merah-putih di badan silinder menghadap keluar
    lp = base.lerp(top_fixed, 0.45) + Vector((0.24*ca, 0.24*sa, 0))
    cube("damper_label", tuple(lp), (0.02, 0.20, 0.13), WHITE, rot=(0, 0, -a))
    cube("damper_label_red", tuple(lp + Vector((0.012*ca, 0.012*sa, 0.07))),
         (0.02, 0.20, 0.045), RED, rot=(0, 0, -a))
    # selang hidrolik dari kaki ke manifold lantai
    hose("hose", [tuple(base + Vector((0.15*ca, 0.15*sa, -0.15))),
                  (3.75*ca, 3.75*sa, 0.10), (4.35*ca, 4.35*sa, 0.10)], 0.045, RUBBER)
    piston = cyl("piston", (0, 0, 0), 0.115, 1.0, CHROME, verts=20)
    rod_eye = sphere("rod_eye", (0, 0, 0), 0.16, STEEL)
    dampers.append((a, top_fixed, piston, rod_eye))
# manifold ring lantai tempat selang bermuara
torus("manifold", (0, 0, 0.10), 4.35, 0.07, DARK)

# ---- panel kontrol menyala (identitas mesin ala GSSI) ----
panel = empty("panel", (3.35, -4.35, 0))
panel.rotation_euler = (0, 0, math.radians(28))
cube("panel_body", (0, 0, 0.85), (0.55, 0.22, 0.85), TEAL_D, panel, bevel=0.04)
cube("panel_face", (0, -0.20, 1.02), (0.48, 0.045, 0.62), DARK, panel, bevel=0.02)
cube("panel_screen", (0, -0.255, 1.28), (0.38, 0.02, 0.30), SCREEN, panel)
lamps = []
for j, col in enumerate([(0.2, 0.95, 0.35), (1.0, 0.75, 0.15), (0.95, 0.25, 0.2)]):
    lm = base_mat(f"lamp{j}", col, 0.0, 0.3, emission=col, estr=2.2)
    sphere("lamp", (-0.30 + j * 0.30, -0.26, 0.82), 0.055, lm, panel)
    lamps.append(lm)
for j in range(4):  # tombol
    cyl("button", (-0.33 + j * 0.22, -0.26, 0.60), 0.05, 0.05,
        [RED, CYAN, WHITE, TEAL][j], panel, rot=(math.pi/2, 0, 0), verts=16)
# gauge tekanan + jarum berputar mengikuti ayunan
cyl("gauge", (0.32, -0.26, 1.28), 0.14, 0.05, WHITE, panel, rot=(math.pi/2, 0, 0), verts=28)
torus("gauge_rim", (0.32, -0.29, 1.28), 0.14, 0.022, STEEL, panel)
needle = cube("needle", (0.32, -0.30, 1.28), (0.012, 0.012, 0.11), RED, panel)
needle.rotation_mode = 'XYZ'
for sx in (-0.42, 0.42):  # kaki panel
    cube("panel_leg", (sx, 0, 0.12), (0.07, 0.16, 0.12), DARK, panel)

# ---- figur detail pose/variasi ----
def person(x, y, vest_rgb, skin, pose, face_ang):
    g = empty("person", (x, y, 0)); g.rotation_euler = (0, 0, face_ang)
    vest = vest_mat("vest", vest_rgb)
    for sx in (-0.11, 0.11):  # kaki terpisah + sepatu
        cyl("leg", (sx, 0, 0.40), 0.085, 0.80, PANTS, g, verts=12)
        cube("shoe", (sx, -0.07, 0.05), (0.09, 0.17, 0.05), SHOE, g, bevel=0.02)
    cyl("torso", (0, 0, 1.12), 0.21, 0.62, vest, g, verts=20)
    sphere("head", (0, 0, 1.68), 0.19, skin, g)
    sphere("hair", (0, 0.035, 1.76), 0.195, HAIR, g, scale=(1, 1, 0.82))
    for sx in (-0.07, 0.07):  # mata
        sphere("eye", (sx, -0.175, 1.70), 0.022, HAIR, g)
    if pose == "point":  # satu tangan menunjuk bola, satu di pinggang
        beam_between("arm_r", (0.24, 0, 1.34), (0.52, -0.18, 1.95), 0.065, vest, g, verts=10)
        sphere("hand_r", (0.54, -0.19, 1.98), 0.07, skin, g)
        beam_between("arm_l", (-0.24, 0, 1.34), (-0.34, 0.05, 0.95), 0.065, vest, g, verts=10)
        sphere("hand_l", (-0.34, 0.05, 0.92), 0.07, skin, g)
    elif pose == "rail":  # dua tangan di railing
        for sx in (-1, 1):
            beam_between("arm", (0.24*sx, 0, 1.34), (0.30*sx, -0.42, 1.06), 0.065, vest, g, verts=10)
            sphere("hand", (0.30*sx, -0.44, 1.05), 0.07, skin, g)
    else:  # pegang tablet/panel
        for sx in (-1, 1):
            beam_between("arm", (0.24*sx, 0, 1.34), (0.16*sx, -0.34, 1.02), 0.065, vest, g, verts=10)
            sphere("hand", (0.16*sx, -0.35, 1.00), 0.07, skin, g)
        cube("tablet", (0, -0.38, 1.06), (0.20, 0.02, 0.15), SCREEN, g,
             rot=(math.radians(-25), 0, 0))
    return g
person(-3.3, -3.1, (0.10, 0.65, 0.60), SKIN, "point", math.radians(35))
person(4.0, -0.7, (0.95, 0.55, 0.25), SKIN2, "rail", math.radians(-70))
person(-4.35, 1.6, (0.85, 0.30, 0.35), SKIN, "tablet", math.radians(65))

# railing observasi dua tingkat
for z, r in ((1.05, 0.035), (0.58, 0.025)):
    torus("rail", (0, 0, z), 4.15, r, STEEL)
for i in range(24):
    a = i * math.pi / 12
    cyl("rail_post", (4.15*math.cos(a), 4.15*math.sin(a), 0.52), 0.028, 1.05, STEEL, verts=8)

# ---- pencahayaan kontras lembut golden hour ----
def light(name, typ, loc, energy, color=(1, 0.9, 0.75), rot=(0, 0, 0)):
    d = bpy.data.lights.new(name, typ); d.energy = energy; d.color = color
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o); return o
sun = light("sun", 'SUN', (6, -4, 12), 3.2, rot=(math.radians(52), 0, math.radians(35)))
sun.data.angle = math.radians(4)
light("fill", 'AREA', (-7, -6, 7), 380, color=(0.85, 0.93, 1.0),
      rot=(math.radians(65), 0, math.radians(-40)))
light("rim", 'POINT', (0, 6.5, 8.5), 260, color=(1.0, 0.82, 0.55))

# ---- kamera orbit terkunci peredam/bola bawah ----
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 30
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam)
sc.camera = cam
target = empty("cam_target", (0, 0, 3.4))
con = cam.constraints.new('TRACK_TO'); con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'

# ---- animasi ----
for f in range(1, FRAMES + 1):
    t = (f - 1) / FPS
    swing = math.radians(4.2) * math.sin(2 * math.pi * t / 3.4)
    pivot.rotation_euler = (swing * 0.45, swing, 0)
    pivot.keyframe_insert("rotation_euler", frame=f)
    bx = 4.6 * math.sin(swing); by = -4.6 * math.sin(swing * 0.45)
    bz = 11.0 - 4.6 * math.cos(swing)
    for a, top_fixed, piston, rod_eye in dampers:
        attach = Vector((bx + 1.7*math.cos(a), by + 1.7*math.sin(a), bz - 1.55))
        d = attach - top_fixed
        piston.location = top_fixed + d / 2
        piston.scale = (1, 1, d.length)
        piston.rotation_mode = 'QUATERNION'
        piston.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        piston.keyframe_insert("location", frame=f)
        piston.keyframe_insert("scale", frame=f)
        piston.keyframe_insert("rotation_quaternion", frame=f)
        rod_eye.location = attach
        rod_eye.keyframe_insert("location", frame=f)
    # jarum gauge + lampu indikator mengikuti ayunan
    needle.rotation_euler = (0, math.radians(55) * math.sin(2 * math.pi * t / 3.4), 0)
    needle.keyframe_insert("rotation_euler", frame=f)
    for j, lm in enumerate(lamps):
        bsdf = lm.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Emission Strength"].default_value = 2.6 if (f // 15 + j) % 3 == 0 else 0.5
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    ang = math.radians(-38 + 30 * (f - 1) / max(FRAMES - 1, 1))
    rad = 12.5 - 1.6 * (f - 1) / max(FRAMES - 1, 1)
    cam.location = (rad * math.sin(ang), -rad * math.cos(ang),
                    4.6 + 0.9 * (f - 1) / max(FRAMES - 1, 1))
    cam.keyframe_insert("location", frame=f)

print(f"OBJECTS={len(bpy.data.objects)} SHADOW={SHADOW} TAA={TAA}")
t0 = time.time()
bpy.ops.render.render(animation=True)
print(f"RENDER_SECONDS={time.time()-t0:.1f} FRAMES={FRAMES} SHADOW={SHADOW} TAA={TAA}")
