"""python mix.py <sounds dir> <out dir> : places the earshot sounds on each video's cue times. 'hit' cues put the sound's peak on t."""
import sys,os,numpy as np,soundfile as sf
SR=48000;D,O=sys.argv[1:3];C={}
def L(n):
    if n not in C:
        x,sr=sf.read(f'{D}/{n}.wav',always_2d=True);assert sr==SR;C[n]=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
    return C[n]
def speed(x,r): n=int(len(x)/r);p=np.arange(n)*r;return np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def box(v,w): c=np.cumsum(np.pad(v,(w//2+1,w-w//2-1)));return np.concatenate([(c[w:]-c[:-w])/w,np.zeros(1)])[:len(v)]
def mix(name,dur,cues,music):
    N=int(dur*SR);fx=np.zeros((N,2));mu=np.zeros((N,2))
    for t,n,db,*o in cues:
        o=o[0] if o else {};x=L(n)
        if 'r' in o:x=speed(x,o['r'])
        if 'cut' in o:x=x[:int(o['cut']*SR)].copy();k=min(len(x),int(.12*SR));x[-k:]*=np.linspace(1,0,k)[:,None]
        if 'pan' in o:x=x*np.array([min(1,1-o['pan']),min(1,1+o['pan'])])
        i=int(t*SR)-(int(np.abs(x).sum(1).argmax()) if o.get('hit') else 0);a=max(0,-i);i=max(0,i);x=x[a:a+N-i];fx[i:i+len(x)]+=x*10**(db/20)
    for a,b,n,db in music:
        x=L(n);m=int((b-a)*SR);x=np.tile(x,(m//len(x)+1,1))[:m]*10**(db/20);f=int(.06*SR);x[:f]*=np.linspace(0,1,f)[:,None];x[-f:]*=np.linspace(1,0,f)[:,None];i=int(a*SR);x=x[:N-i];mu[i:i+len(x)]+=x
    # music ducks up to 6 dB under loud effects
    w=int(.05*SR);e=np.sqrt(np.maximum(box((fx**2).sum(1),w),0));e=box(e,int(.25*SR));mu*=(10**(-6*np.clip(e/.15,0,1)/20))[:,None]
    y=fx+mu;y[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write(f'{O}/{name}.wav',y/max(1,np.abs(y).max()/.98),SR,subtype='PCM_24')
H={'hit':1}
P=lambda ts,db=-8:[(t,f'pop_{i%3+1}',db) for i,t in enumerate(ts)]
giant=[(0,'boom',-2),(.35,'scream',-10,{'cut':1.3}),(.9,'boom',-4),(1.7,'whoosh',-6,H),(3.0,'laugh1',-3),(3.35,'laughs',-4,{'cut':1.7}),(5.0,'grow',-5),(5.05,'boing',-3),(5.2,'gasp',0),(6.4,'laughs',-2,{'cut':1.6}),(6.6,'laugh1',-5,{'r':1.12,'cut':1.4}),
 (8.0,'grow',-4,{'r':.9}),(8.05,'boing',-3,{'r':.85}),(8.2,'gasp',0),(9.3,'laughs',0,{'cut':2.1}),(9.6,'laugh1',-3,{'r':.94}),(9.9,'laughs',-4,{'r':1.1,'cut':1.5}),
 (11.4,'grow',-3,{'r':.72}),(11.5,'boom',-1),(12.1,'gasp',0),(12.6,'scream',-9),(13.65,'grow',-4,{'r':.55}),(14.4,'laughs',-7,{'r':.95,'cut':1.6}),(15.9,'boomfar',-3,{'cut':1.9,'hit':1}),(16.3,'scream',-12,{'r':1.1}),
 (19.0,'siren',-13,{'cut':3.0}),(19.0,'boomfar',-7,{'cut':3.1}),(22.1,'riser',-9,H),(22.15,'punch',2,H),(22.15,'boom',1),(22.2,'boomfar',0,{'cut':3}),(22.7,'cheer',-4,{'cut':3.6}),(23.8,'boom',-6),
 (25.4,'grow',-9,{'r':1.2}),(26.0,'boing',-6),(26.7,'grow',-9,{'r':1.35}),(27.0,'success',-4),(28.0,'cheer',-10,{'cut':1.7}),(29.7,'swish',0),(30.15,'fall',-1,H),(30.6,'laugh1',-1,{'cut':.95}),(31.05,'gasp',2),(31.6,'grow',-2,{'r':.7}),(33,'riser',-7,H)]+P([1.85,3.05,3.7,6.5,9.4,24.3,25.7,28.1])
doors=[(0,'boing',-8)]+[(.75+i*.4,'step_%d'%(i+1),0) for i in range(3)]+[(t,'tick',4) for t in(2.9,3.9,4.9)]+[(5.9,'error',0)]
for a,o,e in((6.2,7.7,8.2),(11.6,13.1,13.7),(17.2,18.8,19.4)):
    doors+=[(a+.1+i*.22,'step_%d'%(i%4+1),-4) for i in range(5)]+[(o+.1,'door',-3,H),(e,'riser',-13,{'hit':1,'r':3.5})]
doors+=[(8.2,'boom',2),(8.3,'boomfar',-4,{'cut':3.2}),(8.35,'scream',-7),(8.4,'fire',8,{'cut':3.1}),(10.1,'gasp',-2),
 *[(13.75+i*.19,'duck_%d'%(i%4+1),-5-(i%3)*2,{'r':.9+.07*(i%5),'pan':((i*7)%11-5)/9}) for i in range(13)],(14.2,'gasp',0),(14.9,'fall',-2,H),(16.0,'duck_1',3),
 (19.4,'fanfare',-3),*[(19.5+i*.24,'coins_%d'%(i%3+1),-8) for i in range(8)],(19.9,'laugh1',-3),(21.6,'swish',0),(21.62,'boom',-5),(21.8,'gasp',1),(22.2,'error',1),(23.0,'lose',-7),(24.4,'success',-6),(25.4,'pop_1',-4),(27.0,'boing',-8),(27.3,'boing',-8,{'r':1.15}),(27.6,'boing',-8,{'r':1.3}),(28.95,'whoosh',-6,H)]+P([8.9,19.9,22.2])
J=[]
def go(t,a,b,d):
    for i in range(a,b): J.append((t,t+d,i));t+=d+.06
go(1.9,0,8,.55);go(7.2,8,11,.5);go(10.9,8,16,.43);go(15.6,16,19,.55);go(19.4,16,24,.42)
obby=[(.1,'pop_1',-4),(1.5,'swish',-4)]+[(a,'jump_%d'%(i%4+1),-13,{'r':1+.012*i}) for a,b,i in J]+[(b,'step_%d'%(i%4+1),-1) for a,b,i in J]
obby+=[(7.0,'success',-9),(8.9,'swish',2),(9.0,'scream',-6),(10.45,'fire',8,{'cut':.5}),(10.4,'lose',-9,{'r':1.6}),(15.4,'error',-1),(17.45,'swish',2),(17.55,'scream',-6,{'r':1.08}),(18.9,'lose',-9,{'r':1.6}),(23.95,'riser',-12,{'hit':1}),(23.95,'fanfare',0),(24.1,'cheer',-5,{'cut':2.4}),(25.9,'wings',-2,{'cut':1.2}),(26.95,'duck_2',1),(27.6,'punch',1,H),(27.6,'boing',-2),(27.8,'scream',-5),(28.6,'lose',-6),(29.6,'boom',-6)]
mix('giant',33,giant,[(0,16.2,'musicfun',4),(16.2,18.9,'musicwarm',4),(18.9,22.15,'music8',4),(22.7,29.7,'musicfun',4),(31.6,33,'music8',4)])
mix('doors',29,doors,[(0,5.9,'musicfun',5),(6.2,13.7,'musicfun',4),(13.7,21.6,'musicfun',4),(24.4,29,'musicfun',5)])
mix('obby',30,obby,[(0,8.9,'music8',4),(10.7,17.45,'music8',4),(19.2,26.4,'music8',4)])
