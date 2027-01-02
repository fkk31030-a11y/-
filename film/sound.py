"""Score (sampled piano + cello) + CC0 foley + voice -> mix.wav.  python3 sound.py <assets dir> out.wav"""
import sys, subprocess, glob, math, re
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR = 48000, 77.0; AS, OUT = sys.argv[1:3]; MG = 1.0; N = int(SR*DUR); C = {}
def load(p):
    if p not in C:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; C[p] = np.frombuffer(r, np.float32).astype(float)
    return C[p]
def fx(n):
    g = [x for x in glob.glob(f'{AS}/sfx/**/{n}', recursive=True)]; assert g, n; x = load(g[0]); return x/(abs(x).max()+1e-9)
def rate(x, r): return np.interp(np.arange(0, len(x)-1, r), np.arange(len(x)), x)
def filt(x, f, k): return sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def db(v): return 10**(v/20)
class Bus:
    def __init__(s): s.b = np.zeros((N+SR*8, 2))
    def add(s, x, t, g=0, pan=0, fi=.002, fo=.02):
        x = x.copy(); a, b = int(fi*SR), int(fo*SR)
        if a: x[:a] *= np.linspace(0, 1, a)[:len(x[:a])]
        if b: b = min(b, len(x)); x[-b:] *= np.linspace(1, 0, b)
        i = max(0, int(t*SR)); x = x[:len(s.b)-i]; th = (pan+1)*math.pi/4
        s.b[i:i+len(x), 0] += x*db(g)*math.cos(th)*1.414; s.b[i:i+len(x), 1] += x*db(g)*math.sin(th)*1.414
def verb(b, sec, wet, lp=5000, pre=.02):
    rn = np.random.RandomState(2); n = int(sec*SR); e = np.exp(-6.9*np.arange(n)/n); out = b.copy()
    for c in (0, 1):
        ir = filt(rn.randn(n)*e, lp, 'low'); ir = filt(ir, 160, 'high'); ir /= np.sqrt((ir**2).sum()); p = int(pre*SR); out[p:, c] += fftconvolve(b[:, c], ir)[:len(b)-p]*wet
    return out
# ---- instruments
NM = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(s): m = re.match(r'([A-G])([#bs]?)(\d)', s); return 12*(int(m[3])+1)+NM[m[1]]+{'#': 1, 's': 1, 'b': -1, '': 0}[m[2]]
def bank(pat): return {midi(re.match(r'([A-G][#s]?\d)', p.split('/')[-1])[1]): p for p in glob.glob(pat) if re.match(r'[A-G][#s]?\d(v4)?\.', p.split('/')[-1])}
PB, CB = bank(f'{AS}/smp/dl/p/package/audio/*.ogg'), bank(f'{AS}/smp/dl/c/package/*.mp3')
def note(B, n, norm):
    m = midi(n) if isinstance(n, str) else n; k = min(B, key=lambda q: abs(q-m)); x = load(B[k]); i = np.argmax(abs(x) > .02*abs(x).max()); return rate(x[i:], 2**((m-k)/12))*(1/(abs(x).max()+1e-9) if norm else 4)
pno, cel, sfx, amb, vo = Bus(), Bus(), Bus(), Bus(), Bus()
rn = np.random.RandomState(7)
def P(n, t, v=-12, d=5): x = filt(note(PB, n, True), 3600, 'low')[:int(d*SR)]; pno.add(x, t+rn.uniform(-.012, .012), v+rn.uniform(-1, 1), (midi(n)-60)/50, .003, min(1.2, d*.4))
def Ce(n, t, d, v=-16, fi=.35):
    x = note(CB, n, True); hop = int(1.5*SR); body = x[int(.25*SR):]
    if len(body) < d*SR:                           # overlap the sustain to hold long notes
        L = min(len(body), int(2.6*SR)); seg = body[:L]; f = int(L*.4); out = np.zeros(int(d*SR)+L); w = np.ones(L); w[:f] = np.sin(np.linspace(0, math.pi/2, f)); w[-f:] = np.cos(np.linspace(0, math.pi/2, f)); i = 0
        while i < d*SR: out[i:i+L] += seg*w; i += L-f
        body = out
    k = int(d*SR); body = body[:k]; cel.add(filt(body, 2600, 'low'), t, v, -.15, min(fi, d/2), min(.9, d*.4))
def arp(t, notes, step, v): [P(n, t+i*step, v-(0 if i == 0 else 3)) for i, n in enumerate(notes)]
# morning
for n, t, v in (('D4', .3, -17), ('A4', 1.1, -20), ('F4', 1.9, -18)): P(n, t, v)
Ce('D2', 2.4, 6.5, -21, 2); Ce('Ds2', 6.9, 2.05, -17, .9); Ce('A3', 6.9, 2.05, -25, 1.4); P('D2', 4.35, -12); P('Ds2', 6.9, -12)
# corner
for n, t, v in (('D3', 13.1, -17), ('F4', 13.2, -15), ('E4', 14.0, -17), ('D4', 14.8, -17), ('A3', 15.6, -19)): P(n, t, v)
q = .415
arp(16.3, ['D3', 'A3', 'D4', 'F4', 'A4'], q, -17); arp(18.4, ['Bb2', 'F3', 'Bb3', 'D4', 'F4'], q, -17)
# the father comes back: almost hopeful
arp(22.3, ['F3', 'C4', 'F4', 'A4', 'C5'], .5, -18); arp(24.7, ['C3', 'G3', 'C4', 'E4', 'G4'], .5, -18); P('D3', 27.3, -18); P('A4', 27.9, -21); P('E4', 30.4, -20); P('D3', 32.3, -17)
# the letter, bars of 3.333 s
bar = 10/3; e = bar/8
CH = [('D3', 'A3', 'D4', 'F4'), ('Bb2', 'F3', 'Bb3', 'D4'), ('G2', 'D3', 'G3', 'Bb3'), ('C3', 'G3', 'C4', 'E4'), ('F2', 'C4', 'F4', 'A4'), ('Bb2', 'F3', 'Bb3', 'F4'), ('A2', 'E3', 'A3', 'D4')]
for b, c in enumerate(CH):
    t = 33.4+b*bar
    for i, k in enumerate((0, 1, 2, 3, 2, 1, 2, 3)):
        if t+i*e < 54.9: P(c[k], t+i*e, (-18 if i else -14)+(b > 2)*1)
for n, t, d, v in (('D2', 33.4, 3.3, -27), ('Bb2', 36.73, 3.3, -26), ('G2', 40.07, 3.3, -25), ('C3', 43.4, 3.3, -24), ('A3', 46.73, 1.7, -19), ('C4', 48.4, 1.7, -19), ('D4', 50.07, 2.2, -19), ('Bb3', 52.2, 1.3, -20), ('A3', 53.4, 1.7, -21), ('F2', 46.73, 3.3, -24), ('Bb2', 50.07, 3.3, -24)): Ce(n, t, d, v)
# shock: one low note
Ce('D2', 55.05, 4.6, -18, .1); Ce('Ds3', 55.6, 3.9, -27, 2.5); P('D2', 55.05, -8, 7)
# collapse + plea
for b, c in enumerate([('Bb2', 'F3', 'D4', 'F4'), ('F2', 'C4', 'F4', 'A4'), ('C3', 'G3', 'C4', 'E4')]):
    t = 60.2+b*bar*.78
    for i, k in enumerate((0, 1, 2, 3, 2, 1)): P(c[k], t+i*.433, -13 if i == 0 else -17)
for n, t, d, v in (('D4', 60.2, 1.4, -15), ('F4', 61.5, 1.5, -15), ('E4', 62.8, 1.3, -16), ('C4', 64.0, 1.5, -18), ('D4', 65.4, 2.6, -18), ('Bb2', 60.2, 2.6, -19), ('F2', 62.8, 2.6, -20), ('C3', 65.4, 2.6, -20)): Ce(n, t, d, v)
for n, t, v in (('D3', 68.2, -14), ('A3', 68.7, -18), ('F4', 69.2, -15), ('E4', 70.2, -16), ('D4', 71.2, -16), ('Bb2', 71.3, -17), ('A3', 72.3, -18), ('D2', 73.5, -14), ('F4', 73.6, -16), ('A4', 74.5, -19), ('D5', 75.2, -21)): P(n, t, v, 7)
# ---- foley
def loop(x, d, xf=.6):
    f = int(xf*SR); out = np.zeros(int(d*SR)+len(x)); w = np.ones(len(x)); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f); i = 0
    while i < d*SR: out[i:i+len(x)] += x*w; i += len(x)-f
    return out[:int(d*SR)]
def step(t, i, g, kind='wood', pan=0): sfx.add(filt(fx(f'footstep_{kind}_00{i%5}.mp3'), 2600, 'low'), t, g, pan); sfx.add(filt(rate(fx(f'footstep0{i%10}.mp3'), .8), 900, 'low'), t, g-2, pan)
amb.add(loop(fx('bird-1.mp3'), 4.3), 0, -31, .4, .2, .1); amb.add(loop(fx('bird-3.mp3'), 2.6), 1.2, -35, -.4, .3, .3)
for i, t in enumerate((.35, .78, 1.2, 1.62)): step(t, i, -13+i*2, pan=-.2)
sfx.add(rate(fx('creak2.mp3'), .72), 1.93, -15, -.2); sfx.add(fx('doorOpen_1.mp3'), 1.9, -11, -.2)
for n, g, r in (('031-glass-break.wav', -5, 1), ('032-glass-break.wav', -6, .93), ('impactGlass_heavy_002.mp3', -9, 1)): sfx.add(rate(fx(n), r), 3.47, g, .3)
for t, n in ((3.62, 0), (3.74, 3), (3.9, 1)): sfx.add(fx(f'impactGlass_light_00{n}.mp3'), t, -19, .35)
sfx.add(filt(fx('020-hit-low.wav'), 400, 'low'), 4.32, -7)
w4 = filt(loop(fx('wind-4.mp3'), 2.0), 500, 'low'); sfx.add(w4*np.linspace(.1, 1, len(w4))**2, 6.9, 2, 0, .3, .03)
sfx.add(rate(fx('cloth1.mp3'), .7), 7.85, -14); sfx.add(fx('whoosh.ogg'), 8.55, -14)
for i, t in enumerate((9.0, 9.72, 10.44)):           # only heard, never shown
    sfx.add(filt(rate(fx(f'impactPunch_heavy_00{i}.mp3'), .75), 900, 'low'), t, -3); sfx.add(filt(fx(f'02{i}-hit-low.wav') if i else fx('019-hit-low.wav'), 220, 'low'), t, -5); sfx.add(fx(f'impactGlass_light_00{i+1}.mp3'), t+.03, -17, .1)
step(11.9, 1, -12, pan=-.5); step(12.3, 2, -14, pan=-.7)
sfx.add(rate(fx('doorClose_4.mp3'), .8), 12.84, -1, -.4); sfx.add(filt(fx('151-door-close.wav'), 1800, 'low'), 12.85, -4, -.4); sfx.add(filt(fx('021-hit-low.wav'), 250, 'low'), 12.86, -8)
pw = fx('165-pencil-write.wav')[:int(3.1*SR)]; sfx.add(pw, 16.35, -17, -.2, .2, .15)
t, g = 16.3, .5
while t < 20.5: sfx.add(filt(fx('clock_tick-4.mp3'), 5000, 'low'), t, -16, -.4); t += g; g = max(.16, g*.9)
amb.add(loop(fx('crickets-2.mp3'), 15.0), 18.3, -31, .3, 1.8, .4); amb.add(loop(filt(fx('wind-4.mp3'), 900, 'low'), 6.4), 27.0, -17, .2, .6, .8)
step(20.85, 3, -19); step(21.2, 1, -18); sfx.add(rate(fx('creak1.mp3'), .55), 21.35, -14, -.2); sfx.add(fx('148-door-open.wav'), 21.3, -14, -.2)
amb.add(filt(fx('cloth2.mp3'), 3000, 'low'), 24.35, -18)
t, per, g = 28.95+.33, .5, -4
for i in range(7): sfx.add(filt(rate(fx(f'impactSoft_medium_00{i%5}.mp3'), .8), 1500, 'low'), t, g, -.3+i*.08); sfx.add(filt(fx(f'impactPunch_medium_00{i%5}.mp3'), 500, 'low'), t, g-6, -.3+i*.08); t += per; per *= .68; g -= 4
sfx.add(rate(fx('paper-3.mp3'), .9), 32.25, -12, -.1); sfx.add(fx('paper-5.mp3'), 33.2, -12); sfx.add(filt(loop(fx('pencil-1.mp3'), 1.3, .1), 4000, 'low'), 36.6, -29)
for i, t in enumerate((39.15, 39.75, 40.35, 40.95, 41.55)): step(t, i, -13+i*1.3, pan=.6-.1*i); sfx.add(fx('168-pencil-write.wav')[:int(.18*SR)], t+.02, -19, -.5)
sfx.add(rate(fx('creak2.mp3'), .6), 42.1, -17, .5)
sfx.add(rate(fx('whoosh.ogg'), .6), 46.75, -24); sfx.add(rate(fx('foley-glass-touch.wav'), .9), 49.1, -19)
sfx.add(rate(fx('pop.ogg'), .55), 53.75, -17); sfx.add(rate(fx('pop.ogg'), .6), 54.3, -19); sfx.add(rate(fx('pop.ogg'), .65), 54.75, -21)
sfx.add(filt(fx('023-hit-cinematic.wav'), 700, 'low'), 55.05, -6)
hb = filt(fx('heartbeat-2.mp3'), 300, 'low'); [sfx.add(hb/abs(hb).max(), 55.15+i/1.1, -4-i*.5) for i in range(5)]
sfx.add(filt(rate(fx('impactSoft_heavy_001.mp3'), .7), 900, 'low'), 60.15, -1); sfx.add(filt(fx('022-hit-low.wav'), 200, 'low'), 60.15, -7); sfx.add(rate(fx('cloth3.mp3'), .8), 60.0, -12); sfx.add(filt(fx('impactSoft_medium_000.mp3'), 1800, 'low'), 60.5, -16, -.4)
amb.add(loop(fx('crickets-1.mp3'), 6.0), 67.6, -32, .3, .8, 1.5); amb.add(loop(filt(fx('wind-4.mp3'), 800, 'low'), 12), 62, -21, 0, 2, 3)
t, i = 68.0, 0
while t < 70.7: step(t, i, -9-i*.5, 'concrete', .1); t += .483; i += 1
# ---- voice
L, M = load(f'{AS}/aud/letter.wav'), load(f'{AS}/aud/lines.wav')
def voice(x, t, g=0):
    x = filt(x, 75, 'high'); k = int(.12*SR); e = np.sqrt(fftconvolve(x**2, np.ones(k)/k, 'same').clip(1e-12)); act = e > e.max()*.18
    x = x/np.sqrt((x[act]**2).mean()); e = e/np.sqrt((e[act]**2).mean()); x = x*np.clip(e, .45, 4)**-.35*db(-16.5)      # level, then gentle compression
    vo.add(x, t, g, 0, .01, .05)
for a, b in ((.2, 1.3), (1.4, 5.3), (5.55, 9.9), (10.85, 13.4), (13.6, 15.2), (15.95, 18.2), (18.85, 20.08)): voice(L[int(a*SR):int(b*SR)], 33.4+a)
for a, b, t, g in ((.22, 1.6, 4.6, 3), (3.55, 4.3, 22.9, 0), (5.6, 8.0, 24.0, 0), (9.2, 9.85, 28.0, 0), (10.9, 14.24, 63.2, 0)): voice(M[int(a*SR):int(b*SR)], t, g)
v = verb(vo.b, .9, .10, 4000)
env = np.abs(vo.b).max(1); k = int(.25*SR); env = np.sqrt(fftconvolve(env**2, np.ones(k)/k, 'same').clip(0)); rms = np.sqrt((vo.b[env > .02]**2).mean())
duck = 1-.5*np.clip(env/.03, 0, 1)
music = verb(pno.b, 2.8, .55, 3800)*1.15+verb(cel.b, 2.4, .5, 3000)*1.0
cut = np.ones(len(music)); 
def dip(a, b, lvl, f=.06):
    i = np.arange(len(cut))/SR; global_ = np.clip((i-a)/f, 0, 1)*np.clip((b+.5-i)/.5, 0, 1); cut[:] *= 1-(1-lvl)*global_
dip(8.88, 11.6, .05); dip(54.95, 55.02, .1)
#print('stems rms dB', {n: round(20*np.log10(np.sqrt((b[:N]**2).mean())+1e-9), 1) for n, b in (('music', music), ('sfx', sfx.b*.55), ('amb', amb.b), ('vo', v))}, 'peak', abs(mix).max())
def lv(b, a, c): x = b[int(a*SR):int(c*SR)]; return round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1)
music *= .66; mu = music*(cut*duck)[:, None]; sf = sfx.b*.8
for n, a, c in (('what', 4.6, 6), ('hits', 9, 11), ('door', 12.8, 13.4), ('son', 23, 23.6), ('got', 24, 26.4), ('dad', 35, 38), ('steps', 39, 42.8), ('hug', 47, 48.2), ('glass', 49.4, 51), ('love', 52.3, 53.6), ('shock', 55, 59), ('fall', 60, 61), ('home', 63.2, 66.5), ('road', 68, 72)): print(f'{n:6} vo {lv(v, a, c):6} mus {lv(mu, a, c):6} sfx {lv(sf, a, c):6}')
mix = music*(cut*duck)[:, None]+verb(sfx.b, .8, .12)*.8*(1-.15*(1-duck))[:, None]+amb.b*1.5+v
mix = mix[:N]; i = int(.9*SR); mix[-i:] *= np.linspace(1, 0, i)[:, None]
mix = np.tanh(mix*MG)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', OUT], stdin=subprocess.PIPE); p.communicate(mix.astype(np.float32).tobytes())
