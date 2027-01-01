import numpy as np,json,os,subprocess,io,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000; N=47*SR; rng=np.random.default_rng(3); K='/home/user/-/.claude/skills/sound-effects/sfx/'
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

E_='/tmp/claude-0/s/053201007761/scratchpad/snd/'
def Q(f,t,g=1,sp=1,p=0,mx=None):   # earshot sounds made for this project
    global K; k=K; K=E_; S(f+'.wav',t,g,sp,p,mx); K=k
exec(open('ep2/times.py').read())
# same hijaz theme as episode 1, with a double-time chase for the treadmill
scale=[50,51,54,55,57,58,60,62]; mel=[0,2,3,4,3,2,1,0,4,5,4,3,2,3,1,0]; mel2=[7,6,5,4,5,4,3,2,3,2,1,2,1,0,0,0]
rest=[(4.15,6.3),(7.75,9.9),(22.55,24.7),(26.3,26.5),(28.6,30.7),(37.2,37.7),(39.8,41.65),(42.95,43.3),(46.55,48)]
ok=lambda t:not any(a<=t<b for a,b in rest)
t=0.;i=0
while t<47:
    B=.5 if not 14.55<=t<22.6 else (.42 if t<19.15 else max(.27,.40-.04*(t-19.15)))
    if ok(t):
        e=i%8; up=5 if t>19.15 and t<22.6 else 0
        if e in(0,5): put(mus,t,dum(),.6)
        if e in(2,3,6): put(mus,t,tek(),.17,.3)
        elif i%2: put(mus,t,tek(),.07,-.3)
        if e in(0,4): put(mus,t,pluck([38,38,43,45][(i//8)%4]+up,.5),.5)
        if e in(2,6): [put(mus,t,pluck(q+up,.3),.17,p) for q,p in((62,-.4),(66,0),(69,.4))]
        if i%2==0 or e==3 or 14.55<=t<22.6:
            k=(mel if (i//32)%2==0 else mel2)[(i//2)%16]; put(mus,t+.005,pluck(scale[k]+12+up,.5),.34,-.15)
            if 16.8<t<22.6 or 41.6<t<43: put(mus,t,clar(scale[k]+12+up,.22),.06,.2)
    t+=B/2; i+=1
# sneaky pizzicato under the two "nothing!" gags
for a,b in((4.2,5.8),(37.0,37.2)):
    x=a; n=0
    while x<b: put(mus,x,pluck([50,51,54,51][n%4],.3),.5); x+=.25; n+=1
# foley
W='whoosh/fs-683101-quick-woosh.ogg'; W2='whoosh/fs-127197-fast-simple-chop-5-aif.ogg'; HIT='impact/kenney-impact-impactsoft-heavy-000.ogg'; BIG='impact/kenney-impact-impactpunch-heavy-000.ogg'; POP='pop/fs-447910-plop.ogg'; MP='pop/fs-258269-mouth-pop.ogg'
def boing(t,a=180,b=420,d=.45,g=.3): x=np.arange(int(d*SR))/SR; f=np.interp(x,[0,.08,d],[a,b,a*1.2])*(1+.12*np.sin(x*2*np.pi*13)); put(fx,t,np.sin(np.cumsum(f)/SR*2*np.pi)*np.exp(-x*6)*(1+.3*np.sin(x*180)),g)
def slide(t,a,b,d,g=.16): put(fx,t,tone(np.geomspace(a,b,20),d,(1,.15),.8,.012),g)

slide(0,300,900,.14,.12); S(POP,.0,.7); S(HIT,.1,.3)
for i in range(9): boing(2.3+i*.24,150+20*(i%2),200,.2,.06)
S('ding/kenney-interface-glass-001.ogg',3.72,.25)
S('transition/fs-683096-woosh.ogg',4.15,.22); S('ding/kenney-interface-bong-001.ogg',4.5,.2)
for i in range(5): S('tick/fs384187.ogg',5.35+i*.09,.4,1+.06*i)
S(W,5.95,.5); slide(5.95,400,1100,.25,.14); S(MP,6.2,.6,.7); boing(6.2,120,260,.35,.35); S(HIT,6.2,.6)
for i,a in enumerate((6.38,6.72,7.0,7.24,7.45,7.64)):
    S(MP,a,1,1+.07*i); S(POP,a,.5,1+.07*i); slide(a,700+90*i,300+50*i,.4,.07); S('tick/fs721514.ogg',a+.95,.35,1+.05*i,(-.6,.6,-.2,.4,-.5,.2)[i])
slide(7.8,150,820,.84,.17); x=rng.normal(size=int(.84*SR)); x=sosfilt(butter(2,[400,2400],'band',fs=SR,output='sos'),x)*np.linspace(0,1,len(x))**2; put(fx,7.8,x,.16); y=tone([70,90,130],.84,(1,.6,.5,.4,.3),.1,.03); put(fx,7.8,y*np.linspace(.1,1,len(y))*(np.sin(np.arange(len(y))/SR*2*np.pi*21)>0),.10)
S(MP,8.62,1,.6); S(HIT,8.62,.9); S(W,8.64,.5); slide(8.64,1300,300,.4,.14)
S(BIG,9.05,1); S('impact/fs524817.ogg',9.05,.5); boing(9.07,110,230,.5,.3)
for i in range(4): S('ding/kenney-interface-glass-002.ogg',9.5+i*.13,.16,.8+.08*i,(-.5,.5)[i%2])
S('transition/fs-683096-woosh.ogg',11.25,.2)
for d in(0,.02): # whistle with a pea trill
    x=np.arange(int(.34*SR))/SR; put(fx,11.4,np.sin(2*np.pi*(2750+d*900)*x+2.5*np.sin(2*np.pi*34*x))*np.minimum(1,x/.01)*np.minimum(1,(.34-x)/.03)*(.7+.3*np.sin(2*np.pi*34*x)),.13)
S(W,14.5,.4); S('transition/fs-786514-swoosh-v2.ogg',14.5,.25)
tt=14.6; n=0
while tt<22.6: # foot falls follow the running cycle
    w_=15+2*4.2*max(0,tt-19.2); S('impact/kenney-impact-impactsoft-heavy-00%d.ogg'%(n%2),tt,.28,1.3+.1*(n%2),(-.2,.2)[n%2],.16); tt+=np.pi/w_; n+=1
L_=int(8.0*SR); x=np.arange(L_)/SR; f=np.interp(x,[0,4.6,8],[85,90,230]); hum=sum(np.sin(np.cumsum(f*k)/SR*2*np.pi)/k for k in(1,2,3,5)); put(fx,14.6,hum*np.minimum(1,x/.1)*np.minimum(1,(8-x)/.03),.035)
for i,n_ in enumerate((74,78,81,86)): put(fx,16.9+i*.1,tone(m(n_),.6,(1,.3,.1),5),.08,-.4+.25*i)
S(POP,19.2,.4); S('tick/fs721514.ogg',19.25,.5); Q('riser',20.75,.28,1,0,1.85)
S(W,22.6,.8); S('whoosh/fs-264777-swoosh.ogg',22.62,.6,1,-.5); slide(22.62,1500,500,.5,.16); S('ding/kenney-interface-glass-001.ogg',22.9,.25)
S(POP,23.06,.35); slide(23.08,900,250,.28,.14)
slide(23.3,1900,300,.56,.2); S(BIG,23.88,1); S(BIG,23.9,.6,.8); S('impact/fs524817.ogg',23.88,.6); boing(23.9,90,210,.6,.4)
for i in range(6): S('tick/fs528561.ogg',23.95+i*.07,.3,1-.03*i)
[put(fx,24.72+i*.09,tone(m(k),.5,(1,.3,.15),4),.12,-.3+.2*i) for i,k in enumerate((69,73,76,81))]; Q('cheer',24.9,.20,1,0,1.5)
for i,n_ in enumerate((74,78,81,86)): put(fx,26.5+i*.1,tone(m(n_),.6,(1,.3,.1),5),.07,-.4+.25*i)
slide(29.1,1400,500,.7,.07)
for t_,g_,s_ in((29.83,.7,1.0),(30.35,.5,1.1),(30.63,.35,1.2)): S('ding/kenney-interface-glass-001.ogg',t_,g_,s_,.4); S('tick/fs721514.ogg',t_,g_*.7,1.3,.4)
for i in range(3): put(fx,30.0+i*.16,tone(m(57-i),.15 if i<2 else .4,(1,.4,.5,.3,.2),3,.01),.11)
S('tick/fs384187.ogg',32.7,.5); boing(33.7,260,150,.25,.16)
S(W2,34.33,.4); S(HIT,34.5,.4); S('ding/kenney-interface-confirmation-002.ogg',35.25,.16)
slide(37.25,300,1700,.24,.2); S(BIG,37.5,.8); S('ding/kenney-interface-bong-001.ogg',37.5,.5)
x=np.arange(int(2.3*SR))/SR; sir=np.sin(np.cumsum(780+190*np.sign(np.sin(2*np.pi*2.55*x)))/SR*2*np.pi); put(fx,37.55,(sir+.3*np.sin(3*np.cumsum(780+190*np.sign(np.sin(2*np.pi*2.55*x)))/SR*2*np.pi))*np.minimum(1,(2.3-x)/.1),.035)
S(MP,39.95,1); S(HIT,39.95,.8)
for i in range(12): S(POP,39.97+i*.085,.5,.85+.05*i,(-.5,.5)[i%2]); S('tick/fs721514.ogg',40.75+i*.085,.4,.9+.04*(i%4),(-.5,.5)[i%2])
S('ding/kenney-interface-glass-002.ogg',41.35,.25,.8)
S(W,41.66,.6); S('impact/fs524817.ogg',41.78,.6); S(BIG,41.78,.7)
S(POP,43.05,.8); boing(43.05,170,340,.4,.3); S(W2,43.1,.35); S(HIT,43.18,.4)
for i in range(7): boing(45.25+i*.24,230+25*(i%2),310,.18,.06)
S('ding/kenney-interface-glass-001.ogg',46.42,.25); [put(fx,46.62+.0*i,pluck(n_,.4),.35) for i,n_ in enumerate((50,57,62))]
L=json.load(open('ep2/lines.json')); duck=np.ones(N+SR*3)
for k,t in T0.items():
    a,s=sf.read(f'ep2/v/{k}.wav'); a=a if s==48000 else resample_poly(a,SR,s); w=k[0]
    a=sosfilt(butter(2,{'m':90,'f':220,'s':350}[w],'high',fs=SR,output='sos'),a)
    a=a+.35*sosfilt(butter(2,[2200,5500],'band',fs=SR,output='sos'),a)
    if w=='m': a=a+.25*sosfilt(butter(2,[110,260],'band',fs=SR,output='sos'),a)
    if w=='s': tt=np.arange(len(a))/SR; a=.75*a+.4*a*np.sin(2*np.pi*70*tt)
    if k in('m1','f8'): a=.9*sosfilt(butter(2,1100,'low',fs=SR,output='sos'),a)+.10*a
    a=np.tanh(a/np.sqrt((a**2).mean())*.16*1.6)/1.3; put(vo,t,a,1,{'m':-.12,'f':.18,'s':0}[w]); i=max(0,int((t-.1)*SR)); duck[i:i+len(a)+int(.25*SR)]=.36
    if t+len(a)/SR>47: print('LONG',k)
x=np.exp(-np.arange(int(.5*SR))/SR*5.5)*rng.normal(size=int(.5*SR)); x/=np.sqrt((x**2).sum()); duck=fftconvolve(duck,np.ones(4800)/4800,'same')[:,None]
def verb(b,g): return b+g*np.stack([fftconvolve(b[:,c],np.roll(x,c*97))[:len(b)] for c in(0,1)],1)
o=verb(mus,.12)*duck*.48+verb(fx,.10)*.60*(.55+.45*duck)+verb(vo,.05)*1.0; o=o[:N]; o[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; o/=np.abs(o).max()/.9; sf.write('ep2/raw.wav',o,SR)
