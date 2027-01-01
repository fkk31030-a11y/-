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
