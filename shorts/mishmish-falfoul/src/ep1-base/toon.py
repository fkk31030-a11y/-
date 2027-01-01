import bpy,math,sys,json,random,os,time
from mathutils import Vector as V, Euler, noise
S,C,PI=math.sin,math.cos,math.pi
D='/tmp/claude-0/s/053201007761/scratchpad/toon/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
T0=dict(m1=2.05,f1=6.1,m2=8.95,f2=14.3,m3=18.5,s1=21.4,m4=23.8,f3=26.85,m5=31.75,f4=33.75,m6=36.05,f5=38.05,m7=41.1)
try: ENV=json.load(open(D+'env.json'))
except: ENV={}
def talk(w,t):
    for k,t0 in T0.items():
        if k[0]==w and k in ENV:
            i=(t-t0)*24
            if 0<=i<len(ENV[k])-1: a=int(i); return ENV[k][a]*(1-i+a)+ENV[k][a+1]*(i-a)
    return 0
cl=lambda x,a=0,b=1:max(a,min(b,x)); L=lambda a,b,u:a+(b-a)*u
ss=lambda t,a,b:(lambda x:x*x*(3-2*x))(cl((t-a)/(b-a)))
def back(x,k=1.9): x=cl(x); return 1+(k+1)*(x-1)**3+k*(x-1)**2
def K(t,*ks):   # [(t,v,(ease))] smooth keys; 'b' overshoots
    if t<=ks[0][0]: return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<b[0]:
            x=(t-a[0])/(b[0]-a[0]); u=back(x) if len(b)>2 and b[2]=='b' else (x if len(b)>2 and b[2]=='l' else x*x*(3-2*x)); return L(a[1],b[1],u)
    return ks[-1][1]
# ---------- materials
def hexc(h): return tuple((((int(h[i:i+2],16)/255)+.055)/1.055)**2.4 for i in(1,3,5))+(1,)
def mat(n,h,r=.55,bump=0,bs=60,emit=0,metal=0,alpha=1,spec=.4,sheen=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; b=N['Principled BSDF']; c=hexc(h)
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    if bump:
        x=N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=bs; x.inputs['Detail'].default_value=2; co=N.new('ShaderNodeTexCoord'); y=N.new('ShaderNodeBump'); y.inputs['Strength'].default_value=bump; y.inputs['Distance'].default_value=.03; k=m.node_tree.links; k.new(co.outputs['Object'],x.inputs['Vector']); k.new(x.outputs['Fac'],y.inputs['Height']); k.new(y.outputs['Normal'],b.inputs['Normal'])
    if alpha<1: b.inputs['Alpha'].default_value=alpha; m.blend_method='BLEND'; m.shadow_method='NONE'
    return m
FUR=mat('fur','#f7912e',.8,.45,26,sheen=.5); CREAM=mat('cream','#ffe3b8',.8,.4,26,sheen=.4); PINK=mat('pink','#f2788a',.5); VEST=mat('vest','#0fa3a0',.85,.8,38,sheen=.4); BTN=mat('btn','#ffd23f',.25,coat=.6)
MF=mat('mfur','#7d92c9',.8,.4,40,sheen=.5); MB=mat('mbelly','#dfe6fa',.8,.3,40); RED=mat('scarf','#e0263a',.85,.6,60); GOG=mat('gog','#ffc21f',.3,coat=.5); LENS=mat('lens','#5fd8ea',.05,coat=1)
WHITE=mat('white','#ffffff',.12,coat=.8); PUP=mat('pup','#0c0a12',.08,coat=1); GRN=mat('iris','#3fae4c',.2,coat=1); BRN=mat('irisb','#8a4a1f',.2,coat=1); SHINE=mat('shine','#ffffff',.2,emit=2.2); MOUTH=mat('mouth','#5a0d20',.6); TONG=mat('tongue','#f0647c',.45); LINE=mat('line','#3a1a18',.6); LEAF=mat('leaf','#58b947',.5)
DOUGH=mat('dough','#e2a04a',.7,.5,24); DATE=mat('date','#5a2612',.5,.4,30); PLATE=mat('plate','#f7f4ff',.15,coat=.8); PBLUE=mat('pblue','#2a56c6',.3)
TEA=mat('tea','#b8400e',.15,coat=.3,emit=.25); GLASS=mat('glass','#e8f6ff',.03,alpha=.12,coat=.3); GOLD=mat('gold','#f0b93a',.22,metal=1); STEEL=mat('steel','#e94f64',.28,coat=.7); DIAL=mat('dial','#fff8ea',.35); DARK=mat('dark','#27202e',.4)
WOOD=mat('wood','#b5652f',.42,.25,5,coat=.25); WALL=mat('wall','#6a5bb0',.7); TILE1=mat('t1','#4bb6d6',.25,coat=.5); TILE2=mat('t2','#f4eedd',.25,coat=.5); TILE3=mat('t3','#f2a33c',.25,coat=.5); SHELF=mat('shelf','#8a4526',.5); LAMP=mat('lamp','#ffc772',.4,emit=5); SKY=mat('sky','#ff9f6b',.5,emit=1.5); FRAME=mat('frame','#fff1d6',.5); TEAR=mat('tear','#bfeaff',.03,coat=1,emit=.35); HEART=mat('heart','#ff4d6d',.3,emit=.5); DUST=mat('dust','#fff0dc',.9,alpha=.7)
# ---------- mesh helpers
def link(o,p=None,loc=(0,0,0),rot=(0,0,0),scl=(1,1,1)):
    if o.name not in col.objects: col.objects.link(o)
    if p: o.parent=p
    o.location=loc; o.rotation_euler=rot; o.scale=scl if hasattr(scl,'__len__') else (scl,)*3; return o
def E(n,p=None,loc=(0,0,0)): return link(bpy.data.objects.new(n,None),p,loc)
_sph={}
import bmesh
def sph(n,m,p,loc,scl,rot=(0,0,0),seg=40):
    if seg not in _sph:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1); me=bpy.data.meshes.new('s'); bm.to_mesh(me); [setattr(f,'use_smooth',True) for f in me.polygons]; _sph[seg]=me
    me=_sph[seg].copy(); me.materials.append(m); return link(bpy.data.objects.new(n,me),p,loc,rot,scl)
def bmo(n,m,p,fn,loc=(0,0,0),rot=(0,0,0),scl=(1,1,1),bev=0,sm=True):
    bm=bmesh.new(); fn(bm); me=bpy.data.meshes.new(n); bm.to_mesh(me); me.materials.append(m); o=link(bpy.data.objects.new(n,me),p,loc,rot,scl)
    if sm: [setattr(f,'use_smooth',True) for f in me.polygons]; me.use_auto_smooth=True; me.auto_smooth_angle=.7
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'
    return o
cyl=lambda r1,r2,h,s=48:(lambda bm:bmesh.ops.create_cone(bm,cap_ends=True,segments=s,radius1=r1,radius2=r2,depth=h))
box=lambda bm:bmesh.ops.create_cube(bm,size=1)
def tube(n,m,p,pts,r,taper=None):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=10; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); o=link(bpy.data.objects.new(n,c),p); c.materials.append(m)
    for i,b in enumerate(s.bezier_points): b.handle_left_type=b.handle_right_type='AUTO'; b.radius=taper[i] if taper else 1
    setp(o,pts); return o
def setp(o,pts):
    for b,q in zip(o.data.splines[0].bezier_points,pts): b.co=q
# ---------- set
bmo('table',WOOD,None,box,(0,-.6,-.2),scl=(16,5.2,.4),bev=.12)
CAB=mat('cab','#2f7f8f',.5,coat=.3)
bmo('cabinet',CAB,None,box,(0,-.6,-4.4),scl=(16,4.7,8))
for i in range(-4,5): bmo('door',mat('dr%d'%i,'#3f9cab',.45,coat=.3),None,box,(i*1.75,-2.98,-1.9),scl=(1.5,.12,2.5),bev=.06); sph('knob',GOLD,None,(i*1.75+.5,-3.1,-1.1),(.09,.09,.09),seg=20)
bmo('wall',WALL,None,box,(0,6.2,4),scl=(24,.2,18)); random.seed(4)
for i in range(18):
    for j in range(4): bmo('tl',[TILE1,TILE2,TILE1,TILE3][(i*3+j*2)%4],None,box,(-7.6+i*.92,6.05,.1+j*.92),(0,0,0),(.86,.12,.86),bev=.05)
bmo('sky',SKY,None,box,(-2.6,6.0,7.0),scl=(3.4,.1,4)); 
for x,z,a,b in((-2.6,7,.14,4.2),(-2.6,7,3.6,.14),(-4.35,7,.26,4.4),(-.85,7,.26,4.4),(-2.6,9.1,3.8,.26),(-2.6,4.9,4.0,.3)): bmo('fr',FRAME,None,box,(x,5.85,z),scl=(a,.25,b),bev=.04)
for z in(5.2,7.7): bmo('sh',SHELF,None,box,(3.2,5.5,z),scl=(5.2,1.1,.2),bev=.05)
jc=['#e94f64','#ffd23f','#58b947','#f7912e','#2a56c6','#c65bd0']
for i in range(10):
    x=1.1+(i%5)*1.02; z=5.3+(i//5)*2.5; r=.3+.12*R if (R:=random.random()) else .3; h=.8+.5*random.random(); m=mat('j%d'%i,jc[(i*2+i//5)%6],.2,coat=.7); bmo('jar',m,None,cyl(r,r*.9,h),(x,5.4,z+h/2),bev=.08); bmo('lid',GOLD if i%2 else FRAME,None,cyl(r*.8,r*.8,.16),(x,5.4,z+h+.07),bev=.03)
for x,y,z in((-3.4,3.2,7.2),(.4,3.8,8.0),(3.4,3,7.0)):
    bmo('ls',m_:=mat('sh%f'%x,'#ff6f59',.4),None,cyl(.75,.18,.6),(x,y,z+.3)); sph('lb',LAMP,None,(x,y,z-.02),(.34,.34,.34)); tube('lw',DARK,None,[(x,y,z+.5),(x,y,z+4),(x,y,z+8)],.025)
# teapot (background table prop) and bowl
tp=E('pot',None,(-3.1,1.2,0)); sph('pb',PBLUE,tp,(0,0,.75),(.95,.95,.75)); sph('pl',GOLD,tp,(0,0,1.45),(.42,.42,.16)); sph('pk',GOLD,tp,(0,0,1.65),(.12,.12,.12)); tube('ps',PBLUE,tp,[(.75,0,.6),(1.2,0,.9),(1.42,0,1.35)],.15,[1.4,.9,.7]); tube('ph',GOLD,tp,[(-.75,0,1.15),(-1.35,0,.95),(-.8,0,.4)],.08)
plate=E('plate',None,(.75,-.6,0)); bmo('p1',PLATE,plate,cyl(.55,.85,.12,64),(0,0,.07),bev=.03); bmo('p2',PBLUE,plate,cyl(.70,.74,.02,64),(0,0,.135))
glass=E('glass',None,(1.7,.1,0)); bmo('sau',PLATE,glass,cyl(.5,.78,.1,64),(0,0,.06),bev=.03); bmo('tea',TEA,glass,cyl(.40,.47,.8),(0,0,.52)); bmo('gl',GLASS,glass,cyl(.44,.56,1.15),(0,0,.68)); bmo('gr',GOLD,glass,lambda bm:bmesh.ops.create_cone(bm,cap_ends=False,segments=48,radius1=.555,radius2=.565,depth=.06),(0,0,1.25))
# kleicha
def cookie(n,r,p=None):
    o=E(n,p); b=bmo(n+'b',DOUGH,o,cyl(r,r,r*.5,40),bev=r*.16); b.modifiers.new('s','SUBSURF').render_levels=1; pts=[]; N=26
    for i in range(N): a=i/N*2.6*2*PI; q=r*(.08+.76*i/N); pts.append((q*C(a),q*S(a),r*.25))
    tube(n+'s',DATE,o,pts,r*.075); return o
KL=cookie('kl',.40); CR=E('crumb'); bmo('cb',DOUGH,CR,lambda bm:bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.085)); sph('cd',DATE,CR,(.03,-.05,.03),(.04,.04,.04),seg=16)
# scale
scl=E('scale',None,(0,.35,0)); bmo('sb',STEEL,scl,cyl(1.5,1.32,.5,64),(0,0,.33),bev=.12); splat=E('splat',scl,(0,0,.66)); bmo('sp',PLATE,splat,cyl(1.3,1.3,.12,64),bev=.05)
for a in(-.9,.9): sph('sf',DARK,scl,(a,-.5,.08),(.2,.2,.1))
dial=E('dial',scl,(0,-1.52,.62)); dial.rotation_euler=(-.12,0,0); bmo('dr',GOLD,dial,cyl(.74,.74,.2,64),(0,.02,0),(PI/2,0,0),bev=.05); bmo('df',DIAL,dial,cyl(.64,.64,.22,64),(0,-.01,0),(PI/2,0,0))
for i in range(11): a=PI*(1.15-1.3*i/10); bmo('dt',DARK if i<8 else RED,dial,box,(.54*C(a),-.125,.54*S(a)),(0,-a,0),(.12,.02,.03))
need=E('need',dial,(0,-.15,-.02)); bmo('nd',RED,need,cyl(.045,.012,.5,12),(0,0,.24)); sph('nh',GOLD,need,(0,0,0),(.07,.05,.07))
sey=[E('se',dial,(x,-.12,.14)) for x in(-.2,.2)]
sep=[]
for e in sey: sph('sw',WHITE,e,(0,0,0),(.13,.06,.16)); sep.append(sph('sp2',PUP,e,(0,-.06,0),(.07,.04,.09)))
smo=sph('smo',MOUTH,dial,(0,-.12,-.3),(.17,.05,.05))
# ---------- characters
def mkeye(n,p,loc,r,iris,lidm):
    e=E(n,p,loc); w=sph(n+'w',WHITE,e,(0,0,0),(r,r*.72,r*1.18)); lk=E(n+'l',e); 
    ir=sph(n+'i',iris,lk,(0,-r*.60,0),(r*.60,r*.18,r*.68)); pu=sph(n+'p',PUP,lk,(0,-r*.70,0),(r*.38,r*.12,r*.46)); s1=sph(n+'s',SHINE,lk,(r*.18,-r*.80,r*.26),(r*.15,r*.06,r*.17),seg=16); sph(n+'t',SHINE,lk,(-r*.17,-r*.80,-r*.2),(r*.075,r*.04,r*.08),seg=16)
    def half(bm):
        bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=24,radius=1); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.01],context='VERTS')
    up=bmo(n+'u',lidm,e,half,scl=(r*1.07,r*.86,r*1.25)); lo=bmo(n+'d',lidm,e,half,scl=(r*1.06,r*.84,r*1.22)); return dict(e=e,lk=lk,pu=pu,up=up,lo=lo,r=r,s=[up.scale[:],lo.scale[:]])
def seteye(q,lx,ly,lid,low=0,pup=1):
    q['lk'].location=(lx*q['r']*.34,abs(lx)*q['r']*.10,ly*q['r']*.42); q['lk'].rotation_euler=(ly*-.35,0,lx*.45); q['up'].rotation_euler=(L(-1.62,.12,lid),0,0); q['lo'].rotation_euler=(PI+L(1.62,-.05,low),0,0); q['pu'].scale=(q['r']*.38*pup,q['r']*.12,q['r']*.46*pup)
def mkmouth(p,loc,s):
    m=E('mo',p,loc); o=E('moo',m); a=sph('ma',MOUTH,o,(0,0,0),(1,.32,1)); t=sph('mt',TONG,o,(0,-.12,-.48),(.62,.26,.42)); te=bmo('mte',WHITE,o,box,(0,-.27,.66),scl=(.62,.12,.26),bev=.08); l=tube('ml',LINE,m,[(-1,0,0),(-.5,0,-.2),(0,0,0),(.5,0,-.2),(1,0,0)],.05); return dict(m=m,o=o,l=l,s=s,te=te)
def setmouth(q,op,w,sm):
    s=q['s']; open_=op>.06; q['o'].scale=(s*w*(1-.22*op),s,max(.001,s*op)); q['o'].hide_render=not open_
    for c in q['o'].children: c.hide_render=not open_
    q['l'].hide_render=open_; W=s*w*1.15; setp(q['l'],[(-W,.10*s,sm*s*.5),(-W*.55,-.02*s,-abs(sm)*s*.18 if sm>0 else s*.12),(0,-.06*s,0 if sm>0 else s*.2),(W*.55,-.02*s,-abs(sm)*s*.18 if sm>0 else s*.12),(W,.10*s,sm*s*.5)]); q['l'].data.bevel_depth=.085*s
def ear(p,m,inner,loc,rot,s):
    e=E('ear',p,loc); e.rotation_euler=rot
    def f(bm):
        bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1)
        for v in bm.verts:
            z=(v.co.z+1)/2; k=(1-z)**.8*1.0+.09*min(1,(1-z)*12); d=math.hypot(v.co.x,v.co.y) or 1; v.co.x*=k/d; v.co.y*=k/d*.5; v.co.z=z*1.75
    bmo('eo',m,e,f,scl=s); bmo('ei',inner,e,f,(0,-.17*s,.10*s),scl=(s*.68,s*.68,s*.72)); return e
class Cat: pass
c=Cat(); c.r=E('cat'); c.b=E('cb',c.r); c.body=sph('body',FUR,c.b,(0,0,1.05),(1.18,1.02,1.12),seg=64); c.belly=sph('belly',CREAM,c.b,(0,-.24,.98),(.86,.86,.88),seg=64)
def vestf(bm):
    NZ,NA=26,64; g=[]
    for iz in range(NZ+1):
        z=-.42+1.20*iz/NZ; w=.20+.52*max(0,.12-z)**.9+.62*max(0,z-.14)**1.1; q=math.sqrt(1-z*z); a0=math.asin(min(.98,w/q))
        g.append([bm.verts.new((q*S(a0+(2*PI-2*a0)*k/NA),-q*C(a0+(2*PI-2*a0)*k/NA),z)) for k in range(NA+1)])
    for iz in range(NZ):
        for k in range(NA): bm.faces.new((g[iz][k],g[iz][k+1],g[iz+1][k+1],g[iz+1][k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
c.vest=bmo('vest',VEST,c.b,vestf,(0,0,1.05),scl=(1.24,1.10,1.17)); q=c.vest.modifiers.new('s','SOLIDIFY'); q.thickness=.06; q=c.vest.modifiers.new('b','SUBSURF'); q.render_levels=1
c.btn=E('btn',c.r,(0,-1.2,1.12)); bmo('bt',BTN,c.btn,cyl(.17,.17,.08,32),(0,0,0),(PI/2,0,0),bev=.03)
for x,z in((-.05,.05),(.05,.05),(-.05,-.05),(.05,-.05)): sph('bh',DARK,c.btn,(x,-.045,z),(.018,.018,.018),seg=12)
c.strap=bmo('strap',VEST,c.b,box,(0,-1.12,1.12),scl=(.46,.07,.17),bev=.03)
c.h=E('ch',c.b,(0,-.05,2.0)); c.head=sph('head',FUR,c.h,(0,0,.62),(1.12,.95,.90),seg=64); c.ck=[sph('ck',CREAM,c.h,(s*.30,-.76,.36),(.40,.30,.30)) for s in(-1,1)]; c.chin=sph('chin',CREAM,c.h,(0,-.68,.14),(.34,.24,.19)); sph('nose',PINK,c.h,(0,-1.06,.55),(.125,.09,.09)); 
for s in(-1,1): sph('chk',FUR,c.h,(s*.78,-.28,.36),(.42,.42,.40)); [tube('wh',FRAME,c.h,[(s*.55,-.92,.38+.09*i),(s*.95,-.98,.42+.14*i),(s*1.3,-.86,.36+.2*i)],.012) for i in(-1,0,1)]
c.eye=[mkeye('ce%d'%s,c.h,(s*.37,-.70,.86),.32,GRN,FUR) for s in(-1,1)]; c.br=[tube('cbr',DATE,c.h,[(-.2,0,0),(0,-.02,.05),(.2,0,0)],.05,[.7,1.1,.7]) for s in(-1,1)]; c.mo=mkmouth(c.h,(0,-1.0,.27),.24)
c.ear=[ear(c.h,FUR,PINK,(s*.66,.02,1.18),(0,s*.42,0),.42) for s in(-1,1)]
for i,(x,z,r) in enumerate(((-.12,1.50,-.45),(0,1.52,0),(.13,1.49,.5))): sph('tuft',FUR,c.h,(x,-.12,z),(.075,.075,.24),(0,r,0))
lf=E('lf',c.h,(.36,-.42,1.42)); lf.rotation_euler=(.5,.9,.2); sph('l1',LEAF,lf,(0,0,.16),(.12,.035,.22)); 
for i,(s,z) in enumerate(((-1,.72),(1,.72),(-1,.5),(1,.5))): sph('st',CREAM,c.h,(s*1.02,-.12,z+.1),(.13,.34,.05),(0,s*.25,0))
c.arm=[tube('ca',FUR,c.r,[(0,0,0)]*3,.23,[1.05,.95,.85]) for _ in(0,1)]; c.hand=[sph('chd',CREAM,c.r,(0,0,0),(.27,.25,.25)) for _ in(0,1)]; c.th=[sph('cth',CREAM,h,(x,-.72,z),(.40,.42,.44),seg=20) for h in c.hand for x,z in((-.55,.30),(0,.48),(.55,.30))]
c.ft=[sph('cf',CREAM,c.r,(s*.55,-.48,.15),(.36,.52,.19)) for s in(-1,1)]; c.tail=tube('ct',FUR,c.r,[(0,0,0)]*4,.19,[1.1,1,.95,.9]); c.tt=sph('ctt',CREAM,c.r,(0,0,0),(.2,.2,.24))
c.sw=[sph('sw',TEAR,c.h,(0,0,0),(.06,.05,.09),seg=20) for _ in range(3)]; c.tr=[sph('tr',TEAR,c.h,(0,0,0),(.075,.05,.10),seg=20) for _ in(0,1)]
m=Cat(); m.r=E('mou'); m.b=E('mb',m.r); sph('mbo',MF,m.b,(0,0,.36),(.27,.25,.34)); sph('mbe',MB,m.b,(0,-.07,.34),(.2,.2,.26)); bmo('sc',RED,m.b,lambda bm:bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=1),(0,0,.64),scl=(.25,.24,.085)); m.sct=tube('sct',RED,m.b,[(0,0,0)]*3,.06,[.8,1.1,1.3])
m.h=E('mh',m.b,(0,0,.68)); sph('mhd',MF,m.h,(0,0,.30),(.42,.36,.36),seg=48); sph('msn',MB,m.h,(0,-.32,.17),(.20,.19,.14)); sph('mno',PINK,m.h,(0,-.51,.22),(.065,.055,.05))
m.ear=[]
for s in(-1,1):
    e=E('mer',m.h,(s*.33,.05,.55)); sph('me1',MF,e,(s*.13,0,.17),(.31,.07,.31)); sph('me2',PINK,e,(s*.13,-.045,.165),(.23,.05,.23)); m.ear.append(e)
m.eye=[mkeye('me%d'%s,m.h,(s*.165,-.275,.40),.145,BRN,MF) for s in(-1,1)]; m.br=[tube('mbr',DARK,m.h,[(0,0,0)]*3,.02) for s in(-1,1)]; m.mo=mkmouth(m.h,(0,-.485,.11),.10)
g=E('gog',m.h,(0,-.20,.60)); g.rotation_euler=(-.55,0,0)
for s in(-1,1): bmo('g1',GOG,g,cyl(.135,.135,.10,32),(s*.145,0,0),(PI/2,0,0),bev=.03); sph('g2',LENS,g,(s*.145,-.035,0),(.10,.04,.10))
tube('gs',DARK,m.h,[(-.30,-.14,.60),(-.36,.12,.54),(0,.36,.52),(.36,.12,.54),(.30,-.14,.60)],.03)
m.arm=[tube('mar',MF,m.r,[(0,0,0)]*3,.055) for _ in(0,1)]; m.hand=[sph('mhn',PINK,m.r,(0,0,0),(.075,.075,.075)) for _ in(0,1)]; m.ft=[sph('mf',PINK,m.r,(s*.14,-.09,.045),(.10,.17,.05)) for s in(-1,1)]; m.tail=tube('mt',PINK,m.r,[(0,0,0)]*4,.03,[1.3,1,.8,.5])
dust=[sph('du',DUST,None,(0,0,-5),(.2,.2,.2),seg=20) for _ in range(16)]; crumbs=[sph('cm',DOUGH,None,(0,0,-5),(.035,.035,.035),seg=10) for _ in range(10)]
def hf(bm):
    bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=24,radius=1)
    for v in bm.verts: x,z=v.co.x,v.co.z; v.co.z=z*.9+abs(x)*.62*math.sqrt(max(0,1-abs(x)*.6)) ; v.co.y*=.4
hearts=[bmo('ht',HEART,None,hf,(0,0,-5),scl=(.12,.12,.12)) for _ in range(5)]
# ---------- lights
def area(n,loc,tgt,e,size,h):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=size; l.color=hexc(h)[:3]; o=link(bpy.data.objects.new(n,l),None,loc); o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); l.use_contact_shadow=True; l.contact_shadow_distance=.3; return o
area('key',(-5,-7,8),(0,0,1.2),1150,2.5,'#ffe2b8'); area('fill',(6,-7,3.5),(0,0,1.3),330,5,'#b9c8ff'); area('rim',(4.5,4.4,6.5),(0,0,1.5),900,2,'#ff9ad2'); area('rim2',(-5,4.2,5),(0,0,1.5),600,2,'#7fd8ff'); area('bg',(0,1.5,9),(0,6,4),480,5,'#ffc48a')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=hexc('#8f8fd8'); w.node_tree.nodes['Background'].inputs[1].default_value=.45
cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.use_dof=True
# ---------- shots: t0,t1,pos0,pos1,tgt0,tgt1,lens0,lens1
SH=[(0,5.5,(1.3,-10.5,3.6),(.35,-8.2,2.0),(.2,0,1.1),(.1,.6,1.15),40,46),(5.5,8.75,(.9,-5.2,1.5),(1.2,-4.5,1.65),(1.55,0,1.45),(1.6,0,1.55),44,48),(8.75,14.1,(.2,-9.0,2.2),(-.65,-7.3,2.35),(-.95,0,1.95),(-1.0,0,2.05),44,48),(14.1,16.55,(1.2,-9.6,1.9),(.7,-9.0,1.7),(.15,0,1.55),(.1,0,1.5),42,42),(16.55,18.45,(1.6,-10.6,.8),(.9,-10.2,1.1),(-.1,0,1.9),(0,0,2.1),42,42),(18.45,21.25,(-2.6,-9.4,1.5),(1.4,-9.7,2.3),(0,0,2.1),(0,0,2.15),42,42),(21.25,23.7,(.35,-6.0,.95),(.1,-4.9,.75),(0,-1.2,.75),(0,-1.2,.68),44,46),(23.7,26.75,(2.6,-9.8,2.4),(2.2,-9.2,2.1),(.45,0,1.75),(.5,0,1.7),42,42),(26.75,29.3,(1.9,-4.5,.55),(1.6,-4.1,.6),(1.65,-.6,1.0),(1.62,-.6,1.02),40,42),(29.3,31.42,(0,-9.0,2.1),(0,-6.6,2.2),(0,0,2.25),(0,0,2.15),42,42),(31.42,33.45,(1.2,-11.5,1.6),(1.6,-10.6,1.5),(.4,0,2.3),(.6,0,2.1),40,40),(33.45,35.95,(1.5,-5.3,1.2),(1.55,-4.7,1.15),(1.75,-.6,.95),(1.72,-.6,.95),42,44),(35.95,38.0,(-.6,-7.2,2.0),(-.8,-6.2,2.3),(-1.0,0,2.35),(-1.0,0,2.45),42,46),(38.0,40.0,(1.9,-8.9,1.7),(1.5,-8.5,1.6),(.15,0,1.5),(.15,0,1.45),42,42),(40.0,41.05,(-1.0,-6.4,2.35),(-1.0,-5.4,2.45),(-1.0,0,2.35),(-1.0,0,2.45),44,46),(41.05,43.2,(.2,-10.6,1.5),(.2,-10.2,1.9),(.0,0,2.2),(.0,0,2.3),42,42),(43.2,45.1,(-.6,-8.0,2.4),(-.95,-6.9,2.7),(-1.0,0,2.65),(-1.0,0,2.8),42,43)]
def limb(o,a,b,bend): a,b=V(a),V(b); setp(o,[a,(a+b)/2+V(bend),b])
def blink(t,k): x=(t*.37+k)%1*2.7; return max(0,1-abs(x-.09)/.09) if x<.18 else 0
def pose(t):
    si=max(i for i,s in enumerate(SH) if t>=s[0]-1e-6); sh=SH[si]; u=cl((t-sh[0])/(sh[1]-sh[0])); u=u*u*(3-2*u)*.6+u*.4
    P=V(sh[2]).lerp(V(sh[3]),u); G=V(sh[4]).lerp(V(sh[5]),u); shk=0
    for a,k in((16.95,.22),(18.3,.16),(31.45,.12),(41.95,.25)):
        if t>=a: shk+=k*math.exp(-(t-a)*6)
    if 29.6<t<31.42: shk+=.03*(t-29.6)
    n1,n2=noise.noise((t*17,0,0)),noise.noise((0,t*17,3)); P+=V((n1*shk*2,0,n2*shk*2)); P.x+=.03*S(t*1.1); P.z+=.02*S(t*1.5+1)
    co.location=P; co.rotation_euler=(G+V((n2*shk,0,n1*shk))-P).to_track_quat('-Z','Y').to_euler(); cam.lens=L(sh[6],sh[7],u); cam.dof.focus_distance=(G-P).length-.5; cam.dof.aperture_fstop=.75 if si in(1,8,11) else 1.3
    # ================= CAT
    tk=talk('m',t); onS=18.3<=t<33.45
    cx=0 if onS else -1.0; cy=.35 if onS else .1; cz=.72 if onS else 0; sq=1+.018*S(t*2.6); rz=0; rx=0; ry=0; hx=hy=hz=0; lx=ly=0; lid=.10; low=0; sm=.8; w=1.25; bl=0; ba=0; red=0; pup=1; puff=1; earz=0
    hl=V((-1.28,-.35,.85)); hr=V((1.28,-.35,.85))
    if t<5.5:
        cx=.1; cy=3.0; cz=K(t,(.7,-3.9),(1.5,-2.45),(2.0,-2.45),(2.35,-1.75,'b')); hx=K(t,(1.5,.1),(2.3,.08)); lx=K(t,(.7,0),(1.55,-.8),(1.75,-.8),(1.9,.8),(2.05,.8),(2.25,.25)); ly=-.7*ss(t,2.1,2.4); pup=K(t,(2.1,1),(2.5,1.35)); hl=V((-1.0,-.75,1.95)); hr=V((1.0,-.75,1.95)); k=ss(t,2.3,2.7); hl=hl.lerp(V((-.55,-1.25,2.05+.08*S(t*16))),k); hr=hr.lerp(V((.55,-1.25,2.05-.08*S(t*16))),k); sm=1; hz=.10*S(t*3.2)*k
        if t>5.2: pup=.55
    elif t<8.75:
        cx=.3; cy=2.6; cz=-1.6; pup=.5; lid=0; bl=.22; sm=-.7; lx=.8; rz=.35; hl=V((-.9,-.8,2)); hr=V((.9,-.8,2)); hx=-.05
    elif t<14.1:
        x=t-8.95; hz=.10*S(x*2.3); lx=K(t,(9.0,.9),(10.3,.9),(10.6,-.5),(11.2,.2),(12.2,.1),(13.2,.6)); bl=K(t,(9,.18),(10.4,.05),(11,.2)); ba=K(t,(9,.35),(10.6,.35),(11.2,-.1)); sm=.9; ry=.05*S(x*2.6)
        hl=V((K(t,(9,-.45),(10.3,-.9),(10.8,-1.45)),-1.05,K(t,(9,1.7),(10.3,1.1),(10.8,1.75))))
        r=K(t,(10.6,0),(11.1,1,'b')); hr=V((1.28,-.35,.85)).lerp(V((1.02,-1.15,1.75+.07*S(t*9)*(t>11.2))),r); hy=.12*S(x*3.1); hx=-.05*S(x*4)
        if t>13.3: lid=.35*ss(t,13.3,13.6); sm=1.2
    elif t<16.55:
        rz=.38; lx=.7; ly=-.4; bl=K(t,(14.2,.1),(15.6,.1),(15.9,.28)); ba=K(t,(15.5,0),(15.9,.5)); sm=K(t,(15.5,.5),(15.9,-.6)); hl=V((-1.2,-.5,.95)); hr=V((1.1,-.75,1.0)); hz=-.12; pup=K(t,(15.6,1),(16,.7))
    elif t<18.45:
        j=cl((t-17.55)/.75); k=j; cx=L(-1.0-.9*ss(t,16.6,16.9),0,k*k*(3-2*k)); cy=L(.3,.35,k); cz=L(0,.72,k)+S(PI*j)*1.7 if j<1 else .72; sq=K(t,(16.9,1),(17.0,.92),(17.25,.78),(17.5,.74),(17.62,1.22),(17.95,1.1),(18.25,1.05),(18.36,.72),(18.6,1.05)); rz=K(t,(16.6,.5),(17.5,.5),(18.2,0)); bl=.2; sm=1; r=S(PI*j); hl=V((-1.35,-.3,.85+1.4*r)); hr=V((1.35,-.3,.85+1.4*r)); lx=.4*(t<17.5); earz=-.4*r; hx=-.15*r
    elif t<21.25:
        x=t-18.45; sq*=K(t,(18.45,.8),(18.7,1.08),(18.95,1)); hx=-.14*ss(t,18.6,18.9); lid=K(t,(18.7,.1),(19.0,.55),(20.6,.55),(20.8,.0)); sm=1.2; bl=.18; ba=-.1; hl=V((-1.5,-.2,1.75+.12*S(t*6))); hr=V((1.5,-.2,1.75-.12*S(t*6))); ry=.07*S(x*4.4); lx=K(t,(20.5,.3),(20.8,0)); ly=K(t,(20.5,.3),(20.85,-.9)); pup=K(t,(20.6,1),(20.9,.55))
    elif t<23.7: lid=0; ly=-.9; pup=.5; bl=.3; sm=-.6; hl=V((-1.1,-.6,1.3)); hr=V((1.1,-.6,1.3))
    elif t<26.75:
        x=t-23.8; rz=.42; ry=.10; lx=.8; ly=-.55; bl=.02; ba=-.55; lid=.12; sm=-.8; p=.10*S(t*13)*(tk>.05); hr=V((1.62+p,-1.0,1.15-p)); hl=V((-1.1,-.75,.95)); hz=.10; hx=.12+.05*S(t*9)
    elif t<29.3: ly=-.9; lx=.6; bl=.1; sm=-.5; lid=.3; rz=.3
    elif t<31.42:
        k=ss(t,29.45,30.6); red=ss(t,29.9,31.2); puff=1-.30*k+.02*S(t*50)*red; sq=1+.17*k+.012*S(t*55)*red; low=.25*red; lid=.0+.1*(1-k); bl=.05+.3*k; ba=.45*k; pup=1-.45*k; sm=-.3; w=.7; hl=V((-.95,-.95,1.25)); hr=V((.95,-.95,1.25)); hx=-.10*k; lx=.15*S(t*30)*red; ly=.3*k; hz=.03*S(t*48)*red
    elif t<33.45:
        q=t-31.45; puff=1+.24*math.exp(-q*2.2)*C(q*17); sq=1-.16*math.exp(-q*3)*C(q*15); lid=0; bl=.32; ba=.4; pup=.5; sm=-.8; lx=K(t,(31.5,0),(31.8,-.4),(32.3,.8)); ly=K(t,(31.5,-.9),(31.9,.9),(32.9,.8),(33.3,-.2)); hl=V((-1.45,-.4,1.9+.2*S(t*15))); hr=V((1.45,-.4,1.9-.2*S(t*15))); hx=K(t,(31.5,.2),(31.95,-.25),(33.2,0)); red=.6*(1-ss(t,31.5,32.5))
    elif t<35.95: lx=.8; ly=-.4; rz=.4
    elif t<38.0:
        x=t-36; k=ss(t,36,36.5); pup=1.45; lid=.05; low=.22*k; bl=.20; ba=.6; sm=1; hl=V((-.42,-1.22,1.55)); hr=V((.42,-1.22,1.55)); hz=.13*S(t*2.4); hx=-.05; ry=.05*S(t*2.4)
    elif t<40.0:
        rz=.40; lx=.7; ly=-.6; pup=K(t,(38,1.4),(39.3,1.4),(39.6,.7)); bl=.15; ba=K(t,(38,.5),(39.4,.4),(39.7,-.1)); sm=K(t,(38,1),(39.4,1),(39.7,0)); hr=V((1.15,-1.25,.88)); hl=V((-.7,-1.1,1.3)); hx=.14
    elif t<41.05:
        hr=V((.50,-1.45,1.72)); hl=V((-1.15,-.5,.9)); lid=.5; lx=K(t,(40.0,.35),(40.35,.35),(40.5,0)); ly=K(t,(40.0,-.8),(40.35,-.8),(40.5,0)); sm=-.15; w=.9; bl=-.03; ba=-.05
    elif t<43.2:
        j=cl((t-41.55)/.42); a=S(PI*j)*.75 if j<1 else 0; cz=a; sq=K(t,(41.05,1),(41.35,1.14),(41.55,.82),(41.65,1.15),(41.93,1.08),(42.02,.74),(42.3,1.06),(42.5,1)); hx=K(t,(41.05,-.05),(41.4,-.28),(42,.1),(42.35,-.42),(42.95,-.42),(43.1,-.1)); lid=K(t,(41.05,.2),(41.2,0)); bl=K(t,(41.05,-.05),(41.3,-.06),(42.2,.25)); ba=K(t,(41.05,-.5),(42,-.5),(42.3,.3)); lx=K(t,(41.1,.5),(42.1,.5),(42.4,.1)); ly=K(t,(42.05,0),(42.35,1)); hl=V((-1.4,-.4,K(t,(41.1,.9),(41.4,2.0),(41.95,1.0),(42.3,1.4)))); hr=V((1.4,-.4,K(t,(41.1,.9),(41.4,2.0),(41.95,1.0),(42.3,1.4)))); pup=K(t,(42,.7),(42.4,1.2)); sm=-.6
        if t>42.35: tk=max(tk,K(t,(42.35,0),(42.6,1),(42.98,1),(43.08,0)))
    else:
        x=t-43.2; sm=1.25; w=1.3; lid=.62; low=.25; bl=.15; hl=V((-.75,-1.02,.95)); hr=V((.75,-1.02,.95)); puff=1.04; hy=.05*S(t*14)*(t<44.2); hx=.03*S(t*28)*(t<44.2); ly=0
    hx+=-.10*tk; bl+=.07*tk; sq*=1+.018*tk; hz+=.05*S(t*5.3)*min(1,tk*2)
    c.r.location=(cx,cy,cz); c.r.rotation_euler=(rx,ry,rz); z=1/math.sqrt(sq); c.b.scale=(z,z,sq); c.r.scale=(1,1,1)
    c.body.scale=(1.18*puff,1.02*puff,1.12); c.belly.scale=(.86*puff,.86*puff,.88); c.vest.scale=(1.24*puff,1.10*puff,1.17)
    pop=t>=31.45; c.strap.hide_render=pop; yb=-(1.10*puff*z+.09)
    c.strap.location=(0,-1.10*puff-.03,1.12)
    if not pop: c.btn.parent=c.r; c.btn.location=(0,yb,1.12*sq); c.btn.rotation_euler=(0,0,0)
    else:
        c.btn.parent=None; q=t-31.45
        A=[(31.45,V((0,-.95,1.9))),(31.75,V((.5,-1.2,4.6))),(32.05,V((-1.7,-.4,2.6))),(32.35,V((.75,-.6,.25))),(32.8,V((2.0,-1.6,1.5))),(33.1,V((2.6,-2.6,-3)))]
        c.btn.location=A[-1][1]
        for a,b in zip(A,A[1:]):
            if a[0]<=t<b[0]: c.btn.location=a[1].lerp(b[1],(t-a[0])/(b[0]-a[0]))
        c.btn.rotation_euler=(q*21,q*9,q*13)
    c.h.rotation_euler=(hx,hy+hz,rz*.15); c.h.location=(0,-.05,2.0)
    lid=max(lid,blink(t,.1) if pup>.7 else 0)
    for i,e in enumerate(c.eye): seteye(e,lx,ly,(1.0 if (i==1 and 44.25<t<44.6) else lid),low,pup)
    for i,b in enumerate(c.br):
        s=(-1,1)[i]; zb=min(1.41,1.28+bl*.42); b.location=(s*.37,-.95*math.sqrt(max(.05,1-.109-((zb-.62)/.9)**2))-.10,zb); b.rotation_euler=(-.2,s*ba*-1.0*-1*.9,s*.32)
    setmouth(c.mo,min(1.25,tk*1.25),w*(1-.18*S(t*21)*(tk>.1)),sm); c.chin.location.z=.14-.12*tk
    for i,e in enumerate(c.ear): s=(-1,1)[i]; e.rotation_euler=(.05*S(t*3+i)+.25*hx,s*(.42+earz*.6+.05*S(t*2.1+i*2)+(.35 if sm<-.5 else 0)),0)
    for i,(a,h) in enumerate(((hl,c.hand[0]),(hr,c.hand[1]))): s=(-1,1)[i]; sp=V((s*1.0*puff*z,-.12,1.62*sq)); limb(c.arm[i],sp,a,(s*.28,-.05,-.18)); h.location=a; h.rotation_euler=(0,s*.3,0)
    for i,f in enumerate(c.ft): s=(-1,1)[i]; f.location=(s*.55,-.48,.15)
    w1=S(t*2.2); c.tail_=[V((.5,.7,.35)),V((1.15,1.0,.55)),V((1.5+.1*w1,1.0,1.25)),V((1.35+.3*w1,.95,1.95))]; setp(c.tail,c.tail_); c.tt.location=c.tail_[3]
    r=red; b=FUR.node_tree.nodes['Principled BSDF'].inputs['Base Color']; f0,f1=hexc('#f7912e'),hexc('#ea2f22'); b.default_value=[L(p,q_,r*.75) for p,q_ in zip(f0,f1)]
    sw=(9<t<14.1) or (29.9<t<31.42) or 24.0<t<26
    for i,o in enumerate(c.sw): f=(t*.8+i/3)%1; o.location=((-.72,.75,.5)[i],-.62,1.25-f*.7); o.hide_render=not sw; k=S(PI*f); o.scale=(.06*k,.05*k,.09*k)
    for i,o in enumerate(c.tr): f=((t-36.2)*.55+i*.35)%1; o.hide_render=not(36.2<t<38); o.location=((-.42,.42)[i],-1.02,.62-f*.42); o.scale=(.075,.05,.075+.05*f)
    chand=hr.copy()
    # ================= MOUSE
    tk=talk('f',t); mx,my,mz=1.62,-.55,0; rz=-.42; msq=1+.02*S(t*4); hx=hz=0; lx,ly=-.5,.5; lid=.12; sm=.9; ba=0; bl=0; hl=V((-.36,-.12,.30)); hr=V((.36,-.12,.30)); vis=True; pup=1; mry=0
    if t<8.75:
        mx,my=1.7,.1; vis=t>5.5; mz=K(t,(5.55,-1.1),(5.85,.62,'b'),(6.1,.52)); msq=K(t,(5.55,1.35),(5.8,1.12),(5.95,.88),(6.15,1)); rz=-.30; lid=K(t,(6,.05),(7.0,.05),(7.3,.42)); hl=V((-.42,-.24,.62)); k=ss(t,7.0,7.3); hr=V((.42,-.24,.62)).lerp(V((.46,-.25,.86+.06*S(t*11))),k); ba=-.45; bl=K(t,(7,0),(7.3,.1)); hz=.12*S(t*3); lx=-.35; ly=.15
    elif t<14.1: vis=t>12 and False
    elif t<16.55: hx=-.12; k=ss(t,14.4,14.7); hl=V((-.36,-.12,.30)).lerp(V((-.52,-.22,.74+.07*S(t*10))),k); hr=V((.30,-.24,.40)); lid=.4; ba=-.35; mz=.05*abs(S(t*7))*(tk>.05); lx=-.6; ly=.6
    elif t<18.45: mx=2.0; hx=-.2; mz=.35*S(PI*cl((t-16.95)/.3)); lid=.05; hl=V((-.40,-.2,.62)); hr=V((.40,-.2,.62)); ly=.8
    elif t<21.25: mx=2.05; vis=t>19; hx=-.2; lid=.45; ly=.8; hl=V((-.12,-.26,.42)); hr=V((.12,-.26,.42)); rz=-.6
    elif t<23.7: vis=False
    elif t<26.75: mx=1.95; my=-.7; hx=-.28; ly=.9; lx=-.5; lid=.03; bl=.12; ba=.3; sm=-.5; pup=.75; hl=V((-.38,-.15,.5)); hr=V((.38,-.15,.5)); mry=-.04
    elif t<29.3:
        rz=K(t,(26.8,-.5),(27.4,-.15)); k=ss(t,27.6,27.9); hx=-.10; lx=K(t,(26.8,-.7),(27.6,-.2),(28,0)); ly=K(t,(26.8,.6),(27.6,.05)); hl=V((-.12,-.33,.48)).lerp(V((-.40,-.3,.72)),k); hr=V((.12,-.33,.48)).lerp(V((.17,-.42,.62+.03*S(t*12))),k); ba=-.2; bl=.08; lid=K(t,(27.5,.05),(27.9,.42)); hz=.13*S(t*3.4)
    elif t<31.42: vis=False
    elif t<33.45: mx=1.95; hx=K(t,(31.45,0),(31.8,-.35)); lx=-.2; ly=.9; lid=0; pup=.7; hl=V((-.38,-.2,.95)); hr=V((.38,-.2,.95)); mz=.25*S(PI*cl((t-33.05)/.35)); sm=1
    elif t<35.95:
        mx,my=1.72,-.6; rz=-.12; k=ss(t,34.55,34.75); hl=V((-.33,-.38,.47)); hr=V((.33,-.38,.47)).lerp(V((.55,-.34,.72)),k); lx=K(t,(33.5,0),(34.5,0),(34.8,.6),(35.4,-.7)); ly=K(t,(33.5,-.6),(34.5,-.6),(34.8,.1)); lid=K(t,(35.0,.1),(35.3,.5)); ba=-.35; sm=1.2; hz=.08*S(t*3)
    elif t<38: vis=False
    elif t<40.0: mx=1.35; my=-.75; rz=-.62; hl=V((-.30,-.52,.74)); hr=V((.25,.30,.5)); hx=-.16; ly=.7; lx=-.4; lid=.42; ba=-.4; sm=1.25
    elif t<41.05: vis=False
    elif t<43.2:
        mx=1.75; my=-.6; b1=cl((t-41.98)/.5); mz=1.1*S(PI*b1); msq=1+.25*S(2*PI*b1); hx=K(t,(41.98,0),(42.3,-.35),(43,-.35)); lid=0; ly=K(t,(41.1,.6),(42.3,1)); lx=-.6; k=ss(t,41.98,42.1); hl=V((-.33,-.38,.47)).lerp(V((-.45,-.15,.98)),k); hr=V((.33,-.38,.47)).lerp(V((.45,-.15,.98)),k); pup=.7; bl=.15; sm=-.6
    else: # perched on the cat's head
        mx,my,mz=-1.0,-.02,3.55; rz=0; hl=V((.10,-.34,.44)); hr=V((-.10,-.34,.46)); lid=.5; ba=-.55; sm=-.7; lx=0; ly=-.55; hx=.12; hz=.04*S(t*14)*(t<44.2)
    hx+=-.12*tk; bl+=.05*tk; msq*=1+.03*tk; hz+=.07*S(t*7)*min(1,tk*2)
    m.r.location=(mx,my,mz); m.r.rotation_euler=(0,mry,rz); m.r.scale=(1.12,1.12,1.12); z=1/math.sqrt(msq); m.b.scale=(z,z,msq); m.h.rotation_euler=(hx,hz,0)
    for o in [m.r]+list(m.r.children_recursive): o.hide_render=not vis
    for i,e in enumerate(m.eye): seteye(e,lx,ly,max(lid,blink(t,.55)),0,pup)
    for i,b in enumerate(m.br): s=(-1,1)[i]; zz=.61+bl*.4; d=ba*.09; setp(b,[(s*.07,-.37,zz+d),(s*.165,-.375,zz+.035),(s*.27,-.33,zz-d*.6)])
    if vis: setmouth(m.mo,min(1.3,tk*1.35),1.2,sm)
    for i,e in enumerate(m.ear): s=(-1,1)[i]; e.rotation_euler=(.1*S(t*5+i),s*(.06+.10*S(t*3.3+i)+.12*tk),0)
    for i,(a,h) in enumerate(((hl,m.hand[0]),(hr,m.hand[1]))): s=(-1,1)[i]; limb(m.arm[i],(s*.2*z,-.03,.52*msq),a,(s*.07,0,-.05)); h.location=a
    setp(m.sct,[(.12,.18,.62),(.28,.36,.55+.05*S(t*6)),(.45,.45,.46+.10*S(t*6-1))]); q=S(t*3); setp(m.tail,[(0,.2,.12),(.25,.5,.08),(.5+.06*q,.5,.3),(.55+.14*q,.45,.62)])
    # ================= PROPS
    glass.location=(1.7,.1,0) if t<8.75 else (3.0,1.0,0); hid=(1.4<0)
    for o in glass.children: o.hide_render=False
    plate.location=(.2,-1.35,0) if t<5.5 else ((.3,-.9,0) if t<8.75 else ((.85,-1.6,0) if t<16.55 or t>=33.45 else (1.25,-1.55,0)))
    k0=plate.location+V((0,0,.25)); kr=(0,0,0); vk=True; vc=False
    if t<8.75: kr=(0,0,t*.0)
    elif t<14.1: k=ss(t,10.6,11.0); vk=True; k0=(V((-.35,-1.5,.25)).lerp(V((cx,cy,0))+Euler((0,ry,0)).to_matrix()@(chand+V((-.0,-.12,.60))),k)); kr=(1.35*k,0,.5*S(t*4)*k)
    elif 31.42<=t<33.45:
        a=cl((t-32.35)/.95); k0=V((1.25,-1.55,.25)).lerp(V((1.95,-.75,1.15)),a)+V((0,0,3.6*4*a*(1-a)*.8)); kr=(a*13,a*4,0)
        vk=True
    elif t<35.95 and t>=33.45: k0=V((mx-.0,my-.62,.62)); kr=(1.25,0,.1*S(t*5)); vc=t>34.6; k=ss(t,34.55,34.75)
    elif 38<=t<40: k0=V((mx+.42,my+.50,.62)); kr=(1.2,0,-.6); vc=True
    elif 35.95<=t<38: vk=False
    elif 40<=t<41.05: vk=False; vc=True
    elif 41.05<=t<43.2:
        k0=V((mx-.05,my-.62,.62+mz)); kr=(1.25,0,0)
        if t>41.98: a=cl((t-41.98)/.98); k0=V((1.7,-1.2,.62)).lerp(V((-1.0,-1.02,2.42)),a)+V((0,0,2.6*4*a*(1-a)*.75)); kr=(1.25+a*11,0,a*5)
        vk=t<42.97
    elif t>=43.2: vk=False
    KL.location=k0; KL.rotation_euler=kr
    for o in KL.children: o.hide_render=not vk
    if vc:
        CR.location=c.r.matrix_basis@(chand+V((0,-.12,.34))) if 40<=t<41.05 else m.r.matrix_basis@((hr if t<36 else hl)+V((0,-.06,.12)))
    CR.scale=(1.7,)*3 if 40<=t<41.05 else (1.15,)*3
    for o in CR.children: o.hide_render=not vc
    vs=16.55<=t<33.45; sz=K(t,(16.6,9),(16.95,0,'l')); q=t-16.95; scl.location=(0,.35,sz+(.35*abs(S(q*11))*math.exp(-q*7) if q>0 else 0)); wob=.05*math.exp(-(t-18.3)*3)*S((t-18.3)*30) if t>18.3 else 0
    if 21.35<t<23.6: wob+=.035*S(t*38)*talk('s',t)
    scl.rotation_euler=(0,wob,0)
    for o in scl.children_recursive: o.hide_render=not vs
    splat.location=(0,0,.66-(.06 if 18.3<t<33.4 else 0))
    a=1.25; 
    if t>18.3: a=L(1.25,-1.45,back(cl((t-18.3)/1.0),2.5))+.07*S(t*40)*(t>19)
    if t>21.25: a=-1.45+.05*S(t*45)
    need.rotation_euler=(0,-a,0); ey=21.3<=t<33.4
    for e in sey:
        for o in e.children: o.hide_render=not(ey and vs)
        e.scale=(1,1,max(.05,K(t,(21.3,.05),(21.5,1.1,'b'))*(1-blink(t,.8))))
    for q_ in sep: q_.location=(.02*S(t*3),-.05,.05)
    smo.hide_render=not(ey and vs); smo.scale=(.17+.03*S(t*23),.05,.03+.13*talk('s',t))
    if ey: need.rotation_euler=(0,-1.45-.05*S(t*45),0)
    for i,o in enumerate(dust):
        o.location=(0,0,-5)
        for a0,x0,rr in((16.95,0,1.5),(41.95,-1,1.3)):
            f=(t-a0)/.75
            if 0<f<1: an=i/16*2*PI; r=rr+1.2*(1-(1-f)**3); o.location=(x0+C(an)*r,.3+S(an)*r*.8,.12+.35*f); k=.26*S(PI*f**.5)*(1-f*.4); o.scale=(k,)*3
    for i,o in enumerate(crumbs):
        o.location=(0,0,-5)
        for a0,P0 in((34.57,V((1.85,-1.25,.65))),(43.0,V((-1,-1.1,2.35))),(43.5,V((-1,-1.1,2.35))),(43.9,V((-1,-1.1,2.35)))):
            f=t-a0
            if 0<f<.6: an=i*2.4; o.location=P0+V((C(an)*1.1*f,-.4*f,S(an)*.9*f+.6*f-3.2*f*f))
    for i,o in enumerate(hearts):
        f=(t-36.7-i*.2)/1.1; o.location=(0,0,-5)
        if 0<f<1 and t<38: o.location=(-1.0+(-1.15,1.1,-.8,.85,1.3)[i]*(1+.15*S(f*8)),-.6,2.4+f*1.7); k=.15*S(PI*f); o.scale=(k,)*3; o.rotation_euler=(0,.3*S(f*9),0)
sc.render.engine='BLENDER_EEVEE'; ev=sc.eevee; ev.taa_render_samples=int(os.environ.get('SPP','8')); ev.use_soft_shadows=True; ev.use_gtao=True; ev.gtao_distance=.6; ev.use_bloom=True; ev.bloom_intensity=.035; ev.bloom_threshold=1.0; ev.light_threshold=.02
for l_ in bpy.data.lights: l_.use_contact_shadow=l_.name=='key'; l_.use_shadow=l_.name in('key','rim')
r=sc.render; r.resolution_x=int(os.environ.get('RX','720')); r.resolution_y=r.resolution_x*16//9; r.image_settings.file_format='JPEG'; r.image_settings.quality=96; r.use_persistent_data=True; sc.view_settings.view_transform='Filmic'; sc.view_settings.look='Medium High Contrast'; sc.view_settings.exposure=.25
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; os.makedirs(out,exist_ok=True)
fr=[round(float(x)*24) for x in a[2].split(',')] if a[1]=='t' else range(int(a[1]),int(a[2]),int(a[3]) if len(a)>3 else 1)
for f in fr:
    fp=f'{out}/{f:05d}.jpg'
    if a[1]!='t' and os.path.exists(fp): continue
    z=time.time(); pose(f/24); bpy.context.view_layer.update(); r.filepath=fp; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-z,2),flush=True)
