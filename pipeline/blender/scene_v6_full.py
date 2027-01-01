# Excavator hidrolik pastel miniatur tambang - Blender detail (teknik Layout GSSI)
# 8 segmen x 10 dtk, 720x1280, 30fps, Eevee TAA1 tanpa shadow (basis pilot peredam detail).
# Pakai: blender -b --factory-startup -P scene_excavator.py -- --seg 1 [--start 1 --end 300 | --still 150]
import bpy, math, os, sys, time, random
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/clips/global-excavator-hydraulic-20261231")
FPS, FRAMES = 30, 300
def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
SEG = int(arg("--seg", "1"))
START = int(arg("--start", "1")); END = int(arg("--end", str(FRAMES)))
STILL = arg("--still")
if STILL: START = END = int(STILL)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 93
sc.render.engine = 'BLENDER_EEVEE'
# --- V6 realisme ---
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.0
sc.eevee.use_shadows = os.environ.get('V6_SHADOW','0')=='1'
for _p,_v in (('shadow_ray_count',1),('shadow_step_count',6),('shadow_resolution_scale',float(os.environ.get('V6_SHADOW_SCALE','0.5')))):
    try: setattr(sc.eevee,_p,_v)
    except Exception: pass
sc.eevee.taa_render_samples = int(os.environ.get('V6_TAA','1'))
sc.render.use_motion_blur = os.environ.get('V6_MB','0')=='1'
sc.render.motion_blur_shutter = 0.25
_w = bpy.data.worlds.new('world'); sc.world = _w; _w.use_nodes = True
_bg = _w.node_tree.nodes['Background']
_bg.inputs[0].default_value = (0.30,0.48,0.68,1); _bg.inputs[1].default_value = 0.55

try: sc.eevee.use_raytracing = False
except Exception: pass
try: sc.eevee.use_ssr = False
except Exception: pass

# ---------------- material: flat pastel + prosedural di permukaan besar ----------------
def base_mat(name, rgb, metallic=0.0, rough=0.5, emission=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        try: m.blend_method = 'BLEND'
        except Exception: pass
    m.diffuse_color = (*rgb, alpha)
    return m

def tex_coord(nt, scale=(1,1,1)):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); return mp

def worn_paint(name, rgb, worn=(0.25,0.20,0.14)):
    if os.environ.get('V6_WORN','1')!='1': return base_mat(name, rgb, 0.25, 0.42)
    m = base_mat(name, rgb, 0.25, 0.42); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; mp = tex_coord(nt, (2.2,2.2,2.2))
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.62
    ramp.color_ramp.elements[0].color = (*rgb, 1)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (*worn, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    bp.inputs['Distance'].default_value = 0.01
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def ground_mat():
    m = base_mat("ground", (0.76,0.60,0.42), 0.0, 0.9); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; mp = tex_coord(nt, (0.35,0.35,0.35))
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.15,0.085,0.04,1)
    ramp.color_ramp.elements[1].color = (0.34,0.20,0.10,1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9
    bp.inputs['Distance'].default_value = 0.06
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def track_mat():
    m = base_mat("track", (0.16,0.16,0.18), 0.4, 0.7); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; mp = tex_coord(nt, (1.0,1.0,1.0))
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (0.20,0.20,0.22,1)
    br.inputs['Color2'].default_value = (0.13,0.13,0.15,1)
    br.inputs['Mortar'].default_value = (0.05,0.05,0.06,1)
    br.inputs['Scale'].default_value = 3.0; br.inputs['Mortar Size'].default_value = 0.02
    br.inputs['Brick Width'].default_value = 0.28; br.inputs['Row Height'].default_value = 0.55
    br.offset = 0.0
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6
    bp.inputs['Distance'].default_value = 0.03
    nt.links.new(br.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def hazard_mat():
    m = base_mat("hazard", (0.95,0.75,0.10), 0.1, 0.5); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; mp = tex_coord(nt, (3,3,3))
    mp.inputs['Rotation'].default_value = (0,0,math.radians(45))
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'
    w.inputs['Scale'].default_value = 1.6
    nt.links.new(mp.outputs['Vector'], w.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.95,0.75,0.10,1)
    ramp.color_ramp.elements[1].position = 0.51
    ramp.color_ramp.elements[1].color = (0.08,0.09,0.10,1)
    nt.links.new(w.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

def vest_mat(name, rgb):
    m = base_mat(name, rgb, 0.0, 0.65); nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; mp = tex_coord(nt, (1,1,3))
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'
    w.inputs['Scale'].default_value = 0.75
    nt.links.new(mp.outputs['Vector'], w.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (*rgb,1)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (0.70,0.78,0.74,1)
    nt.links.new(w.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

YELLOW = worn_paint("yellow_paint", (0.82,0.33,0.008))
YELLOW2 = worn_paint("yellow_dark", (0.68,0.32,0.02))
DARK   = base_mat("dark_metal", (0.16,0.19,0.22), 0.5, 0.5)
STEEL  = base_mat("steel", (0.42,0.46,0.50), 0.9, 0.32)
CHROME = base_mat("chrome", (0.80,0.85,0.90), 1.0, 0.07)
RUBBER = base_mat("rubber", (0.05,0.06,0.07), 0.0, 0.88)
GLASS  = base_mat("glass", (0.16,0.32,0.42), 0.1, 0.05, alpha=0.38)
WHITE  = base_mat("white", (0.97,0.96,0.92), 0.0, 0.5)
RED    = base_mat("red", (0.86,0.16,0.13), 0.1, 0.45)
ORANGE = base_mat("orange", (0.96,0.48,0.14), 0.0, 0.55)
TEAL   = base_mat("teal", (0.01,0.20,0.23), 0.2, 0.42)
CYAN   = base_mat("cyan_flow", (0.10,0.85,0.92), 0.0, 0.3, emission=(0.05,0.75,0.85), estr=1.8)
CYAN_GLASS = base_mat("cyan_glass", (0.35,0.85,0.90), 0.0, 0.15, alpha=0.30)
OIL    = base_mat("oil", (0.95,0.62,0.15), 0.0, 0.25, alpha=0.62)
SOIL   = worn_paint("soil", (0.30,0.18,0.09), worn=(0.16,0.10,0.05))
SOIL_L = worn_paint("soil_light", (0.45,0.30,0.17), worn=(0.30,0.19,0.10))
ROCK   = worn_paint("rock", (0.32,0.31,0.30), worn=(0.18,0.17,0.16))
GROUND = ground_mat(); TRACK = track_mat(); HAZARD = hazard_mat()
SKIN   = base_mat("skin", (0.72,0.44,0.30), 0.0, 0.6)
SKIN2  = base_mat("skin2", (0.78,0.55,0.40), 0.0, 0.55)
HAIR   = base_mat("hair", (0.10,0.08,0.07), 0.0, 0.7)
PANTS  = base_mat("pants", (0.03,0.05,0.14), 0.0, 0.7)
LAMP   = base_mat("lamp", (1.0,0.92,0.70), 0.0, 0.3, emission=(1.0,0.88,0.55), estr=2.4)
CREAM  = base_mat("cream", (0.96,0.89,0.76), 0.0, 0.65)
HILL   = worn_paint("hill", (0.52,0.36,0.20))
HILL2  = worn_paint("hill2", (0.42,0.30,0.18))
CLOUD  = base_mat("cloud", (0.80,0.82,0.86), 0.0, 1.0)

# ---------------- helper geometri (low-poly) ----------------
SEG_ONLY = {}   # obj -> set segmen yang menampilkan
def only(obj, segs):
    SEG_ONLY[obj] = set(segs); return obj
def link(o, material=None, parent=None):
    if material: o.data.materials.append(material)
    if parent: o.parent = parent
    return o
def cube(name, loc, scale, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if min(scale) > 0.07 and os.environ.get('V6_BEVEL','1')=='1':
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = min(0.035, min(scale)*0.35); bv.segments = 2
    return link(o, material, parent)
def cyl(name, loc, radius, depth, material, parent=None, rot=(0,0,0), verts=18):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth_by_angle(angle=0.523599)
    return link(o, material, parent)
def sphere(name, loc, radius, material, parent=None, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=20, ring_count=14)
    o = bpy.context.object; o.name = name; o.scale = scale; bpy.ops.object.shade_smooth_by_angle(angle=0.523599)
    return link(o, material, parent)
def cone(name, loc, r1, depth, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=0.0, depth=depth, location=loc, rotation=rot, vertices=18)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth_by_angle(angle=0.523599)
    return link(o, material, parent)
def torus(name, loc, major, minor, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc,
        rotation=rot, major_segments=36, minor_segments=10)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth_by_angle(angle=0.523599)
    return link(o, material, parent)
def empty(name, loc=(0,0,0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc
    bpy.context.collection.objects.link(e)
    if parent: e.parent = parent
    return e
def beam(name, p1, p2, radius, material, parent=None, verts=12):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    o = cyl(name, tuple((p1+p2)/2), radius, d.length, material, parent, verts=verts)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return o
def hose(name, points, radius, material, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    cu.materials.append(material)
    if parent: o.parent = parent
    return o
def label(parent, loc, w=0.34, h=0.22, rot=(0,0,0), segs=None):
    objs=[cube("label", loc, (w/2, 0.012, h/2), WHITE, parent, rot=rot),
          cube("label_red", (loc[0], loc[1]-0.006, loc[2]+h*0.30), (w/2, 0.012, h*0.16), RED, parent, rot=rot),
          cube("label_line", (loc[0], loc[1]-0.006, loc[2]-h*0.12), (w*0.36, 0.012, 0.018), DARK, parent, rot=rot)]
    if segs:
        for o in objs: only(o, segs)
    return objs

# ---------------- latar tambang pastel golden hour ----------------
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
_wnt = world.node_tree
_bg = _wnt.nodes["Background"]
_bg.inputs[0].default_value = (0.10,0.26,0.50,1); _bg.inputs[1].default_value = 0.55
_bg2 = _wnt.nodes.new('ShaderNodeBackground')
_bg2.inputs[0].default_value = (0.14,0.34,0.62,1); _bg2.inputs[1].default_value = 0.9
_lp = _wnt.nodes.new('ShaderNodeLightPath')
_mix = _wnt.nodes.new('ShaderNodeMixShader')
_wnt.links.new(_lp.outputs['Is Camera Ray'], _mix.inputs['Fac'])
_wnt.links.new(_bg.outputs[0], _mix.inputs[1])
_wnt.links.new(_bg2.outputs[0], _mix.inputs[2])
_wnt.links.new(_mix.outputs[0], _wnt.nodes["World Output"].inputs[0])
cube("ground", (0,2,-0.12), (22,18,0.12), GROUND)
# teras tambang belakang + bukit + matahari + awan
for i,(y,z,w,m) in enumerate([(8.5,0.5,20,HILL),(10.5,1.3,22,HILL2),(12.5,2.2,24,HILL)]):
    cube("terrace", (0,y,z-0.5), (w/2,1.4,0.55), m)
sphere("hill_l", (-11,13,0), 4.5, HILL2, scale=(1.3,0.7,0.55))
sphere("hill_r", (12,13,0), 5.0, HILL, scale=(1.3,0.7,0.5))
sphere("sun_disc", (-8.5,14,8.6), 0.001, base_mat("sunm",(1,0.82,0.52),0,1,emission=(1,0.78,0.42),estr=1.1))
for (x,y,z,s) in [(-6,12,8.2,1.0),(3.5,13,9.0,1.3),(8.5,12,7.6,0.8)]:
    pass # awan kartun dihapus v6
    pass
# tumpukan tanah/batu, kerucut, barel
for (x,y,r,m) in [(-4.6,2.6,1.5,SOIL_L),(6.8,3.4,1.8,SOIL),(-5.6,-0.6,1.1,SOIL),(2.8,4.6,1.3,SOIL_L)]:
    sphere("soil_pile", (x,y,0), r, m, scale=(1.25,1.0,0.52))
random.seed(11)
for i in range(16):
    x,y = random.uniform(-6.5,8), random.uniform(-3.4,4.5)
    if abs(x) < 2.6 and abs(y) < 1.8: continue
    sphere("rock", (x,y,0.10), random.uniform(0.10,0.26), ROCK,
           scale=(1,0.85,0.65))
def traffic_cone(x,y):
    cube("cone_base",(x,y,0.03),(0.20,0.20,0.03),ORANGE)
    cone("cone",(x,y,0.34),0.20,0.62,ORANGE)
    cyl("cone_stripe",(x,y,0.36),0.125,0.13,WHITE,verts=18)
for (x,y) in [(-4.3,-3.5),(4.3,-2.9),(6.3,-1.2)]: traffic_cone(x,y)
for (x,y) in [(-3.8,-1.9),(-3.35,-2.25)]:
    cyl("barrel",(x,y,0.42),0.30,0.84,TEAL,verts=18)
    torus("barrel_ring",(x,y,0.62),0.30,0.025,DARK)

# ---------------- truk mini ----------------
truck = empty("truck", (4.45,2.05,0)); truck.rotation_euler = (0,0,math.radians(-7))
cube("truck_chassis",(0,0,0.62),(1.85,0.62,0.14),DARK,truck)
# bak terbuka
cube("bed_floor",(-0.55,0,1.02),(1.25,0.78,0.08),TEAL,truck)
cube("bed_side_near",(-0.55,-0.78,1.42),(1.25,0.05,0.42),TEAL,truck)
cube("bed_side_far",(-0.55,0.78,1.42),(1.25,0.05,0.42),TEAL,truck)
cube("bed_back",(-1.78,0,1.42),(0.05,0.78,0.42),TEAL,truck)
cube("bed_front",(0.68,0,1.42),(0.05,0.78,0.42),TEAL,truck)
for dx in (-1.5,-0.55,0.4):
    cube("bed_rib",(dx,-0.84,1.42),(0.06,0.03,0.42),DARK,truck)
truck_mound = sphere("truck_soil",(-0.55,0,1.55),0.75,SOIL,truck,scale=(1.5,0.95,0.55))
# kabin truk
cube("truck_cab",(1.35,0,1.18),(0.58,0.72,0.62),YELLOW,truck)
cube("truck_glass",(1.62,-0.30,1.48),(0.34,0.05,0.30),GLASS,truck)
cube("truck_glass_side",(1.35,-0.73,1.48),(0.45,0.03,0.30),GLASS,truck)
cube("truck_bumper",(1.98,0,0.68),(0.10,0.72,0.16),DARK,truck)
sphere("truck_lamp",(1.99,-0.45,0.95),0.09,LAMP,truck)
for dx in (-1.25,0.95):
    for dy in (-0.68,0.68):
        cyl("truck_wheel",(dx,dy,0.42),0.42,0.26,RUBBER,truck,rot=(math.pi/2,0,0),verts=20)
        cyl("truck_hub",(dx,dy-0.14 if dy<0 else dy+0.14,0.42),0.18,0.04,STEEL,truck,rot=(math.pi/2,0,0),verts=16)

# ---------------- figur pekerja rompi reflektif ----------------
def person(x,y,vest_rgb,skin,pose,face,helmet=YELLOW2):
    g = empty("person",(x,y,0)); g.rotation_euler=(0,0,face)
    vest = base_mat('vest_flat',vest_rgb,0,0.65)
    for sx in (-0.11,0.11):
        cyl("leg",(sx,0,0.40),0.085,0.80,PANTS,g,verts=12)
        cube("shoe",(sx,-0.07,0.05),(0.09,0.17,0.05),RUBBER,g)
    cyl("torso",(0,0,1.12),0.21,0.62,vest,g,verts=16)
    sphere("head",(0,0,1.68),0.19,skin,g)
    sphere("helmet",(0,0,1.78),0.215,helmet,g,scale=(1,1,0.72))
    cyl("helmet_brim",(0,0,1.72),0.26,0.035,helmet,g,verts=18)
    for sx in (-0.07,0.07): sphere("eye",(sx,-0.175,1.68),0.022,HAIR,g)
    if pose=="point":
        beam("arm_r",(0.24,0,1.34),(0.55,-0.20,1.90),0.065,vest,g,verts=10)
        sphere("hand_r",(0.57,-0.21,1.93),0.07,skin,g)
        beam("arm_l",(-0.24,0,1.34),(-0.35,0.05,0.95),0.065,vest,g,verts=10)
        sphere("hand_l",(-0.35,0.05,0.92),0.07,skin,g)
    else:
        for sx in (-1,1):
            beam("arm",(0.24*sx,0,1.34),(0.16*sx,-0.34,1.02),0.065,vest,g,verts=10)
            sphere("hand",(0.16*sx,-0.35,1.00),0.07,skin,g)
        cube("tablet",(0,-0.38,1.06),(0.20,0.02,0.15),
             base_mat("screen",(0.05,0.30,0.38),0,0.3,emission=(0.1,0.7,0.8),estr=1.2),
             g,rot=(math.radians(-25),0,0))
    return g
person(-2.7,-2.4,(0.85,0.32,0.03),SKIN,"point",math.radians(30))
person(3.9,-3.7,(0.01,0.16,0.07),SKIN2,"tablet",math.radians(-25),helmet=WHITE)

# ---------------- excavator: track + roda ----------------
for sy in (-0.88,0.88):
    cube("track",(0,sy,0.46),(1.90,0.34,0.44),TRACK)
    cube("track_frame",(0,sy,0.92),(1.55,0.28,0.10),DARK)
    outer = sy-0.36 if sy<0 else sy+0.36
    for dx in (-1.35,-0.68,0,0.68,1.35):
        cyl("road_wheel",(dx,outer,0.42),0.25,0.07,DARK,rot=(math.pi/2,0,0),verts=18)
        cyl("wheel_hub",(dx,outer-(0.05 if sy<0 else -0.05),0.42),0.11,0.05,STEEL,rot=(math.pi/2,0,0),verts=12)
    for dx in (-1.78,1.78):
        cyl("idler",(dx,outer,0.50),0.30,0.10,DARK,rot=(math.pi/2,0,0),verts=18)
cube("under_frame",(0,0,0.98),(1.35,0.85,0.16),DARK)
cyl("slew_ring",(0,0,1.14),1.12,0.22,DARK,verts=28)
for i in range(10):
    a=i*math.pi/5
    cyl("slew_bolt",(1.02*math.cos(a),1.02*math.sin(a),1.27),0.045,0.07,STEEL,verts=6)

# ---------------- upper body (slew) ----------------
upper = empty("upper",(0,0,1.22))
cube("deck",(-0.25,0,0.16),(1.75,1.06,0.16),YELLOW2,upper)
cube("counterweight",(-1.92,0,0.78),(0.34,1.00,0.68),YELLOW,upper)
cube("cw_hazard",(-2.28,0,0.45),(0.03,0.85,0.20),HAZARD,upper)
label(upper,(-1.92,-1.015,0.95),0.55,0.34)
cube("engine_hood",(-0.95,0.42,0.86),(0.88,0.60,0.56),YELLOW,upper)
cube("hood_top",(-0.95,0.42,1.45),(0.80,0.52,0.05),YELLOW2,upper)
for i in range(5):  # ventilasi louver sisi kamera
    cube("vent",(-1.45+i*0.26,-0.20,0.92),(0.08,0.03,0.34),DARK,upper)
label(upper,(-0.95,-0.20,0.45),0.50,0.30)
cyl("exhaust",(-1.55,0.72,1.62),0.07,0.42,DARK,upper,verts=12)
cyl("air_filter",(-0.35,0.75,1.30),0.16,0.42,STEEL,upper,rot=(0,math.pi/2,0),verts=16)
cube("fuel_tank",(0.15,0.72,0.62),(0.62,0.34,0.42),YELLOW2,upper)
# handrail + tangga
for (x1,y1,x2,y2) in [(-1.7,-1.0,0.2,-1.0),(-1.7,1.0,-0.1,1.0)]:
    beam("rail",(x1,y1,0.78),(x2,y2,0.78),0.028,STEEL,upper,verts=8)
    for t in (0,0.5,1):
        beam("rail_post",(x1+(x2-x1)*t,y1+(y2-y1)*t,0.30),(x1+(x2-x1)*t,y1+(y2-y1)*t,0.78),0.024,STEEL,upper,verts=8)
for i in range(3):
    cube("step",(0.95,-0.95,0.12+i*0.0),(0.30,0.16,0.04),DARK,upper)
# lampu kerja bodi
for (x,y,z) in [(0.95,-0.85,1.55),(-2.05,-0.7,1.35)]:
    cube("work_lamp_box",(x,y,z),(0.11,0.11,0.11),DARK,upper)
    sphere("work_lamp",(x+0.06,y-0.06,z),0.075,LAMP,upper)

# kabin kaca + operator
cab = empty("cab",(0.55,-0.60,0.30),upper)
cube("cab_floor",(0,0,0.05),(0.52,0.44,0.06),DARK,cab)
cube("cab_roof",(0,0,1.52),(0.55,0.47,0.07),YELLOW,cab)
for dx in (-0.48,0.48):
    for dy in (-0.40,0.40):
        cube("cab_pillar",(dx,dy,0.78),(0.05,0.05,0.74),YELLOW2,cab)
cube("cab_glass_front",(0.50,0,0.92),(0.03,0.38,0.52),GLASS,cab)
cube("cab_glass_side",(0,-0.43,0.92),(0.46,0.03,0.52),GLASS,cab)
cube("cab_glass_side2",(0,0.43,0.92),(0.46,0.03,0.52),GLASS,cab)
cube("cab_door_low",(0,-0.43,0.32),(0.46,0.03,0.26),YELLOW,cab)
cube("cab_wiper",(0.54,-0.15,0.95),(0.02,0.03,0.42),DARK,cab,rot=(0,0,math.radians(18)))
beam("mirror_arm",(0.48,-0.40,1.35),(0.72,-0.62,1.30),0.025,DARK,cab,verts=8)
cube("mirror",(0.74,-0.64,1.22),(0.03,0.10,0.16),STEEL,cab)
# operator duduk + joystick
cube("seat",(-0.18,0,0.42),(0.26,0.28,0.10),DARK,cab)
cube("seat_back",(-0.42,0,0.78),(0.08,0.28,0.38),DARK,cab)
op_vest = base_mat('op_vest_flat',(0.95,0.55,0.15),0,0.65)
cyl("op_torso",(-0.15,0,0.88),0.20,0.58,op_vest,cab,verts=16)
sphere("op_head",(-0.15,0,1.36),0.185,SKIN2,cab)
sphere("op_helmet",(-0.15,0,1.45),0.21,YELLOW2,cab,scale=(1,1,0.72))
for sy in (-0.16,0.16):
    beam("op_thigh",(-0.12,sy,0.55),(0.28,sy,0.48),0.085,PANTS,cab,verts=10)
    beam("op_shin",(0.28,sy,0.48),(0.30,sy,0.10),0.07,PANTS,cab,verts=10)
    cube("op_shoe",(0.36,sy,0.06),(0.14,0.08,0.05),RUBBER,cab)
joy_sticks = []
for sy in (-0.34,0.34):
    cube("joy_console",(0.08,sy,0.62),(0.30,0.11,0.16),DARK,cab)
    jg = empty("joystick",(0.16,sy,0.72),cab)
    cyl("joy_stick",(0,0,0.14),0.032,0.28,DARK,jg,verts=10)
    sphere("joy_ball",(0,0,0.31),0.065,RED,jg)
    joy_sticks.append(jg)
    beam("op_arm",(-0.10,sy*0.75,1.08),(0.14,sy,0.92),0.06,op_vest,cab,verts=10)
    sphere("op_hand",(0.16,sy,0.95),0.065,SKIN2,cab)
cube("cab_screen",(0.42,0.28,1.05),(0.03,0.16,0.12),
     base_mat("cab_screen",(0.05,0.30,0.38),0,0.3,emission=(0.1,0.7,0.8),estr=1.4),cab)

# ---------------- boom / stick / bucket berartikulasi ----------------
L1, L2 = 3.2, 2.4
P0 = Vector((0.85,0.25,0.83))          # boom foot, lokal upper (world z=2.05)
boom = empty("boom_grp", tuple(P0), upper)
for sy in (-0.30,0.30):
    cube("boom_plate",(L1/2,sy,0),(L1/2,0.09,0.36),YELLOW,boom)
    cube("boom_plate_tip",(L1-0.35,sy,0),(0.38,0.09,0.24),YELLOW2,boom)
cube("boom_top",(L1/2,0,0.38),(L1/2-0.2,0.24,0.06),YELLOW2,boom)
cyl("boom_foot_pin",(0,0,0),0.20,0.85,STEEL,boom,rot=(math.pi/2,0,0),verts=18)
cyl("boom_tip_pin",(L1,0,0),0.17,0.80,STEEL,boom,rot=(math.pi/2,0,0),verts=18)
label(boom,(1.55,-0.405,0.05),0.62,0.36)
cube("boom_lamp_box",(0.55,-0.42,0.42),(0.10,0.08,0.10),DARK,boom)
sphere("boom_lamp",(0.60,-0.47,0.42),0.07,LAMP,boom)
for sy in (-0.14,0.14):  # selang hitam sepanjang boom
    hose("boom_hose",[(0.15,sy,0.50),(1.2,sy,0.56),(2.4,sy,0.52),(3.15,sy,0.30)],0.045,RUBBER,boom)
stick = empty("stick_grp",(L1,0,0),boom)
for sy in (-0.22,0.22):
    cube("stick_plate",(L2/2,sy,0),(L2/2,0.07,0.25),YELLOW,stick)
cube("stick_top",(L2/2,0,0.27),(L2/2-0.15,0.16,0.05),YELLOW2,stick)
cyl("stick_tip_pin",(L2,0,0),0.15,0.62,STEEL,stick,rot=(math.pi/2,0,0),verts=18)
# telinga silinder stick di belakang pin
cube("stick_ear",(-0.42,0,0.22),(0.30,0.10,0.20),YELLOW2,stick,rot=(0,math.radians(-25),0))
label(stick,(1.15,-0.305,0.02),0.46,0.28)
for sy in (-0.11,0.11):
    hose("stick_hose",[(0.05,sy,0.38),(1.1,sy,0.42),(2.3,sy,0.26)],0.04,RUBBER,stick)
bucket = empty("bucket_grp",(L2,0,0),stick)
for sy in (-0.56,0.56):
    cube("bucket_side",(0.38,sy,-0.34),(0.50,0.05,0.40),YELLOW2,bucket,rot=(0,math.radians(18),0))
cube("bucket_back",(0.02,0,-0.34),(0.07,0.56,0.50),YELLOW,bucket)
cube("bucket_floor",(0.55,0,-0.68),(0.58,0.56,0.06),YELLOW2,bucket,rot=(0,math.radians(-14),0))
cube("bucket_edge",(1.08,0,-0.80),(0.14,0.58,0.05),STEEL,bucket,rot=(0,math.radians(-14),0))
for i in range(5):
    y=-0.44+i*0.22
    cone("bucket_tooth",(1.28,y,-0.86),0.075,0.34,STEEL,bucket,rot=(0,math.radians(104),0))
cube("bucket_ear",( -0.05,0,0.28),(0.16,0.09,0.30),YELLOW2,bucket)
bucket_soil = sphere("bucket_soil",(0.36,0,0.02),0.44,SOIL,bucket,scale=(1.35,1.45,0.90))
for (x,y,z,r) in [(0.20,-0.3,0.30,0.14),(0.60,0.28,0.26,0.12),(0.40,0.02,0.40,0.11)]:
    sphere("bucket_rock",(x,y,z),r,ROCK,bucket)

# silinder hidrolik dinamis: barrel + piston chrome (diupdate per frame)
def make_cylinder(r_barrel, r_rod, barrel_mat=YELLOW2):
    barrel = cyl("cyl_barrel",(0,0,0),r_barrel,1.0,barrel_mat,upper,verts=18)
    rod = cyl("cyl_rod",(0,0,0),r_rod,1.0,CHROME,upper,verts=16)
    collar = cyl("cyl_collar",(0,0,0),r_barrel*1.12,1.0,DARK,upper,verts=18)
    eye = sphere("cyl_eye",(0,0,0),r_barrel*0.95,STEEL,upper)
    return barrel, rod, collar, eye
boom_cyls = [make_cylinder(0.17,0.095) for _ in range(2)]   # pasangan kiri/kanan
stick_cyl = make_cylinder(0.15,0.085)
bucket_cyl = make_cylinder(0.12,0.07)
def set_cylinder(parts, A, B):
    barrel, rod, collar, eye = parts
    A, B = Vector(A), Vector(B); d = B - A; L = d.length; dn = d / L
    def place(o, p1, p2):
        o.location = (p1 + p2) / 2
        o.scale = (1, 1, (p2 - p1).length)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0,0,1)).rotation_difference(dn)
        o.keyframe_insert("location", frame=CUR_F)
        o.keyframe_insert("scale", frame=CUR_F)
        o.keyframe_insert("rotation_quaternion", frame=CUR_F)
    place(barrel, A, A + d*0.58)
    place(collar, A + d*0.54, A + d*0.62)
    place(rod, A + d*0.55, B)
    eye.location = B; eye.keyframe_insert("location", frame=CUR_F)

# ---------------- prop cutaway seg3: pompa + selang transparan ----------------
pump_grp = empty("pump_grp",(-0.55,-1.10,2.05))
only(cube("pump_recess",(0,0.16,0),(0.62,0.10,0.62),DARK,pump_grp),{3})
only(cyl("pump_motor",(0,0.30,0),0.34,0.42,STEEL,pump_grp,rot=(math.pi/2,0,0),verts=20),{3})
pump_rotor = empty("pump_rotor",(0,0,0),pump_grp); only(pump_rotor,{3})
only(cyl("pump_disc",(0,0,0),0.44,0.16,YELLOW2,pump_rotor,rot=(math.pi/2,0,0),verts=24),{3})
for i in range(9):
    a=i*2*math.pi/9
    only(cube("pump_tooth",(0.47*math.cos(a),0,0.47*math.sin(a)),(0.09,0.09,0.09),STEEL,pump_rotor,
              rot=(0,-a,0)),{3})
only(cyl("pump_hub",(0,-0.12,0),0.15,0.10,DARK,pump_rotor,rot=(math.pi/2,0,0),verts=16),{3})
only(torus("pump_ring",(0,-0.02,0),0.56,0.05,DARK,pump_grp,rot=(math.pi/2,0,0)),{3})
# selang transparan pompa -> boom (world, slew=0 di seg3)
PUMP_PATH = [(-0.55,-1.18,2.35),(0.15,-1.25,2.75),(0.85,-0.95,3.05),(1.45,-0.55,3.45),(2.05,-0.30,3.85)]
only(hose("pump_hose_glass",PUMP_PATH,0.085,CYAN_GLASS),{3})
only(hose("pump_hose_in",[(-1.55,-1.05,1.55),(-1.15,-1.18,1.85),(-0.85,-1.18,2.0)],0.075,CYAN_GLASS),{3})
label(pump_grp,(0,-0.14,0.74),0.55,0.30,segs={3})

# ---------------- prop seg4: Pascal (silinder kecil + gauge + cincin tekanan) ----------------
pascal = empty("pascal",(0.7,-2.9,2.75))
only(cyl("pascal_chamber",(0.25,0,0),0.88,3.5,CYAN_GLASS,pascal,rot=(0,math.pi/2,0),verts=28),{4})
only(cyl("pascal_cap_r",(2.02,0,0),0.95,0.18,STEEL,pascal,rot=(0,math.pi/2,0),verts=28),{4})
only(cyl("pascal_cap_l",(-1.52,0,0),0.95,0.18,YELLOW2,pascal,rot=(0,math.pi/2,0),verts=28),{4})
pascal_oil = only(cyl("pascal_oil",(0.65,0,0),0.80,2.7,base_mat("pascal_oil_m",(0.10,0.80,0.88),0,0.25,emission=(0.05,0.65,0.75),estr=0.9,alpha=0.48),pascal,rot=(0,math.pi/2,0),verts=24),{4})
pascal_piston = only(cyl("pascal_piston",(-0.85,0,0),0.82,0.34,DARK,pascal,rot=(0,math.pi/2,0),verts=24),{4})
pascal_rod = only(cyl("pascal_rod",(-1.75,0,0),0.20,1.5,CHROME,pascal,rot=(0,math.pi/2,0),verts=16),{4})
only(cyl("pascal_small",(-2.65,0,0),0.42,0.9,YELLOW,pascal,rot=(0,math.pi/2,0),verts=20),{4})
pascal_rings = []
for i in range(3):
    r = only(torus("pressure_ring",(0,0,0),0.72,0.05,CYAN,pascal,rot=(0,math.pi/2,0)),{4})
    pascal_rings.append(r)
# gauge seg4
gauge = empty("gauge4",(1.45,-0.25,1.42),pascal); only(gauge,{4})
only(cyl("gauge_face",(0,0,0),0.56,0.12,WHITE,gauge,rot=(math.pi/2,0,0),verts=28),{4})
only(torus("gauge_rim",(0,-0.07,0),0.56,0.05,STEEL,gauge,rot=(math.pi/2,0,0)),{4})
for i in range(7):
    a=math.radians(-120+i*40)
    only(cube("gauge_tick",(0.44*math.sin(a),-0.08,0.44*math.cos(a)),(0.025,0.02,0.09),
              RED if i>=5 else DARK,gauge,rot=(0,a,0)),{4})
gauge_needle = empty("gauge_needle",(0,-0.10,0),gauge); only(gauge_needle,{4})
only(cube("needle",(0,0,0.24),(0.035,0.02,0.24),RED,gauge_needle),{4})
only(sphere("gauge_hub",(0,-0.11,0),0.07,DARK,gauge),{4})
only(hose("gauge_hose",[(2.15,-3.05,3.62),(2.25,-3.00,3.25),(2.65,-2.90,2.90)],0.05,RUBBER),{4})

# ---------------- prop seg6: joystick besar + blok katup spool ----------------
valve = empty("valve",(0.35,-2.75,1.55))
only(cube("valve_block",(0,0,0),(1.45,0.42,0.48),STEEL,valve),{6})
only(cube("valve_top",(0,0,0.52),(1.30,0.36,0.07),DARK,valve),{6})
for dx in (-0.95,0,0.95):
    only(cyl("valve_port",(dx,0,0.72),0.16,0.34,YELLOW2,valve,verts=16),{6})
    only(cyl("valve_port_hole",(dx,0,0.90),0.09,0.04,DARK,valve,verts=14),{6})
only(cyl("valve_inlet",(-1.62,0,0),0.20,0.36,YELLOW2,valve,rot=(0,math.pi/2,0),verts=16),{6})
valve_window = only(cube("valve_window",(0,-0.44,0),(1.30,0.03,0.34),CYAN_GLASS,valve),{6})
spool = empty("spool",(0,-0.30,0),valve); only(spool,{6})
only(cyl("spool_shaft",(0,0,0),0.11,2.5,CHROME,spool,rot=(0,math.pi/2,0),verts=14),{6})
for dx in (-0.95,-0.32,0.32,0.95):
    only(cyl("spool_land",(dx,0,0),0.24,0.30,YELLOW,spool,rot=(0,math.pi/2,0),verts=18),{6})
label(valve,(0,-0.47,-0.34),0.60,0.26,segs={6})
big_joy = empty("big_joy",(-2.15,-2.75,0.55)); only(big_joy,{6})
only(cube("big_joy_base",(0,0,0),(0.42,0.42,0.28),DARK,big_joy),{6})
only(cyl("big_joy_boot",(0,0,0.36),0.24,0.22,RUBBER,big_joy,verts=16),{6})
big_joy_stick = empty("big_joy_stick",(0,0,0.45),big_joy); only(big_joy_stick,{6})
only(cyl("big_joy_rod",(0,0,0.42),0.07,0.85,STEEL,big_joy_stick,verts=12),{6})
only(sphere("big_joy_ball",(0,0,0.92),0.17,RED,big_joy_stick),{6})
# jalur aliran katup (world)
VALVE_IN = [(-2.6,-2.75,1.55),(-1.9,-2.75,1.55),(-1.25,-2.95,1.55)]
VALVE_OUT_A = [( -0.60,-3.05,1.95),(-0.60,-3.05,2.45),(-0.20,-2.80,3.10),(0.45,-1.60,3.55)]
VALVE_OUT_B = [(1.30,-3.05,1.95),(1.30,-3.05,2.45),(1.75,-2.80,3.10),(2.30,-1.60,3.70)]
only(hose("valve_hose_a",VALVE_OUT_A,0.075,CYAN_GLASS),{6})
only(hose("valve_hose_b",VALVE_OUT_B,0.075,CYAN_GLASS),{6})
only(hose("valve_hose_in",VALVE_IN,0.085,CYAN_GLASS),{6})

# ---------------- prop seg7: tangki return cutaway ----------------
tank = empty("tank",(-1.45,-1.28,2.05))
only(cube("tank_glass",(0,0,0),(0.72,0.26,0.66),CYAN_GLASS,tank),{7})
only(cube("tank_frame_top",(0,0,0.68),(0.76,0.30,0.05),YELLOW2,tank),{7})
only(cube("tank_frame_bot",(0,0,-0.68),(0.76,0.30,0.05),YELLOW2,tank),{7})
tank_oil = only(cube("tank_oil",(0,0,-0.18),(0.66,0.20,0.46),OIL,tank),{7})
tank_surface = only(cube("tank_surface",(0,0,0.29),(0.66,0.20,0.025),
                    base_mat("oil_surface",(1.0,0.75,0.30),0,0.2,emission=(0.9,0.55,0.1),estr=0.5),tank),{7})
only(cyl("tank_filter",(0.38,0,-0.05),0.17,0.85,WHITE,tank,verts=18),{7})
for i in range(4):
    only(torus("filter_ring",(0.38,0,-0.35+i*0.22),0.175,0.02,STEEL,tank),{7})
only(cyl("tank_cap",(-0.45,0,0.80),0.14,0.16,DARK,tank,verts=14),{7})
label(tank,(0,-0.31,-0.52),0.55,0.26,segs={7})
TANK_RETURN = [(1.9,-0.65,3.65),(0.9,-1.05,3.35),(-0.2,-1.30,3.05),(-1.15,-1.32,2.85)]
only(hose("tank_return_hose",TANK_RETURN,0.075,CYAN_GLASS),{7})
TANK_OUT = [(-1.85,-1.35,1.45),(-1.35,-1.40,1.30),(-0.75,-1.30,1.55)]
only(hose("tank_out_hose",TANK_OUT,0.07,CYAN_GLASS),{7})
tank_bubbles = [only(sphere("bubble",(0,0,0),0.045,CYAN,tank),{7}) for _ in range(8)]

# aliran cyan: bola-bola bergerak di jalur
flow_balls = [sphere("flow", (0,0,-5), 0.065, CYAN) for _ in range(14)]
def path_pos(points, s):
    pts=[Vector(p) for p in points]
    segs=[(pts[i+1]-pts[i]).length for i in range(len(pts)-1)]
    total=sum(segs); d=(s%1.0)*total
    for i,L in enumerate(segs):
        if d<=L: return pts[i]+(pts[i+1]-pts[i])*(d/max(L,1e-6))
        d-=L
    return pts[-1]
# partikel tanah tuang seg8
soil_bits = [sphere("soil_bit",(0,0,-5),0.09,SOIL) for _ in range(14)]
for b in soil_bits: only(b,{8})


# ================= V4 detail: tebing, bayangan kontak, debu, detail mesin =================
SHADOW_M = base_mat("fake_shadow",(0.14,0.10,0.06),0,1,alpha=0.42)
DUST_M = base_mat("dust",(0.52,0.40,0.26),0,1,alpha=0.22)
STRATA=[(0.26,0.14,0.07),(0.34,0.19,0.09),(0.21,0.11,0.05),(0.38,0.22,0.11),(0.18,0.09,0.045)]
def fake_shadow(x,y,sx,sy,z=0.015):
    o=cyl("fake_shadow",(x,y,z),1.0,0.012,SHADOW_M,verts=24); o.scale=(sx,sy,1); return o
# backdrop langit gradasi + kabut jarak (bidang transparan berlapis)
def gradient_mat():
    m=base_mat("sky_grad",(0.62,0.84,0.96),0,1); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=0.18; ramp.color_ramp.elements[0].color=(0.98,0.55,0.28,1)
    ramp.color_ramp.elements[1].position=0.62; ramp.color_ramp.elements[1].color=(0.05,0.20,0.52,1)
    nt.links.new(tc.outputs['Generated'],sep.inputs['Vector']); nt.links.new(sep.outputs['Z'],ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
    b.inputs["Emission Color"].default_value=(0.55,0.75,0.9,1); b.inputs["Emission Strength"].default_value=0.38
    return m
cube("sky_backdrop",(0,24,14),(80,0.1,26),gradient_mat())

# tebing tambang berlapis (strata) belakang + samping
random.seed(23)
for lvl in range(5):
    y=7.2+lvl*1.15; z=0.55+lvl*0.95
    cube("cliff_base",(0,y+0.25,z),(13,0.85,0.52),worn_paint("strata_base",STRATA[lvl%5]))
    for xi in range(-4,5):
        w=random.uniform(2.2,3.4)
        cube("cliff",(xi*2.7+random.uniform(-0.3,0.3),y,z),(w/2,0.62,0.50),
             worn_paint("strata",STRATA[lvl%5]))

for lvl in range(4):  # tebing kiri dekat
    cube("cliff_l",(-8.6,3.5-lvl*0.4,0.5+lvl*0.9),(1.1,2.6,0.48),worn_paint("strata_l",STRATA[lvl%5]))
# jalur ban/track di tanah + genangan + kerikil rapat
for (x,y,rz) in [(0.5,-2.2,0.06),(0.5,-3.4,-0.04),(5.2,0.2,1.35)]:
    cube("tire_track",(x,y,0.012),(3.6,0.30,0.012),base_mat("track_m",(0.45,0.33,0.21),0,1,alpha=0.55),rot=(0,0,rz))
    cube("tire_track2",(x,y+ (0.85 if rz<1 else 0),0.012),(3.6,0.30,0.012),base_mat("track_m2",(0.45,0.33,0.21),0,1,alpha=0.55),rot=(0,0,rz))
cyl("puddle",(-3.4,-3.6,0.015),0.85,0.015,base_mat("puddle_m",(0.45,0.72,0.85),0.1,0.08),verts=24).scale=(1.4,0.8,1)
for i in range(18):
    x,y=random.uniform(-7,8.5),random.uniform(-4.2,5.2)
    if abs(x)<2.4 and abs(y)<1.7: continue
    sphere("gravel",(x,y,0.05),random.uniform(0.035,0.09),ROCK if i%3 else SOIL_L,scale=(1.3,1,0.38))
# bayangan kontak palsu
fake_shadow(0,0,2.5,1.55); fake_shadow(4.45,2.05,2.3,1.15); fake_shadow(-2.7,-2.4,0.42,0.42)
fake_shadow(3.9,-3.7,0.42,0.42); fake_shadow(-4.6,2.6,1.9,1.3); fake_shadow(6.8,3.4,2.2,1.5)
# rantai track: pad baja keliling track dekat & jauh + grouser
for sy in (-1.24,1.24):
    for i in range(15):
        x=-1.75+i*0.25
        cube("track_pad",(x,sy,0.93),(0.105,0.035,0.055),DARK)
        cube("track_pad_b",(x,sy,0.06),(0.105,0.035,0.055),DARK)
    for a_deg in (-60,-30,0,30,60):
        a=math.radians(a_deg)
        cube("track_pad_e",(1.92+0.42*math.sin(a),sy,0.50+0.44*math.cos(a)),(0.105,0.035,0.055),DARK,rot=(0,-a,0))
        cube("track_pad_e2",(-1.92-0.42*math.sin(a),sy,0.50+0.44*math.cos(a)),(0.105,0.035,0.055),DARK,rot=(0,a,0))
# detail bucket: rusuk samping, baut, pelat aus
for sy in (-0.63,0.63):
    for dx in (0.05,0.38,0.70):
        cube("bucket_rib",(dx,sy,-0.34),(0.05,0.03,0.38),YELLOW,bucket,rot=(0,math.radians(18),0))
    for dx in (0.15,0.55):
        cyl("bucket_bolt",(dx,sy,-0.15),0.045,0.05,STEEL,bucket,rot=(math.pi/2,0,0),verts=6)
cube("bucket_wear",(0.55,0,-0.60),(0.55,0.57,0.025),STEEL,bucket,rot=(0,math.radians(-14),0))
# decal strip boom/stick + rusuk + selang tambahan bertekstur (ring)
for parent,L in ((boom,L1),(stick,L2)):
    cube("decal_stripe",(L*0.52,-0.405 if parent is boom else -0.305,0.16),(L*0.34,0.012,0.07),DARK,parent)
    cube("decal_stripe2",(L*0.52,-0.405 if parent is boom else -0.305,-0.18),(L*0.34,0.012,0.045),RED,parent)
    for i in range(4):
        cube("arm_rib",(0.45+i*(L-0.8)/3,-0.40 if parent is boom else -0.30,0),(0.045,0.03,0.30 if parent is boom else 0.21),YELLOW2,parent)
# beacon kabin + antena + wiper detail
beacon=sphere("beacon",(0.30,-0.30,1.66),0.075,base_mat("beacon_m",(1,0.55,0.05),0,0.3,emission=(1,0.45,0.02),estr=2.6),cab)
beam("antenna",(-0.45,0.38,1.55),(-0.52,0.42,2.25),0.014,DARK,cab,verts=6)
# detail truk: rusuk bak, mudflap, lampu belakang, decal
for dx in (-1.65,-1.1,-0.55,0.0,0.55):
    cube("bed_rib2",(dx,-0.845,1.42),(0.05,0.025,0.40),YELLOW2,truck)
cube("truck_decal",(1.35,-0.745,1.02),(0.42,0.012,0.09),DARK,truck)
for dy in (-0.55,0.55):
    sphere("truck_tail",(-1.86,dy,0.82),0.07,RED,truck)
    cube("mudflap",(-1.72,dy,0.30),(0.04,0.24,0.26),RUBBER,truck)
# tanah menetes dari bucket (parent bucket, jatuh lokal)
trickle=[sphere("trickle",(0.75+random.uniform(-0.25,0.35),random.uniform(-0.4,0.4),-0.85),random.uniform(0.03,0.055),SOIL,bucket) for _ in range(12)]
# debu melayang + asap knalpot
dust=[sphere("dust",(random.uniform(-4,7),random.uniform(-3,3),random.uniform(0.15,0.9)),random.uniform(0.07,0.16),DUST_M,scale=(1.5,1,0.7)) for _ in range(12)]
puffs=[sphere("puff",(-1.55,0.72,1.9),0.09,base_mat("puff_m",(0.62,0.62,0.66),0,1,alpha=0.18),upper) for _ in range(7)]
# animasi sekunder pre-keyframe semua frame
clouds=[o for o in bpy.data.objects if o.name.startswith("cloud")]
for f in list(range(1,301,3))+[300]:
    tt=(f-1)/30.0
    upper.location=(0,0,1.22+0.012*math.sin(2*math.pi*tt*7))
    upper.keyframe_insert("location",frame=f)
    truck.location=(4.45,2.05,0.015*math.sin(2*math.pi*tt*5+1))
    truck.keyframe_insert("location",frame=f)
    bs=1+0.45*max(0,math.sin(2*math.pi*tt*1.6)); beacon.scale=(bs,bs,bs)
    beacon.keyframe_insert("scale",frame=f)
    for i,o in enumerate(clouds):
        if f==1: o["x0"]=o.location.x
        o.location.x=o["x0"]+0.35*math.sin(2*math.pi*tt/9+i)
        o.keyframe_insert("location",frame=f)
    for i,o in enumerate(dust):
        if f==1: o["p0"]=tuple(o.location)
        x0,y0,z0=o["p0"]
        o.location=(x0+0.55*math.sin(2*math.pi*tt/6+i*1.7),y0+0.2*math.cos(2*math.pi*tt/7+i),
                    z0+0.35*((tt*0.22+i/12)%1.0))
        o.keyframe_insert("location",frame=f)
    for i,o in enumerate(puffs):
        ph=(tt*0.55+i/7)%1.0
        o.location=(-1.55-0.35*ph,0.72,1.90+1.15*ph); ss=0.45+1.1*ph; o.scale=(ss,ss,ss)
        o.keyframe_insert("location",frame=f); o.keyframe_insert("scale",frame=f)
    for i,o in enumerate(trickle):
        ph=(tt*1.15+i/12)%1.0
        o.location=(0.75+0.22*math.sin(i*2.4),0.38*math.cos(i*1.9),-0.85-1.5*ph*ph)
        ss=1-0.4*ph; o.scale=(ss,ss,ss)
        o.keyframe_insert("location",frame=f); o.keyframe_insert("scale",frame=f)

# ===== V5: burung jauh, highlight part aktif, selang bergoyang =====
BIRD_M=base_mat("bird",(0.16,0.20,0.26),0,0.9)
birds=[]
for i in range(0):
    bg=empty(f"bird{i}",(-10+i*1.1,12.5,10.2+0.3*(i%3)))
    cube("bird_wing",(-0.14,0,0.04),(0.15,0.02,0.025),BIRD_M,bg,rot=(0,0,0.5))
    cube("bird_wing",(0.14,0,0.04),(0.15,0.02,0.025),BIRD_M,bg,rot=(0,0,-0.5))
    birds.append(bg)
for f in list(range(1,301,3))+[300]:
    tt=(f-1)/30.0
    for i,bg in enumerate(birds):
        bg.location=(-10+i*1.1+tt*1.0,12.5,10.2+0.3*(i%3)+0.18*math.sin(2*math.pi*tt*0.9+i))
        bg.rotation_euler=(0,0,0.22*math.sin(2*math.pi*tt*2.2+i*1.3))
        bg.keyframe_insert("location",frame=f); bg.keyframe_insert("rotation_euler",frame=f)
GLOW_M=base_mat("glow_cyan",(0,0.9,1),0,0.2,emission=(0,0.85,1),estr=1.5)
glow_ring=torus("glow_ring",(0,0,0),1.05,0.018,GLOW_M,upper,rot=(math.pi/2,0,0))
glow_ring2=torus("glow_ring2",(0,0,0),1.16,0.010,base_mat("glow_gold",(1,0.78,0.1),0,0.2,emission=(1,0.72,0.05),estr=1.2),upper,rot=(math.pi/2,0,0))
sway_hoses=[beam("sway_hose",(0,0,0),(1,0,0),0.045,RUBBER,upper,verts=8) for _ in range(3)]

# ---------------- pencahayaan golden hour ----------------
def light(name,typ,loc,energy,color=(1,0.88,0.70),rot=(0,0,0)):
    d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color
    o=bpy.data.objects.new(name,d); o.location=loc; o.rotation_euler=rot
    bpy.context.collection.objects.link(o); return o
sun=light("sun",'SUN',(6,-4,12),4.6,rot=(math.radians(50),0,math.radians(32)))
sun.data.angle=math.radians(2)
for _o in bpy.data.objects:
    if _o.type=='LIGHT' and _o.name!='sun': _o.data.use_shadow=False
light("fill",'AREA',(-7,-7,7),110,color=(0.85,0.92,1.0),rot=(math.radians(62),0,math.radians(-38)))


light("rim",'SUN',(5,9,10),1.6,color=(1,0.72,0.42),rot=(__import__("math").radians(-52),0,__import__("math").radians(155)))
glow_light=light("glow_light",'POINT',(3,-2.5,3.5),90,color=(0.25,0.9,1.0))
glow_light.data.shadow_soft_size=1.2
cam_data=bpy.data.cameras.new("cam"); cam_data.lens=27
cam=bpy.data.objects.new("cam",cam_data); bpy.context.collection.objects.link(cam)
sc.camera=cam
target=empty("cam_target",(1,0,2.4))
con=cam.constraints.new('TRACK_TO'); con.target=target
con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'

# ---------------- koreografi per segmen ----------------
# pose: (u, boom_deg, stick_deg_abs, bucket_deg_abs, slew_deg)
POSES = {
 1:[(0,26,-80,-118,0),(0.32,34,-66,-88,0),(0.62,50,-40,-68,0),(1,58,-28,-55,0)],
 2:[(0,42,-50,-82,-2),(0.5,47,-44,-76,1),(1,49,-41,-70,2)],
 3:[(0,50,-35,-65,0),(1,52,-33,-63,0)],
 4:[(0,50,-35,-65,0),(1,50,-35,-65,0)],
 5:[(0,40,-46,-78,0),(0.55,55,-30,-60,0),(1,63,-21,-48,0)],
 6:[(0,48,-40,-70,0),(0.5,54,-34,-62,0),(1,50,-26,-52,0)],
 7:[(0,52,-33,-63,0),(1,50,-36,-66,0)],
 8:[(0,56,-27,-58,4),(0.35,57,-26,-62,17),(0.62,57,-26,-128,17),(1,55,-28,-95,10)],
}
CAMS = {  # (pos0,pos1,tgt0,tgt1)
 1:((7.2,-11.8,4.4),(6.0,-9.6,3.7),(1.1,0,2.6),(1.6,0,2.8)),
 2:((8.8,-5.0,2.9),(6.6,-7.0,3.5),(4.5,0,2.6),(3.6,0,2.5)),
 3:((2.4,-6.4,2.9),(1.1,-5.1,2.6),(-0.1,-0.4,2.3),(0.3,-0.4,2.5)),
 4:((0.6,-11.6,3.5),(0.6,-10.0,3.3),(0.6,-2.7,3.0),(0.6,-2.7,3.0)),
 5:((5.4,-6.8,3.4),(4.5,-5.9,4.2),(1.5,0,2.2),(1.9,0,3.0)),
 6:((-0.2,-9.6,2.9),(0.3,-8.0,2.7),(-0.2,-2.5,1.9),(0.1,-2.5,2.0)),
 7:((-3.6,-6.6,3.1),(-2.5,-5.3,2.8),(-1.2,-0.4,2.1),(-1.0,-0.4,2.2)),
 8:((5.3,-8.8,3.5),(6.4,-11.0,4.2),(2.1,0.5,2.6),(1.5,0,2.5)),
}
def smooth(u):
    u=min(max(u,0.0),1.0)
    base=u*u*u*(10-15*u+6*u*u)  # lambat-berat di awal & akhir
    over=0.022*math.sin(math.pi*min(max((u-0.72)/0.28,0.0),1.0)) if u>0.72 else 0.0
    return base+over*(1-u)  # overshoot kecil lalu menetap
def pose_at(u):
    keys=POSES[SEG]
    for i in range(len(keys)-1):
        if keys[i][0]<=u<=keys[i+1][0]:
            t=smooth((u-keys[i][0])/max(keys[i+1][0]-keys[i][0],1e-6))
            return [keys[i][j]+(keys[i+1][j]-keys[i][j])*t for j in range(1,5)]
    return list(keys[-1][1:])
def lerp3(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))

# visibilitas per segmen
for o,segs in list(SEG_ONLY.items()):
    if SEG not in segs and o.name in bpy.data.objects:
        bpy.data.objects.remove(o, do_unlink=True)
for b in flow_balls:
    b.hide_render = SEG not in (3,6,7)

CUR_F = 1
for f in range(START, END+1):
    CUR_F = f
    u = (f-1)/(FRAMES-1); t = (f-1)/FPS
    a1d,a2d,a3d,slew = pose_at(u)
    a1,a2,a3 = map(math.radians,(a1d,a2d,a3d))
    upper.rotation_euler=(0,0,math.radians(slew+1.1*math.sin(2*math.pi*u*1.5)*math.exp(-2.2*u)))  # inersia slew
    upper.keyframe_insert("rotation_euler",frame=f)
    flex=math.radians(0.85)*math.sin(2*math.pi*t/2.8)*math.exp(-0.55*u)  # boom melentur halus beban
    boom.rotation_euler=(0,-a1-flex,0); boom.keyframe_insert("rotation_euler",frame=f)
    stick.rotation_euler=(0,-(a2-a1)+flex*0.7,0); stick.keyframe_insert("rotation_euler",frame=f)
    bucket.rotation_euler=(0,-(a3-a2),0); bucket.keyframe_insert("rotation_euler",frame=f)
    for jg in joy_sticks:
        jg.rotation_euler=(math.radians(10)*math.sin(2*math.pi*t/2.5),math.radians(-8)*math.sin(2*math.pi*t/3.1),0)
        jg.keyframe_insert("rotation_euler",frame=f)
    # titik sendi lokal upper
    d1=Vector((math.cos(a1),0,math.sin(a1))); up1=Vector((-math.sin(a1),0,math.cos(a1)))
    d2=Vector((math.cos(a2),0,math.sin(a2))); up2=Vector((-math.sin(a2),0,math.cos(a2)))
    d3=Vector((math.cos(a3),0,math.sin(a3))); up3=Vector((-math.sin(a3),0,math.cos(a3)))
    P1=P0+d1*L1; P2=P1+d2*L2
    # silinder boom sepasang: pangkal bodi -> underside boom 42%
    for k,sy in enumerate((-0.23,0.73)):
        A=Vector((-0.05,sy,0.28)); B=P0+d1*(L1*0.42)-up1*0.42; B.y=sy
        set_cylinder(boom_cyls[k],A,B)
    # silinder stick: atas boom dekat pangkal -> telinga stick
    A=P0+d1*(L1*0.16)+up1*0.48; A.y=0.25
    B=P1-d2*0.55+up2*0.34; B.y=0.25
    set_cylinder(stick_cyl,A,B)
    # silinder bucket: atas stick -> telinga bucket
    A=P1+d2*(L2*0.22)+up2*0.38; A.y=0.25
    B=P2+up3*0.52-d3*0.05; B.y=0.25
    set_cylinder(bucket_cyl,A,B)
    # tanah bucket & truk
    if SEG==8:
        shrink=1.0-0.92*smooth(min(max((u-0.34)/0.30,0),1))
        bucket_soil.scale=(1.35*shrink,1.45*shrink,0.90*shrink)
        grow=0.45+0.75*smooth(min(max((u-0.34)/0.42,0),1))
        truck_mound.scale=(1.5*grow,0.95*grow,0.55*grow)
    else:
        bucket_soil.scale=(1.35,1.45,0.90)
        truck_mound.scale=(0.68,0.43,0.25)
    bucket_soil.keyframe_insert("scale",frame=f)
    truck_mound.keyframe_insert("scale",frame=f)
    # kamera
    p0,p1,g0,g1=CAMS[SEG]; e=smooth(u)
    _cp=lerp3(p0,p1,e); _tg=lerp3(g0,g1,e)
    env=smooth(min(u/0.34,1.0))*(1-smooth(min(max((u-0.72)/0.28,0.0),1.0)))  # push-in, tahan, tarik keluar
    cam.location=tuple(_cp[i]+(_tg[i]-_cp[i])*0.10*env for i in range(3))
    cam.location=(cam.location[0],cam.location[1],cam.location[2]+0.05*math.sin(2*math.pi*t/4.5))
    cam.keyframe_insert("location",frame=f)
    target.location=_tg; target.keyframe_insert("location",frame=f)
    # highlight pulse di bucket (part aktif seg1/2/8), cahaya mengikuti
    pulse=1+0.10*math.sin(2*math.pi*t*1.8)
    for gr,base_r in ((glow_ring,1.0),(glow_ring2,1.0)):
        gr.location=(P2.x,P2.y-0.15,P2.z-0.25); gr.scale=(pulse,pulse,pulse)
        gr.keyframe_insert("location",frame=f); gr.keyframe_insert("scale",frame=f)
    glow_light.location=(P2.x,P2.y-2.6,P2.z+0.6)
    glow_light.data.energy=70+45*(0.5+0.5*math.sin(2*math.pi*t*1.8))
    glow_light.keyframe_insert("location",frame=f); glow_light.data.keyframe_insert("energy",frame=f)
    # selang bergoyang mengikuti boom (3 segmen melengkung)
    _ha=P0+d1*0.25+up1*0.52; _hb=P1-d2*0.35+up2*0.40
    for hi,ho in enumerate(sway_hoses):
        _m1=_ha+(_hb-_ha)*((hi+0.5)/3); _m1.z-=0.16+0.05*math.sin(2*math.pi*t/1.9+hi); _m1.y=0.42
        _m0=_ha+(_hb-_ha)*(hi/3); _m0.y=0.42
        _m2=_ha+(_hb-_ha)*((hi+1)/3); _m2.y=0.42
        _mid=(_m0+_m2)/2; _mid.z-=0.13+0.05*math.sin(2*math.pi*t/1.9+hi)
        _dir=_m2-_m0; ho.location=tuple(_mid); ho.scale=(1,1,_dir.length/2)
        ho.rotation_mode='QUATERNION'; ho.rotation_quaternion=Vector((0,0,1)).rotation_difference(_dir.normalized())
        ho.keyframe_insert("location",frame=f); ho.keyframe_insert("scale",frame=f); ho.keyframe_insert("rotation_quaternion",frame=f)
    # --- seg3 pompa berputar + aliran cyan ke boom ---
    if SEG==3:
        pump_rotor.rotation_euler=(0,-2*math.pi*t*1.6,0)
        pump_rotor.keyframe_insert("rotation_euler",frame=f)
        for i,b in enumerate(flow_balls):
            b.location=path_pos(PUMP_PATH, t*0.55+i/len(flow_balls))
            b.keyframe_insert("location",frame=f)
    # --- seg4 Pascal: piston kecil mendorong, gauge naik, cincin tekanan menyebar ---
    if SEG==4:
        push=smooth(min(u*1.25,1.0))
        pascal_piston.location=(-0.85+0.85*push,0,0)
        pascal_piston.keyframe_insert("location",frame=f)
        pascal_rod.location=(-1.75+0.85*push,0,0)
        pascal_rod.keyframe_insert("location",frame=f)
        pascal_oil.scale=(1,1,1.0-0.30*push)  # sumbu lokal z = panjang silinder terotasi
        pascal_oil.location=(0.65+0.42*push,0,0)
        pascal_oil.keyframe_insert("scale",frame=f)
        pascal_oil.keyframe_insert("location",frame=f)
        gauge_needle.rotation_euler=(0,math.radians(-115+225*push+6*math.sin(2*math.pi*t*2)*push),0)
        gauge_needle.keyframe_insert("rotation_euler",frame=f)
        for i,r in enumerate(pascal_rings):
            ph=(t*0.45+i/3.0)%1.0
            r.location=(-0.35+2.1*ph,0,0)
            s=0.55+0.72*ph
            r.scale=(s,s,s)
            r.keyframe_insert("location",frame=f); r.keyframe_insert("scale",frame=f)
    # --- seg6 katup: spool geser, aliran ganti arah di tengah ---
    if SEG==6:
        slide=math.tanh(3.2*math.sin(2*math.pi*(u-0.02)))  # -1..1, ganti arah ~u=0.5
        spool.location=(0.34*slide,-0.30,0)
        spool.keyframe_insert("location",frame=f)
        big_joy_stick.rotation_euler=(0,math.radians(20)*slide,0)
        big_joy_stick.keyframe_insert("rotation_euler",frame=f)
        out_path = VALVE_OUT_A if slide<0 else VALVE_OUT_B
        for i,b in enumerate(flow_balls):
            if i<5:
                b.location=path_pos(VALVE_IN, t*0.8+i/5)
            else:
                b.location=path_pos(out_path, t*0.55+(i-5)/9)
            b.keyframe_insert("location",frame=f)
    # --- seg7 tangki return: aliran kembali, permukaan bergelombang, gelembung ---
    if SEG==7:
        for i,b in enumerate(flow_balls):
            if i<9:
                b.location=path_pos(TANK_RETURN, t*0.45+i/9)
            else:
                b.location=path_pos(TANK_OUT, t*0.6+(i-9)/5)
            b.keyframe_insert("location",frame=f)
        tank_surface.rotation_euler=(math.radians(2.2)*math.sin(2*math.pi*t/1.7),
                                     math.radians(1.6)*math.sin(2*math.pi*t/2.3),0)
        tank_surface.location=(0,0,0.29+0.018*math.sin(2*math.pi*t/1.7))
        tank_surface.keyframe_insert("rotation_euler",frame=f)
        tank_surface.keyframe_insert("location",frame=f)
        for i,b in enumerate(tank_bubbles):
            ph=(t*0.35+i/8.0)%1.0
            b.location=(-0.45+0.11*i,0,-0.55+0.78*ph)
            b.keyframe_insert("location",frame=f)
    # --- seg8 tanah menuang ke truk ---
    if SEG==8:
        pouring = 0.34<u<0.82
        for i,b in enumerate(soil_bits):
            if pouring:
                ph=((t*1.5)+i/len(soil_bits))%1.0
                b.location=(4.35+0.28*math.sin(i*2.3),1.55+0.32*math.cos(i*1.7),
                            3.55-1.75*ph*ph)
                s=1.0-0.35*ph; b.scale=(s,s,s)
            else:
                b.location=(0,0,-5); b.scale=(0.01,0.01,0.01)
            b.keyframe_insert("location",frame=f); b.keyframe_insert("scale",frame=f)

print(f"OBJECTS={len(bpy.data.objects)} SEG={SEG} FRAMES={START}-{END}")
t0=time.time()
if STILL:
    sc.frame_set(START)
    path=os.path.join(OUT,"visual_v6",f"qc_seg{SEG}.jpg")
    sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
    print(f"STILL_SAVED={path}")
else:
    fdir=os.path.join(OUT,"visual_v6",f"frames_seg{SEG}")
    os.makedirs(fdir,exist_ok=True)
    sc.frame_start,sc.frame_end=START,END
    sc.render.filepath=os.path.join(fdir,"f_")
    bpy.ops.render.render(animation=True)
print(f"RENDER_SECONDS={time.time()-t0:.1f} SEG={SEG} FRAMES={END-START+1}")
