import numpy as np,json,os,subprocess,io,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000; N=45*SR; rng=np.random.default_rng(3); K=os.path.expanduser('~/.claude/skills/sound-effects/sfx/')
mus=np.zeros((N+SR*3,2)); fx=np.zeros((N+SR*3,2)); vo=np.zeros((N+SR*3,2))
def put(b,t,x,g=1,p=0):
    i=int(t*SR); 
    if i<0 or i>=len(b): return
    x=x[:len(b)-i]; b[i:i+len(x),0]+=x*g*np.sqrt(.5*(1-p))*1.2; b[i:i+len(x),1]+=x*g*np.sqrt(.5*(1+p))*1.2
def S(f,t,g=1,sp=1,p=0,mx=None):
    a,s=sf.read(K+f); a=a.mean(1) if a.ndim>1 else a; a=resample_poly(a,int(480),int(480*s/SR*sp)) if s!=SR or sp!=1 else a
    if mx: a=a[:int(mx*SR)]; a=a*np.minimum(1,np.linspace(len(a)/2000,0,len(a)))
    put(fx,t,a/np.abs(a).max(),g,p)
def tone(fr,d,h=(1,),dec=6,vib=0):
    t=np.arange(int(d*SR))/SR; f=np.interp(t/d,np.linspace(0,1,len(fr)),fr) if hasattr(fr,'__len__') else np.full(len(t),fr); f=f*(1+vib*np.sin(t*2*np.pi*7)); ph=np.cumsum(f)/SR*2*np.pi
    x=sum(a*np.sin(ph*(i+1)) for i,a in enumerate(h)); return x*np.exp(-t*dec)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)
m=lambda n:440*2**((n-69)/12)
def pluck(n,d=.6,b=.5): # oud/pizz string
    L=int(SR/m(n)); y=np.zeros(int(d*SR)); buf=rng.uniform(-1,1,L); buf=np.convolve(buf,[.25,.5,.25],'same')
    for i in range(0,len(y),L):
        k=min(L,len(y)-i); y[i:i+k]=buf[:k]; buf=(.5+b*0)*(buf+np.roll(buf,1))*.985
    return y*np.exp(-np.arange(len(y))/SR*4)
dum=lambda:tone([150,70,58],.32,(1,.2),11); 
def tek(g=1): x=rng.normal(size=int(.09*SR)); return sosfilt(butter(2,[2200,7000],'band',fs=SR,output='sos'),x)*np.exp(-np.arange(len(x))/SR*60)*g
def clar(n,d): t=np.arange(int(d*SR))/SR; return tone(m(n),d,(1,.05,.5,.03,.25,.02,.1),1.5,.006)
# hijaz on D, 120 bpm, sections with rests for the gags
B=.5; Q=(2.05,)
rest=[(5.35,6.0),(8.6,8.95),(20.6,23.9),(29.4,33.6),(40.0,41.2),(42.95,44.0)]
ok=lambda t:not any(a<=t<b for a,b in rest)
scale=[50,51,54,55,57,58,60,62]; mel=[0,2,3,4,3,2,1,0,4,5,4,3,2,3,1,0]; mel2=[7,6,5,4,5,4,3,2,3,2,1,2,1,0,0,0]
for i in range(180):
    t=i*B/2
    if not ok(t): continue
    e=i%8
    if e in(0,5) : put(mus,t,dum(),.55)
    if e in(2,3,6): put(mus,t,tek(),.16,.3)
    elif i%2: put(mus,t,tek(),.06,-.3)
    if e in(0,4): put(mus,t,pluck([38,38,43,45][(i//8)%4],.5),.5)
    if e in(2,6): [put(mus,t,pluck(q,.3),.17,p) for q,p in((62,-.4),(66,0),(69,.4))]
    if i%2==0 or e==3:
        k=(mel if (i//32)%2==0 else mel2)[(i//2)%16]; put(mus,t+.01,pluck(scale[k]+12,.5),.34,-.15)
        if 24<=t<29 or 35.9<t<38: put(mus,t,clar(scale[k]+12,.24),.05,.2)
sneak=[50,None,51,None,54,None,51,50]
# foley
W='whoosh/fs-683101-quick-woosh.ogg'; W2='whoosh/fs-127197-fast-simple-chop-5-aif.ogg'; HIT='impact/kenney-impact-impactsoft-heavy-000.ogg'; BIG='impact/kenney-impact-impactpunch-heavy-000.ogg'; POP='pop/fs-447910-plop.ogg'; MP='pop/fs-258269-mouth-pop.ogg'
def boing(t,a=180,b=420,d=.45,g=.3): x=np.arange(int(d*SR))/SR; f=np.interp(x,[0,.08,d],[a,b,a*1.2])*(1+.12*np.sin(x*2*np.pi*13)); put(fx,t,np.sin(np.cumsum(f)/SR*2*np.pi)*np.exp(-x*6)*(1+.3*np.sin(x*180)),g)
def slide(t,a,b,d,g=.16): put(fx,t,tone(np.geomspace(a,b,20),d,(1,.15),.8,.012),g)
boing(1.0,150,260,.35,.14); S(W2,2.0,.25); boing(2.05,200,460); S('ding/kenney-interface-glass-001.ogg',2.35,.3)
S(POP,5.55,.7); slide(5.55,400,1300,.28); S('ding/kenney-interface-glass-002.ogg',5.85,.35); boing(5.8,300,520,.3,.18)
S('transition/fs-683096-woosh.ogg',8.7,.2); S(POP,10.65,.3)
S('transition/fs-683096-woosh.ogg',14.05,.2); S('ding/kenney-interface-confirmation-001.ogg',15.0,.12)
slide(16.5,1500,280,.45,.2); S(BIG,16.95,.9); S('impact/fs524817.ogg',16.95,.4); boing(17.2,120,200,.35,.2); S(W,17.5,.4); slide(17.55,260,900,.4,.15); S(BIG,18.3,1); boing(18.32,140,330,.6,.35)
for i in range(9): S('tick/fs528561.ogg',18.35+i*.09,.25+.02*i,1-.03*i)
S('ding/kenney-interface-bong-001.ogg',19.3,.5); S(POP,21.32,.5); S(POP,21.4,.4,.8)
for i in range(3): put(fx,20.75+i*.18,tone(m(58-i),.17 if i<2 else .5,(1,.4,.5,.3,.2),3,.01),.14)
S('ding/kenney-interface-confirmation-002.ogg',27.7,.15)
slide(29.5,170,760,1.85,.13); x=rng.normal(size=int(1.9*SR)); x=sosfilt(butter(2,[500,2600],'band',fs=SR,output='sos'),x)*np.linspace(0,1,len(x))**2; put(fx,29.5,x,.14); y=tone([75,95,120],1.0,(1,.6,.5,.4,.3),.1,.03); put(fx,30.4,y*np.linspace(.1,1,len(y))*(np.sin(np.arange(len(y))/SR*2*np.pi*19)>0),.09)
S(MP,31.45,1); S(HIT,31.45,.9)
for t,p,s in((31.75,-.1,1.0),(32.05,-.7,1.15),(32.35,.3,.9),(32.8,.8,1.2)): S('ding/kenney-interface-glass-00%d.ogg'%(1+int(s>1)),t,.45,1/s,p); boing(t,300*s,700*s,.2,.12)
slide(32.35,500,1150,.45,.12); slide(32.8,1150,420,.5,.12); S(W2,33.25,.4); S(POP,33.3,.35)
S('impact/fs745291.ogg',34.57,.6); S('tick/fs384187.ogg',34.57,.6); S('ding/kenney-interface-glass-002.ogg',34.75,.2,.8)
for i,n in enumerate((74,78,81,86)): put(fx,36.6+i*.11,tone(m(n),.6,(1,.3,.1),5),.08,-.4+.25*i)
S('tick/fs721514.ogg',40.35,.7); S('tick/fs721514.ogg',40.8,.7,.9)
S(W2,41.35,.3); S(W,41.55,.3); S(BIG,41.95,1); S('impact/fs524817.ogg',41.95,.5); S(W2,42.0,.5); slide(42.0,350,1400,.5,.15); slide(42.5,1400,380,.45,.15); S(MP,42.97,1); S('impact/kenney-impact-impactsoft-heavy-001.ogg',42.98,.6)
for i in range(4):
    x=rng.normal(size=int(.09*SR)); x=sosfilt(butter(2,[900,5000],'band',fs=SR,output='sos'),x)*np.exp(-np.arange(len(x))/SR*35); put(fx,43.22+i*.225,x,.28)
for i,(n,t) in enumerate(((57,44.05),(54,44.22),(50,44.42))): [put(fx,t,pluck(n+o,.7),.45) for o in(0,12)]
put(fx,44.42,dum(),.7); S('ding/fs-349504-triangle-open-04.ogg',44.42,.25)
T0=dict(m1=2.05,f1=6.1,m2=8.95,f2=14.3,m3=18.5,s1=21.4,m4=23.8,f3=26.85,m5=31.75,f4=33.75,m6=36.05,f5=38.05,m7=41.1)
L=json.load(open('tts/lines.json')); duck=np.ones(N+SR*3)
for k,t in T0.items():
    a,s=sf.read(f'tts/{k}.wav'); a=resample_poly(a,320,147); w=k[0]
    a=sosfilt(butter(2,{'m':90,'f':220,'s':350}[w],'high',fs=SR,output='sos'),a)
    a=a+.35*sosfilt(butter(2,[2200,5500],'band',fs=SR,output='sos'),a)
    if w=='m': a=a+.25*sosfilt(butter(2,[110,260],'band',fs=SR,output='sos'),a)
    if w=='s': tt=np.arange(len(a))/SR; a=.6*a+.6*a*np.sin(2*np.pi*70*tt)
    a=np.tanh(a/np.sqrt((a**2).mean())*.16*1.6)/1.3; put(vo,t,a,1,{'m':-.12,'f':.18,'s':0}[w]); i=int((t-.1)*SR); duck[i:i+len(a)+int(.25*SR)]=.36
    if t+len(a)/SR>45: print('LONG',k)
x=np.exp(-np.arange(int(.5*SR))/SR*5.5)*rng.normal(size=int(.5*SR)); x/=np.sqrt((x**2).sum()); duck=fftconvolve(duck,np.ones(4800)/4800,'same')[:,None]
def verb(b,g): return b+g*np.stack([fftconvolve(b[:,c],np.roll(x,c*97))[:len(b)] for c in(0,1)],1)
o=verb(mus,.12)*duck*.55+verb(fx,.10)*.62+verb(vo,.05)*1.0; o=o[:N]; o[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; o/=np.abs(o).max()/.9; sf.write('raw.wav',o,SR)
