#!/usr/bin/env python3
"""v5 -> v6: realisme (AgX, PBR worn aktif, shadow asli, bevel, langit gradasi,
glow diperkecil). Menghasilkan scene_v6_full.py & scene_v6_cut.py."""
import os, re
BASE = os.path.expanduser("~/workspace/clips/global-excavator-hydraulic-20261231")
os.chdir(BASE)

HEADER = """
# --- V6 realisme ---
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.55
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
"""

def sub(s, old, new, cnt=1, must=True):
    n = s.count(old)
    if must and n == 0: raise SystemExit(f"TIDAK KETEMU: {old[:90]}")
    return s.replace(old, new, cnt if cnt else n)

# ---------------- FULL ----------------
s = open("scene_v5_full.py").read()
s = sub(s, "sc.view_settings.view_transform = 'Standard'\nsc.render.engine = 'BLENDER_EEVEE'\nsc.eevee.taa_render_samples = 1\nsc.eevee.use_shadows = False",
           "sc.render.engine = 'BLENDER_EEVEE'" + HEADER)
# worn paint aktif (noise + bump), detail diturunkan agar CPU sanggup
s = sub(s, "    return base_mat(name, rgb, 0.25, 0.42)  # flat: noise worn mahal di software GL\n", "    if os.environ.get('V6_WORN','1')!='1': return base_mat(name, rgb, 0.25, 0.42)\n")
s = sub(s, "nz.inputs['Detail'].default_value = 5.0", "nz.inputs['Detail'].default_value = 3.0")
s = sub(s, "ramp.color_ramp.elements[0].position = 0.60", "ramp.color_ramp.elements[0].position = 0.52")
s = sub(s, "bp.inputs['Strength'].default_value = 0.18", "bp.inputs['Strength'].default_value = 0.35")
# ground: bump kuat
s = sub(s, """    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

def track_mat():""",
"""    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9
    bp.inputs['Distance'].default_value = 0.06
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def track_mat():""")
s = sub(s, "GROUND = base_mat('ground_flat',(0.72,0.54,0.36),0,0.95); TRACK = base_mat('track_flat',(0.15,0.15,0.17),0.4,0.7); HAZARD = hazard_mat()",
           "GROUND = ground_mat(); TRACK = track_mat(); HAZARD = hazard_mat()")
# warna linear realistis (AgX): kuning CAT, tanah, kulit, dsb diturunkan
for old,new in [
 ("YELLOW = worn_paint(\"yellow_paint\", (0.99,0.60,0.02))","YELLOW = worn_paint(\"yellow_paint\", (0.85,0.42,0.015))"),
 ("YELLOW2 = worn_paint(\"yellow_dark\", (0.90,0.46,0.03))","YELLOW2 = worn_paint(\"yellow_dark\", (0.68,0.32,0.02))"),
 ("STEEL  = base_mat(\"steel\", (0.58,0.64,0.68), 0.85, 0.35)","STEEL  = base_mat(\"steel\", (0.42,0.46,0.50), 0.9, 0.32)"),
 ("CHROME = base_mat(\"chrome\", (0.85,0.90,0.94), 0.95, 0.16)","CHROME = base_mat(\"chrome\", (0.80,0.85,0.90), 1.0, 0.07)"),
 ("GLASS  = base_mat(\"glass\", (0.42,0.68,0.80), 0.0, 0.12, alpha=0.42)","GLASS  = base_mat(\"glass\", (0.16,0.32,0.42), 0.1, 0.05, alpha=0.38)"),
 ("SOIL   = worn_paint(\"soil\", (0.48,0.33,0.20), worn=(0.34,0.22,0.13))","SOIL   = worn_paint(\"soil\", (0.30,0.18,0.09), worn=(0.16,0.10,0.05))"),
 ("SOIL_L = worn_paint(\"soil_light\", (0.66,0.49,0.32), worn=(0.50,0.36,0.22))","SOIL_L = worn_paint(\"soil_light\", (0.45,0.30,0.17), worn=(0.30,0.19,0.10))"),
 ("ROCK   = base_mat(\"rock\", (0.55,0.54,0.52), 0.0, 0.85)","ROCK   = worn_paint(\"rock\", (0.32,0.31,0.30), worn=(0.18,0.17,0.16))"),
 ("SKIN   = base_mat(\"skin\", (0.94,0.72,0.56), 0.0, 0.55)","SKIN   = base_mat(\"skin\", (0.72,0.44,0.30), 0.0, 0.6)"),
 ("CLOUD  = base_mat(\"cloud\", (1.0,0.94,0.88), 0.0, 0.9)","CLOUD  = base_mat(\"cloud\", (0.92,0.90,0.88), 0.0, 1.0, alpha=0.88)"),
 ("STRATA=[(0.62,0.38,0.22),(0.74,0.48,0.28),(0.52,0.32,0.20),(0.80,0.56,0.34),(0.46,0.28,0.18)]",
  "STRATA=[(0.40,0.22,0.11),(0.52,0.30,0.15),(0.33,0.18,0.09),(0.58,0.36,0.18),(0.28,0.15,0.08)]"),
]:
    s = sub(s, old, new)
# strata pakai worn paint bertekstur, bukan flat
s = s.replace('base_mat("strata_base",STRATA[lvl%5],0,0.95)', 'worn_paint("strata_base",STRATA[lvl%5])')
s = s.replace('base_mat("strata",STRATA[lvl%5],0,0.95)', 'worn_paint("strata",STRATA[lvl%5])')
s = s.replace('base_mat("strata_l",STRATA[lvl%5],0,0.95)', 'worn_paint("strata_l",STRATA[lvl%5])')
# langit: satu backdrop gradasi halus, bukan pita
s = sub(s, """[cube("sky_band",(0,20,z),(46,0.1,2.6),base_mat("sky_b",c,0,1)) for z,c in [(1.5,(1.0,0.74,0.48)),(4.2,(0.98,0.82,0.62)),(6.9,(0.78,0.86,0.88)),(9.6,(0.55,0.80,0.93)),(12.3,(0.38,0.72,0.94)),(15.5,(0.30,0.66,0.92))]]""",
"""cube("sky_backdrop",(0,21,8),(48,0.1,11),gradient_mat())""")
s = sub(s, "ramp.color_ramp.elements[0].color=(1.0,0.70,0.42,1)", "ramp.color_ramp.elements[0].color=(0.98,0.55,0.28,1)")
s = sub(s, "ramp.color_ramp.elements[1].color=(0.28,0.66,0.92,1)", "ramp.color_ramp.elements[1].color=(0.12,0.34,0.66,1)")
s = sub(s, "b.inputs[\"Emission Strength\"].default_value=0.12", "b.inputs[\"Emission Strength\"].default_value=0.55")
# bayangan palsu dimatikan (shadow asli), glow ring diperkecil/ditipiskan
s = sub(s, "SHADOW_M = base_mat(\"fake_shadow\",(0.45,0.33,0.21),0,1)", "SHADOW_M = base_mat(\"fake_shadow\",(0.14,0.10,0.06),0,1,alpha=0.42)")
s = sub(s, 'GLOW_M=base_mat("glow_cyan",(0,0.9,1),0,0.2,emission=(0,0.85,1),estr=3.2)',
           'GLOW_M=base_mat("glow_cyan",(0,0.9,1),0,0.2,emission=(0,0.85,1),estr=1.5)')
s = sub(s, 'glow_ring=torus("glow_ring",(0,0,0),1.05,0.045,GLOW_M,upper,rot=(math.pi/2,0,0))',
           'glow_ring=torus("glow_ring",(0,0,0),1.05,0.018,GLOW_M,upper,rot=(math.pi/2,0,0))')
s = sub(s, 'glow_ring2=torus("glow_ring2",(0,0,0),1.22,0.025,base_mat("glow_gold",(1,0.78,0.1),0,0.2,emission=(1,0.72,0.05),estr=2.6),upper,rot=(math.pi/2,0,0))',
           'glow_ring2=torus("glow_ring2",(0,0,0),1.16,0.010,base_mat("glow_gold",(1,0.78,0.1),0,0.2,emission=(1,0.72,0.05),estr=1.2),upper,rot=(math.pi/2,0,0))')
s = sub(s, "glow_light=light(\"glow_light\",'POINT',(3,-2.5,3.5),260,", "glow_light=light(\"glow_light\",'POINT',(3,-2.5,3.5),90,")
s = sub(s, "glow_light.data.energy=200+130*", "glow_light.data.energy=70+45*")
# matahari lebih tegas, sudut bayangan lebih kecil
s=s.replace("sun','SUN',(6,-4,12),5.2,","sun','SUN',(6,-4,12),3.4,")
s = sub(s, "sun.data.angle=math.radians(5)", "sun.data.angle=math.radians(2)\nfor _o in bpy.data.objects:\n    if _o.type=='LIGHT' and _o.name!='sun': _o.data.use_shadow=False")
s = sub(s, "light(\"fill\",'AREA',(-7,-7,7),170,", "light(\"fill\",'AREA',(-7,-7,7),110,")
# bevel tepi kubus besar
s = sub(s, """    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return link(o, material, parent)""",
"""    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if min(scale) > 0.07 and os.environ.get('V6_BEVEL','1')=='1':
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = min(0.035, min(scale)*0.35); bv.segments = 2
    return link(o, material, parent)""")
s=s.replace('"visual_v5"','"visual_v6"')
s=sub(s,"_bg.inputs[0].default_value = (0.30,0.66,0.92,1); _bg.inputs[1].default_value = 0.42","_bg.inputs[0].default_value = (0.10,0.26,0.50,1); _bg.inputs[1].default_value = 0.55")
s=sub(s,"_bg2.inputs[0].default_value = (0.34,0.70,0.94,1); _bg2.inputs[1].default_value = 1.0","_bg2.inputs[0].default_value = (0.14,0.34,0.62,1); _bg2.inputs[1].default_value = 0.9")
s=sub(s,'HILL   = base_mat("hill", (0.82,0.66,0.48), 0.0, 0.9)','HILL   = worn_paint("hill", (0.52,0.36,0.20))')
s=sub(s,'HILL2  = base_mat("hill2", (0.72,0.58,0.44), 0.0, 0.9)','HILL2  = worn_paint("hill2", (0.42,0.30,0.18))')

# --- koreksi visual dari still QC v6 ---
s=s.replace("sc.view_settings.exposure = 0.55","sc.view_settings.exposure = 0.20")
s=s.replace('cube("sky_backdrop",(0,21,8),(48,0.1,11),gradient_mat())','cube("sky_backdrop",(0,24,14),(80,0.1,26),gradient_mat())')
s=s.replace('CLOUD  = base_mat("cloud", (0.92,0.90,0.88), 0.0, 1.0, alpha=0.88)','CLOUD  = base_mat("cloud", (0.80,0.82,0.86), 0.0, 1.0)')
s=s.replace("(0.85,0.42,0.015)","(0.95,0.40,0.01)")
s=s.replace("ramp.color_ramp.elements[0].position = 0.52","ramp.color_ramp.elements[0].position = 0.62")
s=s.replace("bp.inputs['Strength'].default_value = 0.35","bp.inputs['Strength'].default_value = 0.15")
s=s.replace("ramp.color_ramp.elements[0].color = (0.44,0.29,0.17,1)","ramp.color_ramp.elements[0].color = (0.24,0.14,0.07,1)")
s=s.replace("ramp.color_ramp.elements[1].color = (0.76,0.56,0.36,1)","ramp.color_ramp.elements[1].color = (0.52,0.34,0.19,1)")
s=s.replace("ramp.color_ramp.elements[1].color=(0.12,0.34,0.66,1)","ramp.color_ramp.elements[1].color=(0.05,0.20,0.52,1)")
s=s.replace('person(3.9,-3.7,(0.15,0.70,0.45)','person(3.9,-3.7,(0.02,0.38,0.20)')
s=s.replace('person(-2.7,-2.4,(0.95,0.55,0.15)','person(-2.7,-2.4,(0.85,0.32,0.03)')

# --- grade v6b: cahaya & warna lebih dalam, hapus elemen kartun ---
s=s.replace("sc.view_settings.exposure = 0.20","sc.view_settings.exposure = 0.0")
s=s.replace("sun','SUN',(6,-4,12),5.2,","sun','SUN',(6,-4,12),3.4,")
s=s.replace("fill','AREA',(-7,-7,7),110,","fill','AREA',(-7,-7,7),55,")
s=s.replace("(0.95,0.40,0.01)","(0.82,0.33,0.008)")
s=s.replace("ramp.color_ramp.elements[0].color = (0.24,0.14,0.07,1)","ramp.color_ramp.elements[0].color = (0.15,0.085,0.04,1)")
s=s.replace("ramp.color_ramp.elements[1].color = (0.52,0.34,0.19,1)","ramp.color_ramp.elements[1].color = (0.34,0.20,0.10,1)")
s=s.replace("STRATA=[(0.40,0.22,0.11),(0.52,0.30,0.15),(0.33,0.18,0.09),(0.58,0.36,0.18),(0.28,0.15,0.08)]","STRATA=[(0.26,0.14,0.07),(0.34,0.19,0.09),(0.21,0.11,0.05),(0.38,0.22,0.11),(0.18,0.09,0.045)]")
s=s.replace('TEAL   = base_mat("teal", (0.04,0.52,0.55), 0.2, 0.42)','TEAL   = base_mat("teal", (0.01,0.20,0.23), 0.2, 0.42)')
s=s.replace('PANTS  = base_mat("pants", (0.20,0.26,0.46), 0.0, 0.7)','PANTS  = base_mat("pants", (0.03,0.05,0.14), 0.0, 0.7)')
s=s.replace('person(3.9,-3.7,(0.02,0.38,0.20)','person(3.9,-3.7,(0.01,0.16,0.07)')
s=s.replace('sphere("cloud", (x,y,z), 0.85*s, CLOUD, scale=(1.6,0.55,0.78))','pass # awan kartun dihapus v6')
s=s.replace('sphere("cloud2", (x+0.9*s,y,z+0.25*s), 0.6*s, CLOUD, scale=(1.5,0.5,0.5))','pass')
s=s.replace('sphere("sun_disc", (-8.5,14,8.6), 1.0,','sphere("sun_disc", (-8.5,14,8.6), 0.001,')
s=s.replace('for i in range(5):\n    bg=empty(f"bird{i}"','for i in range(0):\n    bg=empty(f"bird{i}"')
s=s.replace('b.inputs["Emission Strength"].default_value=0.55','b.inputs["Emission Strength"].default_value=0.38')
open("scene_v6_full.py","w").write(s); print("scene_v6_full.py ok")

# ---------------- CUT ----------------
s = open("scene_v5_cut.py").read()
s = sub(s, "sc.view_settings.view_transform='Standard'; sc.render.engine='BLENDER_EEVEE'\nsc.eevee.taa_render_samples=1; sc.eevee.use_shadows=False",
           "sc.render.engine='BLENDER_EEVEE'" + HEADER)
# material cutaway: warna linear + tanah bertekstur noise
s = sub(s, 'YEL=brick_mat("yel",(0.98,0.62,0.04),(0.93,0.57,0.05),(0.78,0.48,0.08),4.5)',
           'YEL=brick_mat("yel",(0.85,0.42,0.015),(0.76,0.37,0.02),(0.55,0.28,0.03),4.5)')
s = sub(s, 'YEL2=mat("yel2",(0.88,0.52,0.05),0.25,0.42)', 'YEL2=mat("yel2",(0.68,0.32,0.02),0.25,0.42)')
s = sub(s, 'TEAL=brick_mat("teal",(0.06,0.52,0.54),(0.05,0.47,0.50),(0.04,0.34,0.36),4.5)',
           'TEAL=brick_mat("teal",(0.02,0.30,0.32),(0.015,0.26,0.28),(0.01,0.16,0.18),4.5)')
s = sub(s, 'CHROME=mat("chrome",(0.88,0.92,0.96),0.95,0.14)', 'CHROME=mat("chrome",(0.80,0.85,0.90),1.0,0.07)')
s = sub(s, 'GLASS=mat("glass",(0.45,0.80,0.88),0,0.12,alpha=0.28)', 'GLASS=mat("glass",(0.16,0.38,0.48),0.1,0.05,alpha=0.30)')
s = sub(s, 'SOIL=mat("soil",(0.48,0.33,0.20),0,0.9); SOILL=mat("soill",(0.66,0.49,0.32),0,0.9)',
           'SOIL=mat("soil",(0.30,0.18,0.09),0,0.95); SOILL=mat("soill",(0.45,0.30,0.17),0,0.95)')
s = sub(s, 'GROUND=mat("ground",(0.70,0.52,0.34),0,0.95); CLOUD=mat("cloud",(1,0.94,0.88),0,0.9)',
           'GROUND=mat("ground",(0.48,0.32,0.18),0,0.98); CLOUD=mat("cloud",(0.92,0.90,0.88),0,1.0,alpha=0.88)')
# noise bump untuk ground cutaway
s = sub(s, 'OILM=mat("oil",(0.20,0.75,0.85),0,0.2,alpha=0.55)',
"""OILM=mat("oil",(0.20,0.75,0.85),0,0.2,alpha=0.55)
def _noise_bump(m,scale=3.0,strength=0.8,dist=0.05,c_dark=None):
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value=(0.4,0.4,0.4)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale
    nz.inputs['Detail'].default_value=3.0
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],nz.inputs['Vector'])
    if c_dark:
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color=(*c_dark,1)
        ramp.color_ramp.elements[1].color=tuple(b.inputs['Base Color'].default_value)
        nt.links.new(nz.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
    nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
_noise_bump(GROUND,4.0,0.9,0.06,(0.26,0.16,0.09))
_noise_bump(SOIL,5.0,0.7,0.04,(0.16,0.10,0.05))""")
s = sub(s, 'SKIN=mat("skin",(0.94,0.72,0.56),0,0.55)', 'SKIN=mat("skin",(0.72,0.44,0.30),0,0.6)')
# bevel kubus besar
s = sub(s, """    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.scale=scale
    bpy.ops.object.transform_apply(scale=True); return link(o,m,p)""",
"""    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.scale=scale
    bpy.ops.object.transform_apply(scale=True)
    if min(scale)>0.07 and os.environ.get('V6_BEVEL','1')=='1':
        bv=o.modifiers.new("bev",'BEVEL'); bv.width=min(0.035,min(scale)*0.35); bv.segments=2
    return link(o,m,p)""")
# langit gradasi satu backdrop (gradient_mat ada di file cut? cek; bila tidak, buat)
if "def gradient_mat" in s:
    s = sub(s, """[cube("sky_band",(0,20,z),(46,0.1,2.6),mat("sky_b",c,0,1)) for z,c in [(1.5,(1.0,0.74,0.48)),(4.2,(0.98,0.82,0.62)),(6.9,(0.78,0.86,0.88)),(9.6,(0.55,0.80,0.93)),(12.3,(0.38,0.72,0.94)),(15.5,(0.30,0.66,0.92))]]""",
            """cube("sky_backdrop",(0,21,8),(48,0.1,11),gradient_mat())""")
    s = s.replace("ramp.color_ramp.elements[0].color=(1.0,0.70,0.42,1)","ramp.color_ramp.elements[0].color=(0.98,0.55,0.28,1)")
    s = s.replace("ramp.color_ramp.elements[1].color=(0.28,0.66,0.92,1)","ramp.color_ramp.elements[1].color=(0.12,0.34,0.66,1)")
    s = s.replace('b.inputs["Emission Strength"].default_value=0.12','b.inputs["Emission Strength"].default_value=0.55')
s = sub(s, 'SHADOW_M=mat("fake_shadow",(0.45,0.33,0.21),0,1)', 'SHADOW_M=mat("fake_shadow",(0.14,0.10,0.06),0,1,alpha=0.42)')
s = sub(s, 'GLOW_M=mat("glow_cyan",(0,0.9,1),0,0.2,emis=(0,0.85,1),estr=3.4)',
           'GLOW_M=mat("glow_cyan",(0,0.9,1),0,0.2,emis=(0,0.85,1),estr=1.5)')
s = sub(s, 'glow_ring=tor("glow_ring",(0,-0.75,3),1.25,0.05,GLOW_M,rot=(math.pi/2,0,0))',
           'glow_ring=tor("glow_ring",(0,-0.75,3),1.25,0.020,GLOW_M,rot=(math.pi/2,0,0))')
s = sub(s, 'glow_ring2=tor("glow_ring2",(0,-0.78,3),1.45,0.028,mat("glow_gold",(1,0.78,0.1),0,0.2,emis=(1,0.72,0.05),estr=2.8),rot=(math.pi/2,0,0))',
           'glow_ring2=tor("glow_ring2",(0,-0.78,3),1.36,0.011,mat("glow_gold",(1,0.78,0.1),0,0.2,emis=(1,0.72,0.05),estr=1.2),rot=(math.pi/2,0,0))')
s = sub(s, 'sun=light("sun",(-6,-6,10),2.6)', 'sun=light("sun",(-6,-6,10),4.6)')
s = sub(s, 'fill=light("fill",(7,-8,6),0.30,', 'fill=light("fill",(7,-8,6),0.22,')
s=s.replace('"visual_v5"','"visual_v6"')
s=s.replace('STRATA=[(0.62,0.38,0.22),(0.74,0.48,0.28),(0.52,0.32,0.20),(0.80,0.56,0.34),(0.46,0.28,0.18)]','STRATA=[(0.40,0.22,0.11),(0.52,0.30,0.15),(0.33,0.18,0.09),(0.58,0.36,0.18),(0.28,0.15,0.08)]')

s=s.replace("sc.view_settings.exposure = 0.55","sc.view_settings.exposure = 0.20")
s=s.replace('cube("sky_backdrop",(0,21,8),(48,0.1,11),gradient_mat())','cube("sky_backdrop",(0,24,14),(80,0.1,26),gradient_mat())')
s=s.replace('CLOUD=mat("cloud",(0.92,0.90,0.88),0,1.0,alpha=0.88)','CLOUD=mat("cloud",(0.80,0.82,0.86),0,1.0)')
s=s.replace("(0.85,0.42,0.015)","(0.95,0.40,0.01)")

s=s.replace("sc.view_settings.exposure = 0.20","sc.view_settings.exposure = 0.0")
s=s.replace('sun=light("sun",(-6,-6,10),4.6)','sun=light("sun",(-6,-6,10),3.2)')
s=s.replace("(0.95,0.40,0.01)","(0.82,0.33,0.008)")
s=s.replace('YEL=brick_mat("yel",(0.82,0.33,0.008),(0.76,0.37,0.02),(0.55,0.28,0.03),4.5)','YEL=brick_mat("yel",(0.82,0.33,0.008),(0.78,0.31,0.01),(0.74,0.29,0.01),4.5)')
s=s.replace('TEAL=brick_mat("teal",(0.02,0.30,0.32),(0.015,0.26,0.28),(0.01,0.16,0.18),4.5)','TEAL=brick_mat("teal",(0.01,0.20,0.23),(0.01,0.18,0.21),(0.01,0.16,0.19),4.5)')
s=s.replace("STRATA=[(0.40,0.22,0.11),(0.52,0.30,0.15),(0.33,0.18,0.09),(0.58,0.36,0.18),(0.28,0.15,0.08)]","STRATA=[(0.26,0.14,0.07),(0.34,0.19,0.09),(0.21,0.11,0.05),(0.38,0.22,0.11),(0.18,0.09,0.045)]")
s=s.replace('GROUND=mat("ground",(0.48,0.32,0.18),0,0.98)','GROUND=mat("ground",(0.34,0.20,0.10),0,0.98)')
s=s.replace('PANTS=mat("pants",(0.2,0.26,0.46),0,0.7)','PANTS=mat("pants",(0.03,0.05,0.14),0,0.7)')
open("scene_v6_cut.py","w").write(s); print("scene_v6_cut.py ok")
