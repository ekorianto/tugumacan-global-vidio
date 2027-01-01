# Tower crane climbing - Eevee upgrade (HDRI+PBR+bevel+raytracing TAA4)
# blender -b --factory-startup -P scene.py -- --seg 1 --start 1 --end 10
import bpy, math, os, sys, json, time, random
from mathutils import Vector
BASE=os.path.expanduser("~/workspace/clips/global-tower-crane-climbing-20270101")
ASSETS=os.path.expanduser("~/workspace/clips/pilot-eevee-upgrade-20270101/assets")
def arg(n,d=None): return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
SEG=int(arg("--seg","1")); START=int(arg("--start","1")); END=int(arg("--end","10"))
TAA=int(os.environ.get("TC_TAA","4"))
tim=json.load(open(f"{BASE}/voice/durations.json"))
SEGDUR=[max(tim['en'][i],tim['id'][i])+0.12 for i in range(14)]
NFRAMES=[round(d*30) for d in SEGDUR]
NF=NFRAMES[SEG-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,NF; sc.render.fps=30
sc.render.resolution_x,sc.render.resolution_y=900,1600; sc.render.resolution_percentage=int(os.environ.get('TC_RES','100'))
sc.render.image_settings.file_format='PNG'; sc.render.engine='BLENDER_EEVEE'
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='Medium High Contrast'
except Exception: pass
sc.eevee.taa_render_samples=TAA; sc.eevee.use_raytracing=os.environ.get('TC_RAY','1')=='1'; sc.eevee.use_fast_gi=os.environ.get('TC_GI','1')=='1'
try: sc.eevee.ray_tracing_method='SCREEN'
except Exception: pass
try: sc.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
except Exception: pass
sc.eevee.use_shadows=False
# world HDRI light, dark clean bg
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputWorld'); mix=nt.nodes.new('ShaderNodeMixShader'); lp=nt.nodes.new('ShaderNodeLightPath')
bh=nt.nodes.new('ShaderNodeBackground'); bh.inputs[1].default_value=0.55
bd=nt.nodes.new('ShaderNodeBackground'); bd.inputs[0].default_value=(0.012,0.025,0.045,1)
env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(os.path.join(ASSETS,"kloppenheim_06_puresky_2k.hdr"))
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(35))
for a,b in [(tc.outputs['Generated'],mp.inputs['Vector']),(mp.outputs['Vector'],env.inputs['Vector']),(env.outputs['Color'],bh.inputs['Color']),(lp.outputs['Is Camera Ray'],mix.inputs['Fac']),(bh.outputs['Background'],mix.inputs[1]),(bd.outputs['Background'],mix.inputs[2]),(mix.outputs['Shader'],out.inputs['Surface'])]: nt.links.new(a,b)

def mat(name,rgb,met=0,rough=.5,emis=None,estr=0,alpha=1):
 m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
 b.inputs["Base Color"].default_value=(*rgb,1); b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=rough
 if emis: b.inputs["Emission Color"].default_value=(*emis,1); b.inputs["Emission Strength"].default_value=estr
 if alpha<1:
  b.inputs["Alpha"].default_value=alpha
  try: m.surface_render_method='BLENDED'
  except Exception: pass
 return m
def pbr(name,tex,scale=1,tint=None,met=0):
 m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value=met
 tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
 nt.links.new(tc.outputs['Object'],mp.inputs['Vector'])
 def tn(suf,nc=False):
  n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(os.path.join(ASSETS,f"{tex}_{suf}_2k.jpg"))
  if nc: n.image.colorspace_settings.name='Non-Color'
  nt.links.new(mp.outputs['Vector'],n.inputs['Vector']); return n
 diff=tn('diff')
 if tint:
  mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs['Fac'].default_value=1; mx.inputs[2].default_value=(*tint,1)
  nt.links.new(diff.outputs['Color'],mx.inputs[1]); nt.links.new(mx.outputs['Color'],b.inputs['Base Color'])
 else: nt.links.new(diff.outputs['Color'],b.inputs['Base Color'])
 nt.links.new(tn('rough',True).outputs['Color'],b.inputs['Roughness'])
 nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.9
 nt.links.new(tn('nor_gl',True).outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
 return m
def worn(name,rgb,rough=.38):
 m=mat(name,rgb,.55,rough); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
 tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,)*3
 nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=4; nz.inputs['Detail'].default_value=5
 nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],nz.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeValToRGB'); dark=tuple(c*.55 for c in rgb)
 ramp.color_ramp.elements[0].position=.25; ramp.color_ramp.elements[0].color=(*dark,1)
 ramp.color_ramp.elements[1].position=.75; ramp.color_ramp.elements[1].color=(*rgb,1)
 nt.links.new(nz.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
 bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.015
 nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal']); return m

YEL=worn("yel",(0.95,0.42,0.02)); YEL2=worn("yel2",(0.75,0.34,0.02),.45); ORG=worn("org",(0.9,0.25,0.03),.42)
TEAL=worn("teal",(0.02,0.3,0.34),.42); DARK=mat("dark",(.09,.11,.13),.6,.45)
STEEL=pbr("steel","metal_plate",.8,tint=(.75,.78,.82),met=.9); CHROME=mat("chrome",(.85,.88,.92),1,.06)
RUB=mat("rub",(.03,.035,.04),0,.92); GLASS=mat("glass",(.35,.65,.75),0,.05,alpha=.22)
FRAMEGLASS=mat("frameglass",(.2,.75,.85),0,.08,emis=(0,.5,.6),estr=.35,alpha=.16)
CYAN=mat("cyan",(.1,.85,.92),0,.3,emis=(.05,.75,.85),estr=2.2)
WHITE=mat("white",(.93,.92,.88),0,.55); CONC=mat("conc",(.55,.56,.55),0,.9); CONC2=mat("conc2",(.42,.44,.45),0,.92)
RED=mat("red",(.8,.12,.1),.2,.42); GROUND=pbr("ground","rocky_terrain_02",.14,tint=(.6,.5,.4))
WIN=mat("win",(.25,.55,.65),.1,.15,emis=(.1,.35,.45),estr=.7); SKIN=mat("skin",(.72,.44,.3),0,.6)
SHADOWM=mat("shadow",(0,0,0),0,1,alpha=.45)

def link(o,m=None,p=None):
 if m: o.data.materials.append(m)
 if p: o.parent=p
 return o
def bevel(o,w=.03):
 bv=o.modifiers.new("bev",'BEVEL'); bv.width=w; bv.segments=3; bv.limit_method='ANGLE'
def cube(n,loc,scale,m,p=None,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.scale=scale
 bpy.ops.object.transform_apply(scale=True)
 if min(scale)>.06: bevel(o,min(.04,min(scale)*.4))
 return link(o,m,p)
def cyl(n,loc,r,d,m,p=None,rot=(0,0,0),v=20):
 bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v)
 o=bpy.context.object; o.name=n; bpy.ops.object.shade_smooth_by_angle(angle=.5236)
 if r>.12 and d>.15: bevel(o,.018)
 return link(o,m,p)
def sph(n,loc,r,m,p=None,scale=(1,1,1)):
 bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=20,ring_count=14)
 o=bpy.context.object; o.name=n; o.scale=scale; bpy.ops.object.shade_smooth_by_angle(angle=.5236); return link(o,m,p)
def tor(n,loc,maj,mino,m,p=None,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=maj,minor_radius=mino,location=loc,rotation=rot,major_segments=40,minor_segments=10)
 o=bpy.context.object; o.name=n; bpy.ops.object.shade_smooth_by_angle(angle=.5236); return link(o,m,p)
def empty(n,loc=(0,0,0),p=None):
 e=bpy.data.objects.new(n,None); e.location=loc; bpy.context.collection.objects.link(e)
 if p: e.parent=p
 return e
def beam(n,p1,p2,r,m,p=None,v=10):
 p1,p2=Vector(p1),Vector(p2); d=p2-p1
 o=cyl(n,tuple((p1+p2)/2),r,d.length,m,p,v=v); o.rotation_mode='QUATERNION'
 o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized()); return o

MX=-1.35  # mast x
# ground + foundation
cube("ground",(0,3,-.12),(26,20,.12),GROUND)
sh=cyl("fakeshadow",(0,.3,.015),1,.012,SHADOWM,v=32); sh.scale=(5.5,2.2,1)
cube("foundation",(MX,0,.28),(1.05,1.05,.28),CONC)
for dx in (-.7,.7):
 for dy in (-.7,.7): cyl("anchor",(MX+dx,dy,.62),.07,.18,STEEL,v=12)
# building right
bld=empty("building",(2.55,.55,0)); floors=[]
for i in range(9):
 f=empty(f"floor{i}",(0,0,.45+i*.92),bld); floors.append(f)
 cube("slab",(0,0,0),(1.55,1.35,.09),CONC,f)
 for cx in (-1.35,1.35):
  for cy in (-1.15,1.15): cube("col",(cx,cy,.42),(.11,.11,.42),CONC2,f)
 cube("core",(0,.75,.42),(.85,.45,.42),CONC2,f)
 for wx in (-.95,-.32,.32,.95): cube("win",(wx,-1.32,.45),(.24,.03,.30),WIN,f)
# mast section builder (local origin at section bottom center)
def mast_section(parent,loc,m=YEL,w=.46,h=1.05):
 g=empty("mastsec",loc,parent); objs=[]
 for sx in (-w,w):
  for sy in (-w,w): objs.append(beam("chord",(sx,sy,0),(sx,sy,h),.055,m,g))
 for z in (0,h):
  for sy in (-w,w): objs.append(beam("horiz",(-w,sy,z),(w,sy,z),.035,m,g))
  for sx in (-w,w): objs.append(beam("horiz",(sx,-w,z),(sx,w,z),.035,m,g))
 for sy in (-w,w):
  objs.append(beam("diag",(-w,sy,0),(w,sy,h),.03,m,g)); objs.append(beam("diag",(w,sy,0),(-w,sy,h),.03,m,g))
 for sx in (-w,w): objs.append(beam("diag",(sx,-w,0),(sx,w,h),.03,m,g))
 return g,objs
mast=empty("mast",(MX,0,.55)); sections=[]
for i in range(7):
 g,_=mast_section(mast,(0,0,i*1.05)); sections.append(g)
# climbing frame around upper mast (origin bottom)
frame=empty("climbframe",(MX,0,5.55)); frame_objs=[]
FW=.62; FH=2.15
for sx in (-FW,FW):
 for sy in (-FW,FW): frame_objs.append(beam("fpost",(sx,sy,0),(sx,sy,FH),.06,ORG,frame))
for z in (0,FH*.5,FH):
 for sy in (-FW,FW): frame_objs.append(beam("fh",(-FW,sy,z),(FW,sy,z),.04,ORG,frame))
 for sx in (-FW,FW): frame_objs.append(beam("fh",(sx,-FW,z),(sx,FW,z),.04,ORG,frame))
for sy in (-FW,FW):
 frame_objs.append(beam("fdiag",(-FW,sy,0),(FW,sy,FH*.5),.032,ORG,frame))
 frame_objs.append(beam("fdiag",(FW,sy,FH*.5),(-FW,sy,FH),.032,ORG,frame))
# roll-in beam to right
beam("rollbeam",(FW,-.3,FH-.25),(FW+1.5,-.3,FH-.25),.05,ORG,frame)
beam("rollbeam2",(FW,.3,FH-.25),(FW+1.5,.3,FH-.25),.05,ORG,frame)
# hydraulic cylinder inside frame front
cylgrp=empty("cylinder",(MX,-.30,5.75))
cyl("barrel",(0,0,.55),.20,1.1,YEL2,cylgrp,v=28)
for z in (.12,.55,.98): tor("bring",(0,0,z),.205,.035,ORG,cylgrp)
cyl("seal",(0,0,1.14),.15,.12,RUB,cylgrp,v=20)
rod=empty("rod",(0,0,1.1),cylgrp)
cyl("rodchrome",(0,0,.45),.11,.95,CHROME,rod,v=24)
cube("rodhead",(0,0,.95),(.30,.18,.10),STEEL,rod)
cube("cylbase",(0,0,-.08),(.34,.24,.12),DARK,cylgrp)
# hoses + flow spheres
def hose(pts,r,m):
 cu=bpy.data.curves.new("hose",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
 for bp,pt in zip(sp.bezier_points,pts): bp.co=pt; bp.handle_left_type=bp.handle_right_type='AUTO'
 o=bpy.data.objects.new("hose",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
hose([(MX-.5,-.75,5.5),(MX-.25,-.8,5.9),(MX,-.5,6.0)],.07,RUB)
cube("powerpack",(MX-.78,-.45,5.85),(.24,.22,.30),TEAL)
flow=[sph("flow",(MX,-.5,6),.055,CYAN) for _ in range(7)]
# top assembly (origin at slewing base)
top=empty("top",(MX,0,6.85))
cyl("slew",(0,0,.18),.58,.36,DARK,top,v=28)
tor("slewring",(0,0,.05),.58,.06,STEEL,top)
cube("deck",(0,0,.45),(1.15,.55,.14),YEL2,top)
# cab front-left
cab=empty("cab",(-.75,-.55,.55),top)
cube("cabbody",(0,0,.42),(.30,.28,.44),WHITE,cab)
cube("cabglass",(.05,-.30,.52),(.24,.03,.30),WIN,cab)
cube("cabroof",(0,0,1.0),(.42,.38,.06),YEL,cab)
sph("operator",(0,0,.62),.17,SKIN,cab); sph("helmet",(0,0,.74),.19,YEL2,cab,scale=(1,1,.7))
# tower peak
for sx in (-.3,.3): beam("peak",(sx,0,.55),(0,0,2.15),.05,YEL,top)
beam("peakx",(-.3,0,.55),(.3,0,1.5),.03,YEL,top); beam("peakx",(.3,0,.55),(-.3,0,1.5),.03,YEL,top)
sph("beacon",(0,0,2.22),.09,RED,top)
# jib to right (lattice), counterjib left
def jib(parent,x0,x1,z,m=YEL):
 g=empty("jib",(0,0,0),parent); n=max(3,int(abs(x1-x0)/.85))
 for i in range(n+1):
  x=x0+(x1-x0)*i/n
  beam("jv",(x,-.22,z),(x,0,z+.5),.035,m,g); beam("jv",(x,.22,z),(x,0,z+.5),.035,m,g)
  beam("jh",(x,-.22,z),(x,.22,z),.03,m,g)
  if i<n:
   xn=x0+(x1-x0)*(i+1)/n
   beam("jd",(x,-.22,z),(xn,-.22,z+.5),.026,m,g); beam("jd",(x,.22,z),(xn,.22,z+.5),.026,m,g)
 beam("jbot",(x0,-.22,z),(x1,-.22,z),.04,m,g); beam("jbot",(x0,.22,z),(x1,.22,z),.04,m,g)
 beam("jtop",(x0,0,z+.5),(x1,0,z+.5),.04,m,g); return g
jib(top,.2,5.6,.62); jib(top,-.2,-2.5,.62)
beam("tie1",(0,0,2.1),(5.45,0,1.12),.022,DARK,top); beam("tie2",(0,0,2.1),(3.2,0,1.12),.022,DARK,top)
beam("tie3",(0,0,2.1),(-2.4,0,1.12),.022,DARK,top)
for i in range(4): cube("counterweight",(-2.35-i*.02,0,.05-i*.02),(.16,.5,.62),CONC2,top)
cube("winch",(-1.5,0,.75),(.45,.4,.3),TEAL,top)
# trolley + hook (world, animated)
trolley=empty("trolley",(MX+3.4,0,7.47)); cube("trolleybox",(0,0,0),(.22,.3,.14),DARK,trolley)
cable=cyl("cable",(0,0,-1),.018,2,DARK,trolley,v=8)
hook=empty("hook",(0,0,-2.1),trolley); cube("hookblock",(0,0,0),(.14,.1,.22),ORG,hook)
tor("hookcurve",(0,0,-.3),.13,.035,STEEL,hook,rot=(0,math.pi/2,0))
load=empty("load",(0,0,-.55),hook); cube("loadbeam",(0,0,-.25),(1.0,.16,.14),STEEL,load)
for dx in (-.8,.8): beam("sling",(0,0,0),(dx,0,-.2),.02,DARK,load)
# new mast section (animated separately)
newsec,_=mast_section(None,(MX+2.6,-.0,1.2),m=ORG)
# bolts at top joint
bolts=[]
for sx in (-.46,.46):
 for sy in (-.46,.46): bolts.append(cyl("bolt",(MX+sx,sy,6.85),.07,.3,CHROME,v=12))
# mobile crane (seg3)
mobile=empty("mobile",(-4.6,-.4,0))
cube("truck",(0,0,.55),(1.5,.55,.4),TEAL,mobile)
cube("truckcab",(1.35,0,.85),(.45,.5,.55),WHITE,mobile)
for dx in (-1.0,-.2,.9):
 for dy in (-.58,.58): cyl("wheel",(dx,dy,.32),.32,.16,RUB,mobile,rot=(math.pi/2,0,0),v=20)
beam("moboom",(-.6,0,.9),(2.6,0,5.6),.14,YEL2,mobile)
beam("moboom2",(-.6,.25,.9),(2.6,.25,5.6),.08,YEL2,mobile)
mcable=cyl("mcable",(2.6,0,4.4),.016,2.4,DARK,mobile,v=8)
# tie-ins to building
ties=[]
for z in (3.6,5.7):
 ties.append(beam("tiein",(MX+.46,0,z),(.95,.2,z),.045,STEEL))
 ties.append(beam("tiein2",(MX+.46,-.4,z),(.95,-.6,z-.5),.035,STEEL))
# figures
def person(x,y,vest):
 g=empty("person",(x,y,0)); vm=mat("vest",vest,0,.65)
 for sx in (-.09,.09):
  cyl("leg",(sx,0,.32),.07,.64,DARK,g,v=12); cube("shoe",(sx,-.06,.04),(.08,.15,.04),RUB,g)
 cyl("torso",(0,0,.9),.18,.55,vm,g,v=16); sph("head",(0,0,1.38),.16,SKIN,g)
 sph("helmet",(0,0,1.48),.18,YEL2,g,scale=(1,1,.7))
 beam("arm",(.2,0,1.05),(.48,-.15,1.55),.055,vm,g,v=10)
 return g
person(-3.1,-1.6,(.95,.55,.15)); person(.4,-1.9,(.2,.8,.4))
random.seed(3)
for i in range(10): sph("rock",(random.uniform(-6,7),random.uniform(-3,2),.06),random.uniform(.07,.18),CONC2,scale=(1,.85,.6))

# --- optimasi draw call: join mesh statis per grup+material ---
def join_children(parent):
    from collections import defaultdict
    groups=defaultdict(list)
    for c in list(parent.children):
        if c.type=='MESH':
            key=c.data.materials[0].name if c.data.materials else 'none'
            groups[key].append(c)
    for key,objs in groups.items():
        if len(objs)<2: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]
        bpy.ops.object.join()
for _g in sections+floors+[frame,top,mobile,newsec]:
    join_children(_g)
frame_objs=[c for c in frame.children if c.type=='MESH']
# lights
def sun(n,loc,e,col,rot):
 ld=bpy.data.lights.new(n,'SUN'); ld.energy=e; ld.color=col; ld.angle=math.radians(2.5)
 o=bpy.data.objects.new(n,ld); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o)
sun("key",(-6,-6,12),3.4,(1,.88,.72),(math.radians(48),math.radians(-18),math.radians(-32)))
sun("rim",(6,9,10),4.2,(1,.78,.5),(math.radians(-52),0,math.radians(155)))
sun("fill",(8,-8,6),.4,(.8,.9,1),(math.radians(60),0,math.radians(35)))
camd=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",camd); bpy.context.collection.objects.link(cam); sc.camera=cam; camd.lens=34
def set_cam(loc,tgt):
 cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
# camera per segment: (loc0,tgt0,loc1,tgt1)
CAMS={
1:((1.2,-17,6.2),(0.4,0,4.6),(-1.5,-16,7.0),(0.2,0,4.9)),
2:((-4.5,-11,8.6),(-.4,0,7.2),(2.5,-10.5,9.2),(-.2,0,7.4)),
3:((-2,-15,4.2),(-1.6,0,3.2),(1.5,-14,5.2),(-1.4,0,3.8)),
4:((-5,-12,8.8),(-.8,0,6.6),(3,-11,9.4),(-.6,0,6.9)),
5:((1,-16,4.6),(0.6,0,4.2),(-1,-15,7.6),(0.4,0,5.6)),
6:((-4.8,-10,7.6),(-1.1,0,6.6),(1.8,-9.5,8.2),(-1.0,0,6.8)),
7:((3.5,-11,7.8),(.2,0,6.4),(-2.5,-10,8.4),(-.4,0,6.7)),
8:((-3.6,-7.5,7.2),(-1.3,-.2,6.5),(.8,-7,7.8),(-1.3,-.2,6.6)),
9:((-3.2,-6.8,7.0),(-1.35,-.3,6.45),(1.2,-6.5,7.5),(-1.35,-.3,6.55)),
10:((-4,-8.5,7.6),(-1.2,0,6.8),(1.6,-8,8.2),(-1.1,0,7.0)),
11:((-4.6,-10.5,7.4),(-.9,0,6.9),(2.2,-10,8.6),(-.7,0,7.3)),
12:((-3.8,-9,7.8),(-.9,0,7.0),(2.0,-8.5,8.4),(-.8,0,7.1)),
13:((-4.5,-11,8.2),(-.6,0,7.2),(2.5,-10.5,8.8),(-.4,0,7.4)),
14:((1.2,-17,6.2),(.4,0,4.6),(-1.5,-16,7.0),(.2,0,4.9)),
}
def smooth(t): return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def hide(o,v): o.hide_render=v; o.hide_viewport=v
def hide_grp(g,v):
 hide(g,v)
 for c in g.children_recursive: hide(c,v)

fdir=os.path.join(BASE,"frames",f"seg{SEG:02d}"); os.makedirs(fdir,exist_ok=True)
t0=time.time(); times=[]
for f in range(START,END+1):
 tf=time.time(); t=(f-1)/max(NF-1,1); e=smooth(min(max(t,0),1))
 # defaults full crane
 top_z=6.85; frame_z=5.55; rod_ext=0.0; nsec=7; nfloor=7
 hide_grp(mobile,True); hide_grp(newsec,True); hide_grp(load,True)
 for s in sections: hide_grp(s,False)
 for fl in floors: hide_grp(fl,False)
 for b in bolts: hide(b,False)
 for ti in ties: hide(ti,True)
 trolley_x=MX+3.4; hook_drop=2.1+0.5*math.sin(t*math.pi)
 frame_mat=ORG
 if SEG==1:
  top.rotation_euler=(0,0,math.radians(4*math.sin(t*math.pi*2))); trolley_x=MX+2.1+0.7*e
 elif SEG==2:
  top.rotation_euler=(0,0,math.radians(-6+12*e)); hook_drop=1.6
 elif SEG==3:
  hide_grp(mobile,False); nsec=4; nfloor=3; top_z=12
  for i,s in enumerate(sections):
   if i>=3: hide_grp(s,True)
  sections[3].location=(0,0,3*1.05+ (1-e)*2.2)
  hide(frame,True)
  for c in frame.children_recursive: hide(c,True)
  hide_grp(cylgrp,True); hide_grp(top,True); hide_grp(trolley,True)
  for b in bolts: hide(b,True)
 elif SEG==4:
  nsec=6; nfloor=4; sections[6].hide_render=True
  for c in sections[6].children_recursive: hide(c,True)
  top_z=6.85+(1-e)*2.4; hook_drop=1.2
 elif SEG==5:
  nfloor=4+int(e*4.99); trolley_x=MX+4.2
 elif SEG==6:
  rod_ext=.45*e; top_z=6.85+.45*e; frame_z=5.55+.45*e
 elif SEG==7:
  hide_grp(newsec,False); hide_grp(load,True)
  # hook carries new section from ground right to beam beside frame
  nx=lerp(MX+4.6,MX+1.55,e); nz=lerp(1.0,5.85,smooth(min(t*1.15,1)))
  newsec.location=(nx,0,nz); trolley_x=nx; hook_drop=(top_z+.62)- (nz+1.35)
 elif SEG==8:
  hide_grp(newsec,False); newsec.location=(MX+1.55,0,5.85); hook_drop=1.0; trolley_x=MX+1.55
 elif SEG==9:
  hide_grp(newsec,False); newsec.location=(MX+1.55,0,5.85); frame_mat=FRAMEGLASS; rod_ext=.18*e; hook_drop=1.0; trolley_x=MX+1.55
 elif SEG==10:
  hide_grp(newsec,False); newsec.location=(MX+1.55,0,5.85); frame_mat=FRAMEGLASS
  rod_ext=.3*e; top_z=6.85+.3*e; frame_z=5.55+.3*e
  for b in bolts: b.location.x += (0.0)  # bolts pop via scale below
  for b in bolts: b.scale=(1,1,1-0.7*e)
 elif SEG==11:
  hide_grp(newsec,False); newsec.location=(MX+1.55,0,5.85); frame_mat=FRAMEGLASS
  rod_ext=.3+.75*e; top_z=6.85+rod_ext; frame_z=5.55+rod_ext
  for b in bolts: hide(b,True)
 elif SEG==12:
  hide_grp(newsec,False); frame_mat=FRAMEGLASS; rod_ext=1.05; top_z=7.90; frame_z=6.60
  newsec.location=(lerp(MX+1.55,MX,e),0,5.85)
  for b in bolts: hide(b,True)
 elif SEG==13:
  frame_mat=FRAMEGLASS; rod_ext=1.05*(1-e); top_z=7.90-0.0*e; frame_z=6.60
  # new section now part of mast (section 7 visible), top settles onto it
  top_z=7.90
  for b in bolts: b.location.z=7.90; b.scale=(1,1,.3+.7*e)
  hide_grp(load,False); trolley_x=MX+3.6; hook_drop=2.4
 elif SEG==14:
  top_z=7.90; frame_z=6.60
  for ti in ties: hide(ti,False)
  top.rotation_euler=(0,0,math.radians(4*math.sin(t*math.pi*2)))
  if t>0.62:  # reverse montage: top lowers a touch, section slides out
   k=(t-0.62)/0.38; hide_grp(newsec,False)
   newsec.location=(lerp(MX,MX+1.8,smooth(k)),0,5.85)
   for c in sections[6].children_recursive: hide(c,True)
   hide(sections[6],True)
 # apply
 if SEG not in (3,):
  top.location=(MX,0,top_z); frame.location=(MX,0,frame_z); cylgrp.location=(MX,-.30,frame_z+.20)
  rod.location=(0,0,1.1+rod_ext*.85)
  trolley.location=(trolley_x,0,top_z+.62)
  cable.scale=(1,1,max(hook_drop,.2)/2); cable.location=(0,0,-hook_drop/2)
  hook.location=(0,0,-hook_drop)
 for o in frame_objs:
  if o.data and hasattr(o.data,'materials') and len(o.data.materials): o.data.materials[0]=frame_mat
 for i,fl in enumerate(floors): hide_grp(fl,i>=nfloor)
 for i,s in enumerate(flow):
  u=(t*1.4+i/len(flow))%1; s.location=(MX-.5+u*.5,-.72,5.55+u*.5)
  hide(s,SEG not in (8,9,10,11))
 c=CAMS[SEG]; loc=tuple(lerp(c[0][i],c[2][i],e) for i in range(3)); tgt=tuple(lerp(c[1][i],c[3][i],e) for i in range(3))
 set_cam(loc,tgt)
 sc.frame_set(f); sc.render.filepath=os.path.join(fdir,f"f_{f:04d}.png")
 bpy.ops.render.render(write_still=True)
 dt=time.time()-tf; times.append(dt); print(f"SEG{SEG} FRAME {f}/{NF} {dt:.1f}s",flush=True)
print(f"SEG{SEG} frames {START}-{END} total {time.time()-t0:.1f}s avg {sum(times)/len(times):.1f}s/frame NF={NF}")
