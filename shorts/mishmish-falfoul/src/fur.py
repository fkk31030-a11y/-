# ================= character upgrade: real strand fur, painted coats, new eyes, tailored vest
FURQ=float(os.environ.get('FURQ','1'))
def relink(m,fn):
    N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']
    for l in list(b.inputs['Normal'].links): K.remove(l)
    return fn(N,K,b)
def coat(name,cols,rough=.62):   # colour painted per vertex, lighter tips, strand-to-strand variation, blush factor
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']
    uv=N.new('ShaderNodeUVMap'); uv.uv_map='Coat'; se=N.new('ShaderNodeSeparateXYZ'); K.new(uv.outputs[0],se.inputs[0]); q1=N.new('ShaderNodeMixRGB'); q1.inputs[1].default_value=hexc(cols[0]); q1.inputs[2].default_value=hexc(cols[1]); K.new(se.outputs[0],q1.inputs[0]); at=N.new('ShaderNodeMixRGB'); at.inputs[2].default_value=hexc(cols[2]); K.new(q1.outputs[0],at.inputs[1]); K.new(se.outputs[1],at.inputs[0]); hi=N.new('ShaderNodeHairInfo'); hs=N.new('ShaderNodeHueSaturation')
    rn=N.new('ShaderNodeMapRange'); rn.inputs['To Min'].default_value=.80; rn.inputs['To Max'].default_value=1.16; K.new(hi.outputs['Random'],rn.inputs['Value'])
    tp=N.new('ShaderNodeMapRange'); tp.inputs['To Min'].default_value=.84; tp.inputs['To Max'].default_value=1.42; K.new(hi.outputs['Intercept'],tp.inputs['Value'])
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; K.new(rn.outputs[0],mu.inputs[0]); K.new(tp.outputs[0],mu.inputs[1]); sk=N.new('ShaderNodeMix'); K.new(hi.outputs['Is Strand'],sk.inputs[0]); sk.inputs[2].default_value=.92; K.new(mu.outputs[0],sk.inputs[3]); K.new(sk.outputs[0],hs.inputs['Value'])
    rd=N.new('ShaderNodeMixRGB'); rd.inputs[0].default_value=0; rd.inputs[2].default_value=hexc('#ea2f22'); K.new(at.outputs[0],rd.inputs[1]); K.new(rd.outputs[0],hs.inputs['Color']); K.new(hs.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25; m['x']=1; return m,rd
CATM,CATRED=coat('coatcat',('#fa9530','#c9520f','#ffe6b4')); MOUM,MOURED=coat('coatmou',('#8499d6','#5f74b4','#eef2ff'))
LIDC=mat('lidc','#f08a2a',.6); LIDM=mat('lidm','#7188c4',.6)
ORG=BLU=(0.,0.); ORD=BLD=(1.,0.); CRM=BLL=(0.,1.)   # coat coordinates: (dark marking, pale)
mixc=lambda a,b,u:tuple(L(x,y,cl(u)) for x,y in zip(a,b))
def paint(o,fn):
    me=o.data; a=me.uv_layers.new(name='Coat'); val=[fn(v.co) for v in me.vertices]
    for l in me.loops: a.data[l.index].uv=val[l.vertex_index]
def fur(o,mt,fn,ln,n,dens=None,comb=(0,.25,-.55),child=14,rad=.011,clump=.25,rough=.03,seed=1):
    """ln = strand length in scene units; comb is in object space"""
    sm=sum(abs(x) for x in o.scale)/3; o.data.materials.clear(); o.data.materials.append(mt); paint(o,fn)
    md=o.modifiers.new('fur','PARTICLE_SYSTEM'); ps=md.particle_system; st=ps.settings; ps.seed=seed
    st.type='HAIR'; st.count=int(n*FURQ); st.hair_step=3; st.hair_length=ln/sm; st.use_advanced_hair=True; st.emit_from='FACE'; st.use_modifier_stack=False; st.distribution='RAND'
    st.normal_factor=.01; st.object_align_factor=tuple(.01*x for x in comb); st.factor_random=.003
    st.child_type='INTERPOLATED'; st.rendered_child_count=child; st.child_percent=child; st.child_length=1; st.child_length_threshold=0; st.clump_factor=clump; st.roughness_2=rough/sm; st.roughness_2_size=.6; st.roughness_endpoint=.02/sm; st.child_parting_factor=0
    st.render_step=2; st.display_step=2; st.root_radius=rad*float(os.environ.get('FURW','1')); st.tip_radius=rad*.22*float(os.environ.get('FURW','1')); st.radius_scale=1; st.shape=-.2; st.material=1
    if dens:
        g=o.vertex_groups.new(name='d'); [g.add([v.index],cl(dens(v.co)),'REPLACE') for v in o.data.vertices]; ps.vertex_group_density='d'
    return ps
def resph(o,seg):  # finer base so the painted markings stay crisp
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1); me=bpy.data.meshes.new('fs'); bm.to_mesh(me); [setattr(f,'use_smooth',True) for f in me.polygons]; o.data=me
nz=lambda p,s:noise.noise((p[0]*s,p[1]*s,p[2]*s))
# ---- cat coat
def cbody(p):
    x,y,z=p; e=(x/.66)**2+((z+.06)/.80)**2+.22*nz(p,5); k=mixc(ORG,ORD,.95*ss(S(z*13+2.2*abs(x)+.8*nz(p,3)),.35,.75)*ss(abs(x)+max(0,y)*.9,.50,.85)) ; k=mixc(k,ORD,.25*ss(y,.1,1)); return mixc(CRM,k,ss(e,.80,1.02)) if y<.1 else k
def chead(p):
    x,y,z=p; k=ORG
    st=max(ss(math.exp(-((abs(x)-c0)/.055)**2),.35,.8)*ss(z,zz,zz+.16) for c0,zz in((0,.62),(.17,.60),(.33,.66))); sd=ss(S(z*15+.5),.45,.85)*ss(abs(x),.80,.92)*(y<.35)*(z<.45); return mixc(mixc(k,ORD,max(st,sd)),CRM,.85*ss(-z,.40,.75)*(y<0))
def vestcov(p):
    z=p.z
    if not -.44<z<.80: return 1
    w=.20+.52*max(0,.12-z)**.9+.62*max(0,z-.14)**1.1; return 1 if (p.y<0 and abs(p.x)<w+.02) else 0
eyeclear=lambda p:0 if min((V((p.x*1.12,p.y*.95,.62+p.z*.90))-V((s*.37,-.70,.86))).length for s in(-1,1))<.34 else 1
resph(c.body,96); fur(c.body,CATM,cbody,.12,2600,vestcov,comb=(0,.1,-.9)); c.belly.hide_render=True; BELLYOFF=True
resph(c.head,112); fur(c.head,CATM,chead,.095,3000,eyeclear,comb=(0,.55,-.25),seed=2)
cmth=lambda o:(lambda p:0 if (V((o.location.x+p.x*o.scale.x,o.location.y+p.y*o.scale.y,o.location.z+p.z*o.scale.z))-V((0,-1.0,.20))).length<.25 else 1)
for o in c.ck: fur(o,CATM,lambda p:CRM,.06,420,cmth(o),comb=(0,.35,-.5),child=14,rad=.009)
fur(c.chin,CATM,lambda p:CRM,.06,200,cmth(c.chin),comb=(0,.1,-.7),rad=.009)
chks=[o for o in c.h.children if o.name.startswith('chk')]
for i,o in enumerate(chks): s=1 if o.location.x>0 else -1; o.scale=(.44,.40,.38); fur(o,CATM,lambda p:mixc(ORG,ORD,ss(S(p.z*9+1),.5,.9)*.8),.17,420,comb=(s*.9,.45,-.55),rad=.013,clump=.55)
for o in c.bul: o.scale=(.68,.64,.61); fur(o,CATM,lambda p:mixc(ORG,ORD,.7*ss(S(p.z*9+1),.6,.95)*ss(abs(p.x),.5,.8)),.09,1500,comb=(0,.35,-.5),seed=3)
for o in c.ft: fur(o,CATM,lambda p:CRM,.055,420,comb=(0,-.2,-.3),rad=.009)
for o in c.hand: fur(o,CATM,lambda p:CRM,.05,320,rad=.009)
for o in c.th: o.data=o.data.copy(); fur(o,CATM,lambda p:CRM,.035/.25,90,rad=.03,child=12); o.particle_systems[0].settings.radius_scale=.28
for o in c.h.children:
    if o.name.startswith('tuft'): o.hide_render=True
for o in list(c.h.children):
    if o.name=='st' or o.name.startswith('st.'): bpy.data.objects.remove(o)   # old solid stripes, now painted in the coat
TUFT=sph('ctop',FUR,c.h,(0,-.16,1.44),(.20,.16,.10)); fur(TUFT,CATM,lambda p:mixc(ORG,ORD,.35),.36,55,lambda p:p.z>0,comb=(0,-.15,.9),clump=.85,rad=.016)
RUFF=sph('ruff',CREAM,c.b,(0,-.72,1.72),(.50,.30,.24)); fur(RUFF,CATM,lambda p:CRM,.22,260,comb=(0,-.15,-1.1),clump=.75,rad=.014)
def furear(e,mt,a,n,ln,rad=.010):
    o=[x for x in e.children if x.name.startswith('eo')][0]; o.data=o.data.copy(); fur(o,mt,lambda p:mixc(a[0],a[1],ss(p.z,1.0,1.7)),ln,n,lambda p:1 if p.y>-.02 or abs(p.x)+abs(p.z-.7)>.75 else 0,comb=(0,.2,.9),rad=rad)
for e in c.ear: furear(e,CATM,(ORG,ORD),420,.07)
EARIN=mat('earin','#ffb9a6',.7); 
for e in c.ear: [x.data.materials.clear() or x.data.materials.append(EARIN) for x in e.children if x.name.startswith('ei')]
# limbs and tail: overlapping furry beads on the same curve the rig already drives
def beads(n,mt,p,cnt,r,fn,ln,cn,rad=.010): 
    out=[]
    for i in range(cnt): o=sph(n,FUR,p,(0,0,0),(r,)*3,seg=24); fur(o,mt,lambda q,i=i:fn(i/(cnt-1)),ln,cn,rad=rad,seed=i+5,comb=(0,.1,-.6)); out.append(o)
    return out
bandc=lambda u,k:mixc(ORG,ORD,ss(S(u*k),.35,.8))
c.armb=[beads('ab',CATM,c.r,8,.215,lambda u:bandc(u,19),.07,130) for _ in(0,1)]
c.tailb=beads('tb',CATM,c.r,12,.19,lambda u:CRM if u>.90 else bandc(u,26),.13,130)
def qb(a,b,d,u): # the auto-handle curve through 3 points, closely
    f=lambda q0,q1,q2,q3,t:.5*((2*q1)+(q2-q0)*t+(2*q0-5*q1+4*q2-q3)*t*t+(3*q1-q0-3*q2+q3)*t**3)
    P=[a-(b-a),a,b,d,d+(d-b)]; i=0 if u<.5 else 1; return f(P[i],P[i+1],P[i+2],P[i+3],(u-.5*i)*2)
def spl(T,u):
    f=lambda q0,q1,q2,q3,t:.5*((2*q1)+(q2-q0)*t+(2*q0-5*q1+4*q2-q3)*t*t+(3*q1-q0-3*q2+q3)*t**3); P=[2*T[0]-T[1]]+list(T)+[2*T[-1]-T[-2]]; n=len(T)-1; i=min(n-1,int(u*n)); return f(P[i],P[i+1],P[i+2],P[i+3],u*n-i)
def setbeads(B,T,r0,r1):
    n=len(B)
    for i,o in enumerate(B): u=i/(n-1); o.location=spl([V(p) for p in T],u); r=L(r0,r1,u); o.scale=(r,r,r)
# ---- mouse coat
mcol=lambda p:mixc(BLU,BLD,.55*ss(p.y,.1,.9)+.25*ss(p.z,.5,1))
def mbod(p): e=(p.x/.62)**2+((p.z+.05)/.74)**2+.2*nz(p,5); return mixc(BLL,mcol(p),ss(e,.8,1.05)) if p.y<.1 else mcol(p)
mb=[o for o in m.b.children if o.name.startswith('mbo')][0]; mbe=[o for o in m.b.children if o.name.startswith('mbe')][0]; mbe.scale=(.01,)*3
mhd=[o for o in m.h.children if o.name.startswith('mhd')][0]; msn=[o for o in m.h.children if o.name.startswith('msn')][0]
resph(mb,80); fur(mb,MOUM,mbod,.045,1300,comb=(0,.1,-.8),rad=.0055)
meye=lambda p:0 if min((V((p.x*.42,p.y*.36,.30+p.z*.36))-V((s*.165,-.275,.40))).length for s in(-1,1))<.155 else 1
resph(mhd,80); fur(mhd,MOUM,lambda p:mixc(mcol(p),BLL,ss(-p.z,.35,.7)*(p.y<0)),.042,1700,meye,comb=(0,.5,-.3),rad=.0055)
fur(msn,MOUM,lambda p:BLL,.026,420,lambda p:0 if (V((p.x*.20,-.32+p.y*.19,.17+p.z*.14))-V((0,-.485,.09))).length<.125 else 1,comb=(0,.4,-.4),rad=.0045)
for o in m.bul: o.scale=(.27,.25,.26); fur(o,MOUM,lambda p:mixc(BLU,BLL,.25*ss(-p.y,.5,1)),.036,800,comb=(0,.4,-.4),rad=.0055)
mtop=sph('mtop',MF,m.h,(0,-.02,.64),(.08,.07,.03)); fur(mtop,MOUM,lambda p:BLD,.15,40,lambda p:p.z>0,comb=(0,.1,.9),clump=.85,rad=.007)
for e in m.ear:
    o=[x for x in e.children if x.name.startswith('me1')][0]; fur(o,MOUM,mcol,.022,600,lambda p:1 if p.y>-.15 or math.hypot(p.x,p.z)>.80 else 0,comb=(0,.2,.3),rad=.0045)
m.armb=[beads('mab',MOUM,m.r,7,.055,lambda u:BLU,.022,70,rad=.0035) for _ in(0,1)]
for f in m.hand: [sph('fin',PINK,f,(x,-.62,.5-abs(x)*.5),(.42,.42,.55),seg=16) for x in(-.62,0,.62)]
for f in m.ft: [sph('toe',PINK,f,(x,-.80,.1),(.36,.28,.8),seg=16) for x in(-.55,0,.55)]
mw=[tube('mw',FRAME,m.h,[(s*.16,-.44,.17+.02*i),(s*.34,-.47,.19+.05*i),(s*.50,-.42,.17+.08*i)],.0045) for s in(-1,1) for i in(-1,0,1)]
# ---- eyes: one glossy ball with a painted iris that really rotates
def eyemat(n,i0,i1,ring):
    M=bpy.data.materials.new(n); M.use_nodes=True; N=M.node_tree.nodes; K=M.node_tree.links; b=N['Principled BSDF']; co=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(co.outputs['Object'],sx.inputs[0])
    def mth(op,a,bv=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for j,v in enumerate((a,bv)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[j].default_value=v
            else: K.new(v,q.inputs[j])
        return q.outputs[0]
    an=mth('ARCCOSINE',mth('MULTIPLY',sx.outputs['Y'],-.9999)); 
    def step(v,a,bb): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; K.new(v,q.inputs['Value']); q.inputs['From Min'].default_value=a; q.inputs['From Max'].default_value=bb; return q.outputs[0]
    def mx(f,a,bb):
        q=N.new('ShaderNodeMixRGB'); K.new(f,q.inputs[0])
        for j,v in((1,a),(2,bb)):
            if isinstance(v,tuple): q.inputs[j].default_value=v
            else: K.new(v,q.inputs[j])
        return q.outputs[0]
    th=mth('ARCTAN2',sx.outputs['X'],sx.outputs['Z']); w=N.new('ShaderNodeTexNoise'); cx=N.new('ShaderNodeCombineXYZ'); K.new(mth('MULTIPLY',th,5.0),cx.inputs[0]); K.new(an,cx.inputs[1]); K.new(cx.outputs[0],w.inputs['Vector']); w.inputs['Scale'].default_value=2.2
    iris=mx(step(sx.outputs['Z'],.45,-.50),hexc(i0),hexc(i1)); iris=mx(mth('MULTIPLY',step(w.outputs['Fac'],.45,.75),.45),iris,hexc(i1)); iris=mx(step(an,.60,.74),iris,hexc(ring))
    pu=N.new('ShaderNodeValue'); pu.outputs[0].default_value=.40; d=mth('SUBTRACT',an,pu.outputs[0]); cin=mx(step(d,-.02,.03),hexc('#07060c'),iris); sc=mx(step(an,.9,1.5),hexc('#ffffff'),hexc('#e9dfe6')); fin=mx(step(an,.74,.79),cin,sc)
    K.new(fin,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.06; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; K.new(mx(step(an,.74,.79),fin,(0,0,0,1)),b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.22; return M,pu
EYC,PUC=eyemat('eyec','#1d8a46','#a6ee5c','#0c3d22'); EYM,PUM=eyemat('eyem','#6b3413','#f0a040','#2c1206')
def neweye(q,M,lidm,rim):
    r=q['r']; [setattr(o,'hide_render',True) for o in q['e'].children_recursive if o not in(q['up'],q['lo'])]
    old=[o for o in q['e'].children_recursive if o not in(q['up'],q['lo'])]; 
    for o in old: bpy.data.objects.remove(o)
    sq=E('esq',q['e']); sq.scale=(r,r*.74,r*1.16); q['ball']=sph('eball',M,sq,(0,0,0),(1,1,1),seg=64)
    for dx,dz,s_ in((.30,.42,.175),(-.26,-.34,.085)): sph('hl',SHINE,q['e'],(dx*r,-.765*r*math.sqrt(1-dx*dx-dz*dz),dz*r*1.16),(s_*r,s_*r*.35,s_*r*1.1),seg=20)
    for o in(q['up'],q['lo']): o.data.materials.clear(); o.data.materials.append(lidm)
for q in c.eye: neweye(q,EYC,LIDC,ORD)
for q in m.eye: neweye(q,EYM,LIDM,BLD)
def seteye(q,lx,ly,lid,low=0,pup=1):
    q['ball'].rotation_euler=(-ly*.42,0,lx*.55); q['up'].rotation_euler=(L(-1.62,.12,lid),0,0); q['lo'].rotation_euler=(PI+L(1.62,-.05,low),0,0); (PUC if q in c.eye else PUM).outputs[0].default_value=cl(.40*pup,.16,.60)
# ---- furry eyebrows for the cat, on the objects the rig already moves
BRW=(1.,0.)
BRM,_=coat('coatbrow',('#7a3410','#5a2409','#a8561f'))
for i,b in enumerate(c.br):
    b.data.materials.clear(); b.data.bevel_depth=0
    o=sph('fbr',FUR,b,(0,-.01,.03),(.19,.042,.042),seg=28); fur(o,BRM,lambda p:ORG,.045,260,comb=((-1,1)[i]*.8,-.1,.25),clump=.5,rad=.009)
# ---- cloth and small parts
def fabric(M,h,scale,stren):
    def f(N,K,b):
        co=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=scale; w.inputs['Distortion'].default_value=1.2; w2=N.new('ShaderNodeTexWave'); w2.bands_direction='Z'; w2.inputs['Scale'].default_value=scale; mm=N.new('ShaderNodeMath'); mm.operation='MAXIMUM'; K.new(co.outputs['Object'],w.inputs['Vector']); K.new(co.outputs['Object'],w2.inputs['Vector']); K.new(w.outputs['Fac'],mm.inputs[0]); K.new(w2.outputs['Fac'],mm.inputs[1]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=stren; bu.inputs['Distance'].default_value=.02; K.new(mm.outputs[0],bu.inputs['Height']); K.new(bu.outputs['Normal'],b.inputs['Normal']); b.inputs['Base Color'].default_value=hexc(h); b.inputs['Sheen Weight'].default_value=.6
    relink(M,f)
fabric(VEST,'#0c9d9c',22,.35); fabric(RED,'#e0233a',60,.4)
TRIM=mat('trim','#ffd451',.5)
def hem():
    NZ,pts=30,[]
    f=lambda z,a:(math.sqrt(1-z*z)*S(a),-math.sqrt(1-z*z)*C(a),z); a0=lambda z:math.asin(min(.98,(.20+.52*max(0,.12-z)**.9+.62*max(0,z-.14)**1.1)/math.sqrt(1-z*z)))
    for i in range(NZ+1): z=-.42+1.2*i/NZ; pts.append(f(z,a0(z)))
    for i in range(1,40): a=a0(.78); pts.append(f(.78,a+(2*PI-2*a)*i/40))
    for i in range(NZ+1): z=.78-1.2*i/NZ; pts.append(f(z,-a0(z)))
    for i in range(1,50): a=a0(-.42); pts.append(f(-.42,-a-(2*PI-2*a)*i/50))
    cu=bpy.data.curves.new('hem','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.034; cu.bevel_resolution=4; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
    for p,q in zip(s.points,pts): p.co=(q[0]*1.03,q[1]*1.03,q[2],1)
    cu.materials.append(TRIM); link(bpy.data.objects.new('hem',cu),c.vest)
hem()
for M in(CREAM,FUR,MF,MB): relink(M,lambda N,K,b:None)
relink(PINK,lambda N,K,b:b.inputs['Coat Weight'].__setattr__('default_value',.5))
def red(k):
    CATRED.inputs[0].default_value=.75*k; LIDC.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=[L(a,b,.75*k) for a,b in zip(hexc('#f08a2a'),hexc('#e02c20'))]
sc.render.hair_type='STRAND'; sc.render.hair_subdiv=0
