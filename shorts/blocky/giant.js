// Story: every time they laugh at him, he grows.
import * as L from './lib.js';const {T,cl,lerp,seg,io,out,back,elastic,track,P,pose,hop,rnd}=L;
export const DUR=33;
const G=[[0,26],[1.7,26],[1.71,.42],[5.0,.42],[5.6,.72,elastic],[8.0,.72],[8.6,1.32,elastic],[11.4,1.32],[12.2,3.4,elastic],[13.6,3.4],[15.9,14.5,io],[24.6,14.5],[25.4,9,elastic],[26,9],[26.7,4,elastic],[27.0,4],[27.7,1,elastic],[31.6,1],[33,3.2,k=>k*k]];
export function build({s,cam,setSun,hemi,sun,H}){
 const school=new T.Group(),city=new T.Group();s.add(school,city);city.position.x=600;s.add(L.clouds(46,14,150));const cc=L.clouds(60,14,170);cc.position.x=600;s.add(cc);
 // school yard
 {school.add(L.ground('#6cc458','#60b84d',300,3));const pad=L.box(26,.12,20,'#e2c48f',.03);pad.position.set(0,.0,-1);school.add(pad);const b=L.building(26,9,6,'#ff9d5c');b.position.set(0,0,-14);school.add(b);const d=L.box(3,3.6,.3,'#6b3f22',.05);d.position.set(0,1.8,-10.9);school.add(d);const sg=L.sign('المدرسة',6,1.3,'#ffd23f','#1b1b22',170);sg.position.set(0,4.35,-10.9);school.add(sg);
 for(const[x,z,k]of[[-9,-8,1.2],[9.5,-7,1.4],[-12,2,1.3],[12.5,3,1.1],[-15,-10,1.7],[16,-11,1.6]]){const t=L.tree(k);t.position.set(x,0,z);school.add(t)}for(let i=-9;i<=9;i++){if(Math.abs(i)<3)continue;const f=L.box(.3,1.1,.2,'#fff',.05);f.position.set(i*1.6,.55,-9.5);school.add(f)}}
 // city
 {city.add(L.ground('#8ccf74','#83c66b',400,6));const road=L.box(14,.12,300,'#4b4f5c',0);road.position.set(0,.02,-60);city.add(road);const cr=L.box(300,.1,12,'#4b4f5c',0);cr.position.set(0,.02,-26);city.add(cr);for(let i=0;i<30;i++){const l=L.box(.5,.1,3,'#ffe27a',0);l.position.set(0,.06,34-i*7);city.add(l)}
 const C=['#ff8a7a','#6fc3ff','#ffd166','#b79bff','#7be0b0','#ff9fd0','#f4f0e6'];let n=0;for(const x of[-15,-28,-42,15,28,42])for(let z=16;z>-110;z-=15){if(z<-18&&z>-34)continue;const h=9+rnd()*16+(z<-40?14:0);const b=L.building(10,h,10,C[n++%7]);b.position.set(x+(x>0?1:-1)*rnd()*1.5,0,z);city.add(b)}
 for(const[x,z,c]of[[-3.5,10,'#ff4d4d'],[3.5,2,'#2f7dff'],[-3.5,-9,'#ffd23f'],[3.5,-40,'#fff'],[20,-24,'#7be0b0'],[-18,-28,'#ff9d5c']]){const k=L.car(c);k.position.set(x,.06,z);if(Math.abs(x)>10)k.rotation.y=1.57;city.add(k)}for(let z=20;z>-14;z-=8)for(const x of[-8.2,8.2]){const t=L.tree(.75);t.position.set(x,0,z);city.add(t)}}
 const sami=L.makeChar({shirt:'#ff7a1a',pants:'#27407a',hair:'#3a2113',style:'spike',badge:'#ffd23f'});s.add(sami);
 const looks=[{shirt:'#8a3ffc',pants:'#22222b',hair:'#111118',style:'cap',skin:'#f0b98a',badge:'#ff4d6d'},{shirt:'#19b5a5',pants:'#444a5c',hair:'#d9822b',style:'flat'},{shirt:'#ff5fa2',pants:'#5b3fa8',hair:'#6b2d12',style:'long',skin:'#ffd9b5'},{shirt:'#3b82f6',pants:'#1f2937',hair:'#111',style:'spike',skin:'#a9713f'},{shirt:'#ffd23f',pants:'#375a2c',hair:'#4a2b17',style:'bun'},{shirt:'#ef4444',pants:'#333a4d',hair:'#c9a227',style:'flat',skin:'#c98a55'}];
 const kids=[...Array(14)].map((_,i)=>{const k=L.makeChar(looks[i%6]);s.add(k);return k});
 const phone=L.box(.2,.36,.04,'#14141c',.02);kids[0].userData.aR.add(phone);phone.position.set(0,-.72,.16);phone.rotation.x=1.4;
 // meteor
 const met=new T.Group(),core=new T.Mesh(new T.IcosahedronGeometry(6,1),new T.MeshStandardMaterial({color:'#6b4636',flatShading:true,emissive:'#ff4a00',emissiveIntensity:.7}));met.add(core);const flames=[...Array(26)].map((_,i)=>{const m=new T.Mesh(new T.BoxGeometry(1,1,1),new T.MeshBasicMaterial({color:['#ffde3b','#ff9a1f','#ff4a1c'][i%3],transparent:true,opacity:.92,fog:false}));m.userData={a:rnd()*6.28,r:rnd()*5,s:rnd(),v:.6+rnd()};met.add(m);return m});s.add(met);
 const debris=[...Array(70)].map((_,i)=>{const m=L.box(1,1,1,['#6b4636','#ff9a1f','#ffde3b','#8a5a44'][i%4],0);m.userData={d:new T.Vector3(rnd()-.5,rnd()*.9-.15,rnd()-.5).normalize(),v:14+rnd()*34,z:.4+rnd()*1.7,r:rnd()*9};s.add(m);return m});
 const conf=[...Array(130)].map((_,i)=>{const m=new T.Mesh(new T.PlaneGeometry(.22,.3),new T.MeshBasicMaterial({color:['#ff4d6d','#ffd23f','#3b82f6','#36d399','#fff'][i%5],side:2}));m.userData={x:(rnd()-.5)*22,z:(rnd()-.5)*18,y:rnd()*14,r:rnd()*9};s.add(m);return m});
 const puffs=[...Array(24)].map((_,i)=>{const m=new T.Mesh(new L.T.BoxGeometry(1,1,1),new T.MeshBasicMaterial({color:'#fff',transparent:true}));m.userData={a:i/24*6.283+rnd()*.2,v:.7+rnd()*.6};s.add(m);return m});
 const V=(x,y,z)=>cam.position.set(x,y,z),look=new T.Vector3(),shake=(a,t)=>{cam.position.x+=Math.sin(t*61)*a;cam.position.y+=Math.sin(t*73+1)*a};
 const put=(c,x,z,ry=0,y=0)=>{c.position.set(x,y,z);c.rotation.set(0,ry,0);c.visible=true;c.scale.setScalar(1)};
 const GR=[5.0,8.0,11.4,24.6,26,27.0];
 function update(t){
  const g=track(G,t),inCity=t<1.7||(t>=13.6&&t<27.9),X=inCity?600:0;school.visible=!inCity;city.visible=inCity;sami.visible=true;sami.scale.setScalar(g);kids.forEach(k=>k.visible=false);phone.visible=false;met.visible=false;debris.forEach(d=>d.visible=false);conf.forEach(d=>d.visible=false);cam.fov=50;cam.up.set(0,1,0);
  let sky='#7cc8ff',fog='#a9dcff';const face=(c,n)=>c.face(n);
  if(t<1.7){ // cold open: the giant
   sami.position.set(X,0,-34);sami.rotation.set(0,0,0);sami.scale.setScalar(17);pose(sami,{...P.run(t,5),aL:-2.2,aR:-2.4,o:.5,bend:.2,nod:.35});face(sami,'angry');
   kids.slice(0,10).forEach((k,i)=>{put(k,X-4+i%5*2+(i>4?.9:0),4+(i>4?-5:0)+t*4,0);pose(k,P.panic(t,i*1.7));face(k,'shock')});
   V(X+.8,1.5,15.5+t*3);look.set(X,17,-20);cam.fov=74;shake(.09*Math.pow(Math.max(0,Math.sin(t*5)),6)+.02,t);setSun(X,8,-10,46);
  }else if(t<5.0){ // meet Sami, tiny
   put(sami,0,1.2,0);sami.scale.setScalar(g);const lg=t>3.0;pose(sami,lg?P.sad(t):P.idle(t));face(sami,lg?'sad':'happy');if(!lg)pose(sami,{...P.idle(t),aR:-2.7,oR:.35+Math.sin(t*14)*.3});
   [[-1.35,-.3,.55],[1.35,-.3,-.55],[0,-1.3,0]].forEach(([x,z,r],i)=>{put(kids[i],x,z,r);pose(kids[i],lg?(i==1?P.laugh2(t,i):P.laugh(t,i*2)):P.idle(t,i));face(kids[i],lg?'laugh':'smug')});
   const k=io(seg(t,1.7,3.2));V(lerp(.5,.1,k),lerp(.55,1.0,k),lerp(3.0,5.6,k));look.set(0,lerp(.45,1.0,k),0);setSun(0,1,0,9);
  }else if(t<8.0){ // first growth, second laugh
   put(sami,0,1.2,0);sami.scale.setScalar(g);const lg=t>6.4;pose(sami,t<6?P.shock(t):lg?P.sad(t):P.idle(t));face(sami,t<6.3?'shock':lg?'sad':'meh');
   [[-1.35,-.3,.55],[1.35,-.3,-.55],[0,-1.3,0]].forEach(([x,z,r],i)=>{put(kids[i],x,z,r);pose(kids[i],lg?(i==2?P.laugh2(t,i):P.laugh(t,i*2)):P.shock(t));face(kids[i],lg?'laugh':'shock')});
   const k=io(seg(t,5,6.4));V(lerp(-1.6,.6,k),lerp(.7,1.15,k),lerp(4.2,5.7,k));look.set(0,.95,0);setSun(0,1,0,9);
  }else if(t<11.4){ // taller than them; the phone comes out, whole school laughs
   put(sami,0,.6,0);sami.scale.setScalar(g);const lg=t>9.3;pose(sami,t<8.9?P.shock(t):lg?P.sad(t):P.idle(t));face(sami,t<9?'shock':lg?'sad':'meh');
   kids.forEach((k,i)=>{const a=(i/14)*4.4+.94,R=i<3?2.3:3.6+(i%2)*1.1;const px=i<3?[-2.3,2.3,-.6][i]:Math.cos(a+1.57)*R*1.1,pz=i<3?[1.2,1.0,-2][i]:-Math.abs(Math.sin(a))*R-.6;if(i>2&&t<9.2)return;put(k,px,pz,Math.atan2(-px,.6-pz));if(i>2)k.position.y=hop(t,12,i,.12)*(lg?1:0);const la=lg;pose(k,la?(i%3?P.laugh(t,i*1.3):P.laugh2(t,i)):P.shock(t));face(k,la?'laugh':'shock')});
   phone.visible=lg;if(lg)pose(kids[0],{...P.laugh(t),aR:-1.55,oR:-.2});
   const k=io(seg(t,8.8,10));V(lerp(2.4,.3,k),lerp(.9,2.6,k),lerp(5.4,9.2,k));look.set(0,lerp(1.2,1.35,k),0);setSun(0,1,0,11);
  }else if(t<13.6){ // giant in the yard
   put(sami,0,-1.5,0);sami.scale.setScalar(g);pose(sami,t<12.5?P.shock(t):{...P.idle(t),nod:.35});face(sami,'shock');
   kids.slice(0,8).forEach((k,i)=>{const px=-4.2+i*1.2;put(k,px,2.6+(i%2)*1.1+seg(t,12.5,13.6)*3,t>12.5?0:Math.PI);pose(k,t>12.5?P.panic(t,i*2):P.shock(t));face(k,'shock')});
   V(lerp(-2.5,-1.2,seg(t,11.4,13.6)),.9,11);look.set(0,3.2,0);cam.fov=58;shake(.05*(1-seg(t,11.6,12.6)),t);setSun(0,2,0,14);
  }else if(t<16.2){ // the video goes viral, he grows past the buildings
   put(sami,X,-14,0);sami.scale.setScalar(g);pose(sami,{...P.shock(t),bend:0});face(sami,'shock');
   kids.slice(0,8).forEach((k,i)=>{put(k,X-5+i*1.45,9+(i%3)*1.5,Math.PI);pose(k,P.shock(t+i));face(k,'shock')});const k=io(seg(t,13.6,15.9));V(X+lerp(3,1.5,k),lerp(2.5,2.2,k),lerp(19,23,k));look.set(X,lerp(5,15,k),-14);cam.fov=lerp(52,64,k);shake(.06*k*(1-seg(t,15.8,16.2)),t);setSun(X,8,-8,40);
  }else if(t<18.9){ // everyone runs, he is alone
   put(sami,X,-14,0);sami.scale.setScalar(g);const d=t-16.2;pose(sami,{...P.sad(t),lL:-1.45,lR:-1.45,ls:.16,bend:.28,nod:.3});sami.position.y=-.52*g;face(sami,'sad');
   kids.slice(0,10).forEach((k,i)=>{put(k,X-5+i%5*2.5,-1+(i>4?-3:0)+d*8,0);pose(k,P.panic(t,i*2));face(k,'shock')});
   const k=io(seg(t,16.2,18.9));V(X+lerp(5,1.6,k),lerp(5,9,k),lerp(24,20,k));look.set(X,lerp(9,13,k),-14);cam.fov=62;setSun(X,8,-8,40);sky='#8fb9dc';fog='#b4cfe4';
  }else if(t<21.2){ // meteor!
   const k=seg(t,18.9,21.2);put(sami,X+3,-20,.1);sami.scale.setScalar(g);pose(sami,{...P.idle(t),nod:-.45,look:-.3});face(sami,t<20.2?'shock':'angry');
   met.visible=true;met.position.set(X-26+k*13,86-k*40,-70+k*22);met.scale.setScalar(1.75);kids.slice(0,10).forEach((q,i)=>{put(q,X-5+i%5*2.4,8+(i>4?-3:0),Math.PI);pose(q,i%2?P.shock(t):P.panic(t,i));face(q,'shock')});
   V(X+1,1.7,19);look.set(X-3,19-k*2,-30);cam.fov=72;shake(.03+.06*k,t);setSun(X,8,-8,42);sky='#ff9a62';fog='#ffb27a';
  }else if(t<24.0){ // jump and punch
   const j=seg(t,21.2,22.15),a=t-22.15,y=t<22.15?out(j)*17:Math.max(0,17-a*a*10);put(sami,X+3,-20,-.12,y);sami.scale.setScalar(g);pose(sami,t<22.15?{aR:lerp(.9,-2.95,io(seg(t,21.75,22.1))),aL:.5,oR:.15,lL:.5,lR:-.35,nod:-.35,twist:lerp(-.5,.4,seg(t,21.7,22.1))}:{...P.cheer(t),aL:.1});face(sami,t<22.4?'angry':'happy');
   const hit=new T.Vector3(X-2.5,50,-22);if(t<22.15){met.visible=true;met.position.lerpVectors(new T.Vector3(X-13,62,-48),hit,j*j);met.scale.setScalar(1.75)}else debris.forEach(d=>{const u=d.userData;d.visible=true;d.position.copy(hit).addScaledVector(u.d,u.v*out(cl(a/1.5))*1.3);d.position.y-=a*a*9;d.rotation.set(a*u.r,a*u.r*.7,0);d.scale.setScalar(u.z*cl(1.9-a,0,1))});
   kids.slice(0,10).forEach((q,i)=>{put(q,X-5+i%5*2.4,8+(i>4?-3:0),Math.PI);pose(q,a>0?P.cheer(t,i):P.shock(t));if(a>.3)q.position.y=hop(t,11,i);face(q,'shock')});
   V(X+1,1.7,21);look.set(X,24,-24);cam.fov=78;shake(t>22.15?.5*Math.exp(-a*3.2):.04,t);setSun(X,10,-14,50);const w=seg(t,22.15,22.7);sky='#'+new T.Color('#ff9a62').lerp(new T.Color('#7cc8ff'),w).getHexString();fog='#'+new T.Color('#ffb27a').lerp(new T.Color('#a9dcff'),w).getHexString();
  }else if(t<27.9){ // thank you -> he shrinks
   put(sami,X,-6,0);sami.scale.setScalar(g);pose(sami,{...P.idle(t),aR:t<26.9?-2.7:0,oR:.4+Math.sin(t*9)*.25,nod:.25});face(sami,'happy');
   kids.forEach((q,i)=>{const sd=i%2?1:-1,r=Math.floor(i/2);put(q,X+sd*(2.0+r%3*1.3),-1.2+Math.floor(r/3)*2.2,Math.PI+sd*-.35);q.position.y=hop(t,10,i*1.4,.4);q.rotation.y=Math.PI-sd*.5;pose(q,P.cheer(t,i));face(q,'happy')});
   const big=cl((g-1)/13.5);V(X+lerp(.4,2.4,big),lerp(1.7,2.4,big),lerp(5.2,24,big));look.set(X,lerp(1.0,14,big),-6);cam.fov=lerp(48,70,big);setSun(X,6,-4,lerp(14,36,big));confetti(t,X,-4);
  }else{ // happy ending... and the slip
   put(sami,0,1,0);sami.scale.setScalar(g);const lg=t>30.5,grow=t>31.6;[[-1.15,.7,.35],[1.15,.7,-.35],[-2.1,-.6,.4],[2.1,-.6,-.4],[0,-1.2,0]].forEach(([x,z,r],i)=>{put(kids[i],x,z,r);if(i==1&&lg&&!grow){pose(kids[i],P.laugh2(t));face(kids[i],'laugh')}else if(t>31.0){pose(kids[i],{...P.shock(t),look:i==1?0:.5*(x<1.1?1:-1)});face(kids[i],'shock')}else{pose(kids[i],lg?P.idle(t):P.cheer(t,i));face(kids[i],'happy');if(!lg)kids[i].position.y=hop(t,9,i,.25)}});
   const slip=seg(t,29.7,30.0);if(t>29.7&&t<30.9){pose(sami,{lL:-1.5*slip,lR:-1.3*slip,aL:-2.4*slip,aR:-2.4*slip,o:.5});sami.position.y=t<30.0?Math.sin(slip*3.14)*.7:-.52*g;face(sami,'shock')}else if(t>=30.9){pose(sami,grow?P.shock(t):{...P.idle(t),nod:.1});face(sami,grow?'angry':'meh')}else{pose(sami,P.cheer(t));face(sami,'happy')}
   const k=io(seg(t,31.5,33));V(lerp(.2,0,k),lerp(1.5,.7,k),lerp(6.4,6.2,k));look.set(0,lerp(1.05,2.6,k),0);cam.fov=lerp(48,62,k);shake(.05*k,t);setSun(0,1,0,10);if(t<29.6)confetti(t,0,0);
  }
  flames.forEach(m=>{const u=m.userData,k=(t*1.7*u.v+u.s)%1;m.position.set(-.35*k*22+Math.cos(u.a)*u.r*(1-k*.6),k*30+2,-k*6+Math.sin(u.a)*u.r*(1-k*.6));m.scale.setScalar((1-k)*5+.3);m.rotation.set(k*5,u.a+k*4,0)});core.rotation.set(t*2,t*1.4,0);
  let pg=0;for(const a of GR)if(a<20&&t>=a&&t<a+.6)pg=a;puffs.forEach(m=>{m.visible=!!pg;if(pg){const k=(t-pg)/.6,u=m.userData,R=(.5+g*.9)*(1+out(k)*u.v*1.4);m.position.set(sami.position.x+Math.cos(u.a)*R,.2*g+k*g*.35,sami.position.z+Math.sin(u.a)*R);m.scale.setScalar(g*.34*(1-k)+.01);m.material.opacity=1-k}});
  s.background.set(sky);s.fog.color.set(fog);cam.lookAt(look)}
 function confetti(t,x,z){conf.forEach(m=>{const u=m.userData;m.visible=true;m.position.set(x+u.x+Math.sin(t*2+u.r)*.5,((u.y-t*3.2)%14+14)%14,z+u.z);m.rotation.set(t*4+u.r,t*3+u.r,0)})}
 const cm=g=>Math.round(g*142);
 function hud(t){const g=t<1.7?26:track(G,t),X=(...a)=>H.text(...a),y=1395;
  if(t>=1.7){const c=cm(g),txt=c>=1000?(c/100).toFixed(0)+' متر':c+' سم';let p=1;for(const a of GR)if(t>=a&&t<a+.5)p=1+.28*(1-(t-a)/.5);const hot=p>1.02;H.raw(`<div style="position:absolute;left:0;right:0;top:190px;text-align:center"><div style="display:inline-block;background:#14141ce6;border:7px solid ${hot?'#ffd23f':'#fff'};border-radius:36px;padding:2px 44px 12px;transform:scale(${p})"><span style="font-size:46px;opacity:.85">طول سامي </span><span style="font-size:88px;color:${hot?'#ffd23f':'#fff'}">${txt}</span></div></div>`)}
  X('كل ما ضحكوا عليه…<br><span style="color:#ffd23f">يكبر!</span>',215,112,0,t,{end:1.7,pop:0});
  if(t>=1.62&&t<1.78)H.flash(1-Math.abs(t-1.7)/.08);
  X('سامي أصغر ولد بالمدرسة',y,84,1.85,t,{end:3.0});H.bubble('هههه يا قزم!',kids[0],2.05,3.05,t,{end:5,shake:2});H.bubble('ههههه',kids[1],2.05,3.7,t,{end:5,shake:3});X('الكل يضحك عليه 😂',y,84,3.4,t,{end:5});
  X('لحظة… هو كبر؟! 😳',y,92,5.1,t,{end:6.45,color:'#ffd23f'});H.bubble('شكلك يضحك ههههه',kids[0],2.05,6.5,t,{end:8,shake:2,size:52});X('ضحكوا مرة ثانية',y,84,6.9,t,{end:8});
  X('كبر أكثر! 😱',y,104,8.1,t,{end:9.2,color:'#ffd23f'});H.bubble('صوّروه! ههههه',kids[0],2.05,9.4,t,{end:11.4,shake:2});X('المدرسة كلها ضحكت',y,84,9.8,t,{end:11.4});
  X('وش سويتوا؟! 💀',y,104,11.6,t,{end:13.6,color:'#ff5a5a'});
  if(t>=13.6&&t<16.2){const n=Math.round(Math.pow(10,2+4*io(seg(t,13.7,15.8)))).toLocaleString('en-US');X(`انتشر المقطع 📱<br><span style="color:#ffd23f">${n}</span> شخص يضحك`,1340,82,13.65,t,{end:16.2})}
  X('الكل خاف منه…',y,92,16.4,t,{end:17.6});X('وصار وحيد 💔',y,100,17.6,t,{end:18.9,color:'#9fd8ff'});X('وفجأة… نيزك! ☄️',y,108,19.05,t,{end:21.2,color:'#ff5a3a'});H.red(t>18.9&&t<22.15?.5+.35*Math.sin(t*9):0);
  if(t>=22.15&&t<22.75)H.flash(1-(t-22.15)/.6);X('سامي أنقذ المدينة! 💪',y,80,22.6,t,{end:24,color:'#ffd23f'});
  H.bubble('شكرًا سامي!',kids[0],2.05,24.3,t,{end:27.8});H.bubble('شكرًا!',kids[3],2.05,25.7,t,{end:27.8});X('ومع كل «شكرًا»… يصغر ❤️',y,72,24.8,t,{end:27.9});
  X('رجع طبيعي وصار عنده أصحاب',1395,74,28.1,t,{end:29.7});if(t>29.7)H.bubble('هه…',kids[1],2.05,30.6,t,{end:31.5});X('لا تضحك!!! 😨',y,124,31.0,t,{end:33,color:'#ff5a5a',rot:Math.sin(t*45)*1.5});if(t>32.85)H.flash((t-32.85)/.15)}
 return{update,hud}}
