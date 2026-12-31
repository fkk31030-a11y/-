// Original blocky-world kit: characters, faces, city, helpers. Everything is a pure function of time.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {T};
export const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,seg=(t,a,b)=>cl((t-a)/(b-a));
export const io=k=>k*k*(3-2*k),out=k=>1-Math.pow(1-k,3),back=k=>{const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)},elastic=k=>k<=0?0:k>=1?1:Math.pow(2,-9*k)*Math.sin((k*9-.75)*2.094)+1;
export const track=(keys,t,e=io)=>{let a=keys[0];if(t<=a[0])return a[1];for(const b of keys){if(t<b[0]){const k=(b[2]||e)((t-a[0])/(b[0]-a[0]));return Array.isArray(a[1])?a[1].map((v,i)=>lerp(v,b[1][i],k)):lerp(a[1],b[1],k)}a=b}return a[1]};
let sd=11;export const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
export const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.62,metalness:0,...o});
export const box=(w,h,d,c,r=.04,o)=>{const m=new T.Mesh(r?new RoundedBoxGeometry(w,h,d,3,r):new T.BoxGeometry(w,h,d),c.isMaterial?c:mat(c,o));m.castShadow=m.receiveShadow=true;return m};
// ---------- faces
const faceCache={};
function face(name){if(faceCache[name])return faceCache[name];const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.lineCap='round';g.lineWidth=13;g.strokeStyle=g.fillStyle='#1b1b22';
 const eye=(x,y,rx,ry)=>{g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.save();g.fillStyle='#fff';g.beginPath();g.arc(x+rx*.3,y-ry*.4,rx*.36,0,7);g.fill();g.restore()},line=(...p)=>{g.beginPath();g.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)g.lineTo(p[i],p[i+1]);g.stroke()},arc=(x,y,r,a,b)=>{g.beginPath();g.arc(x,y,r,a,b);g.stroke()};
 const mouth=(x,y,w,h,tongue=1)=>{g.save();g.fillStyle='#5a1020';g.beginPath();g.moveTo(x-w,y);g.lineTo(x+w,y);g.quadraticCurveTo(x+w,y+h,x,y+h);g.quadraticCurveTo(x-w,y+h,x-w,y);g.fill();g.fillStyle='#fff';g.fillRect(x-w+6,y,w*2-12,h*.22);if(tongue){g.fillStyle='#ff6b81';g.beginPath();g.ellipse(x,y+h*.82,w*.5,h*.2,0,0,7);g.fill()}g.restore()};
 if(name=='happy'){eye(82,100,15,22);eye(174,100,15,22);arc(128,140,44,.35,2.8)}
 if(name=='laugh'){line(60,112,84,90,108,112);line(148,112,172,90,196,112);mouth(128,138,52,76)}
 if(name=='sad'){eye(82,112,15,20);eye(174,112,15,20);line(58,82,100,66);line(198,82,156,66);arc(128,206,34,3.6,5.8);g.fillStyle='#58b8ff';g.beginPath();g.ellipse(190,158,11,18,0,0,7);g.fill()}
 if(name=='shock'){g.save();g.fillStyle='#fff';for(const x of[80,176]){g.beginPath();g.arc(x,98,34,0,7);g.fill();g.lineWidth=7;g.stroke()}g.restore();eye(80,98,9,9);eye(176,98,9,9);g.fillStyle='#5a1020';g.beginPath();g.ellipse(128,184,24,36,0,0,7);g.fill()}
 if(name=='angry'){eye(82,112,15,18);eye(174,112,15,18);line(56,74,104,96);line(200,74,152,96);arc(128,204,38,3.7,5.72)}
 if(name=='smug'){eye(82,106,15,15);eye(174,106,15,15);line(58,84,106,86);line(150,72,198,66);g.beginPath();g.moveTo(92,168);g.quadraticCurveTo(140,192,174,152);g.stroke()}
 if(name=='meh'){eye(82,106,14,18);eye(174,106,14,18);line(96,176,160,176)}
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;return faceCache[name]=new T.MeshBasicMaterial({map:tx,transparent:true,polygonOffset:true,polygonOffsetFactor:-2})}
// ---------- character: feet at y=0, 1.8 tall, faces +z
export function makeChar({skin='#ffcf9e',shirt='#ff7a1a',pants='#2b3a67',hair='#4a2b17',style='flat',badge}={}){
 const g=new T.Group(),body=new T.Group();g.add(body);const limb=(w,h,d,c,x,y,tip)=>{const p=new T.Group();p.position.set(x,y,0);const m=box(w,h,d,c,.05);m.position.y=-h/2;p.add(m);if(tip){const q=box(w*1.03,h*.3,d*1.03,tip,.05);q.position.y=-h*.86;p.add(q)}return p};
 const lL=limb(.33,.68,.34,pants,-.18,.68,'#24242c'),lR=limb(.33,.68,.34,pants,.18,.68,'#24242c');g.add(lL,lR);
 const up=new T.Group();up.position.y=.68;body.add(up);const to=box(.72,.66,.37,shirt,.06);to.position.y=.33;up.add(to);
 if(badge){const b=box(.26,.26,.03,badge,.012);b.position.set(0,.38,.19);b.rotation.z=.785;up.add(b)}
 const aL=limb(.26,.66,.32,shirt,-.5,.64,skin),aR=limb(.26,.66,.32,shirt,.5,.64,skin);up.add(aL,aR);
 const hd=new T.Group();hd.position.y=.68;up.add(hd);const hb=box(.58,.52,.54,skin,.12);hb.position.y=.27;hd.add(hb);const fc=new T.Mesh(new T.PlaneGeometry(.5,.5),face('happy'));fc.position.set(0,.26,.275);hd.add(fc);
 const H=(w,h,d,x,y,z,r=0)=>{const m=box(w,h,d,hair,.05);m.position.set(x,y,z);m.rotation.z=r;hd.add(m)};
 if(style=='flat'){H(.64,.2,.6,0,.56,-.01);H(.64,.3,.16,0,.36,-.25)}
 if(style=='spike'){H(.63,.14,.6,0,.54,-.01);for(let i=0;i<5;i++)H(.14,.24,.3,-.24+i*.12,.66,.02*(i%2),(.3-i*.15));H(.63,.3,.14,0,.36,-.25)}
 if(style=='long'){H(.66,.16,.62,0,.55,-.01);H(.66,.62,.16,0,.24,-.27);H(.1,.5,.4,-.32,.3,-.08);H(.1,.5,.4,.32,.3,-.08)}
 if(style=='cap'){H(.64,.2,.6,0,.56,-.01);H(.5,.06,.3,0,.49,.38)}
 if(style=='bun'){H(.64,.18,.6,0,.55,-.01);H(.3,.26,.3,0,.74,-.08);H(.64,.3,.14,0,.36,-.25)}
 Object.assign(g.userData,{lL,lR,aL,aR,up,hd,fc,body});g.face=n=>{fc.material=face(n)};return g}
export function pose(c,p={}){const u=c.userData;u.lL.rotation.set(p.lL||0,0,-(p.ls||0));u.lR.rotation.set(p.lR||0,0,p.ls||0);u.aL.rotation.set(p.aL||0,0,-(p.oL??p.o??.06));u.aR.rotation.set(p.aR||0,0,p.oR??p.o??.06);u.up.rotation.set(p.bend||0,p.twist||0,p.lean||0);u.hd.rotation.set(p.nod||0,p.look||0,p.tilt||0);u.up.position.y=.68+(p.bob||0)}
export const P={idle:(t,s=0)=>({bob:Math.sin(t*2.4+s)*.012,aL:Math.sin(t*2+s)*.06,aR:-Math.sin(t*2+s)*.06}),
 laugh:(t,s=0)=>{const q=Math.sin(t*22+s);return{bend:-.14+q*.05,nod:-.2+q*.06,bob:q*.025,aR:-1.45+q*.06,oR:0,aL:-.75,oL:-.35}},
 laugh2:(t,s=0)=>{const q=Math.sin(t*20+s);return{bend:.35+q*.09,nod:.05,bob:q*.03,aR:-.8,oR:-.4,aL:-.8,oL:-.4}},
 run:(t,f=11,s=0)=>{const q=Math.sin(t*f+s);return{lL:q*.95,lR:-q*.95,aL:-q*1.1,aR:q*1.1,bend:.16,bob:Math.abs(Math.cos(t*f+s))*.07}},
 panic:(t,s=0)=>{const q=Math.sin(t*15+s);return{lL:q*.95,lR:-q*.95,aL:-2.9+q*.25,aR:-2.9-q*.25,o:.3,bend:.12,bob:Math.abs(q)*.07}},
 cheer:(t,s=0)=>{const q=Math.sin(t*10+s);return{aL:-2.85,aR:-2.85,oL:.3+q*.2,oR:.3-q*.2}},
 sad:(t)=>({nod:.42,bend:.16,aL:.08,aR:.08,bob:Math.sin(t*2)*.01}),
 shock:(t)=>({aL:-1.9,aR:-1.9,o:.75,bend:-.12,nod:-.12,lean:Math.sin(t*40)*.012})};
export const hop=(t,f=10,s=0,h=.35)=>Math.abs(Math.sin(t*f/2+s))*h;
// ---------- sets
const tex=(w,h,fn,rx=1,ry=1)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t};
export {tex};
export const ground=(c1,c2,size=300,cell=2)=>{const m=new T.Mesh(new T.PlaneGeometry(size,size),mat('#fff',{map:tex(128,128,g=>{g.fillStyle=c1;g.fillRect(0,0,128,128);g.fillStyle=c2;g.fillRect(0,0,64,64);g.fillRect(64,64,64,64)},size/cell/2,size/cell/2),roughness:.9}));m.rotation.x=-Math.PI/2;m.receiveShadow=true;return m};
export function building(w,h,d,c,win='#bfe6ff'){const g=new T.Group(),f=Math.max(1,Math.round(h/3)),n=Math.max(1,Math.round(w/2.4)),t=tex(128,128,q=>{q.fillStyle=c;q.fillRect(0,0,128,128);q.fillStyle='#0003';q.fillRect(26,24,80,84);q.fillStyle=win;q.fillRect(24,20,78,82);q.fillStyle='#fff8';q.fillRect(30,26,20,70)},n,f),m=new T.Mesh(new T.BoxGeometry(w,h,d),mat('#fff',{map:t}));m.position.y=h/2;m.castShadow=m.receiveShadow=true;const r=box(w+.5,.6,d+.5,'#eef1f6',.1);r.position.y=h+.2;g.add(m,r);return g}
export function tree(s=1,c='#43b649'){const g=new T.Group(),a=box(.5,1.8,.5,'#8b5a33',.06);a.position.y=.9;const b=box(2.2,1.5,2.2,c,.2);b.position.y=2.4;const d=box(1.4,1,1.4,c,.2);d.position.y=3.5;g.add(a,b,d);g.scale.setScalar(s);return g}
export function car(c){const g=new T.Group(),a=box(2,.8,4.2,c,.15);a.position.y=.75;const b=box(1.7,.7,2.1,'#dff3ff',.12);b.position.y=1.45;g.add(a,b);for(const x of[-1,1])for(const z of[-1.3,1.3]){const w=box(.35,.75,.75,'#222',.15);w.position.set(x,.4,z);g.add(w)}return g}
export function clouds(y=40,n=14,R=130){const g=new T.Group(),m=new T.MeshBasicMaterial({color:'#fff',fog:false});for(let i=0;i<n;i++){const c=new T.Group(),a=i/n*6.283;for(let j=0;j<3;j++){const b=new T.Mesh(new RoundedBoxGeometry(9+rnd()*8,3+rnd()*3,6,2,.8),m);b.position.set((j-1)*6,rnd()*2,0);c.add(b)}c.position.set(Math.cos(a)*R,y+rnd()*30,Math.sin(a)*R);c.lookAt(0,c.position.y,0);g.add(c)}return g}
export function sign(txt,w,h,bg='#ffd23f',fg='#1b1b22',px=150){const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex(1024,Math.round(1024*h/w),g=>{const H=Math.round(1024*h/w);g.fillStyle=bg;g.fillRect(0,0,1024,H);g.fillStyle=fg;g.font=`900 ${px}px Cairo`;g.textAlign='center';g.textBaseline='middle';g.direction='rtl';g.fillText(txt,512,H/2+px*.06)})}));return m}
