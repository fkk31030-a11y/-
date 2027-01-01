# ---------- episode 2 props
def setvis(root,on):
    for o in root.children_recursive: o.hide_render=not on
KS=[cookie('k%d'%i,.34) for i in range(12)]
c.bul=[sph('cbul',FUR,c.h,(0,0,0),(.1,.1,.1),seg=48) for _ in(0,1)]
m.bul=[sph('mbul',MF,m.h,(0,0,0),(.05,.05,.05),seg=36) for _ in(0,1)]
jar=E('stand'); bmo('jb',mat('jarb','#e94f64',.25,coat=.6),jar,cyl(.52,.48,.95),(0,0,.5),bev=.08); bmo('jl',GOLD,jar,cyl(.55,.55,.16),(0,0,1.02),bev=.05)
wsl=E('whistle',m.h,(0,-.60,.10)); sph('w1',GOLD,wsl,(0,-.05,-.02),(.085,.06,.085),seg=24); bmo('w2',GOLD,wsl,box,(0,.03,.035),scl=(.07,.16,.05),bev=.012)
# treadmill, forward = -y like the cat
tm=E('tread'); BELT=mat('belt','#2b2440',.6); STR=mat('strp','#ffd23f',.4); TMB=mat('tmb','#e94f64',.3,coat=.6)
bmo('tb',BELT,tm,box,(0,.1,.24),scl=(2.5,4.6,.30),bev=.12)
for s in(-1,1): bmo('tr',TMB,tm,box,(s*1.42,.1,.24),scl=(.34,4.9,.44),bev=.12); tube('tp',GOLD,tm,[(s*1.42,-1.9,.4),(s*1.5,-2.0,1.2),(s*1.42,-1.5,1.75)],.07); sph('tk',TMB,tm,(s*1.42,-1.45,1.77),(.13,.13,.13),seg=20)
stripes=[bmo('ts',STR,tm,box,scl=(2.3,.16,.03)) for _ in range(6)]
rod=tube('rod',WOOD,None,[(0,0,0)]*3,.05,[1.3,1,.6]); strg=tube('strg',FRAME,None,[(0,0,0)]*2,.014)
bgl=bpy.data.objects['bg'].data; BGC=tuple(bgl.color); BGE=bgl.energy
# ---------- shots: t0,t1,pos0,pos1,tgt0,tgt1,lens0,lens1,fstop
SH=[(0,2.15,(.1,-7.0,2.6),(.1,-6.5,2.55),(.12,0,2.1),(.12,0,2.1),44,46,1.6),
(2.15,4.2,(-.5,-6.3,2.7),(-.25,-5.5,2.65),(0,0,2.2),(0,0,2.25),44,47,1.4),
(4.2,5.85,(1.0,-5.2,1.75),(1.05,-4.5,1.85),(1.05,-1.2,1.8),(1.05,-1.2,1.9),42,46,1.0),
(5.85,9.4,(1.3,-10.4,2.7),(.7,-10.0,2.4),(.05,0,1.75),(.05,-.4,1.55),42,42,2.4),
(9.4,11.3,(.5,-6.9,1.25),(.15,-6.3,1.1),(0,-2.7,.92),(0,-2.7,.9),42,46,1.6),
(11.3,14.55,(-1.2,-7.9,1.9),(-.5,-6.9,1.85),(.16,-1.2,1.4),(.12,-1.2,1.45),42,44,1.3),
(14.55,19.15,(4.6,-10.6,2.7),(2.9,-11.4,3.0),(.45,-.3,2.35),(.45,-.3,2.45),40,42,2.8),
(19.15,20.7,(1.7,-6.3,4.9),(1.35,-5.3,4.85),(.0,-.2,4.35),(.0,-.2,4.45),42,46,1.3),
(20.7,23.3,(3.3,-9.8,.9),(2.6,-9.4,1.2),(.35,-.3,2.45),(.45,-.3,2.75),38,40,2.8),
(23.3,24.65,(0,-11.4,1.5),(0,-10.6,1.7),(0,0,2.1),(0,0,2.0),40,40,2.8),
(24.65,26.4,(-.5,-5.9,.95),(-.15,-5.1,.9),(0,-1.2,.85),(0,-1.2,.82),42,46,1.3),
(26.4,28.65,(-.9,-7.0,3.7),(-.5,-6.2,3.5),(0,.3,3.05),(0,.3,3.1),42,46,1.4),
(28.65,30.6,(.8,-5.9,.9),(.5,-5.4,.85),(.12,-1.2,.72),(.12,-1.2,.75),42,44,1.4),
(30.6,34.35,(1.6,-10.8,2.1),(1.2,-10.2,1.9),(.45,0,1.75),(.5,0,1.65),42,42,2.6),
(34.35,37.25,(.9,-6.6,1.9),(.4,-5.8,1.75),(.05,-.3,1.35),(.02,-.3,1.35),42,45,1.5),
(37.25,39.95,(-.4,-5.6,.9),(.1,-4.6,.8),(0,-1.2,.85),(0,-1.2,.78),42,46,1.4),
(39.95,41.65,(.5,-8.6,2.3),(.3,-9.2,2.5),(0,-.3,1.45),(0,-.3,1.4),42,42,2.4),
(41.65,43.05,(-.3,-8.6,2.6),(0,-5.0,2.75),(0,0,2.35),(0,0,2.45),42,46,1.3),
(43.05,47.1,(.1,-4.55,1.55),(.1,-4.1,1.5),(.20,-.9,1.14),(.20,-.9,1.16),41,44,1.9)]
def limb(o,a,b,bend): a,b=V(a),V(b); setp(o,[a,(a+b)/2+V(bend),b])
def blink(t,k): x=(t*.37+k)%1*2.7; return max(0,1-abs(x-.09)/.09) if x<.18 else 0
class St(dict):
    __getattr__=dict.__getitem__; __setattr__=dict.__setitem__
def cat0(t): return St(vis=True,x=0,y=0,z=0,sq=1+.018*S(t*2.6),rx=0,ry=0,rz=0,hx=0,hy=0,hz=0,lx=0,ly=0,lid=.10,low=0,sm=.8,w=1.25,bl=0,ba=0,red=0,pup=1,puff=1,ear=0,hl=V((-1.28,-.35,.85)),hr=V((1.28,-.35,.85)),ck=0,run=None,tk=talk('m',t),sweat=0,tear=0,btn=True)
def mou0(t): return St(vis=True,x=1.62,y=-.55,z=0,rz=-.42,ry=0,sq=1+.02*S(t*4),hx=0,hz=0,lx=-.5,ly=.5,lid=.12,sm=.9,ba=0,bl=0,hl=V((-.36,-.12,.30)),hr=V((.36,-.12,.30)),pup=1,ck=0,tk=talk('f',t),wh=False,mat=None)
MOUTHC=V((0,-1.05,2.27))
def applycat(q,t):
    tk=q.tk; q.hx+=-.10*tk; q.bl+=.07*tk; sq=q.sq*(1+.018*tk); q.hz+=.05*S(t*5.3)*min(1,tk*2); puff=q.puff
    c.r.location=(q.x,q.y,q.z); c.r.rotation_euler=(q.rx,q.ry,q.rz); z=1/math.sqrt(sq); c.b.scale=(z,z,sq)
    c.body.scale=(1.18*puff,1.02*puff,1.12); c.belly.scale=(.86*puff,.86*puff,.88); c.vest.scale=(1.24*puff,1.10*puff,1.17)
    c.strap.location=(0,-1.10*puff-.03,1.12)
    for o in [c.r]+list(c.r.children_recursive): o.hide_render=not q.vis
    c.strap.hide_render=not(q.vis and q.btn)
    if q.btn: c.btn.parent=c.r; c.btn.location=(0,-(1.10*puff*z+.09),1.12*sq); c.btn.rotation_euler=(0,0,0)
    c.h.rotation_euler=(q.hx,q.hy+q.hz,q.rz*.12); c.h.location=(0,-.05,2.0)
    lid=max(q.lid,blink(t,.1) if q.pup>.7 else 0)
    for e in c.eye: seteye(e,q.lx,q.ly,lid,q.low,q.pup)
    for i,b in enumerate(c.br): s=(-1,1)[i]; zb=min(1.41,1.28+q.bl*.42); b.location=(s*.37,-.95*math.sqrt(max(.05,1-.109-((zb-.62)/.9)**2))-.10,zb); b.rotation_euler=(-.2,s*q.ba*.9,s*.32)
    if q.vis: setmouth(c.mo,min(1.25,tk*1.25),q.w*(1-.18*S(t*21)*(tk>.1)),q.sm)
    c.chin.location.z=.14-.12*tk
    for i,o in enumerate(c.bul): s=(-1,1)[i]; k=q.ck; wb=.05*S(t*19+i)*min(1,k); o.location=(s*(.56+.34*k),-.46-.10*k,.30-.07*k); o.scale=(.30+.38*k+wb,.30+.34*k,.30+.31*k-wb); o.hide_render=not(q.vis and k>.02)
    for i,o in enumerate(c.ck): s=(-1,1)[i]; o.scale=(.40+.10*q.ck,.30+.05*q.ck,.30+.06*q.ck)
    for i,e in enumerate(c.ear): s=(-1,1)[i]; e.rotation_euler=(.05*S(t*3+i)+.25*q.hx,s*(.42+q.ear*.6+.05*S(t*2.1+i*2)+(.35 if q.sm<-.5 else 0)),0)
    for i,(a,h) in enumerate(((q.hl,c.hand[0]),(q.hr,c.hand[1]))): s=(-1,1)[i]; limb(c.arm[i],V((s*1.0*puff*z,-.12,1.62*sq)),a,(s*.28,-.05,-.18)); h.location=a; h.rotation_euler=(0,s*.3,0)
    for i,f in enumerate(c.ft):
        s=(-1,1)[i]
        if q.run is None: f.location=(s*.55,-.48,.15); f.rotation_euler=(0,0,0)
        else: p=q.run+PI*i; f.location=(s*.52,-.30-.85*C(p),.15+.62*max(0,S(p))); f.rotation_euler=(.7*max(0,S(p)),0,0)
    w1=S(t*2.2); T=[V((.5,.7,.35)),V((1.15,1.0,.55)),V((1.5+.1*w1,1.0,1.25)),V((1.35+.3*w1,.95,1.95))]; setp(c.tail,T); c.tt.location=T[3]
    b=FUR.node_tree.nodes['Principled BSDF'].inputs['Base Color']; b.default_value=[L(p,q_,q.red*.75) for p,q_ in zip(hexc('#f7912e'),hexc('#ea2f22'))]
    for i,o in enumerate(c.sw): f=(t*(1.6 if q.run else .8)+i/3)%1; o.location=((-.72,.75,.5)[i],-.62+.6*f*(q.run is not None),1.25-f*.7); o.hide_render=not(q.vis and q.sweat); k=S(PI*f)*(1.5 if q.run else 1); o.scale=(.06*k,.05*k,.09*k)
    for o in c.tr: o.hide_render=True
def applymou(q,t):
    tk=q.tk; q.hx+=-.12*tk; q.bl+=.05*tk; sq=q.sq*(1+.03*tk); q.hz+=.07*S(t*7)*min(1,tk*2)
    m.r.location=(q.x,q.y,q.z); m.r.rotation_euler=(0,q.ry,q.rz); m.r.scale=(1.12,)*3; z=1/math.sqrt(sq); m.b.scale=(z,z,sq); m.h.rotation_euler=(q.hx,q.hz,0)
    for o in [m.r]+list(m.r.children_recursive): o.hide_render=not q.vis
    for e in m.eye: seteye(e,q.lx,q.ly,max(q.lid,blink(t,.55)),0,q.pup)
    for i,b in enumerate(m.br): s=(-1,1)[i]; zz=.61+q.bl*.4; d=q.ba*.09; setp(b,[(s*.07,-.37,zz+d),(s*.165,-.375,zz+.035),(s*.27,-.33,zz-d*.6)])
    if q.vis: setmouth(m.mo,min(1.3,tk*1.35),1.2*(1-.35*min(1,q.ck)),q.sm)
    for i,o in enumerate(m.bul): s=(-1,1)[i]; k=q.ck; wb=.022*S(t*21+i)*min(1,k); o.location=(s*(.20+.17*k),-.24-.05*k,.16); o.scale=(.10+.17*k+wb,.10+.15*k,.10+.16*k-wb); o.hide_render=not(q.vis and k>.02)
    for o in wsl.children: o.hide_render=not(q.vis and q.wh)
    for i,e in enumerate(m.ear): s=(-1,1)[i]; e.rotation_euler=(.1*S(t*5+i),s*(.06+.10*S(t*3.3+i)+.12*tk),0)
    for i,(a,h) in enumerate(((q.hl,m.hand[0]),(q.hr,m.hand[1]))): s=(-1,1)[i]; limb(m.arm[i],(s*.2*z,-.03,.52*sq),a,(s*.07,0,-.05)); h.location=a
    setp(m.sct,[(.12,.18,.62),(.28,.36,.55+.05*S(t*6)),(.45,.45,.46+.10*S(t*6-1))]); w=S(t*3); setp(m.tail,[(0,.2,.12),(.25,.5,.08),(.5+.06*w,.5,.3),(.55+.14*w,.45,.62)])
SPIT=(6.38,6.72,7.0,7.24,7.45,7.64)
TR=.62 # treadmill heading
def pose(t):
    si=max(i for i,s in enumerate(SH) if t>=s[0]-1e-6); sh=SH[si]; u=cl((t-sh[0])/(sh[1]-sh[0])); u=u*u*(3-2*u)*.6+u*.4
    if si==17: u=cl((t-41.7)/.35)**2*(3-2*cl((t-41.7)/.35))*.9+.1*u
    P=V(sh[2]).lerp(V(sh[3]),u); G=V(sh[4]).lerp(V(sh[5]),u); shk=0
    for a,k in((6.2,.10),(9.05,.24),(23.88,.28),(37.5,.18),(42.0,.12)):
        if t>=a and t<a+1.5: shk+=k*math.exp(-(t-a)*6)
    if 7.8<t<8.62: shk+=.035*(t-7.8)/.8
    if 20.7<t<22.65: shk+=.02
    if 37.6<t<39.9: shk+=.008
    if 41.75<t<42.8: shk+=.03
    n1,n2=noise.noise((t*17,0,0)),noise.noise((0,t*17,3)); P+=V((n1*shk*2,0,n2*shk*2)); P.x+=.03*S(t*1.1); P.z+=.02*S(t*1.5+1)
    co.location=P; co.rotation_euler=(G+V((n2*shk,0,n1*shk))-P).to_track_quat('-Z','Y').to_euler(); cam.lens=L(sh[6],sh[7],u); cam.dof.focus_distance=max(.5,(G-P).length-.5); cam.dof.aperture_fstop=sh[8]
    q=cat0(t); w=mou0(t); sx,sy,sz,ss_=0,-1.2,0,1; sv=False; jv=False; tv=False; rv=False; bait=None; ck=[None]*12; sb=0; needle=1.25; eyes=0; srot=0; sly=0; dz=0; alarm=0
    def held(hr): return None
    if t<4.2:   # cheeks full, caught
        q.ck=1+.05*S(t*9); q.sm=-.45; q.w=.55; q.pup=K(t,(0,.55),(.3,.5),(2,.6)); q.lid=0; q.bl=.28; q.ba=.35; q.sweat=1; q.hl=V((-.75,-1.05,1.35)); q.hr=V((.75,-1.05,1.35)); q.sq*=K(t,(0,1.10),(.16,.94),(.34,1.0))
        q.lx=K(t,(0,0),(.25,0),(.4,.62),(1.9,.62),(2.2,0)); q.ly=K(t,(.25,0),(.4,-.25),(1.9,-.25),(2.2,0))
        jv=True; w.x,w.y,w.z=1.1,-1.25,1.1; w.rz=-.85; w.ba=-.6; w.lid=.18; w.lx=-.8; w.ly=.5; w.sm=-.5
        w.z=K(t,(0,1.0),(.14,1.5),(.28,1.1)); w.hl=V((-.52,-.35,.72+.06*S(t*12))); w.hr=V((.30,-.24,.38)); w.hx=-.12
        if t>=2.15:
            x=t-2.25; q.hy=0; q.rz=.20*S(x*13)*K(t,(2.25,1),(3.7,1),(4.0,.2)); q.lx=-.5*S(x*13); q.sm=.5; q.w=.7; q.tk*=.28; q.lid=K(t,(3.6,0),(3.75,.9),(3.9,0)); w.hl=V((-.36,-.12,.30)); w.hr=V((.36,-.12,.30)); w.lid=.45
    elif t<5.85: # mouse doubts, cracks his knuckles
        q.ck=1; q.sm=-.45; q.w=.55; q.pup=.5; q.lid=0; q.bl=.3; q.ba=.35; q.lx=.62; q.ly=-.2
        jv=True; w.x,w.y,w.z=1.1,-1.25,1.1; w.rz=K(t,(4.2,-.55),(4.5,-.15),(5.3,-.15),(5.5,-.7)); w.lid=K(t,(4.25,.1),(4.5,.52),(5.3,.52),(5.5,.25)); w.ba=K(t,(4.2,0),(4.5,-.5),(5.5,-.8)); w.bl=.12; w.lx=K(t,(4.3,-.6),(4.6,0),(5.3,0),(5.5,-.8)); w.ly=.05; w.sm=1.3; w.hz=.16*ss(t,4.4,4.7)*(1-ss(t,5.3,5.5))
        k=ss(t,5.25,5.45); w.hl=V((-.36,-.12,.30)).lerp(V((-.10,-.42,.50+.03*S(t*40)*k)),k); w.hr=V((.36,-.12,.30)).lerp(V((.10,-.42,.50-.03*S(t*40)*k)),k)
    elif t<9.4: # poke, spit, spit, spit ... the scale
        q.x,q.y=-.35,1.55; q.rz=.12; q.lid=0
        n=sum(t>=a for a in SPIT); rec=max([math.exp(-(t-a)*9) for a in SPIT if t>=a] or [0]); k=ss(t,7.8,8.5); out=t>=8.62
        q.ck=(1.05-.06*n-.12*rec+.55*k) if not out else max(0,.95*math.exp(-(t-8.62)*9)); q.w=.6; q.sm=-.6
        if 6.2<t<6.38: q.ck=1.15; q.sq=.90
        q.tk=max(rec,0); q.hx=-.05-.16*rec+.10*(1-rec)*(n>0); q.pup=.5+.25*rec; q.bl=.3; q.ba=.4; q.ly=-.3; q.lx=.4*(t<6.35)
        q.red=k*(not out)*.9; q.hl=V((-1.35,-.45,1.2+.35*rec)); q.hr=V((1.35,-.45,1.2+.35*rec))
        if k and not out: q.low=.3*k; q.pup=.45; q.hz=.05*S(t*50)*k; q.hl=V((-.8,-1.05,1.15)); q.hr=V((.8,-1.05,1.15)); q.sq*=1+.07*k
        if out: x=t-8.62; q.tk=max(.15,math.exp(-x*2)*1.1); q.hx=-.42*math.exp(-x*4); q.w=1.4; q.pup=1.1; q.hl=V((-1.5,-.3,1.9*math.exp(-x)+.4)); q.hr=V((1.5,-.3,1.9*math.exp(-x)+.4)); q.ba=0; q.puff=1-.06*math.exp(-x*3)*C(x*16)
        for i,a in enumerate(SPIT):
            x=t-a
            if x>=0:
                vx=(-1.7,1.5,-.5,1.05,-1.25,.4)[i]; vz=(2.6,2.2,3.4,2.9,2.0,3.2)[i]; vy=-1.75-.13*i; z=2.3+vz*x-5.6*x*x
                xg=(vz+math.sqrt(vz*vz+4*5.6*2.2))/(2*5.6); xx=min(x,xg); b=max(0,x-xg); z=2.3+vz*xx-5.6*xx*xx+(abs(S(b*9))*.35*math.exp(-b*5) if b else 0)
                ck[i]=(V((q.x+vx*(xx+.25*(1-math.exp(-b*4))),.45+vy*(xx+.12*(1-math.exp(-b*4))),max(.11,z))),(xx*9*(b<.5),xx*5*(b<.5),x*2),.72)
        w.x,w.y=1.5,-.9; j=cl((t-5.95)/.28); w.x=L(1.9,1.0,j) if t<6.25 else L(1.0,1.85,ss(t,6.3,6.6)); w.y=L(-.9,.1,j) if t<6.25 else L(.1,-.6,ss(t,6.3,6.6)); w.z=.55*S(PI*j)+1.0*j*(t<6.25) if t<6.25 else 1.0*(1-ss(t,6.3,6.55)); w.rz=-1.1 if t<6.3 else -.5; w.hl=V((-.30,-.60,.52)) if 6.1<t<6.4 else V((-.36,-.15,.35+.3*rec)); w.ly=.7; w.hx=-.2; w.lid=.05; w.pup=.7; w.sm=.9 if t<7.8 else -.3
        if out: w.x+=.3*ss(t,8.62,8.9); w.hl=V((-.4,-.2,.95)); w.hr=V((.4,-.2,.95)); w.tk=.8
        sv=out
        if out:
            x=cl((t-8.62)/.43); ss_=L(.12,1,x**.7); p=V((q.x,.3,2.3)).lerp(V((0,-1.2,0)),x); sx,sy,sz=p.x,p.y,p.z*(1-x)+1.5*S(PI*x)
            if t>9.05: b=t-9.05; sx,sy=0,-1.2; sz=.22*abs(S(b*11))*math.exp(-b*8)
            srot=.10*S(t*30)*math.exp(-max(0,t-9.05)*6); eyes=.9
        if t>8.5: w.y=-.4; w.x=max(w.x,1.95)
    elif t<11.3: # the scale breathes
        sv=True; eyes=K(t,(9.4,.05),(9.6,1.15,'b')); sly=.3; srot=.05*S(t*9)*math.exp(-(t-9.4)); w.vis=False; q.x,q.y=-.35,1.7; q.lid=.2; q.ly=-.8; q.sm=.9
        for i in range(6): ck[i]=(V(((-2.0,1.75,-1.0,1.3,-2.3,2.2)[i],-2.6+.25*i,.11)),(0,0,i),.72)
    elif t<14.55: # the coach
        sv=True; eyes=1; sly=.95; q.x,q.y=-1.55,1.5; q.rz=.35; q.lx=.7; q.ly=.0; q.bl=.15; q.ba=.45; q.sm=-.6; q.lid=.25; q.hz=-.12
        w.x,w.y,w.z=0,-1.2,.72; w.rz=-.08; w.wh=t<11.78; x=t-11.4; w.sq=K(t,(11.3,1.0),(11.38,1.15),(11.7,1.12),(11.85,1)); w.ba=-.75; w.lid=.22; w.lx=K(t,(11.8,-.4),(12.3,-.4),(12.6,.05)); w.ly=.1; w.sm=.9; w.hr=V((.42,-.20,.34)) if t>11.8 else V((.12,-.50,.72)); w.hl=V((-.40,-.24,.40)).lerp(V((-.44,-.30,.95+.10*S(t*13))),ss(t,11.85,12.05)); w.hz=.10*S(t*5)*(t>11.8)
        if t>13.1: w.hr=V((.42,-.20,.34)).lerp(V((.13,-.36,.52)),ss(t,13.1,13.35))   # thumb at his chest
        for i in range(6): ck[i]=(V(((-2.3,2.1,-2.6,2.5,-2.3,2.4)[i],-2.4+.25*i,.11)),(0,0,i),.72)
    elif t<23.3: # treadmill
        tv=True; fast=ss(t,19.2,20.9); ph=t*15+ (max(0,t-19.2)**2)*4.2; fl=t>=22.62
        q.y=.25; q.z=.42; q.rz=TR; q.run=ph; q.z+=.10*abs(S(ph)); q.rx=.06+.08*fast; q.sweat=1; q.red=.85*fast; q.lid=.05; q.pup=1.1-.5*fast; q.bl=.12+.15*fast; q.ba=.15+.3*fast; q.sm=1.1 if fast<.4 else -.7; q.ly=.25-.1*fast; q.lx=.15; q.hz=.05*S(ph); q.puff=1+.02*S(ph*2); q.w=1.35
        q.tk=max(q.tk,.22+.15*abs(S(ph)))
        q.hl=V((-.95,-.75-.55*C(ph+PI),1.45)); q.hr=V((.95,-.75-.55*C(ph),1.45))
        if t<19.15: k=ss(t,16.8,17.1); q.hl=q.hl.lerp(V((-.6,-1.45,2.05+.10*S(t*17))),k); q.hr=q.hr.lerp(V((.6,-1.45,2.05-.10*S(t*17))),k); q.pup=1.1+.35*k
        R=Euler((q.rx,0,TR)).to_matrix()
        base=V((0,.25,.42+.10*abs(S(ph)))); hd=base+R@V((0,-.12,3.52)); w.x,w.y,w.z=hd; w.rz=TR-.25; w.hl=V((.06,-.44,.56)); w.hr=V((.16,-.42,.62)); w.ba=-.5; w.lid=.18; w.lx=.1; w.ly=-.35; w.hx=.10; w.sm=1.2; w.hz=.06*S(ph)
        if 19.15<=t<20.7: w.rz=.55; w.lx=-.1; w.ly=-.1; w.ba=-.9; w.lid=.28; w.hr=V((.40,-.25,.95+.10*S(t*22))); w.hx=0
        if fl:
            x=t-22.62; q.ry=-11*x; ctr=V((-13*x,.25+4*x,2.2+7*x))-Euler((q.rx,q.ry,TR)).to_matrix()@V((0,0,1.8)); q.x,q.y,q.z=ctr; q.hl=V((-1.5,-.3,2.1)); q.hr=V((1.5,-.3,2.1)); q.pup=.4; q.tk=1; q.vis=x<.4
            g=cl((t-23.08)/.25); w.x,w.y,w.z=V((0,.25,.42))+Euler((.14,0,TR)).to_matrix()@V((0,-.12,3.52)); w.z-=3.6*g*g; w.rz=.5; w.pup=.45; w.lid=0; w.ba=.4; w.lx,w.ly=K(t,(22.7,.1),(22.8,.1),(22.9,0)),K(t,(22.62,-.9),(22.85,-.9),(22.95,.0)); w.hx=0; w.sm=-.6; w.bl=.15
        rv=True; W=m.r.location; pr=Euler((0,0,TR)).to_matrix(); O=V((w.x,w.y,w.z)); dz_=S(ph*.5)*.12
        h0=O+Euler((0,0,w.rz)).to_matrix()@(w.hl*1.12); tip=O+pr@V((.35,-2.35,1.15+.06*S(ph))); cookp=tip+V((.22*S(t*6),0,-1.75+.05*S(ph)))
        setp(rod,[h0-(tip-h0)*.12,(h0+tip)/2+V((0,0,.35)),tip]); setp(strg,[tip,cookp+V((0,0,.38))]); bait=(cookp,(1.25,0,.5+.5*S(t*3)),.95)
    elif t<24.65: # crash on the scale
        sv=True; sy=.35; f=cl((t-23.55)/.33); q.y=.35; q.z=L(8.5,.72,f*f); w.vis=False; q.hl=V((-1.5,-.3,2.1)); q.hr=V((1.5,-.3,2.1)); q.pup=.45; q.lid=0; q.tk=.9*(f<1); q.sm=-.6; q.bl=.25; q.sq=1.15
        if f>=1: x=t-23.88; q.sq=1-.34*math.exp(-x*5)*C(x*15); q.hl=V((-1.45,-.5,.75)); q.hr=V((1.45,-.5,.75)); q.lid=.45*(x<.5); q.hz=.14*S(x*9); q.puff=1+.15*math.exp(-x*5); dz=1
        sly=K(t,(23.4,0),(23.5,1.0)); eyes=1 if f<.9 else K(t,(23.88,.15),(24.3,.15),(24.5,1)); needle=1.25 if f<1 else L(1.25,-1.3,back(cl((t-23.9)/.5),2.5)); q.btn=t<23.9
    elif t<30.6:
        sv=True; sy=.35; eyes=1.05; w.vis=False; needle=-1.3+.05*S(t*30); q.y=.35; q.z=.72; q.btn=False
        if t<26.4: q.ly=-.9; sly=.2; srot=.03*S(t*14)*(t>24.8)
        elif t<28.65: # hope
            x=t-26.4; q.pup=1.45; q.lid=0; q.bl=.25; q.ba=.25; q.sm=1.3; q.w=1.35; q.hl=V((-.48,-1.25,1.85+.10*abs(S(t*9)))); q.hr=V((.48,-1.25,1.85+.10*abs(S(t*9)))); q.ly=K(t,(26.4,-.6),(26.8,0)); q.hz=.10*S(t*6); q.z+=.10*abs(S(t*9)); q.low=.15
        else: eyes=K(t,(28.65,1),(28.8,.55)); sly=.1
    elif t<34.35: # mouse laughs, then it is his turn
        sv=True; sy=.35; q.y=.35; q.z=.72; q.btn=False; needle=-1.3; q.lid=.5; q.sm=-.9; q.ba=.55; q.bl=.05; q.ly=-.35; q.hx=.10; q.hl=V((-1.15,-.55,.8)); q.hr=V((1.15,-.55,.8)); q.lx=.6
        x=t-30.6; w.x,w.y=1.95,-1.0; w.rz=-.3
        if t<32.45: w.ry=.35*S(t*9); w.sq=1+.10*S(t*26); w.lid=.92; w.hx=-.35; w.hl=V((-.10,-.34,.34)); w.hr=V((.12,-.34,.30)) if S(t*12)>0 else V((.14,-.36,.38)); w.sm=1.4; w.z=.10*abs(S(t*13)); eyes=1; sly=0; w.tk=max(w.tk,.35)
        else:
            w.pup=K(t,(32.5,1),(32.8,.5)); w.lid=.03; w.lx=-.6; w.ly=.2; w.bl=.18; w.ba=.35; w.sm=K(t,(32.5,1.0),(32.8,-.5)); w.sq*=K(t,(33.6,1),(33.75,.9),(33.95,1)); w.hr=V((.13,-.36,.52)) if t>33.5 else w.hr
            q.lx=.8; q.ly=-.5; q.lid=.25; q.sm=.6+.5*ss(t,33,33.6); q.ba=-.45; eyes=1.05; srot=.03*S(t*14)*(talk('s',t)>.1)
    elif t<41.65: # the mouse on the scale
        sv=True; sy=.35; q.x,q.y=-2.75,.9; q.rz=.45; q.lx=.9; q.ly=-.3; q.btn=False; q.sm=.9; w.x,w.y,w.z=0,-.15,.66; w.rz=-.05; w.lx=0; w.ly=.05; needle=1.25-.12*(t>34.6); eyes=1; sly=.9
        if t<37.25: w.z=L(1.3,.66,cl((t-34.35)/.15)**2); w.ba=-.3; w.lid=K(t,(34.4,.05),(35.0,.05),(35.3,.5)); w.sm=1.3; w.bl=.12; k=ss(t,34.9,35.2); w.hl=V((-.14,-.34,.50)).lerp(V((-.42,-.26,.36)),k); w.hr=V((.14,-.34,.50)).lerp(V((.20,-.44,.70+.04*S(t*12))),k); w.hz=.14*S(t*3.6); w.hx=-.08
        else:
            needle=L(1.13,-1.5,back(cl((t-37.3)/.22),2.5))+.10*S(t*60); w.pup=.45; w.lid=0; w.ba=.5; w.bl=.2; w.sm=-.7; w.hl=V((-.44,-.2,.55)); w.hr=V((.44,-.2,.55)); srot=.045*S(t*37); alarm=.5+.5*S(t*16); eyes=1.25; sly=.1
            if t>=39.95:
                n=12; w.sq=1+.05*S(t*40)*(t<41.1); w.ry=.05*S(t*34)*(t<41.1); w.lx=K(t,(41.0,0),(41.2,-.9)); w.ly=.1; srot*=.4
                for i in range(12):
                    a=39.97+i*.085; x=t-a
                    if x>=0:
                        an=i*2.4+.5; r=.9+.75*((i*.618)%1); vz=3.0+((i*.37)%1)*1.6; gx,gy=C(an)*r*1.15,-1.9-.35*abs(S(an))*r; z0=1.0; tg=(vz+math.sqrt(vz*vz+4*6*(z0-.11)))/12; f=min(1,x/tg); xx=min(x,tg); b=max(0,x-tg)
                        ck[i]=(V((L(.35*C(an),gx,f),L(-.25,gy,f),max(.11,z0+vz*xx-6*xx*xx)+(i%3==2)*.17*f+abs(S(b*10))*.22*math.exp(-b*6))),(xx*8*(f<1),xx*6*(f<1),i),.8)
                q.lid=0; q.pup=.55; q.bl=.3; q.sm=-.3; q.tk=max(q.tk,.5*ss(t,40.4,40.8))
    elif t<43.05: # FALFOUL!
        w.vis=False; q.btn=False; q.lid=0; q.pup=.6; q.bl=-.06; q.ba=-.8; q.sm=-.8; q.red=ss(t,41.7,41.9)*.6; q.w=1.5; q.hl=V((-1.45,-.5,2.1+.1*S(t*40))); q.hr=V((1.45,-.5,2.1-.1*S(t*40))); q.hx=-.12; q.sq=K(t,(41.65,.9),(41.85,1.12),(42.9,1.06)); q.hz=.03*S(t*50); q.y=0
        if 41.9<t<42.8: q.tk=max(q.tk,.9)
    else: # the same question, the other way round
        w.x,w.y,w.z=0,-.9,0; w.rz=0; w.ck=1+.06*S(t*9); w.sm=-.4; w.lid=0; w.pup=.5; w.bl=.18; w.ba=.4; w.hl=V((-.26,-.36,.44)); w.hr=V((.26,-.36,.44)); w.sq*=K(t,(43.05,1.12),(43.2,.93),(43.38,1)); w.lx=K(t,(43.1,0),(43.3,.9),(44.9,.9),(45.15,0)); w.ly=K(t,(43.1,0),(43.3,.5),(44.9,.5),(45.15,0))
        k=back(cl((t-43.1)/.28)); q.btn=False; q.x=L(3.6,1.12,k); q.y=1.5; q.rz=-.42; q.ry=-.06; q.lx=-.6; q.ly=-.5; q.ba=-.7; q.lid=.2; q.bl=.02; q.sm=-.5; q.z=-.55; q.hx=.10; q.hl=V((-1.15,-1.1,1.75+.06*S(t*12)))
        if t>=45.1: x=t-45.2; w.rz=.24*S(x*13)*K(t,(45.2,1),(46.3,1),(46.6,.2)); w.lx=-.5*S(x*13); w.sm=.5; w.tk*=.28; w.lid=K(t,(46.3,0),(46.45,.9),(46.6,0)); q.lid=.45
    applycat(q,t); applymou(w,t)
    # ---- props
    glass.location=(4.5,1.6,0); plate.location=(-9,0,-5)
    if t<9.4 or t>=41.65: glass.location=(3.0,1.2,0)
    jar.location=(1.1,-1.25,0); setvis(jar,jv)
    tm.rotation_euler=(0,0,TR); tm.location=(0,0,0); setvis(tm,tv)
    if tv:
        sp=ph*.62
        for i,o in enumerate(stripes): y=((i/6*4.5+sp)%4.5)-2.15; o.location=(0,y,.40)
    rod.hide_render=strg.hide_render=not rv
    KL.location=bait[0] if bait else (0,0,-9); KL.rotation_euler=bait[1] if bait else (0,0,0); KL.scale=((bait[2] if bait else 1),)*3; setvis(KL,bool(bait))
    if t<5.85: # the bite still sticking out of the cat's mouth
        M=c.r.matrix_basis@Euler((0,0,0)).to_matrix().to_4x4(); p=V((q.x,q.y,0))+Euler((0,0,q.rz)).to_matrix()@V((.0,-1.12+.02*S(t*18),2.25)); KL.location=p; KL.rotation_euler=(1.35,.1,q.rz); KL.scale=(.55,)*3; setvis(KL,True)
    if t>=43.05: p=V((w.x,w.y,0))+Euler((0,0,w.rz)).to_matrix()@(V((0,0,.76))+Euler((w.hx,w.hz,0)).to_matrix()@V((0,-.57,.135))); KL.location=p; KL.rotation_euler=(1.35,.1,w.rz); KL.scale=(.24,)*3; setvis(KL,True)
    for o,k in zip(KS,ck):
        setvis(o,bool(k))
        if k: o.location,o.rotation_euler,s=k; o.scale=(s/.72*.85,)*3
    setvis(CR,False)
    setvis(scl,sv); scl.location=(sx,sy,sz); scl.rotation_euler=(0,srot,0); scl.scale=(ss_,)*3
    splat.location=(0,0,.66-(.06 if 23.88<t<34 else .03*(34.5<t<41.65))); need.rotation_euler=(0,-needle,0)
    st=talk('s',t)
    for e in sey: e.scale=(1,1,max(.05,eyes*(1-blink(t,.8)))); [setattr(o,'hide_render',not sv) for o in e.children]
    for i,p in enumerate(sep): p.location=(.035*S(t*3),-.05,.05*sly) if not 9.4<t<10.9 else (.05*C(t*13+i*2),-.05,.06*S(t*13+i*2))
    smo.hide_render=not sv; smo.scale=(.17+.03*S(t*23),.05,.03+.13*st)
    bgl.color=BGC if not alarm else tuple(L(a,b,alarm) for a,b in zip(BGC,(1,.02,.02))); bgl.energy=BGE*(1+1.2*alarm)
    # the lost button
    if not q.btn:
        c.btn.parent=None; c.btn.location=(0,0,-9); c.btn.rotation_euler=(0,0,0)
        if 28.65<=t<30.6:
            x=t-29.45
            A=[(0,V((1.05,-1.9,3.2))),(.38,V((.98,-2.0,.16))),(.66,V((.86,-2.1,.75))),(.9,V((.78,-2.15,.16))),(1.05,V((.72,-2.2,.34))),(1.18,V((.68,-2.22,.12)))]
            p=A[-1][1] if x>=0 else V((0,0,-9))
            for a,b in zip(A,A[1:]):
                if a[0]<=x<b[0]: f=(x-a[0])/(b[0]-a[0]); up=b[1].z>a[1].z; p=a[1].lerp(b[1],f); p.z=L(a[1].z,b[1].z,(1-(1-f)**2) if up else f*f)
            c.btn.location=p; r_=min(1,max(0,x)/1.18); c.btn.rotation_euler=(1.57*r_-.35*r_+x*12*(0<x<1.18),x*7*(0<x<1.18),0)
        for o in c.btn.children: o.hide_render=False
    for i,o in enumerate(dust):
        o.location=(0,0,-5)
        for a0,x0,y0,rr in((9.05,0,-1.2,1.5),(23.88,0,.3,1.5),(34.5,0,-.1,.5)):
            f=(t-a0)/.75
            if 0<f<1: an=i/16*2*PI; r=rr+1.2*(1-(1-f)**3); o.location=(x0+C(an)*r,y0+S(an)*r*.8,.12+.35*f+(.6 if a0==34.5 else 0)); k=.26*S(PI*f**.5)*(1-f*.4)*(.35 if a0==34.5 else 1); o.scale=(k,)*3
        if 20.2<t<22.7:
            f=(t*1.7+i/16)%1; p=Euler((0,0,TR)).to_matrix()@V(((-.7,.7)[i%2]+.3*S(i*3),1.2+2.6*f,.45+.9*f)); o.location=p; k=(.10+.28*f)*S(PI*f**.7); o.scale=(k,)*3
    for i,o in enumerate(crumbs):
        o.location=(0,0,-5)
        for a0 in SPIT+(8.62,):
            f=t-a0
            if 0<f<.45: an=i*2.4; o.location=V((-.35,.45,2.3))+V((C(an)*1.5*f,-1.6*f,S(an)*1.2*f+.6*f-3.2*f*f))
        for a0,P0 in((.15,V((0,-1.3,2.2))),(2.5,V((0,-1.3,2.2))),(3.1,V((0,-1.3,2.2))),(43.2,V((0,-1.5,.9))),(45.5,V((0,-1.5,.9))),(46.0,V((0,-1.5,.9)))):
            f=t-a0
            if 0<f<.6: s_=1 if a0<10 else .45; an=i*2.4; o.location=P0+V((C(an)*(.35+.9*((i*.618)%1))*f,-.4*f,S(an)*.5*f+(.1+.9*((i*.37)%1))*f-3.2*f*f))*s_
    for o in hearts:
        o.location=(0,0,-5)
    if 16.9<t<19.1:
        for i,o in enumerate(hearts):
            f=((t-16.9)*.9+i*.2)%1; o.location=V((0,.25,2.9))+Euler((0,0,TR)).to_matrix()@V(((-1.3,1.25,-1.0,1.05,1.5)[i]*(1+.15*S(f*8)),-.5,f*1.5)); k=.15*S(PI*f); o.scale=(k,)*3; o.rotation_euler=(0,.3*S(f*9),.4)
