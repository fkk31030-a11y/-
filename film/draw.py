"""Hand-drawn stick-figure engine: boiling ink lines on a grey-blue wall."""
import cairo, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
W, H = 1080, 1920
INK = (12/255, 13/255, 16/255)
DAY = (115/255, 136/255, 155/255)
NIGHT = (70/255, 88/255, 108/255)
PAPER = (228/255, 229/255, 222/255)
WHITE = (.95, .96, .96)
FONTS = os.environ.get('FILM_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, k): return a+(b-a)*k
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def ss(t, a, b):
    k = clamp((t-a)/(b-a)) if b != a else float(t >= a); return k*k*(3-2*k)
def eo(t, a, b): k = clamp((t-a)/(b-a)); return 1-(1-k)**3
def ei(t, a, b): k = clamp((t-a)/(b-a)); return k**3
def back(t, a, b):
    k = clamp((t-a)/(b-a)); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2

def crom(pts, closed):
    n = len(pts); out = []
    for i in range(n if closed else n-1):
        g = (lambda j: pts[j % n]) if closed else (lambda j: pts[max(0, min(n-1, j))])
        p0, p1, p2, p3 = g(i-1), g(i), g(i+1), g(i+2)
        out.append((p1, (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6),
                    (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6), p2))
    return out

class D:
    def __init__(s, surf, t, bg):
        s.c = cairo.Context(surf); s.t = t; s.bg = bg; s.n = 0; s.boil = int(t*8) % 5
        s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
        s.ink = INK; s.alpha = 1; s.w = 10; s.amp = 1.9
        s.c.set_source_rgb(*bg); s.c.paint()
    def cam(s, x=540, y=960, z=1, r=0, shake=0):
        rn = random.Random(int(s.t*24)*7+1)
        s.c.identity_matrix(); s.c.translate(540+rn.uniform(-1, 1)*shake, 960+rn.uniform(-1, 1)*shake)
        s.c.rotate(r+rn.uniform(-1, 1)*shake*.0006); s.c.scale(z, z); s.c.translate(-x, -y)
    def path(s, pts, closed=False, sharp=False, amp=None):
        """resample + wobble, then smooth"""
        s.n += 1; rn = random.Random(s.n*131+s.boil*7919); a = s.amp if amp is None else amp
        P = []
        m = len(pts)
        for i in range(m if closed else m-1):
            p, q = pts[i], pts[(i+1) % m]; L = math.dist(p, q); k = max(1, int(L/70)) if sharp else 1
            for j in range(k): P.append((lerp(p[0], q[0], j/k), lerp(p[1], q[1], j/k), j == 0))
        if not closed: P.append((*pts[-1], True))
        Q = [(x+rn.uniform(-a, a), y+rn.uniform(-a, a)) for x, y, _ in P]
        c = s.c; c.new_path(); c.move_to(*Q[0])
        if sharp:
            # smooth inside each side, keep the corners
            for i in range(1, len(Q)): c.line_to(*Q[i])
            if closed: c.close_path()
        else:
            for p1, b, d, e in crom(Q, closed): c.curve_to(*b, *d, *e)
    def line(s, pts, w=None, col=None, closed=False, fill=None, sharp=True, a=None, amp=None):
        s.path(pts, closed, sharp, amp); al = s.alpha if a is None else a
        if fill is not None:
            s.c.set_source_rgba(*fill, al); s.c.fill_preserve()
        if w == 0: s.c.new_path(); return
        s.c.set_source_rgba(*(col or s.ink), al); s.c.set_line_width(w or s.w); s.c.stroke()
    def curve(s, pts, **k): s.line(pts, sharp=False, **k)
    def oval(s, x, y, rx, ry=None, rot=0, n=12, **k):
        ry = ry or rx; cr, sr = math.cos(rot), math.sin(rot); P = []
        for i in range(n):
            a = i/n*2*math.pi; u, v = rx*math.cos(a), ry*math.sin(a); P.append((x+u*cr-v*sr, y+u*sr+v*cr))
        s.line(P, closed=True, sharp=False, **k)
    def dot(s, x, y, r, col=None, a=None):
        s.c.new_path(); s.c.arc(x, y, r, 0, 7); s.c.set_source_rgba(*(col or s.ink), s.alpha if a is None else a); s.c.fill()
    def poly(s, pts, col, a=1, blur=0):
        s.c.new_path(); [s.c.line_to(*p) for p in pts]; s.c.close_path(); s.c.set_source_rgba(*col, a); s.c.fill()
    def softpoly(s, pts, col, a):
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        for k in (1.06, 1.03, 1.0, .97): s.poly([(cx+(x-cx)*k, cy+(y-cy)*k) for x, y in pts], col, a/4)
    def glow(s, x, y, r, col, a):
        g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(.45, *col, a*.38); g.add_color_stop_rgba(1, *col, 0)
        s.c.set_source(g); s.c.new_path(); s.c.arc(x, y, r, 0, 7); s.c.fill()

def ik(a, b, l1, l2, bend):
    dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1e-6
    if d > (l1+l2)*.999: k = (l1+l2)*.999/d; b = (a[0]+dx*k, a[1]+dy*k); dx *= k; dy *= k; d *= k
    d = max(d, abs(l1-l2)+1); A = math.acos(clamp((l1*l1+d*d-l2*l2)/(2*l1*d), -1, 1)); th = math.atan2(dy, dx)+bend*A
    return (a[0]+l1*math.cos(th), a[1]+l1*math.sin(th)), b

def limb(d, a, b, l, bend, w=None, col=None):
    e, b = ik(a, b, l, l, bend); d.line([a, e, b], w=w, col=col, amp=1.2); return b

MAN = dict(hr=72, hv=80, neck=34, torso=158, arm=84, leg=104)
BOY = dict(hr=58, hv=62, neck=18, torso=92, arm=56, leg=60)

def hat(d, x, y, s=1, rot=0, w=None, fill=None):
    """x,y = centre of brim"""
    c = d.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    w = (w or d.w)/s; f = fill or d.bg
    d.curve([(-60, -4), (-46, -52), (-16, -76), (2, -66), (22, -80), (50, -58), (66, -4)], w=w, fill=f)
    d.curve([(-4, -66), (6, -62), (16, -56)], w=w)
    d.oval(2, 2, 108, 19, n=14, w=w, fill=f); c.restore()

def smoke(d, x, y, t, s=1, a=1):
    P = [(x+s*(8+i*12+math.sin(t*3.2+i*1.1)*(4+i*1.1)), y-s*i*13) for i in range(7)]
    d.curve(P, w=6*s, a=a*.9)

def head(d, kind, x, y, s=1, look=0, tilt=0, brow=0, mouth='flat', talk=0, eyes='dot', cig=False, hatk=True, tear=0, backview=False, w=None, fill=None, col=None):
    """brow: -1 angry .. 1 sad. look: -1..1 horizontal face turn"""
    K = MAN if kind == 'man' else BOY; c = d.c; c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); W_ = (w or d.w)/s
    oldink = d.ink; d.ink = col or d.ink
    f = d.bg if fill is None else fill
    d.oval(0, 0, K['hr'], K['hv'], w=W_, fill=f)
    if not backview:
        o = look*24; ey = 2 if kind == 'man' else -4; gap = 25 if kind == 'man' else 21
        for sg in (-1, 1):
            ex = o+sg*gap
            if eyes == 'dot': d.dot(ex, ey, 6.6)
            elif eyes == 'closed': d.curve([(ex-10, ey), (ex, ey+6), (ex+10, ey)], w=W_*.6)
            elif eyes == 'wide': d.oval(ex, ey, 13, 15, n=8, w=W_*.5, fill=WHITE); d.dot(ex, ey, 4)
            if brow: d.line([(ex-sg*13, ey-16-brow*6), (ex+sg*14, ey-16+brow*6)], w=W_*.7, amp=1)
        my = 40 if kind == 'man' else 30
        if talk > .12: d.oval(o, my, 15, 4+15*talk, n=8, w=W_*.7, fill=INK if col is None else None)
        elif mouth == 'flat': d.line([(o-26, my+2), (o+24, my-2)], w=W_*.8, amp=1)
        elif mouth == 'frown': d.curve([(o-20, my+8), (o, my-3), (o+20, my+8)], w=W_*.8)
        elif mouth == 'smile': d.curve([(o-20, my-3), (o, my+7), (o+20, my-3)], w=W_*.8)
        elif mouth == 'o': d.oval(o, my+2, 9, 11, n=8, w=W_*.7)
        if tear:
            for sg, ph in ((-1, 0), (1, .5)):
                k = (d.t*.8+ph) % 1; d.oval(o+sg*gap, ey+14+k*52, 5, 8, n=6, w=W_*.25, fill=WHITE, a=tear*(1-k*.6))
        if cig:
            d.line([(o+(14 if talk > .12 else 24), my-1), (o+66, my+10)], w=W_*1.3, amp=.6); smoke(d, o+74, my, d.t)
    if kind == 'boy':
        d.curve([(-52, -30), (-34, -66), (-8, -50), (6, -78), (20, -52), (44, -62), (52, -28)], w=W_)
    if kind == 'man' and hatk: hat(d, 0, -46, 1, 0, W_, f)
    d.ink = oldink; c.restore()

def person(d, kind, hip, feet, hands, lean=0, bend=(1, -1), kb=(-1, -1), s=1, hd=None, w=None, col=None, crouch=0, bag=False):
    K = MAN if kind == 'man' else BOY
    T = K['torso']*s; sh = (hip[0]+lean*T, hip[1]-T*math.sqrt(max(0, 1-lean*lean)))
    for f, k in zip(feet, kb): limb(d, hip, f, max(K['leg']*s, math.dist(hip, f)/2*1.004), k, w, col)
    d.curve([sh, ((sh[0]+hip[0])/2-3, (sh[1]+hip[1])/2), hip], w=w, col=col)
    hc = (sh[0]+lean*K['neck']*s*2, sh[1]-(K['neck']+K['hv'])*s)
    d.line([sh, (lerp(sh[0], hc[0], .5), lerp(sh[1], hc[1], .4))], w=w, col=col)
    if bag: d.line([(sh[0]-34, sh[1]+6), (sh[0]+34, sh[1]+6), (sh[0]+38, sh[1]+84), (sh[0]-38, sh[1]+84)], closed=True, fill=INK, w=w)
    ends = [limb(d, (sh[0], sh[1]+6*s), h, K['arm']*s, b, w, col) for h, b in zip(hands, bend) if h]
    h = dict(hd or {}); off = h.pop('off', (0, 0))
    head(d, kind, hc[0]+off[0], hc[1]+off[1], s, w=w, col=col, **h); return sh, hc, ends

def sitting(d, kind, x, y, s=1, flip=1, bow=0, hd=None, tremble=0, w=None):
    """on the floor hugging the knees"""
    K = MAN if kind == 'man' else BOY; c = d.c; c.save(); rn = random.Random(int(d.t*12)); c.translate(x+rn.uniform(-1, 1)*tremble, y); c.scale(flip*s, s)
    T, L = K['torso']*1.18, K['leg']*(1.28 if kind == 'boy' else 1.12)
    sh = (T*.2, -T*.98); knee = (L*.74, -L*.98); foot = (L*1.12, 0)
    d.curve([(0, 0), (-T*.1, -T*.5), sh], w=w)
    d.line([(4, 0), (knee[0]+22, knee[1]+6), (foot[0]+24, 0), (foot[0]+50, -2)], w=w); d.line([(0, 0), knee, foot, (foot[0]+26, 0)], w=w)
    h = dict(hd or {}); hx, hy = sh[0]+K['hr']*.5+bow*K['hr']*.35, sh[1]-K['hv']*(.98-bow*.3)
    hand = (lerp(knee[0], foot[0], .5)+16, lerp(knee[1], foot[1], .5)); d.line([sh, (sh[0]+T*.06, sh[1]+T*.5), hand], w=w)
    c.save(); head(d, kind, hx, hy, 1, tilt=.12+bow*.42, w=w, **h); c.restore(); c.restore()

def mug(d, x, y, s=1):
    d.oval(x-4*s, y, 15*s, 17*s, w=8*s, n=8); d.line([(x+8*s, y-32*s), (x+70*s, y-32*s), (x+66*s, y+30*s), (x+12*s, y+30*s)], closed=True, fill=INK, w=8*s)

def ball(d, x, y, r=48, rot=0, sq=0):
    c = d.c; c.save(); c.translate(x, y); c.scale(1+sq, 1-sq); c.rotate(rot); d.oval(0, 0, r, w=8, fill=WHITE)
    P = [(r*.36*math.sin(i*2*math.pi/5), -r*.36*math.cos(i*2*math.pi/5)) for i in range(5)]
    d.line(P, closed=True, fill=INK, w=3, amp=.6)
    for i in range(5):
        a = i*2*math.pi/5; d.line([P[i], (r*.72*math.sin(a), -r*.72*math.cos(a))], w=4, amp=.5)
        d.line([(r*.95*math.sin(a+b), -r*.95*math.cos(a+b)) for b in (-.25, .25)]+[(r*.72*math.sin(a), -r*.72*math.cos(a))], closed=True, fill=INK, w=2, amp=.4)
    c.restore()

def glass(d, x, y, s=1, rot=0, cracked=0, flower=False, w=None):
    c = d.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); w = (w or 7)/s
    if flower:
        d.curve([(4, -6), (0, -60), (10, -120)], w=w)
        for i in range(6):
            a = i*math.pi/3; d.oval(10+17*math.cos(a), -138+17*math.sin(a), 10, n=7, w=w*.6, fill=WHITE)
        d.dot(10, -138, 8); d.curve([(2, -72), (26, -92), (34, -84), (2, -66)], w=w*.7)
    d.line([(-26, -68), (-20, 0), (20, 0), (26, -68)], w=w, fill=mix(d.bg, WHITE, .35), a=.55); d.line([(-26, -68), (-20, 0), (20, 0), (26, -68)], w=w, amp=.8)
    d.oval(0, -68, 26, 5, n=8, w=w*.8)
    c.restore()

_f = {}
def font(name, size, wght=None):
    k = (name, size, wght)
    if k not in _f:
        f = ImageFont.truetype(f'{FONTS}/{name}.ttf', size, layout_engine=ImageFont.Layout.RAQM)
        if wght: f.set_variation_by_axes([wght])
        _f[k] = f
    return _f[k]
_tx = {}
def text_surf(txt, fn, size, col, wght=None, shadow=0, rtl=False):
    k = (txt, fn, size, col, wght, shadow)
    if k in _tx: return _tx[k]
    f = font(fn, size, wght); kw = dict(direction='rtl', language='ar') if rtl else {}
    x0, y0, x1, y1 = f.getbbox(txt, **kw); pad = 30
    im = Image.new('L', (int(x1-x0)+2*pad, int(y1-y0)+2*pad), 0); ImageDraw.Draw(im).text((pad-x0, pad-y0), txt, font=f, fill=255, **kw)
    a = np.asarray(im, float)/255; rgb = np.zeros(a.shape+(3,)); A = a.copy(); rgb[:] = 0
    if shadow:
        from PIL import ImageFilter
        st = Image.new('L', im.size, 0); ImageDraw.Draw(st).text((pad-x0, pad-y0), txt, font=f, fill=255, stroke_width=5, stroke_fill=255, **kw)
        b = np.asarray(st.filter(ImageFilter.GaussianBlur(5)), float)/255*shadow
        A = a+b*(1-a)
    rgb = a[..., None]*np.array(col)
    buf = np.zeros(a.shape+(4,), np.uint8); buf[..., 0] = rgb[..., 2]*255; buf[..., 1] = rgb[..., 1]*255; buf[..., 2] = rgb[..., 0]*255; buf[..., 3] = A*255
    su = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, a.shape[1], a.shape[0], a.shape[1]*4)
    _tx[k] = (su, a.shape[1], a.shape[0], x0-pad, y0-pad, f.getlength(txt, **kw)); return _tx[k]
def put(c, ts, x, y, a=1, clip=None):
    c.save(); c.set_source_surface(ts[0], x, y)
    if clip is not None: c.rectangle(x, y-50, 30+(ts[1]-60)*clip, ts[2]+100); c.clip()
    c.paint_with_alpha(a); c.restore()
