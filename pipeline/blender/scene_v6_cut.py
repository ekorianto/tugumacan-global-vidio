# Excavator v3: segmen kunci 3-7 close-up cutaway detail (Layout GSSI technique)
# blender -b --factory-startup -P scene_v3.py -- --seg 3 [--start 1 --end 300 | --still 150]
import bpy, math, os, sys, random
from mathutils import Vector
OUT=os.path.expanduser("~/workspace/clips/global-excavator-hydraulic-20261231")
def arg(n,d=None): return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
SEG=int(arg("--seg","3")); START=int(arg("--start","1")); END=int(arg("--end","300"))
STILL=arg("--still")
if STILL: START=END=int(STILL)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,300; sc.render.fps=30
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
sc.render.engine='BLENDER_EEVEE'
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

try: sc.eevee.use_raytracing=False
except Exception: pass

def mat(name,rgb,met=0.0,rough=0.5,emis=None,estr=0.0,alpha=1.0):
    m=bpy.data.materials.new(name); b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*rgb,1); b.inputs["Metallic"].default_value=met
    b.inputs["Roughness"].default_value=rough
    if emis: b.inputs["Emission Color"].default_value=(*emis,1); b.inputs["Emission Strength"].default_value=estr
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
    return m
def brick_mat(name,c1,c2,mortar,scale=3.0):
    m=mat(name,c1,0.3,0.5); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value=(1.4,1.4,1.4)
    br=nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1)
    br.inputs['Mortar'].default_value=(*mortar,1); br.inputs['Scale'].default_value=scale
    br.inputs['Mortar Size'].default_value=0.015; br.inputs['Brick Width'].default_value=0.30
    br.inputs['Row Height'].default_value=0.55; br.offset=0.0
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],br.inputs['Vector'])
    nt.links.new(br.outputs['Color'],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.5; bp.inputs['Distance'].default_value=0.02
    nt.links.new(br.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
YEL=brick_mat("yel",(0.82,0.33,0.008),(0.78,0.31,0.01),(0.74,0.29,0.01),4.5)
YEL2=mat("yel2",(0.68,0.32,0.02),0.25,0.42)
TEAL=brick_mat("teal",(0.01,0.20,0.23),(0.01,0.18,0.21),(0.01,0.16,0.19),4.5)
DARK=mat("dark",(0.16,0.19,0.22),0.5,0.5); STEEL=mat("steel",(0.58,0.64,0.68),0.85,0.35)
CHROME=mat("chrome",(0.80,0.85,0.90),1.0,0.07); RUB=mat("rub",(0.05,0.06,0.07),0,0.88)
GLASS=mat("glass",(0.16,0.38,0.48),0.1,0.05,alpha=0.30)
CYAN=mat("cyan",(0.10,0.85,0.92),0,0.3,emis=(0.05,0.75,0.85),estr=2.0)
ORNG=mat("orng",(0.98,0.55,0.12),0,0.35,emis=(0.9,0.45,0.05),estr=1.2)
WHITE=mat("white",(0.97,0.96,0.92),0,0.5); RED=mat("red",(0.86,0.16,0.13),0.1,0.45)
SOIL=mat("soil",(0.30,0.18,0.09),0,0.95); SOILL=mat("soill",(0.45,0.30,0.17),0,0.95)
GROUND=mat("ground",(0.34,0.20,0.10),0,0.98); CLOUD=mat("cloud",(0.80,0.82,0.86),0,1.0)
OILM=mat("oil",(0.20,0.75,0.85),0,0.2,alpha=0.55)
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
_noise_bump(SOIL,5.0,0.7,0.04,(0.16,0.10,0.05))
LAMP=mat("lamp",(1,0.92,0.7),0,0.3,emis=(1,0.88,0.55),estr=2.2)
SKIN=mat("skin",(0.72,0.44,0.30),0,0.6); PANTS=mat("pants",(0.03,0.05,0.14),0,0.7)

def link(o,m=None,p=None):
    if m: o.data.materials.append(m)
    if p: o.parent=p
    return o
def cube(n,loc,scale,m,p=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.scale=scale
    bpy.ops.object.transform_apply(scale=True)
    if min(scale)>0.07 and os.environ.get('V6_BEVEL','1')=='1':
        bv=o.modifiers.new("bev",'BEVEL'); bv.width=min(0.035,min(scale)*0.35); bv.segments=2
    return link(o,m,p)
def cyl(n,loc,r,d,m,p=None,rot=(0,0,0),v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v)
    o=bpy.context.object; o.name=n; bpy.ops.object.shade_smooth_by_angle(angle=0.5236); return link(o,m,p)
def sph(n,loc,r,m,p=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=20,ring_count=14)
    o=bpy.context.object; o.name=n; o.scale=scale; bpy.ops.object.shade_smooth_by_angle(angle=0.5236); return link(o,m,p)
def tor(n,loc,maj,mino,m,p=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=maj,minor_radius=mino,location=loc,rotation=rot,major_segments=40,minor_segments=10)
    o=bpy.context.object; o.name=n; bpy.ops.object.shade_smooth_by_angle(angle=0.5236); return link(o,m,p)
def empty(n,loc=(0,0,0),p=None):
    e=bpy.data.objects.new(n,None); e.location=loc; bpy.context.collection.objects.link(e)
    if p: e.parent=p
    return e
def beam(n,p1,p2,r,m,p=None,v=14):
    p1,p2=Vector(p1),Vector(p2); d=p2-p1
    o=cyl(n,tuple((p1+p2)/2),r,d.length,m,p,v=v); o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized()); return o
def hose(n,pts,r,m,p=None):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,pt in zip(sp.bezier_points,pts):
        bp.co=pt; bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(n,cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    if p: o.parent=p
    return o
def bolts(cx,cy,cz,rad,n,m=STEEL,r=0.05):
    for i in range(n):
        a=i*2*math.pi/n
        cyl("bolt",(cx+rad*math.cos(a),cy,cz+rad*math.sin(a)),r,0.09,m,rot=(math.pi/2,0,0),v=6)
def plate_label(x,y,z,w=0.55,h=0.34,p=None):
    cube("plate",(x,y,z),(w/2,0.015,h/2),WHITE,p)
    cube("plate_red",(x,y-0.012,z+h*0.30),(w/2,0.015,h*0.16),RED,p)
    cube("plate_line",(x,y-0.012,z-h*0.12),(w*0.36,0.015,0.02),DARK,p)
def gauge(x,y,z,r=0.42):
    g=empty("gauge",(x,y,z))
    cyl("gauge_body",(0,0,0),r,0.16,DARK,g,rot=(math.pi/2,0,0),v=28)
    cyl("gauge_face",(0,-0.09,0),r*0.86,0.03,WHITE,g,rot=(math.pi/2,0,0),v=28)
    for i in range(7):
        a=math.radians(210-i*40)
        cube("tick",(r*0.68*math.cos(a),-0.115,r*0.68*math.sin(a)),(0.035,0.01,0.09),DARK,g,rot=(0,-a+math.pi/2,0))
    tor("gauge_rim",(0,-0.10,0),r*0.92,0.035,CHROME,g,rot=(math.pi/2,0,0))
    needle=empty("needle",(0,-0.13,0),g)
    cube("needle_arm",(0,0,r*0.34),(0.028,0.012,r*0.36),RED,needle)
    cyl("needle_hub",(0,0,0),0.07,0.05,DARK,needle,rot=(math.pi/2,0,0),v=14)
    return g,needle
def person(x,y,vest_rgb,point=True):
    g=empty("person",(x,y,0)); vest=mat("vest",vest_rgb,0,0.65)
    for sx in (-0.11,0.11):
        cyl("leg",(sx,0,0.40),0.085,0.80,PANTS,g,v=12); cube("shoe",(sx,-0.07,0.05),(0.09,0.17,0.05),RUB,g)
    cyl("torso",(0,0,1.12),0.21,0.62,vest,g,v=16)
    cube("vest_stripe",(0,-0.20,1.12),(0.20,0.02,0.05),WHITE,g)
    sph("head",(0,0,1.68),0.19,SKIN,g); sph("helmet",(0,0,1.79),0.215,YEL2,g,scale=(1,1,0.72))
    cyl("brim",(0,0,1.72),0.26,0.035,YEL2,g,v=18)
    for sx in (-0.07,0.07): sph("eye",(sx,-0.175,1.68),0.022,DARK,g)
    if point:
        beam("arm_r",(0.24,0,1.34),(0.58,-0.18,1.95),0.065,vest,g,v=10); sph("hand",(0.60,-0.19,1.98),0.07,SKIN,g)
        beam("arm_l",(-0.24,0,1.34),(-0.36,0.05,0.95),0.065,vest,g,v=10); sph("hand",(-0.36,0.05,0.92),0.07,SKIN,g)
    return g
def gear(cx,cy,cz,r,teeth,m):
    g=empty("gear",(cx,cy,cz))
    cyl("gear_disc",(0,0,0),r,0.30,m,g,rot=(math.pi/2,0,0),v=28)
    for i in range(teeth):
        a=i*2*math.pi/teeth
        cube("tooth",(r*1.02*math.cos(a),0,r*1.02*math.sin(a)),(0.13,0.15,0.11),m,g,rot=(0,-a,0))
    cyl("gear_hub",(0,-0.18,0),r*0.30,0.10,STEEL,g,rot=(math.pi/2,0,0),v=16)
    cyl("gear_shaft",(0,-0.26,0),r*0.14,0.14,CHROME,g,rot=(math.pi/2,0,0),v=12)
    return g
def flow_spheres(pts,n=14,r=0.075,m=CYAN):
    # pts: polyline; returns spheres + updater data
    spheres=[sph("flow",pts[0],r,m) for _ in range(n)]
    segs=[]; total=0
    for a,b in zip(pts,pts[1:]):
        L=(Vector(b)-Vector(a)).length; segs.append(L); total+=L
    def pos(u):
        d=(u%1.0)*total
        for i,L in enumerate(segs):
            if d<=L:
                t=d/L if L else 0; return Vector(pts[i]).lerp(Vector(pts[i+1]),t)
            d-=L
        return Vector(pts[-1])
    return spheres,pos

# latar
world=bpy.data.worlds.new("W"); sc.world=world; world.use_nodes=True
bg=world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.30,0.66,0.92,1); bg.inputs[1].default_value=0.55
cube("ground",(0,2,-0.12),(22,18,0.12),GROUND)
for i,(y,z,w) in enumerate([(8.5,0.5,20),(10.5,1.3,22)]):
    cube("terrace",(0,y,z-0.5),(w/2,1.4,0.55),mat("hill",(0.82,0.66,0.48),0,0.9))
for (x,y,z,s) in [(-6,12,8.2,1.0),(3.5,13,9.0,1.3),(8.5,12,7.6,0.8)]:
    sph("cloud",(x,y,z),0.85*s,CLOUD,scale=(1.6,0.55,0.78))
random.seed(7)
for i in range(12):
    sph("rock",(random.uniform(-6,7),random.uniform(-3,3.5),0.08),random.uniform(0.09,0.22),mat("rock",(0.55,0.54,0.52),0,0.85),scale=(1,0.85,0.65))
# platform baja
cube("platform",(0,0.3,0.10),(3.1,1.15,0.10),DARK)
for dx in (-2.8,-1.4,0,1.4,2.8): cube("plat_stripe",(dx,-0.88,0.21),(0.30,0.06,0.012),YEL2)
# lampu
def light(n,loc,energy,color=(1,0.9,0.78)):
    ld=bpy.data.lights.new(n,'SUN'); ld.energy=energy; ld.color=color
    o=bpy.data.objects.new(n,ld); o.location=loc; bpy.context.collection.objects.link(o); return o
sun=light("sun",(-6,-6,10),3.2); sun.rotation_euler=(math.radians(48),math.radians(-18),math.radians(-32))
fill=light("fill",(7,-8,6),0.22,(0.85,0.92,1.0)); fill.rotation_euler=(math.radians(60),0,math.radians(35))
rim=light("rim",(4,8,9),1.5,(1,0.8,0.55)); rim.rotation_euler=(math.radians(-50),0,math.radians(160))
cam_data=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",cam_data)
bpy.context.collection.objects.link(cam); sc.camera=cam; cam_data.lens=37
def set_cam(loc,target):
    cam.location=loc
    d=Vector(target)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()

anim=None
if SEG==3:  # POMPA cutaway + selang transparan + gauge
    person(-2.15,-0.85,(0.95,0.55,0.15))
    # motor kiri
    cyl("motor",(-2.05,0.35,2.55),0.78,1.35,TEAL,rot=(0,math.pi/2,0),v=26)
    for i in range(6): tor("motor_fin",(-2.55+i*0.20,0.35,2.55),0.80,0.045,DARK,rot=(0,math.pi/2,0))
    cube("motor_box",(-2.05,0.35,3.48),(0.42,0.34,0.18),DARK); plate_label(-2.05,-0.47,2.55,0.6,0.36)
    cube("motor_foot",(-2.05,0.35,1.55),(0.65,0.45,0.35),DARK)
    beam("shaft",(-1.35,0.35,2.55),(-0.75,0.35,2.55),0.13,CHROME)
    # rumah pompa cutaway: cincin + panel belakang, gir terlihat
    cyl("pump_back",(-0.05,0.62,2.55),1.12,0.22,YEL,rot=(math.pi/2,0,0),v=32)
    tor("pump_ring",(-0.05,0.18,2.55),1.08,0.13,YEL2,rot=(math.pi/2,0,0))
    tor("pump_seal",(-0.05,0.02,2.55),0.98,0.045,RUB,rot=(math.pi/2,0,0))
    bolts(-0.05,-0.02,2.55,1.08,10)
    g1=gear(-0.42,0.28,2.78,0.52,10,STEEL); g2=gear(0.34,0.28,2.30,0.42,9,DARK)
    cube("pump_foot",(-0.05,0.35,1.25),(0.75,0.45,0.30),DARK)
    # selang transparan ke silinder mini kanan atas
    hose_pts=[(0.85,0.1,3.25),(1.55,-0.15,3.95),(2.25,-0.1,4.55)]
    hose("hose_glass",hose_pts,0.17,GLASS); hose("hose_core",hose_pts,0.10,OILM)
    for p in (hose_pts[0],hose_pts[-1]): cyl("fitting",p,0.21,0.30,STEEL,rot=(math.radians(35),0,math.radians(-35)),v=14)
    flow,flowpos=flow_spheres(hose_pts,12,0.085)
    cyl("mini_barrel",(2.55,0.25,5.05),0.34,1.25,YEL,rot=(0,math.radians(38),0),v=22)
    tor("mini_seal",(2.32,0.25,4.62),0.30,0.05,RUB,rot=(0,math.radians(38),0))
    rod=beam("mini_rod",(2.72,0.25,5.45),(3.05,0.25,6.05),0.11,CHROME)
    gg,needle=gauge(1.95,-0.55,1.85,0.46)
    beam("gauge_pipe",(1.55,-0.2,2.2),(1.95,-0.45,2.28),0.05,STEEL)
    set_cam((0.1,-11.0,3.4),(0.1,0,3.1))
    def anim(t):
        g1.rotation_euler=(0,-t*math.pi*4,0); g2.rotation_euler=(0,t*math.pi*4*10/9+0.3,0)
        for i,s in enumerate(flow): s.location=flowpos(t*0.55+i/len(flow))
        needle.rotation_euler=(0,math.radians(115-150*min(1,t*1.4)),0)
elif SEG==4:  # PASCAL dua silinder
    person(-2.55,-0.85,(0.15,0.70,0.45))
    # pipa penghubung transparan + oli
    pipe=[(-1.55,0,2.05),(-0.5,-0.1,1.72),(0.6,-0.1,1.72),(1.55,0,2.05)]
    hose("pipe_glass",pipe,0.20,GLASS); hose("pipe_oil",pipe,0.13,OILM)
    flow,flowpos=flow_spheres(pipe,12,0.09)
    # silinder kecil kiri: piston dorong turun
    cyl("small_barrel",(-1.55,0.25,3.15),0.42,1.9,TEAL,v=24)
    tor("small_rim",(-1.55,0.25,4.08),0.42,0.06,DARK); tor("small_seal",(-1.55,0.25,2.28),0.38,0.05,RUB)
    plate_label(-1.55,-0.20,3.15,0.5,0.32)
    small_piston=empty("small_piston",(-1.55,0.25,4.35))
    cyl("small_disc",(0,0,0),0.36,0.20,STEEL,small_piston,v=22)
    tor("small_pseal",(0,0,-0.12),0.34,0.045,RUB,small_piston)
    cyl("small_rod",(0,0,0.75),0.11,1.35,CHROME,small_piston,v=14)
    cube("push_block",(0,0,1.55),(0.42,0.42,0.16),YEL2,small_piston)
    # silinder besar kanan: piston luas naik angkat beban
    cyl("big_barrel",(1.55,0.25,3.05),0.78,2.1,YEL,v=28)
    tor("big_rim",(1.55,0.25,4.08),0.78,0.07,DARK); tor("big_seal",(1.55,0.25,2.10),0.72,0.055,RUB)
    bolts(1.55,-0.55,2.05,0.0,1)  # placeholder kecil
    plate_label(1.55,-0.56,3.05,0.62,0.36)
    big_piston=empty("big_piston",(1.55,0.25,3.95))
    cyl("big_disc",(0,0,0),0.70,0.24,STEEL,big_piston,v=26)
    tor("big_pseal",(0,0,-0.14),0.67,0.05,RUB,big_piston)
    cyl("big_rod",(0,0,0.62),0.17,1.05,CHROME,big_piston,v=16)
    cube("load",(0,0,1.30),(0.85,0.62,0.42),SOIL,big_piston)
    sph("load_mound",(0,0,1.70),0.62,SOILL,big_piston,scale=(1.25,0.9,0.55))
    gg,needle=gauge(0,-0.75,4.55,0.44)
    beam("gauge_pipe",(0,-0.3,1.85),(0,-0.65,4.12),0.045,STEEL)
    # cincin tekanan mengembang
    rings=[tor("pring",(0,-0.35,2.9),0.35,0.035,CYAN,rot=(math.pi/2,0,0)) for _ in range(3)]
    set_cam((0,-11.0,3.7),(0,0,3.4))
    def anim(t):
        k=0.5-0.5*math.cos(t*math.pi*2)  # 0..1..0
        small_piston.location.z=4.55-0.55*k
        big_piston.location.z=3.90+0.50*k
        for i,s in enumerate(flow): s.location=flowpos(t*0.5+i/len(flow))
        needle.rotation_euler=(0,math.radians(115-170*k),0)
        for i,r in enumerate(rings):
            u=(t*1.4+i/3)%1.0; s=0.5+u*2.0; r.scale=(s,1,s)
elif SEG==5:  # SILINDER BOOM close-up
    person(-2.5,-0.85,(0.95,0.55,0.15))
    # boom beam pivot kanan atas + bucket beban
    boom=empty("boom",(2.45,0.35,5.15))
    cube("boom_beam",(-1.65,0,0.55),(1.95,0.30,0.34),YEL,boom,rot=(0,math.radians(14),0))
    plate_label(-1.65,-0.33,0.62,0.62,0.36,p=boom)
    cyl("boom_pin",(0,0,0),0.24,0.85,STEEL,boom,rot=(math.pi/2,0,0),v=18)
    # bucket di ujung kiri boom
    bk=empty("bucket",(-3.75,0,0.55),boom)
    cube("bucket_back",(0,0,0),(0.14,0.55,0.62),YEL2,bk,rot=(0,math.radians(20),0))
    cube("bucket_floor",(0.42,0,-0.52),(0.48,0.55,0.10),YEL2,bk,rot=(0,math.radians(-12),0))
    for sy in (-0.55,0.55): cube("bucket_side",(0.22,sy,-0.05),(0.48,0.05,0.55),YEL,bk)
    for i in range(4): cube("tooth",(0.92,-0.40+i*0.27,-0.60),(0.20,0.07,0.07),STEEL,bk,rot=(0,math.radians(-18),0))
    sph("bucket_soil",(0.25,-0.18,0.34),0.58,SOIL,bk,scale=(1.1,0.95,0.75))
    # tumpuan boom kanan
    cube("boom_support",(2.65,0.35,2.55),(0.42,0.55,2.40),TEAL)
    plate_label(2.75,-0.23,3.4,0.5,0.32)
    # silinder diagonal: barrel bawah kiri -> rod ke boom
    base=Vector((-1.85,0.1,1.05)); mouth=Vector((-0.35,0.1,2.95))
    d=(mouth-base); dn=d.normalized()
    barrel=beam("barrel",tuple(base),tuple(mouth),0.46,YEL,v=26)
    # ring penguat + seal di mulut + label
    for u in (0.15,0.5,0.85):
        p=base+d*u; t=tor("barrel_ring",tuple(p),0.47,0.055,YEL2)
        t.rotation_mode='QUATERNION'; t.rotation_quaternion=Vector((0,0,1)).rotation_difference(dn)
    seal=tor("rod_seal",tuple(mouth+dn*0.08),0.30,0.07,RUB)
    seal.rotation_mode='QUATERNION'; seal.rotation_quaternion=Vector((0,0,1)).rotation_difference(dn)
    collar=cyl("collar",tuple(mouth+dn*0.22),0.34,0.28,STEEL,v=22)
    collar.rotation_mode='QUATERNION'; collar.rotation_quaternion=Vector((0,0,1)).rotation_difference(dn)
    cyl("base_pin",tuple(base),0.20,0.95,STEEL,rot=(math.pi/2,0,0),v=16)
    cube("base_mount",(-2.15,0.35,0.62),(0.45,0.55,0.45),DARK)
    # piston+rod grup bergerak sepanjang dn
    rod_grp=empty("rod_grp",tuple(mouth))
    rod=cyl("rod",(0,0,0),0.20,2.45,CHROME,rod_grp,v=20)
    rod.rotation_mode='QUATERNION'; rod.rotation_quaternion=Vector((0,0,1)).rotation_difference(dn)
    rod.location=tuple(dn*0.72)
    eye=cyl("rod_eye",tuple(dn*1.95),0.26,0.34,STEEL,rod_grp,rot=(math.pi/2,0,0),v=18)
    # selang transparan aliran ke barrel
    hose_pts=[(-2.9,-0.35,0.55),(-2.45,-0.45,1.05),(-2.02,-0.30,1.35)]
    hose("hose_glass",hose_pts,0.16,GLASS); hose("hose_core",hose_pts,0.10,OILM)
    flow,flowpos=flow_spheres(hose_pts,9,0.08)
    gg,needle=gauge(2.35,-0.85,1.55,0.42)
    set_cam((-0.1,-11.6,3.8),(-0.1,0,3.5))
    def anim(t):
        k=0.5-0.5*math.cos(t*math.pi*2)
        rod_grp.location=tuple(mouth+dn*(0.55*k))
        boom.rotation_euler=(0,math.radians(-7*k),0)
        for i,s in enumerate(flow): s.location=flowpos(t*0.7+i/len(flow))
        needle.rotation_euler=(0,math.radians(100-140*k),0)
elif SEG==6:  # KATUP spool transparan
    # joystick kiri
    cube("joy_base",(-2.45,0,1.15),(0.55,0.55,0.55),DARK)
    plate_label(-2.45,-0.58,1.15,0.5,0.32)
    joy=empty("joy",(-2.45,0,1.72))
    cyl("joy_stick",(0,0,0.55),0.09,1.1,DARK,joy,v=14); sph("joy_ball",(0,0,1.18),0.20,RED,joy)
    tor("joy_boot",(0,0,0.08),0.24,0.09,RUB,joy)
    person(-2.65,-0.85,(0.15,0.70,0.45))
    # blok katup transparan tengah
    cube("valve_block",(0.15,0.30,3.05),(1.55,0.62,0.85),GLASS)
    cube("valve_frame_top",(0.15,0.30,3.94),(1.60,0.66,0.09),TEAL)
    cube("valve_frame_bot",(0.15,0.30,2.16),(1.60,0.66,0.09),TEAL)
    for dx in (-1.32,1.62): cube("valve_end",(dx,0.30,3.05),(0.10,0.66,0.85),YEL2)
    plate_label(0.15,-0.36,3.94,0.62,0.30)
    # spool bergeser
    spool=empty("spool",(0.15,0.05,3.05))
    cyl("spool_shaft",(0,0,0),0.13,2.7,CHROME,spool,rot=(0,math.pi/2,0),v=16)
    for dx in (-0.95,-0.32,0.32,0.95):
        cyl("spool_land",(dx,0,0),0.34,0.34,STEEL,spool,rot=(0,math.pi/2,0),v=20)
        tor("spool_seal",(dx+0.20,0,0),0.32,0.04,RUB,spool,rot=(0,math.pi/2,0))
    # port atas/bawah + selang
    ports=[]
    for dx in (-0.85,0.15,1.15):
        cyl("port_top",(dx,0.30,4.28),0.17,0.42,STEEL,v=14); cyl("port_bot",(dx,0.30,1.82),0.17,0.42,STEEL,v=14)
    hose_in=[(-0.85,0.1,0.55),(-0.85,0.15,1.35),(-0.85,0.30,1.95)]
    hose("hose_in_glass",hose_in,0.17,GLASS); hose("hose_in_core",hose_in,0.11,OILM)
    flow_in,flow_in_pos=flow_spheres(hose_in,8,0.085)
    hose_out=[(1.15,0.30,4.45),(1.85,0.1,5.15),(2.45,0.1,5.75)]
    hose("hose_out_glass",hose_out,0.17,GLASS); hose("hose_out_core",hose_out,0.11,OILM)
    flow_out,flow_out_pos=flow_spheres(hose_out,8,0.085)
    hose_ret=[(0.15,0.30,1.70),(0.75,-0.1,0.95),(1.55,-0.1,0.60)]
    hose("hose_ret_glass",hose_ret,0.15,GLASS)
    flow_ret,flow_ret_pos=flow_spheres(hose_ret,8,0.075,ORNG)
    # silinder mini kanan atas menerima oli
    cyl("mini_barrel",(2.75,0.25,6.15),0.36,1.15,YEL,rot=(0,math.radians(35),0),v=22)
    mini_rod=beam("mini_rod",(2.95,0.25,6.55),(3.25,0.25,7.05),0.11,CHROME)
    set_cam((0,-11.4,3.7),(0,0,3.4))
    def anim(t):
        k=math.sin(t*math.pi*2)
        spool.location.x=0.15+0.34*k
        joy.rotation_euler=(0,math.radians(16*k),0)
        for i,s in enumerate(flow_in): s.location=flow_in_pos(t*0.8+i/len(flow_in))
        for i,s in enumerate(flow_out): s.location=flow_out_pos(t*0.8+i/len(flow_out))
        for i,s in enumerate(flow_ret): s.location=flow_ret_pos(t*0.6+i/len(flow_ret))
elif SEG==7:  # TANGKI + filter + pendingin
    person(-2.55,-0.85,(0.95,0.55,0.15))
    # filter kiri
    cyl("filter",(-1.95,0.25,3.15),0.52,1.85,TEAL,v=24)
    tor("filter_rim",(-1.95,0.25,4.05),0.52,0.06,DARK); tor("filter_rim2",(-1.95,0.25,2.28),0.52,0.06,DARK)
    for i in range(5): tor("filter_rib",(-1.95,0.25,2.55+i*0.32),0.535,0.028,STEEL)
    plate_label(-1.95,-0.30,3.15,0.55,0.34)
    cube("filter_foot",(-1.95,0.25,1.85),(0.45,0.45,0.42),DARK)
    # pendingin + kipas tengah atas
    cube("cooler",(0.05,0.45,4.85),(0.85,0.22,0.62),DARK)
    for i in range(7): cube("cooler_fin",(-0.68+i*0.24,0.20,4.85),(0.05,0.05,0.55),STEEL)
    fan=empty("fan",(0.05,0.05,4.85))
    tor("fan_ring",(0,0,0),0.52,0.05,STEEL,fan,rot=(math.pi/2,0,0))
    for i in range(5):
        a=i*2*math.pi/5
        cube("fan_blade",(0.30*math.cos(a),0,0.30*math.sin(a)),(0.30,0.03,0.13),YEL2,fan,rot=(0,-a,math.radians(25)))
    cyl("fan_hub",(0,-0.05,0),0.14,0.14,DARK,fan,rot=(math.pi/2,0,0),v=14)
    # tangki transparan kanan + oli + level
    cube("tank_glass",(1.95,0.30,2.85),(1.05,0.68,1.45),GLASS)
    cube("tank_frame_top",(1.95,0.30,4.34),(1.10,0.72,0.09),YEL2)
    cube("tank_frame_bot",(1.95,0.30,1.36),(1.10,0.72,0.09),YEL2)
    for dx in (0.88,3.02):
        for dy in (-0.36,0.96): cube("tank_post",(dx,dy,2.85),(0.07,0.07,1.45),YEL2)
    oil=cube("tank_oil",(1.95,0.30,2.15),(0.96,0.58,0.72),OILM)
    plate_label(1.95,-0.42,4.34,0.62,0.30)
    cyl("tank_cap",(1.45,0.30,4.58),0.20,0.22,RED,v=16)
    # selang balik: filter -> cooler -> tangki, tetesan jatuh
    hose_pts=[(-1.95,0.1,4.25),(-1.1,-0.1,4.95),(-0.35,0.0,4.95)]
    hose("hose1_glass",hose_pts,0.16,GLASS); hose("hose1_core",hose_pts,0.10,OILM)
    flow1,flow1pos=flow_spheres(hose_pts,9,0.08)
    hose_pts2=[(0.75,0.1,4.85),(1.45,-0.05,4.75),(1.95,0.05,4.45)]
    hose("hose2_glass",hose_pts2,0.16,GLASS); hose("hose2_core",hose_pts2,0.10,OILM)
    flow2,flow2pos=flow_spheres(hose_pts2,9,0.08)
    drops=[sph("drop",(1.95,0.05,4.3),0.085,CYAN) for _ in range(6)]
    # selang keluar bawah tangki ke pompa
    hose_out=[(1.35,0.0,1.35),(0.6,-0.25,0.75),(-0.5,-0.25,0.55)]
    hose("hose_out_glass",hose_out,0.16,GLASS); hose("hose_out_core",hose_out,0.10,OILM)
    flow3,flow3pos=flow_spheres(hose_out,9,0.08)
    gg,needle=gauge(-0.55,-0.85,2.35,0.40)
    set_cam((0.05,-11.4,3.7),(0.05,0,3.4))
    def anim(t):
        fan.rotation_euler=(0,-t*math.pi*6,0)
        for i,s in enumerate(flow1): s.location=flow1pos(t*0.6+i/len(flow1))
        for i,s in enumerate(flow2): s.location=flow2pos(t*0.6+i/len(flow2))
        for i,s in enumerate(flow3): s.location=flow3pos(t*0.6+i/len(flow3))
        for i,d in enumerate(drops):
            u=(t*0.9+i/len(drops))%1.0; d.location=(1.95,0.05,4.35-u*1.35)
        needle.rotation_euler=(0,math.radians(60-40*math.sin(t*math.pi*2)),0)
else:
    raise SystemExit(f"seg {SEG} tidak di v3")


# ================= V4 detail cutaway: tebing, bayangan, debu, siluet mesin =================
SHADOW_M=mat("fake_shadow",(0.14,0.10,0.06),0,1,alpha=0.42)
DUST_M=mat("dust",(0.52,0.40,0.26),0,1,alpha=0.22)
STRATA=[(0.26,0.14,0.07),(0.34,0.19,0.09),(0.21,0.11,0.05),(0.38,0.22,0.11),(0.18,0.09,0.045)]
def gradient_mat():
    m=mat("sky_grad",(0.62,0.84,0.96),0,1); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=0.18; ramp.color_ramp.elements[0].color=(0.98,0.55,0.28,1)
    ramp.color_ramp.elements[1].position=0.62; ramp.color_ramp.elements[1].color=(0.12,0.34,0.66,1)
    nt.links.new(tc.outputs['Generated'],sep.inputs['Vector']); nt.links.new(sep.outputs['Z'],ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
    b.inputs["Emission Color"].default_value=(0.55,0.75,0.9,1); b.inputs["Emission Strength"].default_value=0.55
    return m
cube("sky_backdrop",(0,24,14),(80,0.1,26),gradient_mat())

random.seed(31)
for lvl in range(5):
    y=7.2+lvl*1.15; z=0.55+lvl*0.95
    cube("cliff_base",(0,y+0.25,z),(13,0.85,0.52),mat("strata_base",STRATA[lvl%5],0,0.95))
    for xi in range(-4,5):
        cube("cliff",(xi*2.7+random.uniform(-0.3,0.3),y,z),(random.uniform(1.1,1.7),0.62,0.50),
             mat("strata",STRATA[lvl%5],0,0.95))

# garis tanah + kerikil + bayangan kontak platform
for i in range(7):
    cube("ground_line",(-6+i*2.0,-2.6,0.012),(0.75,0.07,0.012),mat("gline",(0.50,0.37,0.24),0,1))
for i in range(16):
    sph("gravel",(random.uniform(-7,8),random.uniform(-3.6,4.6),0.05),random.uniform(0.035,0.09),
        mat("rock3",(0.55,0.54,0.52),0,0.85) if i%3 else SOILL,scale=(1.3,1,0.38))
_sh=cyl("fake_shadow",(0,0.3,0.015),1.0,0.012,SHADOW_M,v=24); _sh.scale=(3.6,1.5,1)
# siluet excavator jauh di teras + truk jauh (skala/kedalaman)
sil=empty("sil_exc",(-5.6,5.6,1.15))
cube("sil_track",(0,0,0.25),(1.15,0.42,0.25),DARK,sil)
cube("sil_body",(-0.25,0,0.85),(0.95,0.55,0.42),YEL2,sil)
cube("sil_cab",(0.45,-0.25,1.35),(0.34,0.30,0.40),YEL,sil)
cube("sil_boom",(1.25,0,1.55),(1.05,0.16,0.20),YEL,sil,rot=(0,math.radians(-32),0))
cube("sil_stick",(2.15,0,1.05),(0.75,0.13,0.16),YEL2,sil,rot=(0,math.radians(38),0))
cube("sil_bucket",(2.62,0,0.45),(0.30,0.34,0.30),DARK,sil)
trk=empty("sil_truck",(5.9,5.2,1.0))
cube("sil_bed",(-0.5,0,0.75),(1.05,0.55,0.42),TEAL,trk)
cube("sil_tcab",(0.95,0,0.70),(0.45,0.52,0.48),YEL,trk)
for dx in (-0.95,0.75):
    cyl("sil_wheel",(dx,-0.55,0.30),0.30,0.18,RUB,trk,rot=(math.pi/2,0,0),v=16)
# kerucut + barel + barrier
for (x,y) in [(-3.9,-2.2),(4.1,-2.0),(3.4,2.8)]:
    cube("cone_base",(x,y,0.03),(0.20,0.20,0.03),ORNG)
    bpy.ops.mesh.primitive_cone_add(radius1=0.20,radius2=0,depth=0.62,location=(x,y,0.34),vertices=16)
    _c=bpy.context.object; _c.data.materials.append(ORNG)
    cyl("cone_stripe",(x,y,0.36),0.125,0.13,WHITE,v=16)
for (x,y) in [(-4.4,0.8),(-3.95,0.45)]:
    cyl("barrel",(x,y,0.42),0.30,0.84,TEAL,v=18); tor("barrel_ring",(x,y,0.62),0.30,0.025,DARK)
# debu melayang + awan drift + getar platform halus
dust=[sph("dust",(random.uniform(-4,7),random.uniform(-2.5,3),random.uniform(0.15,1.0)),
          random.uniform(0.07,0.16),DUST_M,scale=(1.5,1,0.7)) for _ in range(12)]
clouds=[o for o in bpy.data.objects if o.name.startswith("cloud")]
persons=[o for o in bpy.data.objects if o.name.startswith("person")]
for f in list(range(1,301,3))+[300]:
    tt=(f-1)/30.0
    for i,o in enumerate(clouds):
        if f==1: o["x0"]=o.location.x
        o.location.x=o["x0"]+0.35*math.sin(2*math.pi*tt/9+i); o.keyframe_insert("location",frame=f)
    for i,o in enumerate(dust):
        if f==1: o["p0"]=tuple(o.location)
        x0,y0,z0=o["p0"]
        o.location=(x0+0.55*math.sin(2*math.pi*tt/6+i*1.7),y0+0.2*math.cos(2*math.pi*tt/7+i),
                    z0+0.35*((tt*0.22+i/12)%1.0))
        o.keyframe_insert("location",frame=f)
    for o in persons:
        o.location.z=0.02*abs(math.sin(2*math.pi*tt*1.4)); o.keyframe_insert("location",frame=f)

# ===== V5: highlight part aktif pulse + burung jauh =====
GLOW_M=mat("glow_cyan",(0,0.9,1),0,0.2,emis=(0,0.85,1),estr=1.5)
glow_ring=tor("glow_ring",(0,-0.75,3),1.25,0.020,GLOW_M,rot=(math.pi/2,0,0))
glow_ring2=tor("glow_ring2",(0,-0.78,3),1.36,0.011,mat("glow_gold",(1,0.78,0.1),0,0.2,emis=(1,0.72,0.05),estr=1.2),rot=(math.pi/2,0,0))
_ld=bpy.data.lights.new("glow_light",'POINT'); _ld.energy=300; _ld.color=(0.25,0.9,1.0)
glow_light=bpy.data.objects.new("glow_light",_ld); bpy.context.collection.objects.link(glow_light); glow_light.hide_render=True  # ring emissive saja, point light mahal di software GL
ACTIVE={3:(-0.05,2.55,1.30),4:(None,3.35,1.05),5:(-0.95,2.15,1.45),6:(0.15,3.05,1.55),7:(None,3.15,1.25)}
BIRD_M=mat("bird",(0.16,0.20,0.26),0,0.9); birds=[]
for i in range(5):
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

# kamera orbit pelan
cam_loc0=Vector(cam.location); cam_rot0=cam.rotation_euler.copy()
fdir=os.path.join(OUT,"visual_v6",f"frames_seg{SEG}"); os.makedirs(fdir,exist_ok=True)
import time; t0=time.time()
for f in range(START,END+1):
    t=(f-1)/299.0
    _te=t+0.018*math.sin(2*math.pi*t)*math.sin(math.pi*t)  # easing berat + overshoot kecil
    if anim: anim(min(max(_te,0.0),1.0))
    ang=math.radians(5.0)*math.sin(t*math.pi*2)
    _env=(min(t/0.34,1.0)**2*(3-2*min(t/0.34,1.0)))*(1-(min(max((t-0.72)/0.28,0.0),1.0)**2*(3-2*min(max((t-0.72)/0.28,0.0),1.0))))
    cam.location=(cam_loc0.x+math.sin(ang)*11.5, cam_loc0.y*math.cos(ang)*(1-0.10*_env), cam_loc0.z+0.35*math.sin(t*math.pi*2))
    _ax,_az,_ar=ACTIVE.get(SEG,(0,3.1,1.3))
    if SEG==4: _ax=-1.55+3.10*(min(max((t-0.42)/0.16,0.0),1.0)**2*(3-2*min(max((t-0.42)/0.16,0.0),1.0)))
    if SEG==7: _ax=-1.95+3.90*(min(max((t-0.42)/0.16,0.0),1.0)**2*(3-2*min(max((t-0.42)/0.16,0.0),1.0)))
    _pulse=_ar*(1+0.09*math.sin(2*math.pi*(f/30.0)*1.8))
    for _gr,_rr in ((glow_ring,_pulse),(glow_ring2,_pulse*1.16)):
        _gr.location=(_ax,-0.78,_az); _gr.scale=(_rr/1.25,_rr/1.25,_rr/1.25)
    glow_light.location=(_ax,-3.2,_az+0.5); glow_light.data.energy=240+150*(0.5+0.5*math.sin(2*math.pi*(f/30.0)*1.8))
    # pertahankan arah pandang kira-kira ke target awal
    tgt=Vector((cam_loc0.x,0,cam_loc0.z-0.3))
    cam.rotation_euler=(tgt-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
    sc.frame_set(f)
    if STILL:
        sc.render.filepath=os.path.join(OUT,"visual_v6",f"still_seg{SEG}_{f}.jpg")
    else:
        sc.render.filepath=os.path.join(fdir,f"f_{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
print(f"V3 seg{SEG} frame {START}-{END} selesai {time.time()-t0:.1f}s")
