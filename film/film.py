"""THE LETTER / الرسالة — 9:16 stick-figure short.  python3 film.py still 3.2 5.1 | python3 film.py render out.mp4"""
import sys, os, subprocess, json
from multiprocessing import Pool
from draw import *
FPS, DUR = 24, 77.0
CUT = dict(A=0, B=4.3, C=6.9, P=8.9, E=11.7, F=16.2, G=20.7, H=27.2, I=31.2, L1=33.4, L2=38.8, L3=43.7, L4=49.0, L5=52.0, S=55.0, K=59.3, M=62.0, R=67.8, Z=73.0)
LET0 = 33.4                                    # letter voice-over starts here
LINES = [('what', .22, 1.6, 4.6), ('son1', 3.55, 4.3, 22.9), ('got', 5.6, 8.0, 24.0), ('son2', 9.2, 9.85, 28.0), ('home', 10.9, 14.24, 63.2)]
ENV = None
def talk(t):
    """mouth opening from the real voice envelope"""
    global ENV
    if ENV is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'env.json'); ENV = json.load(open(p)) if os.path.exists(p) else []
    i = int(int(t*12)/12*100); return ENV[i] if 0 <= i < len(ENV) else 0

MOON = (.90, .92, .93); LAMP = (186/255, 199/255, 208/255)

# ---------- sets ----------
def door(d, op, fill=None, switch=True):
    """same doorway as the reference frame; op 0..1"""
    fr = [(198, 1436), (196, 606), (631, 604), (629, 1398)]
    if fill and op > .02: d.poly([(198, 1436), (196, 606), (631, 604), (629, 1398)], fill)
    d.line([(0, 1455), (198, 1436), (629, 1398)]); d.line([(945, 1478), (1080, 1512)] if op > .6 else [(629, 1398), (1080, 1512)])
    d.line(fr)
    th = op*2.28; x = 631-435*math.cos(th); yt = 604+345*math.sin(th)*(.25+.75*op); yb = lerp(1436, 1398, ss(op, 0, .1)) if op < .1 else 1398+232*math.sin(th)*(.25+.75*op)
    d.line([(631, 604), (x, yt), (x+3, yb), (629, 1398)], closed=True, fill=d.bg)
    kx = lerp(x, 631, .12); d.oval(kx, (yt+yb)/2+20, 9, 11, n=8, w=6)
    if switch:
        d.line([(120, 948), (167, 948), (167, 1018), (120, 1018)], closed=True, w=7); d.oval(143, 983, 7, 9, n=7, w=5); d.dot(143, 963, 3); d.dot(143, 1003, 3)

def shards(d, x, y, k):
    rn = random.Random(5)
    for i in range(13):
        a = rn.uniform(-2.9, -.25); v = rn.uniform(50, 170); g = 190; r = rn.uniform(8, 20)
        px = x+math.cos(a)*v*k; py = min(y+rn.uniform(-10, 40), y+math.sin(a)*v*k*1.6+g*k*k*1.4) ; ro = rn.uniform(0, 6)+k*3
        d.line([(px+r*math.cos(ro+j), py+r*.7*math.sin(ro+j)) for j in (0, 2.0, 3.7)], closed=True, w=4.5, fill=mix(d.bg, WHITE, .5), amp=.7)

def alert(d, x, y, k, flip=1):
    for dx, dy, ex, ey in ((-14, 0, -46, -14), (0, -20, -18, -58), (18, -26, 20, -68)): d.line([(x+flip*dx, y+dy), (x+flip*lerp(dx, ex, k), y+lerp(dy, ey, k))], w=8)

def window(d, x0, y0, x1, y1, sky, k=0, stars=0, opened=0, t=0, mullion=True):
    """k 0..1 sun crosses, then moon"""
    c = d.c; d.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], sky); c.save(); c.rectangle(x0, y0, x1-x0, y1-y0); c.clip(); w, h = x1-x0, y1-y0
    if stars:
        rn = random.Random(3)
        for i in range(16): d.dot(x0+rn.random()*w, y0+rn.random()*h*.75, rn.uniform(1.8, 3.6), WHITE, stars*(.55+.45*math.sin(t*3+i)))
    if k < .62:
        q = k/.62; d.oval(x0+w*(.1+.95*q), y0+h*(.55-.9*q*(1-q)*1.2+.75*max(0, q-.6)), 36, n=10, w=7, fill=WHITE)
    else:
        q = ss(k, .62, 1); mx, my = x1-w*.33, y0+h*(1.15-.82*q); d.glow(mx, my, 130, MOON, .35); d.oval(mx, my, 36, n=10, w=6, fill=MOON)
    c.restore()
    d.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True)
    if mullion: d.line([((x0+x1)/2, y0), ((x0+x1)/2, y1)], w=8); d.line([(x0, (y0+y1)/2), (x1, (y0+y1)/2)], w=8)
    d.line([(x0-22, y1+14), (x1+22, y1+14)])

def man_stand(d, x, y, s=1, hands=None, t=0, hd=None, lean=0, feet=None, bend=(1, -1), **k):
    hip = (x, y-205*s); b = math.sin(t*2)*2
    feet = feet or [(x-34*s, y), (x+52*s, y)]
    hands = hands or [(x-66*s, y-212*s+b), (x+70*s, y-212*s+b)]
    return person(d, 'man', hip, feet, hands, lean, bend, (-1, -1), s, hd, **k)
def boy_stand(d, x, y, s=1, hands=None, t=0, hd=None, lean=0, feet=None, bend=(1, -1), **k):
    feet = feet or [(x-24*s, y), (x+28*s, y)]; hands = hands or [(x-44*s, y-112*s), (x+46*s, y-112*s)]
    return person(d, 'boy', (x, y-118*s), feet, hands, lean, bend, (-1, -1), s, hd, **k)

# ---------- scenes ----------
def A(d, t):
    op = ss(t, 1.95, 2.6); z = 1+.05*ss(t, 0, 4.3); d.cam(540, 1010, z, 0, 5*(1-eo(t, 2.5, 2.8)) if t > 2.5 else 0)
    if op < .05:                                       # his feet under the door
        d.poly([(204, 1428), (624, 1391), (626, 1398), (202, 1436)], LAMP)
        k = ss(t, .5, 1.8); fx = lerp(560, 400, k)
        for i, o in enumerate((-32, 32)): d.line([(fx+o+6*math.sin(t*7+i*3)-18, 1411-o*.08), (fx+o+18, 1409-o*.08)], w=11)
    door(d, op)
    if op > .3:
        d.c.save(); d.c.new_path(); [d.c.line_to(*p) for p in ((202, 1440), (200, 608), (627, 608), (625, 1402))]; d.c.close_path(); d.c.clip()
        man_stand(d, 392, 1398, 1, hands=[(312, 1196), (508, 1112+math.sin(t*2)*2)], t=t, hd=dict(cig=True, look=-.1-.35*ss(t, 3.6, 3.9), brow=-.55*ss(t, 3.7, 4)), feet=[(362, 1396), (456, 1390)])
        mug(d, 508, 1112+math.sin(t*2)*2); d.c.restore()
        if t < 3.3: alert(d, 300, 776, back(t, 2.6, 2.9))
        door(d, op, switch=False) if op < 1 else None
    # the boy
    st = t > 2.35; fall = clamp((t-3.05)/.42); sq = .06*math.sin(ss(t, 2.3, 2.6)*math.pi); x, y = 800, 1745
    turn = -.9*ss(t, 1.0, 1.25); fr = ss(t, 2.35, 2.5); tr = math.sin(t*50)*2.2*fr
    hands = [(x-50+tr, y-150), (x-8+tr, y-150)]
    if t > 3.05: k = eo(t, 3.05, 3.25); hands = [(x-58-10*k+tr, y-150-38*k), (x+22+26*k+tr, y-150-38*k)]
    boy_stand(d, x+tr*.5, y, 1.12, hands=hands, hd=dict(look=turn, eyes='wide' if fr > .5 else 'dot', brow=.9*fr, mouth='o' if t > 3.05 else ('frown' if fr > .5 else 'flat'), off=(0, 8*fr)), bend=(1, -1))
    if t < 3.47: glass(d, x-30+tr, y-122+fall*fall*128, .8, rot=fall*1.1)
    else: shards(d, x-30, y+4, eo(t, 3.47, 3.85))

def B(d, t):
    u = t-4.3; k = ss(t, 4.35, 4.75); z = 1.0+.16*ei(u, 0, 2.6)+.05*ss(t, 4.5, 4.8); tk = talk(t)
    d.cam(540, 930, z, -.02*k, 9*tk)
    if k > .5:
        for i in range(26):                            # anger lines
            a = i/26*2*math.pi+.1*(int(t*8) % 2); r0 = 690+40*math.sin(i*2.3); d.line([(540+r0*math.cos(a), 930+r0*1.25*math.sin(a)), (540+1100*math.cos(a), 930+1100*1.25*math.sin(a))], w=9, a=.55)
    d.w = 15; d.line([(520, 1250), (516, 1420), (250, 1900)], w=22); d.line([(516, 1420), (520, 2000)], w=22); d.line([(516, 1420), (800, 1900)], w=22)
    head(d, 'man', 540, 980, 4.1, look=-.12, tilt=-.03*k, brow=-k*1.15, talk=tk*1.05 if 4.5 < t < 6.2 else 0, cig=True, w=17)
    d.w = 10

def C(d, t):
    u = t-6.9; g = ss(t, 6.9, 8.5); d.cam(540, 1060, 1.02+.08*g, 0, 2+5*g)
    sh = mix(d.bg, INK, .42); s = 1.5+1.0*g
    d.line([(0, 1500), (1080, 1500)])
    up = ss(t, 7.8, 8.35); dn = ei(t, 8.62, 8.9)
    x, y = 560, 1740+260*g; ex = x+lerp(70, 105, up)*s; hx = lerp(lerp(x+75*s, x+150*s, up), x-60*s, dn); hy = lerp(lerp(y-215*s, y-415*s, up), y-260*s, dn)
    d.c.save(); d.c.rectangle(-400, -400, 2000, 1895); d.c.clip()
    d.c.push_group(); d.amp = 4
    man_stand(d, x, y, s, hands=[(x-95*s, y-250*s), None], hd=dict(backview=True, fill=sh), w=17*s, col=sh, bend=(1, 1))
    q = up*(1-dn); S0 = (x, y-357*s); E_ = (lerp(x+70*s, x+128*s, q), lerp(y-300*s, y-430*s, q)); H_ = (lerp(x+82*s, x+150*s, q)-90*s*dn, lerp(y-205*s, y-585*s, q)-40*s*dn)
    d.line([S0, E_, H_], w=17*s, col=sh); th = math.atan2(H_[1]-E_[1], H_[0]-E_[0])
    for o in (-.75, -.28, .15, .55): d.line([H_, (H_[0]+34*s*math.cos(th+o), H_[1]+34*s*math.sin(th+o))], w=9*s, col=sh)
    d.c.pop_group_to_source(); d.c.paint_with_alpha(.95); d.c.restore(); d.amp = 1.9
    bx = 540+math.sin(t*46)*2.5; c = ss(t, 7.9, 8.5)
    boy_stand(d, bx, 1700, 1.12, hands=[(bx-40, lerp(1560, 1420, c)), (bx+42, lerp(1560, 1420, c))] , hd=dict(backview=False, brow=1, eyes='closed' if t > 8.4 else 'wide', mouth='frown', off=(0, 18*c)), bend=(1, -1), feet=[(bx-26, 1700), (bx+30, 1700)])

HITS = (9.0, 9.72, 10.44)
def P(d, t):
    last = max([h for h in HITS if t >= h], default=None); q = t-last if last else 9; n = sum(t >= h for h in HITS)
    dec = math.exp(-q*5); d.cam(540, 900, 1.08+.07*n*.5+.05*ss(t, 10.6, 11.7), 0, 26*dec)
    rot = [0, -.03, .05, -.17][n]+.06*dec*math.sin(q*42); c = d.c
    d.line([(540, 560), (540, 575)], w=12); c.save(); c.translate(540, 565); c.rotate(rot); c.translate(-540, -565)
    d.line([(400, 690), (540, 565), (680, 690)], w=6)
    d.line([(270, 690), (810, 690), (810, 1290), (270, 1290)], closed=True, w=13, fill=mix(d.bg, WHITE, .28)); d.line([(306, 726), (774, 726), (774, 1254), (306, 1254)], closed=True, w=6)
    ob = d.bg; d.bg = mix(d.bg, WHITE, .28)
    man_stand(d, 455, 1215, .82, hands=[(398, 1050), (556, 1112)], hd=dict(mouth='smile'), w=8); boy_stand(d, 625, 1215, .9, hands=[(556, 1112), (676, 1050)], hd=dict(mouth='smile'), w=8); d.bg = ob
    d.line([(306, 1215), (774, 1215)], w=5)
    cr = [[(774, 800), (700, 850), (660, 935), (590, 960)], [(660, 935), (690, 1040), (650, 1130)], [(590, 960), (520, 930), (470, 985), (380, 970), (306, 1040)], [(520, 930), (540, 840), (500, 726)], [(470, 985), (480, 1100), (420, 1254)]]
    for i in range([0, 1, 2, 5][n]): d.line(cr[i], w=4.5, col=WHITE, amp=.8)
    c.restore()
    if q < .09: c.identity_matrix(); c.set_source_rgba(*INK, .93 if q < .045 else .5); c.paint()

def corner(d, t):
    d.line([(560, -200), (560, 1380)]); d.line([(-300, 1560), (560, 1380), (1400, 1580)])

def E(d, t):
    cl = ss(t, 12.55, 12.86); z = 1.0+.34*ss(t, 12.4, 16.6); d.cam(560, lerp(1060, 1230, ss(t, 12.4, 16.4)), z, 0, 12*math.exp(-(t-12.86)*6) if t > 12.86 else 0)
    if cl < 1:
        k = 1-cl; L = LAMP; d.softpoly([(-300, 560), (lerp(-300, 700, k), 700), (lerp(-300, 860, k), 1620), (-300, 1900)], L, .7)
        sh = mix(d.bg, INK, .35); x = 150-230*ss(t, 11.7, 12.5); man_stand(d, x, 1700, 1.55, hd=dict(backview=True, fill=sh), col=sh, w=22, t=t)
    corner(d, t)
    fl = .35*(1-ss(t, 12.5, 13)); sitting(d, 'boy', 530, 1600, 1.75, bow=.62-.18*ss(t, 14.2, 15), tremble=3.2*(1-.5*ss(t, 13.5, 15.5)), hd=dict(brow=1, eyes='closed' if t < 14.3 else 'dot', mouth='frown', look=.25, tear=ss(t, 13.2, 13.7)))

def F(d, t):
    k = clamp((t-16.2)/3.9); night = ss(k, .38, .72); d.cam(540, 1010, 1.0+.05*k)
    sky = mix(mix((.78, .84, .88), (.86, .80, .72), math.sin(clamp((k-.25)/.4)*math.pi)*.5), (34/255, 46/255, 64/255), night)
    d.line([(0, 1500), (1080, 1500)])
    window(d, 560, 560, 900, 1010, sky, k=k, stars=night, t=t)
    if night > .2: d.softpoly([(600, 1500), (860, 1500), (760, 1800), (420, 1800)], MOON, .16*night)
    cx, cy = 290, 690; d.oval(cx, cy, 92, w=10, n=14, fill=mix(d.bg, WHITE, .25))
    for i in range(12): a = i*math.pi/6; d.line([(cx+74*math.sin(a), cy-74*math.cos(a)), (cx+82*math.sin(a), cy-82*math.cos(a))], w=5, amp=.4)
    m = ss(k, 0, 1)*2*math.pi*13+4; d.line([(cx, cy), (cx+62*math.sin(m), cy-62*math.cos(m))], w=6, amp=.5); h = m/12+3.7; d.line([(cx, cy), (cx+40*math.sin(h), cy-40*math.cos(h))], w=9, amp=.5)
    # desk, chair, writing boy
    bx, by = 330, 1500; d.line([(235, 1730), (235, 1560), (395, 1560), (395, 1730)]); d.line([(235, 1560), (225, 1360)])
    wr = t < 19.5; jx = (math.sin(t*23)*9+((t*1.6) % 1)*60) if wr else 30
    d.line([(440, 1450), (880, 1450)], w=13); d.line([(475, 1450), (475, 1730)]); d.line([(845, 1450), (845, 1730)])
    d.line([(520, 1440), (690, 1440), (660, 1426), (548, 1426)], closed=True, w=5, fill=PAPER)
    up = ss(t, 19.5, 19.9)
    person(d, 'boy', (322, 1553), [(455, 1728), (420, 1730)], [(540+jx, 1432), (520, 1440)], lean=.36-.2*up, bend=(-1, -1), kb=(-1, -1), s=1.2, hd=dict(look=.55, brow=.8, mouth='frown', eyes='dot', off=(0, 10*(1-up)), tear=.9 if k > .5 else 0))
    d.line([(540+jx, 1432), (562+jx, 1384)], w=6); glass(d, 800, 1443, .95, cracked=1)
    tape(d, 800, 1443, .95)

def tape(d, x, y, s, w=None):
    c = d.c; c.save(); c.translate(x, y); c.scale(s, s)
    d.line([(-14, -68), (-2, -44), (-12, -24), (4, 0)], w=w or 3.5, amp=.6); d.line([(-2, -44), (14, -36), (24, -46)], w=w or 3.5, amp=.6)
    for a, b in (((-22, -52), (8, -42)), ((-16, -16), (10, -22))): d.line([a, b], w=9, col=WHITE, amp=.4)
    c.restore()

def G(d, t):
    op = ss(t, 21.35, 22.3); d.cam(lerp(540, 480, ss(t, 23.4, 27)), lerp(1000, 960, ss(t, 23.4, 27)), 1.0+.2*ss(t, 23.2, 27.2))
    if op < .03: d.poly([(204, 1428), (624, 1391), (626, 1398), (202, 1436)], LAMP)
    else: d.softpoly([(202, 1436), (629, 1398), (629+330*op, 1960), (202-60*op, 1960)], LAMP, .55*op)
    door(d, op, fill=LAMP)
    if op > .3:
        d.c.save(); d.c.new_path(); [d.c.line_to(*p) for p in ((203, 1440), (201, 610), (626, 609), (624, 1402))]; d.c.close_path(); d.c.clip(); ob = d.bg; d.bg = LAMP
        sh = ss(t, 24.3, 24.8); hx, hy = lerp(432, 520, sh), lerp(1180, 1088, sh)
        if sh < .5: ball(d, hx+30, hy+10, 44)
        man_stand(d, 392, 1398, 1, hands=[(322, 1196), (hx, hy)], t=t, hd=dict(look=.12*math.sin(t*1.3), brow=.75, mouth='smile' if t > 24.2 else 'flat', talk=talk(t), tilt=.05*sh), feet=[(362, 1396), (456, 1390)])
        if sh >= .5: ball(d, hx+36, hy-22, 44, rot=.3)
        d.bg = ob; d.c.restore(); door(d, op, switch=False) if op < 1 else None

def Hs(d, t):
    z = 1.0+.07*ss(t, 27.2, 31.2); d.cam(540, 1010, z); W0 = (34/255, 46/255, 64/255)
    d.line([(0, 1400), (1080, 1400)])
    window(d, 560, 520, 900, 1010, W0, k=1, stars=1, t=t, mullion=False)
    d.softpoly([(590, 1400), (880, 1400), (800, 1860), (380, 1860)], MOON, .2)
    d.line([(560, 520), (470, 575), (470, 1075), (560, 1010)], fill=d.bg); d.line([(470, 820), (560, 765)], w=7)     # open sash
    for i in range(3):                                     # curtain in the wind
        o = i*28; sw = 60+36*math.sin(t*1.9+i*.5); d.curve([(905-o, 500), (900-o+sw*.3, 640), (880-o-sw*.6, 800), (900-o-sw*1.5, 960), (870-o-sw*2.1, 1080+12*math.sin(t*3+i))], w=8)
    d.line([(430, 500), (1010, 500)], w=8)
    # empty bed + desk
    d.line([(40, 1560), (40, 1180)]); d.line([(40, 1390), (430, 1390), (430, 1560)]); d.line([(40, 1470), (430, 1470)]); d.curve([(52, 1385), (70, 1335), (150, 1332), (168, 1385)], w=9, fill=mix(d.bg, WHITE, .3)); d.curve([(430, 1400), (350, 1380), (290, 1420), (240, 1388), (215, 1440), (250, 1500)], w=8)
    d.line([(740, 1340), (1040, 1340)], w=12); d.line([(765, 1340), (765, 1560)]); d.line([(1015, 1340), (1015, 1560)])
    d.line([(800, 1332), (822, 1266), (918, 1266), (896, 1332)], closed=True, w=6, fill=PAPER); glass(d, 975, 1332, .75, flower=True); tape(d, 975, 1332, .75)
    if t > 30.0: d.glow(860, 1300, 190, WHITE, .28*ss(t, 30.0, 30.7))
    # father, from behind
    fx, fy = 240, 1800; drop = clamp((t-28.95)/.33); sl = ss(t, 28.9, 29.3); k2 = talk(t)
    man_stand(d, fx, fy, 1.3, hands=[(fx-88, fy-275+14*sl), (fx+lerp(118, 96, sl), fy-lerp(330, 272, sl))], t=t, hd=dict(backview=True, look=.4, tilt=.03*math.sin(t*1.5)+.05*k2, off=(4*k2, -6*k2)), w=14)
    y0, y1 = fy-345, fy-52; T = t-28.95; bx = fx+150
    if T < 0: by = y0
    elif T < .33: by = lerp(y0, y1, (T/.33)**2); bx += 20*T
    else:
        q = T-.33; amp, per = 170, .5; x = bx+6
        while q > per and amp > 6: q -= per; amp *= .42; per *= .68
        by = y1-(amp*4*(q/per)*(1-q/per) if amp > 6 else 0); bx = bx+6+205*(1-math.exp(-(T-.33)*.9))
    ball(d, bx, by, 52, rot=max(0, T)*2.6*math.exp(-max(0, T)*.5))

def I_(d, t):
    d.cam(540, 1000, 1.0+.06*ss(t, 31.2, 33.4)); d.glow(620, 1000, 760, MOON, .16)
    d.line([(-50, 1300), (1130, 1300)], w=15); d.line([(-50, 1352), (1130, 1352)], w=9)
    glass(d, 830, 1290, 3.3, flower=True, w=13); tape(d, 830, 1290, 3.3)
    lift = ei(t, 32.3, 33.35); px, py = 360, 1292; d.c.save(); d.c.translate(-80*lift, -520*lift); d.c.rotate(-.12*lift)
    d.line([(px-210, py), (px-150, py-270), (px+170, py-270), (px+110, py)], closed=True, w=11, fill=PAPER); d.line([(px-180, py-135), (px+140, py-135)], w=4, a=.35)
    d.c.save(); d.c.translate(px-20, py-215); d.c.transform(cairo.Matrix(1, 0, -.22, 1, 0, 0)); ts = text_surf('Dad', 'caveat', 150, INK, 700); put(d.c, ts, -ts[1]/2, -20); d.c.restore()
    r = ss(t, 31.5, 32.2); sh = math.sin(t*38)*3*r; hx, hy = lerp(-260, px-165, r)+sh, lerp(1560, py-120, r)
    d.line([(hx-420, hy+420), (hx-60, hy+50), (hx, hy)], w=24)
    for a in (-.5, -.1, .3): d.line([(hx, hy), (hx+70*math.cos(a), hy+70*math.sin(a))], w=17)
    d.c.restore()

LET = [('Dad...', .24, 1.1), ('by the time you read this,', 1.5, 3.05), ("I'll be gone.", 3.28, 4.5), ('Every morning I counted', 0, 0), ('your footsteps,', 0, 0), ('before the door opened.', 0, 0),
       ('I never wanted anything', 0, 0), ('from you. Just one hug.', 0, 0), ("I'm sorry I broke the glass.", 0, 0), ('I still love you.', 18.88, 20.15)]
def sheet(d, t, upto, reveal=True):
    c = d.c; c.save(); c.translate(540, 900); c.rotate(-.025+.006*math.sin(t*1.4)); c.translate(-540+math.sin(t*41)*1.3, -900)
    d.poly([(150, 330), (962, 352), (950, 1530), (138, 1508)], INK, .22); d.line([(130, 310), (945, 330), (935, 1510), (120, 1490)], closed=True, w=9, fill=PAPER)
    d.line([(126, 905), (940, 922)], w=3, a=.22)
    for i, (s, a, b) in enumerate(LET):
        if i >= upto: break
        k = clamp((t-LET0-a)/max(.01, b-a)) if reveal and b else 1
        if k > 0: ts = text_surf(s, 'caveat', 77, INK, 600); put(c, ts, 165, 345+i*109+ts[4]-10, clip=k)
    c.restore()
def thumbs(d, t):
    tr = math.sin(t*41)*1.8
    for s, x in ((1, 100), (-1, 965)):
        d.line([(x-s*210, 1990), (x-s*30+tr, 1560), (x+s*12+tr, 1470)], w=30)
        for a in (-.25, .2, .65): d.line([(x-s*5+tr, 1500), (x+s*(88*math.cos(a))+tr, 1500-88*math.sin(a)-14)], w=19)
def L1(d, t): d.cam(540, lerp(840, 800, ss(t, 33.4, 38.8)), 1.1+.08*ss(t, 33.4, 38.8)); sheet(d, t, 3); thumbs(d, t)

STEPS = (39.15, 39.75, 40.35, 40.95, 41.55)
def L2(d, t):
    d.cam(540, 1040, 1.04+.1*ss(t, 38.8, 43.7)); d.line([(0, 1560), (1080, 1560)])
    # door edge with light beneath
    d.line([(690, 1560), (690, 640), (1020, 640), (1020, 1560)]); d.oval(740, 1130, 12, w=7)
    d.poly([(696, 1541), (1014, 1541), (1014, 1556), (696, 1556)], WHITE); n = sum(t >= s for s in STEPS); last = STEPS[n-1] if n else 0
    x = 985-26*n; lift = 10*math.exp(-(t-last)*9) if n else 0
    if n: d.softpoly([(700, 1566), (1010, 1566), (900, 1800), (520, 1800)], WHITE, .18)
    for i, o in enumerate((-36, 30)): d.line([(x+o-20, 1549-(lift if (n+i) % 2 else 0)), (x+o+22, 1549-(lift if (n+i) % 2 else 0))], w=15)
    if t > 42.1: k = ss(t, 42.1, 42.9); d.softpoly([(1020, 640), (1020-150*k, 640), (1020-150*k, 1560), (1020, 1560)], WHITE, .8*k)
    # tally marks on the wall
    for g in range(4):
        for j in range(5):
            i = g*5+j; now = i >= 15
            if now and i-15 >= n: continue
            gx, gy = 120+(g % 2)*230, 700+(g//2)*190; k = eo(t, STEPS[i-15], STEPS[i-15]+.16) if now else 1
            if j < 4: d.line([(gx+j*34, gy), (gx+j*34+4, gy+110*k)], w=8)
            else: d.line([(gx-22, gy+96), (gx-22+150*k, gy+96-86*k)], w=8)
    j = 5*math.exp(-(t-last)*8) if n else 0
    sitting(d, 'boy', 290, 1555-j, 1.35, bow=.22, tremble=1.5+j, hd=dict(eyes='wide', brow=1, mouth='frown', look=.7))

def hug(d, t, k, a):
    """father kneeling, arms round the boy — drawn in chalk"""
    o = d.ink, d.alpha, d.bg; d.ink = WHITE; d.alpha = a; w = 10; c = d.c
    def part(p0, p1): return clamp((k-p0)/(p1-p0))
    def tr(pts, q):
        if q <= 0: return
        L = [0]; [L.append(L[-1]+math.dist(pts[i], pts[i+1])) for i in range(len(pts)-1)]; tot = L[-1]*q; out = [pts[0]]
        for i in range(len(pts)-1):
            if L[i+1] <= tot: out.append(pts[i+1])
            else: f = (tot-L[i])/(L[i+1]-L[i]); out.append((lerp(pts[i][0], pts[i+1][0], f), lerp(pts[i][1], pts[i+1][1], f))); break
        d.line(out, w=w)
    d.glow(560, 1330, 560, WHITE, .2*a*k)
    tr([(470, 1640), (470, 1560), (480, 1400)], part(0, .25)); tr([(470, 1560), (330, 1640), (230, 1640)], part(.1, .3)); tr([(470, 1560), (560, 1530), (570, 1640)], part(.1, .35))
    tr([(650, 1640), (655, 1560), (640, 1440)], part(.15, .4)); tr([(655, 1560), (690, 1640)], part(.2, .4))
    q = part(.35, .6)
    if q > 0:
        d.alpha = a*q; f = mix(o[2], WHITE, .12); head(d, 'boy', 612, 1352, 1.12, tilt=-.28, eyes='closed', mouth='smile', fill=f); head(d, 'man', 498, 1282, 1.12, tilt=.2, look=.3, eyes='closed', mouth='smile', fill=f); d.alpha = a
    tr([(482, 1418), (590, 1470), (700, 1455)], part(.5, .8)); tr([(482, 1418), (600, 1530), (705, 1510)], part(.55, .85)); tr([(641, 1452), (560, 1480), (440, 1440)], part(.6, .95))
    d.ink, d.alpha, d.bg = o

def L3(d, t):
    d.cam(540, 1180, 1.0+.1*ss(t, 46.8, 49)); on = ss(t, 46.95, 47.9); off = ss(t, 48.45, 48.95)
    d.line([(0, 1640), (1080, 1640)]); d.alpha = 1-.8*on; ph = clamp((t-43.7)/3.6); x = 560+330*ph; w = t*5.2; sw = 44*(1-on)
    d.ink = mix(d.bg, INK, 1-.8*on)
    man_stand(d, x, 1640, 1.15, hands=[(x-50+math.sin(w)*26, 1400), (x+96, 1312)], hd=dict(look=.9, cig=True, mouth='flat'), feet=[(x-6+math.sin(w)*sw, 1640-max(0, math.cos(w))*16), (x-6-math.sin(w)*sw, 1640-max(0, -math.cos(w))*16)], lean=.05); mug(d, x+96, 1312)
    bx = 250+40*ss(t, 44.2, 45.5); r = ss(t, 44.6, 45.5)-ss(t, 46.4, 46.9)*.8
    boy_stand(d, bx, 1640, 1.15, hands=[(bx+lerp(-46, 138, r), lerp(1510, 1350, r)), (bx+lerp(50, 142, r), lerp(1510, 1388, r))], lean=.14*r, bend=(-1, -1), hd=dict(look=.8, brow=.9, mouth='frown'))
    d.alpha = 1; d.ink = INK
    if on > 0 and off < 1: hug(d, t, clamp((t-46.95)/1.05), 1-off)
    if 0 < off < 1:
        rn = random.Random(8)
        for i in range(70): d.dot(300+rn.random()*430, 1230+rn.random()*400-off*rn.uniform(40, 220), rn.uniform(2, 5), WHITE, (1-off)*.9)

def L4(d, t):
    d.cam(560, 1010, 1.05+.1*ss(t, 49, 52), .01); d.glow(560, 980, 720, WHITE, .2); d.line([(-50, 1330), (1130, 1330)], w=15)
    glass(d, 560, 1318, 6.0, flower=True, w=15); tape(d, 560, 1318, 6.0, w=1.4)
    for x, r in ((250, .3), (300, 2.0), (845, 1.1)): d.line([(x+26*math.cos(r+j), 1306+18*math.sin(r+j)) for j in (0, 2, 3.8)], closed=True, w=6, fill=mix(d.bg, WHITE, .5), amp=.7)

def L5(d, t):
    d.cam(540, 1180, 1.14+.07*ss(t, 52, 55), 0); sheet(d, t, 10)
    for x, y, t0, r in ((640, 1395, 53.75, 46), (420, 1290, 54.3, 34), (760, 1255, 54.75, 26)):
        if t > t0:
            k = eo(t, t0, t0+.35); d.glow(x, y, r*2.0*k+1, (.35, .42, .5), .5); d.oval(x, y, r*k, r*.9*k, n=12, w=4, fill=(.72, .76, .78), a=.75)
        elif t > t0-.22: q = (t-t0+.22)/.22; d.oval(x, lerp(y-700, y, q*q), 9, 17, n=8, w=3, fill=WHITE)
    thumbs(d, t)

def S(d, t):
    k = ss(t, 55, 59.3); hb = max(0, math.sin((t-55)*2*math.pi*1.1))**6; d.cam(540, 960, 1.0+.38*k+.03*hb, .02*math.sin(t*.9), 3+6*ss(t, 55.1, 55.3)*(1-.5*k))
    for i in range(7):                                       # the room closing in
        r = 380+i*125-120*k-18*hb; rn = random.Random(i+int(t*8)*13); P = [(540+(r+rn.uniform(-9, 9))*math.cos(a/16*2*math.pi), 960+(r+rn.uniform(-9, 9))*1.3*math.sin(a/16*2*math.pi)) for a in range(16)]
        d.curve(P, closed=True, w=5+i*1.6, a=.16+.1*i*k)
    d.line([(540, 1240), (536, 1420), (250, 1900)], w=22); d.line([(536, 1420), (540, 2100)], w=22); d.line([(536, 1420), (830, 1900)], w=22)
    op = eo(t, 55.15, 55.5); s = 4.1; x, y = 540, 980
    head(d, 'man', x, y, s, brow=0, mouth='none', eyes='none', w=17)
    for sg in (-1, 1):
        ex, ey = x+sg*104, y-50; d.oval(ex, ey, 52+12*op, 46+24*op, n=12, w=12, fill=WHITE); d.dot(ex+math.sin(t*31)*2, ey+math.cos(t*27)*2, lerp(24, 10, op))
        d.line([(ex-sg*52, ey-112-22*op), (ex+sg*54, ey-84+14*op)], w=15)
        L = ss(t, 56.3+.3*(sg > 0), 57.6+.3*(sg > 0))
        if L > 0:
            d.line([(ex+sg*6, ey+70), (ex+sg*12, ey+70+190*L)], w=15, col=WHITE, a=.85); q = ((t*.9+.4*sg) % 1); d.oval(ex+sg*(7+7*q), ey+70+190*L*q+(160*q if L > .95 else 0), 13, 19, n=8, w=5, fill=WHITE)
    m = op*(1+.12*math.sin(t*34)); d.oval(x, y+160, 40+10*op, 8+44*m, n=10, w=13, fill=INK)

def K(d, t):
    u = t-59.3; d.cam(540, 1120, 1.08-.1*ss(t, 59.3, 62), 0, 14*math.exp(-(t-60.15)*7) if t > 60.15 else 0)
    d.glow(540, 1330, 900, LAMP, .3); d.line([(0, 1660), (1080, 1660)])
    k = ei(t, 59.65, 60.15); x = 540; hipy = lerp(1660-225, 1660-112, k); f = ss(t, 60.4, 61.6); tr = math.sin(t*37)*1.6
    feet = [(x-lerp(36, 190, k), 1660), (x+lerp(56, -140, k), 1660)]; s = 1.15
    c = d.c
    if k < .5: legs = feet
    sh = (x+lerp(6, 60, f)+tr, hipy-182+30*f)
    if k < .6:
        for ft, kb in zip(feet, (-1, -1)): limb(d, (x, hipy), ft, 120, kb)
    else:
        for o in (0, 46): d.line([(x, hipy), (x+50+o, 1658), (x-80+o, 1660)])
    d.curve([(x, hipy), ((x+sh[0])/2-10*f, (hipy+sh[1])/2), sh]); hc = (sh[0]+20+30*f, sh[1]-112+34*f); d.line([sh, (lerp(sh[0], hc[0], .4), lerp(sh[1], hc[1], .4))])
    head(d, 'man', hc[0], hc[1], s, look=.45, tilt=.1+.45*f, brow=1.1, eyes='wide' if t < 60.5 else 'closed', mouth='o' if t < 60.5 else 'frown', hatk=False, tear=ss(t, 60.3, 60.8)); 
    d.curve([(hc[0]-50, hc[1]-66), (hc[0]-20, hc[1]-88), (hc[0]+16, hc[1]-84), (hc[0]+42, hc[1]-68)], w=7)
    e = (sh[0]+lerp(66, 92, f), sh[1]+lerp(74, 62, f)); h = (sh[0]+lerp(120, 64, f), sh[1]+lerp(20, -8, f)); d.line([sh, e, h]); d.line([sh, (e[0]-20, e[1]+22), (h[0]+4, h[1]+30)])
    d.line([(h[0]-12, h[1]-52), (h[0]+62, h[1]-40), (h[0]+50, h[1]+44), (h[0]-22, h[1]+32)], closed=True, w=6, fill=PAPER)
    q = clamp((t-59.95)/.55); hx, hy = lerp(hc[0], 250, q), lerp(1200, 1642, q*q)-150*q*(1-q)
    if t < 59.95: hx, hy = hc[0], hc[1]-52
    hat(d, hx, hy, 1.1, rot=-2.2*q*(1-q)*1.5)
    ball(d, 890, 1610, 48, rot=.5)

def M(d, t):
    d.cam(560, lerp(1210, 1150, ss(t, 62, 67.8)), 1.3-.2*ss(t, 62, 67.8)); corner(d, t); d.softpoly([(700, -200), (1000, -200), (820, 1700), (330, 1700)], MOON, .12)
    hd = dict(brow=1.1, eyes='closed' if (t % 2.3) < 1.3 else 'dot', mouth='frown', look=.25, tear=1, talk=talk(t)*.8, hatk=False)
    sitting(d, 'man', 520, 1590, 1.2, bow=.42+.05*math.sin(t*1.6), tremble=2.4, hd=hd)
    d.line([(672, 1440), (739, 1452), (727, 1532), (659, 1520)], closed=True, w=6, fill=PAPER); hat(d, 300, 1625, 1.1, rot=-.06); ball(d, 890, 1612, 46, rot=.9)

def R(d, t):
    u = t-67.8; d.cam(540, 1000, 1.06-.06*ss(t, 67.8, 73)); hz = 1120; rn = random.Random(11)
    for i in range(46): d.dot(rn.random()*1080, rn.random()*860+60, rn.uniform(1.6, 3.8), WHITE, .35+.4*abs(math.sin(t*1.3+i)))
    d.glow(800, 420, 210, MOON, .4); d.oval(800, 420, 58, n=12, w=8, fill=MOON)
    d.curve([(-20, hz-10), (220, hz-50), (430, hz-6), (700, hz-44), (1100, hz-4)], w=8)
    d.line([(505, hz-8), (-60, 1960)]); d.line([(560, hz-8), (1140, 1960)])
    for i in range(5): a, b = (i/5)**2, ((i+.45)/5)**2; d.line([(lerp(533, 540, a), lerp(hz, 1900, a)), (lerp(533, 540, b), lerp(hz, 1900, b))], w=4+12*a, a=.7)
    lx, ly = 838, 1480; d.softpoly([(640, 905), (735, 905), (830, 1520), (400, 1520)], LAMP, .34); d.line([(lx, ly), (lx, 860), (690, 850)]); d.line([(646, 900), (668, 854), (712, 854), (732, 900)], closed=True, w=8, fill=WHITE); d.glow(690, 890, 150, WHITE, .5)
    k = clamp(u/3.0); stop = ss(t, 70.6, 70.9); s = lerp(1.18, .98, k); y = lerp(1560, 1440, k); x = 590; w = t*6.5; sw = (1-stop)*26*s
    f = [(x-14*s+6*stop, y-max(0, math.sin(w))*18*s*(1-stop)), (x+14*s, y-max(0, -math.sin(w))*18*s*(1-stop))]
    tb = ss(t, 71.1, 71.5)*(1-ss(t, 72.3, 72.6))
    boy_stand(d, x+math.sin(w)*3*(1-stop), y, s, hands=[(x-46*s, y-112*s+math.sin(w)*6*(1-stop)), (x+46*s, y-112*s-math.sin(w)*6*(1-stop))], feet=f, bag=True, hd=dict(backview=tb < .5, look=-.95, brow=.9, mouth='frown', tilt=-.06*ss(t, 67.8, 70)))

def Z(d, t): pass

SC = [('A', A, DAY), ('B', B, mix(DAY, (.50, .44, .48), .25)), ('C', C, mix(DAY, NIGHT, .25)), ('P', P, DAY), ('E', E, None), ('F', F, None), ('G', G, NIGHT), ("H", Hs, NIGHT), ('I', I_, NIGHT), ('L1', L1, NIGHT), ('L2', L2, mix(DAY, WHITE, .18)),
      ('L3', L3, mix(DAY, WHITE, .14)), ('L4', L4, mix(DAY, WHITE, .10)), ('L5', L5, NIGHT), ('S', S, NIGHT), ('K', K, mix(NIGHT, INK, .12)), ('M', M, mix(NIGHT, INK, .08)), ('R', R, mix(NIGHT, INK, .22)), ('Z', Z, INK)]

# ---------- words on screen ----------
SUBS = [(4.55, 6.3, 'شسويت؟!'), (22.85, 23.7, 'بابا؟'), (24.0, 26.6, 'جبتلك شي وياي...'), (27.95, 28.95, 'وين رحت؟!'),
        (33.6, 34.75, 'بابا...'), (34.85, 38.5, 'من تقرا هاي الرسالة، أكون آني رحت.'), (39.0, 41.85, 'كل صبح چنت أعد خطواتك...'), (41.9, 43.5, 'قبل لا تنفتح الباب.'),
        (44.25, 46.8, 'ما ردت منك أي شي...'), (46.98, 48.8, 'بس حضن واحد.'), (49.35, 51.6, 'سامحني لأن كسرت الگلاص.'), (52.25, 54.7, 'بعدني أحبك.'), (63.2, 67.3, 'ارجع للبيت... الله يخليك، ارجع.')]
CARDS = [(.35, 2.2, '٧:٠٠ الصبح'), (20.95, 22.9, '٩:٤٠ بالليل')]

def grain():
    rn = np.random.RandomState(4); g = np.zeros((H//4, W//4)); 
    for s, a in ((1, .5), (6, .9), (24, 1.1)):
        n = rn.rand(H//4//s+2, W//4//s+2)-.5; im = Image.fromarray(n.astype('f')).resize((W//4, H//4), Image.BICUBIC); g += np.asarray(im)*a
    g = np.asarray(Image.fromarray(g.astype('f')).resize((W, H), Image.BICUBIC))+(rn.rand(H, W)-.5)*.7
    yy, xx = np.mgrid[0:H, 0:W]; v = ((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2
    return (1+g*.045)*(1-.34*np.clip(v, 0, 1)**1.3)
GR = None

def frame(i):
    global GR
    if GR is None: GR = grain().astype('f')[..., None]
    t = i/FPS; surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    nm, fn, bg = [s for s in SC if CUT[s[0]] <= t][-1]
    if nm == 'E': bg = mix(mix(DAY, NIGHT, .15), NIGHT, .55*ss(t, 12.55, 12.9))
    if nm == 'F': bg = mix(DAY, NIGHT, ss(t, 17.3, 19.0))
    pt = int(t*12)/12 if nm in 'ACEGHKMR' else t                 # characters animate on twos
    d = D(surf, t, bg); fn(d, t if nm != 'R' else t)
    c = d.c; c.identity_matrix()
    for a, b, s in CARDS:
        if a <= t <= b: al = ss(t, a, a+.25)*(1-ss(t, b-.3, b)); ts = text_surf(s, 'playpen', 62, WHITE, 700, .55, True); put(c, ts, 540-ts[1]/2, 330, al)
    for a, b, s in SUBS:
        if a <= t <= b:
            al = ss(t, a, a+.12)*(1-ss(t, b-.15, b)); sz = 92 if s == 'شسويت؟!' else 64; ts = text_surf(s, 'playpen', sz, WHITE, 700, .7, True)
            if ts[1] > 1000: ts = text_surf(s, 'playpen', int(sz*940/ts[1]), WHITE, 700, .7, True)
            y = 470 if nm in ('H', 'L2', 'M') else 1500
            if nm in ('L1', 'L5'):                     # keep it readable over white paper
                w2, h2 = ts[1]/2-4, 62; c.new_path(); r_ = 40
                for cx, cy, a0 in ((540+w2-r_, y-h2+r_, -90), (540+w2-r_, y+h2-r_, 0), (540-w2+r_, y+h2-r_, 90), (540-w2+r_, y-h2+r_, 180)): c.arc(cx, cy, r_, math.radians(a0), math.radians(a0+90))
                c.close_path(); c.set_source_rgba(*INK, .82*al); c.fill()
            put(c, ts, 540-ts[1]/2, y-ts[2]/2, al)
    if t >= CUT['Z']:
        for s, y, a, sz, f, rtl, col in (('احضنه اليوم...', 800, 73.5, 92, 'playpen', True, WHITE), ('قبل لا يصير رسالة.', 950, 74.5, 92, 'playpen', True, WHITE), ('Hug him today, before he becomes a letter.', 1130, 75.2, 54, 'caveat', False, (.62, .70, .78))):
            ts = text_surf(s, f, sz, col, 700, 0, rtl); put(c, ts, 540-ts[1]/2, y-ts[2]/2, ss(t, a, a+.5)*(1-ss(t, 76.6, 77)))
    f = max(ss(t, 11.45, 11.68)*(t < 11.7), (1-ss(t, 11.7, 12.0))*(t >= 11.7)*(t < 12.1), ss(t, 20.45, 20.7)*(t < 20.7), (1-ss(t, 20.7, 21.0))*(20.7 <= t < 21.1), ss(t, 61.7, 62)*(t < 62), (1-ss(t, 62, 62.4))*(62 <= t < 62.5), ss(t, 67.4, 67.8)*(t < 67.8), (1-ss(t, 67.8, 68.3))*(67.8 <= t < 68.4), ss(t, 72.5, 73)*(t < 73))
    if f > 0: c.set_source_rgba(*INK, f); c.paint()
    if 3.47 <= t < 3.53: c.set_source_rgba(1, 1, 1, .25); c.paint()
    wf = 0
    for s in (38.8, 43.7, 49.0, 52.0): wf = max(wf, math.exp(-(t-s)*9) if t >= s and t-s < .5 else 0)
    if wf: c.set_source_rgba(*WHITE, .55*wf); c.paint()
    surf.flush(); a = np.ndarray((H, surf.get_stride()//4, 4), np.uint8, surf.get_data())[:, :W, :3].astype('f')
    return np.clip(a*GR+np.random.RandomState(i).randint(0, 2, (H, W, 1)), 0, 255).astype(np.uint8)[..., ::-1]

def _b(i): return frame(i).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[3:]]; n = len(ts); cols = min(n, 6); rows = -(-n//cols); th = (360, 640); im = Image.new('RGB', (cols*th[0], rows*th[1]))
        with Pool(4) as p: fr = p.map(frame, [round(x*FPS) for x in ts])
        for j, f in enumerate(fr): im.paste(Image.fromarray(f).resize(th, Image.LANCZOS), (j % cols*th[0], j//cols*th[1]))
        im.save(sys.argv[2])
    else:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(_b, range(int(DUR*FPS)), chunksize=6): ff.stdin.write(b)
        ff.stdin.close(); sys.exit(ff.wait())
