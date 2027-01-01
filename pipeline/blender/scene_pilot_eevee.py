# Pilot Eevee upgrade: segmen silinder boom excavator 5 dtk (150 frame @30fps)
# Basis scene v6 seg5; upgrade: HDRI Poly Haven CC0 2K (cahaya+refleksi, latar
# kamera gelap via Light Path), tekstur PBR CC0 tanah+metal, bevel tepi,
# raytracing + Fast GI, TAA dari env PILOT_TAA, latar gelap + rim light.
# blender -b --factory-startup -P scene_pilot_eevee.py -- --start 1 --end 150
import bpy, math, os, sys, random, time
from mathutils import Vector
BASE = os.path.expanduser("~/workspace/clips/pilot-eevee-upgrade-20270101")
ASSETS = os.path.join(BASE, "assets")
def arg(n, d=None): return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
START = int(arg("--start", "1")); END = int(arg("--end", "150"))
TAA = int(os.environ.get("PILOT_TAA", "64"))
RAY = os.environ.get("PILOT_RAY", "1") == "1"
SHADOW = os.environ.get("PILOT_SHADOW", "0") == "1"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 150; sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 900, 1600
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
sc.eevee.taa_render_samples = TAA
sc.eevee.use_raytracing = RAY
try:
    sc.eevee.ray_tracing_method = 'SCREEN'
except Exception: pass
sc.eevee.use_fast_gi = True
try:
    sc.eevee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'
except Exception: pass
sc.eevee.use_shadows = SHADOW
for p, v in (('shadow_ray_count', 1), ('shadow_step_count', 6), ('shadow_resolution_scale', 0.5)):
    try: setattr(sc.eevee, p, v)
    except Exception: pass

# --- World: HDRI untuk cahaya/refleksi, latar kamera gelap bersih ---
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
mix = nt.nodes.new('ShaderNodeMixShader')
lp = nt.nodes.new('ShaderNodeLightPath')
bg_hdri = nt.nodes.new('ShaderNodeBackground'); bg_hdri.inputs[1].default_value = 0.5
bg_dark = nt.nodes.new('ShaderNodeBackground')
bg_dark.inputs[0].default_value = (0.012, 0.02, 0.035, 1); bg_dark.inputs[1].default_value = 1.0
env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(os.path.join(ASSETS, "kloppenheim_06_puresky_2k.hdr"))
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(35))
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
nt.links.new(env.outputs['Color'], bg_hdri.inputs['Color'])
nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
nt.links.new(bg_hdri.outputs['Background'], mix.inputs[1])
nt.links.new(bg_dark.outputs['Background'], mix.inputs[2])
nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

def mat(name, rgb, met=0.0, rough=0.5, emis=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m

def pbr_mat(name, tex, scale=1.0, tint=None, met=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = met
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex_node(suffix, noncolor=False):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(ASSETS, f"{tex}_{suffix}_2k.jpg"))
        if noncolor: n.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    diff = tex_node('diff')
    if tint:
        mixc = nt.nodes.new('ShaderNodeMixRGB'); mixc.blend_type = 'MULTIPLY'
        mixc.inputs['Fac'].default_value = 1.0; mixc.inputs[2].default_value = (*tint, 1)
        nt.links.new(diff.outputs['Color'], mixc.inputs[1])
        nt.links.new(mixc.outputs['Color'], b.inputs['Base Color'])
    else:
        nt.links.new(diff.outputs['Color'], b.inputs['Base Color'])
    rough = tex_node('rough', True)
    nt.links.new(rough.outputs['Color'], b.inputs['Roughness'])
    nor = tex_node('nor_gl', True)
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.9
    nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

def worn_paint(name, rgb, rough=0.38):
    # cat metalik worn: noise mengotori warna + roughness + bump halus
    m = mat(name, rgb, 0.55, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.55, 0.55, 0.55)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0
    nz.inputs['Detail'].default_value = 5.0; nz.inputs['Roughness'].default_value = 0.75
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    dark = tuple(c * 0.55 for c in rgb)
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*rgb, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    bp.inputs['Distance'].default_value = 0.015
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

YEL = worn_paint("yel", (0.95, 0.38, 0.01))
YEL2 = worn_paint("yel2", (0.72, 0.36, 0.02), 0.45)
TEAL = worn_paint("teal", (0.02, 0.28, 0.32), 0.42)
DARK = mat("dark", (0.10, 0.12, 0.14), 0.6, 0.45)
STEEL = pbr_mat("steel_pbr", "metal_plate", 0.8, tint=(0.75, 0.78, 0.82), met=0.9)
CHROME = mat("chrome", (0.85, 0.88, 0.92), 1.0, 0.06)
RUB = mat("rub", (0.03, 0.035, 0.04), 0, 0.92)
GLASS = mat("glass", (0.35, 0.6, 0.72), 0.0, 0.05, alpha=0.28)
CYAN = mat("cyan", (0.10, 0.85, 0.92), 0, 0.3, emis=(0.05, 0.75, 0.85), estr=2.2)
WHITE = mat("white", (0.95, 0.94, 0.90), 0, 0.5)
RED = mat("red", (0.80, 0.12, 0.10), 0.2, 0.42)
SOIL = mat("soil", (0.22, 0.13, 0.06), 0, 0.97)
GROUND = pbr_mat("ground_pbr", "rocky_terrain_02", 0.16, tint=(0.62, 0.5, 0.4))
OILM = mat("oil", (0.15, 0.7, 0.82), 0, 0.15, alpha=0.55)
SKIN = mat("skin", (0.72, 0.44, 0.30), 0, 0.6); PANTS = mat("pants", (0.03, 0.05, 0.14), 0, 0.7)
SHADOW_M = mat("fake_shadow", (0.0, 0.0, 0.0), 0, 1, alpha=0.45)

def link(o, m=None, p=None):
    if m: o.data.materials.append(m)
    if p: o.parent = p
    return o
def bevel(o, w=0.03):
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = w; bv.segments = 3
    bv.limit_method = 'ANGLE'
def cube(n, loc, scale, m, p=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = n; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if min(scale) > 0.05: bevel(o, min(0.04, min(scale) * 0.4))
    return link(o, m, p)
def cyl(n, loc, r, d, m, p=None, rot=(0, 0, 0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = n
    bpy.ops.object.shade_smooth_by_angle(angle=0.5236)
    if r > 0.12 and d > 0.15: bevel(o, 0.018)
    return link(o, m, p)
def sph(n, loc, r, m, p=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=16)
    o = bpy.context.object; o.name = n; o.scale = scale
    bpy.ops.object.shade_smooth_by_angle(angle=0.5236); return link(o, m, p)
def tor(n, loc, maj, mino, m, p=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=maj, minor_radius=mino, location=loc,
                                     rotation=rot, major_segments=48, minor_segments=12)
    o = bpy.context.object; o.name = n
    bpy.ops.object.shade_smooth_by_angle(angle=0.5236); return link(o, m, p)
def empty(n, loc=(0, 0, 0), p=None):
    e = bpy.data.objects.new(n, None); e.location = loc
    bpy.context.collection.objects.link(e)
    if p: e.parent = p
    return e
def beam(n, p1, p2, r, m, p=None, v=20):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    o = cyl(n, tuple((p1 + p2) / 2), r, d.length, m, p, v=v)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o
def hose(n, pts, r, m, p=None):
    cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, pt in zip(sp.bezier_points, pts):
        bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(n, cu); bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    if p: o.parent = p
    return o
def plate_label(x, y, z, w=0.55, h=0.34, p=None):
    cube("plate", (x, y, z), (w/2, 0.015, h/2), WHITE, p)
    cube("plate_red", (x, y-0.012, z+h*0.30), (w/2, 0.015, h*0.16), RED, p)
    cube("plate_line", (x, y-0.012, z-h*0.12), (w*0.36, 0.015, 0.02), DARK, p)
def gauge(x, y, z, r=0.42):
    g = empty("gauge", (x, y, z))
    cyl("gauge_body", (0, 0, 0), r, 0.16, DARK, g, rot=(math.pi/2, 0, 0), v=32)
    cyl("gauge_face", (0, -0.09, 0), r*0.86, 0.03, WHITE, g, rot=(math.pi/2, 0, 0), v=32)
    for i in range(7):
        a = math.radians(210 - i*40)
        cube("tick", (r*0.68*math.cos(a), -0.115, r*0.68*math.sin(a)),
             (0.035, 0.01, 0.09), DARK, g, rot=(0, -a+math.pi/2, 0))
    tor("gauge_rim", (0, -0.10, 0), r*0.92, 0.035, CHROME, g, rot=(math.pi/2, 0, 0))
    needle = empty("needle", (0, -0.13, 0), g)
    cube("needle_arm", (0, 0, r*0.34), (0.028, 0.012, r*0.36), RED, needle)
    cyl("needle_hub", (0, 0, 0), 0.07, 0.05, DARK, needle, rot=(math.pi/2, 0, 0), v=16)
    return g, needle
def person(x, y, vest_rgb):
    g = empty("person", (x, y, 0)); vest = mat("vest", vest_rgb, 0, 0.65)
    for sx in (-0.11, 0.11):
        cyl("leg", (sx, 0, 0.40), 0.085, 0.80, PANTS, g, v=14)
        cube("shoe", (sx, -0.07, 0.05), (0.09, 0.17, 0.05), RUB, g)
    cyl("torso", (0, 0, 1.12), 0.21, 0.62, vest, g, v=20)
    cube("vest_stripe", (0, -0.20, 1.12), (0.20, 0.02, 0.05), WHITE, g)
    sph("head", (0, 0, 1.68), 0.19, SKIN, g)
    sph("helmet", (0, 0, 1.79), 0.215, YEL2, g, scale=(1, 1, 0.72))
    cyl("brim", (0, 0, 1.72), 0.26, 0.035, YEL2, g, v=22)
    for sx in (-0.07, 0.07): sph("eye", (sx, -0.175, 1.68), 0.022, DARK, g)
    beam("arm_r", (0.24, 0, 1.34), (0.58, -0.18, 1.95), 0.065, vest, g, v=12)
    sph("hand", (0.60, -0.19, 1.98), 0.07, SKIN, g)
    beam("arm_l", (-0.24, 0, 1.34), (-0.36, 0.05, 0.95), 0.065, vest, g, v=12)
    sph("hand", (-0.36, 0.05, 0.92), 0.07, SKIN, g)
    return g
def flow_spheres(pts, n=12, r=0.08, m=CYAN):
    spheres = [sph("flow", pts[0], r, m) for _ in range(n)]
    segs = []; total = 0
    for a, b in zip(pts, pts[1:]):
        L = (Vector(b) - Vector(a)).length; segs.append(L); total += L
    def pos(u):
        d = (u % 1.0) * total
        for i, L in enumerate(segs):
            if d <= L:
                t = d / L if L else 0
                return Vector(pts[i]).lerp(Vector(pts[i+1]), t)
            d -= L
        return Vector(pts[-1])
    return spheres, pos

# --- set gelap bersih: lantai PBR, platform metal, tanpa tebing/awan kartun ---
cube("ground", (0, 3, -0.12), (26, 20, 0.12), GROUND)
cube("platform", (0, 0.3, 0.10), (3.1, 1.15, 0.10), STEEL)
for dx in (-2.8, -1.4, 0, 1.4, 2.8):
    cube("plat_stripe", (dx, -0.88, 0.21), (0.30, 0.06, 0.012), YEL2)
_sh = cyl("fake_shadow", (0, 0.3, 0.015), 1.0, 0.012, SHADOW_M, v=32); _sh.scale = (3.7, 1.55, 1)
random.seed(7)
for i in range(14):
    sph("rock", (random.uniform(-6, 7), random.uniform(-3, 3.5), 0.07),
        random.uniform(0.08, 0.2), SOIL, scale=(1, 0.85, 0.6))

def sun_light(n, loc, energy, color, rot):
    ld = bpy.data.lights.new(n, 'SUN'); ld.energy = energy; ld.color = color
    ld.angle = math.radians(2.5)
    o = bpy.data.objects.new(n, ld); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o); return o
# key hangat + rim kuat dari belakang (gaya referensi bersih) + fill dingin lemah
sun_light("key", (-6, -6, 10), 3.4, (1, 0.88, 0.72),
          (math.radians(48), math.radians(-18), math.radians(-32)))
sun_light("rim", (5, 9, 8), 4.2, (1, 0.78, 0.5),
          (math.radians(-52), 0, math.radians(155)))
sun_light("fill", (7, -8, 5), 0.35, (0.8, 0.9, 1.0),
          (math.radians(60), 0, math.radians(35)))

cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam); sc.camera = cam; cam_data.lens = 37
def set_cam(loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# --- segmen silinder boom (sama komposisi v6 seg5) ---
person(-2.5, -0.85, (0.95, 0.55, 0.15))
boom = empty("boom", (2.45, 0.35, 5.15))
cube("boom_beam", (-1.65, 0, 0.55), (1.95, 0.30, 0.34), YEL, boom, rot=(0, math.radians(14), 0))
plate_label(-1.65, -0.33, 0.62, 0.62, 0.36, p=boom)
cyl("boom_pin", (0, 0, 0), 0.24, 0.85, STEEL, boom, rot=(math.pi/2, 0, 0), v=24)
bk = empty("bucket", (-3.75, 0, 0.55), boom)
cube("bucket_back", (0, 0, 0), (0.14, 0.55, 0.62), YEL2, bk, rot=(0, math.radians(20), 0))
cube("bucket_floor", (0.42, 0, -0.52), (0.48, 0.55, 0.10), YEL2, bk, rot=(0, math.radians(-12), 0))
for sy in (-0.55, 0.55): cube("bucket_side", (0.22, sy, -0.05), (0.48, 0.05, 0.55), YEL, bk)
for i in range(4):
    cube("tooth", (0.92, -0.40 + i*0.27, -0.60), (0.20, 0.07, 0.07), STEEL, bk,
         rot=(0, math.radians(-18), 0))
sph("bucket_soil", (0.25, -0.18, 0.34), 0.58, SOIL, bk, scale=(1.1, 0.95, 0.75))
cube("boom_support", (2.65, 0.35, 2.55), (0.42, 0.55, 2.40), TEAL)
plate_label(2.75, -0.23, 3.4, 0.5, 0.32)
base = Vector((-1.85, 0.1, 1.05)); mouth = Vector((-0.35, 0.1, 2.95))
d = mouth - base; dn = d.normalized()
beam("barrel", tuple(base), tuple(mouth), 0.46, YEL, v=36)
for u in (0.15, 0.5, 0.85):
    p = base + d * u; t = tor("barrel_ring", tuple(p), 0.47, 0.055, YEL2)
    t.rotation_mode = 'QUATERNION'
    t.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dn)
seal = tor("rod_seal", tuple(mouth + dn*0.08), 0.30, 0.07, RUB)
seal.rotation_mode = 'QUATERNION'
seal.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dn)
collar = cyl("collar", tuple(mouth + dn*0.22), 0.34, 0.28, STEEL, v=28)
collar.rotation_mode = 'QUATERNION'
collar.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dn)
cyl("base_pin", tuple(base), 0.20, 0.95, STEEL, rot=(math.pi/2, 0, 0), v=20)
cube("base_mount", (-2.15, 0.35, 0.62), (0.45, 0.55, 0.45), DARK)
rod_grp = empty("rod_grp", tuple(mouth))
rod = cyl("rod", (0, 0, 0), 0.20, 2.45, CHROME, rod_grp, v=28)
rod.rotation_mode = 'QUATERNION'
rod.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dn)
rod.location = tuple(dn * 0.72)
cyl("rod_eye", tuple(dn * 1.95), 0.26, 0.34, STEEL, rod_grp, rot=(math.pi/2, 0, 0), v=24)
hose_pts = [(-2.9, -0.35, 0.55), (-2.45, -0.45, 1.05), (-2.02, -0.30, 1.35)]
hose("hose_glass", hose_pts, 0.16, GLASS); hose("hose_core", hose_pts, 0.10, OILM)
flow, flowpos = flow_spheres(hose_pts, 9, 0.08)
gg, needle = gauge(2.35, -0.85, 1.55, 0.42)
# ring highlight tipis di silinder (part aktif)
GLOW_M = mat("glow_cyan", (0, 0.9, 1), 0, 0.2, emis=(0, 0.85, 1), estr=1.4)
glow = tor("glow_ring", (-0.95, -0.55, 2.15), 1.05, 0.016, GLOW_M, rot=(math.pi/2, 0, 0))
set_cam((-0.1, -13.8, 4.1), (-0.1, 0, 3.4))
cam_loc0 = Vector(cam.location)

fdir = os.path.join(BASE, "frames"); os.makedirs(fdir, exist_ok=True)
t0 = time.time(); times = []
for f in range(START, END + 1):
    tf = time.time()
    t = (f - 1) / 149.0
    te = t + 0.018 * math.sin(2*math.pi*t) * math.sin(math.pi*t)
    te = min(max(te, 0.0), 1.0)
    k = 0.5 - 0.5 * math.cos(te * math.pi * 2)
    rod_grp.location = tuple(mouth + dn * (0.55 * k))
    boom.rotation_euler = (0, math.radians(-7 * k), 0)
    for i, s in enumerate(flow): s.location = flowpos(te * 0.7 + i / len(flow))
    needle.rotation_euler = (0, math.radians(100 - 140 * k), 0)
    ang = math.radians(4.0) * math.sin(t * math.pi * 2)
    env = (min(t/0.34, 1.0)**2 * (3 - 2*min(t/0.34, 1.0))) * \
          (1 - (min(max((t-0.72)/0.28, 0.0), 1.0)**2 * (3 - 2*min(max((t-0.72)/0.28, 0.0), 1.0))))
    cam.location = (cam_loc0.x + math.sin(ang) * 11.5,
                    cam_loc0.y * math.cos(ang) * (1 - 0.08 * env),
                    cam_loc0.z + 0.3 * math.sin(t * math.pi * 2))
    tgt = Vector((cam_loc0.x, 0, cam_loc0.z - 0.3))
    cam.rotation_euler = (tgt - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    pulse = 1.05 * (1 + 0.07 * math.sin(2*math.pi*(f/30.0)*1.8))
    glow.scale = (pulse/1.05, pulse/1.05, pulse/1.05)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(fdir, f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    dt = time.time() - tf; times.append(dt)
    print(f"FRAME {f} {dt:.1f}s", flush=True)
print(f"PILOT TAA{TAA} ray={RAY} shadow={SHADOW} frame {START}-{END} "
      f"total {time.time()-t0:.1f}s rata2 {sum(times)/len(times):.1f}s/frame")
