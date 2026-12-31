// Sky obby: three levels, each fall is funnier, and the finish line lies.
import * as L from './lib.js';const {T,cl,lerp,seg,io,out,back,P,pose,hop,rnd}=L;
export const DUR=30;
// platforms along -z: [x, y, z, width, depth, colour]
const LV=[{t0:0,c:['#6fe08a','#4ccf6e'],w:2.2},{t0:7,c:['#ffd23f','#ffb52e'],w:1.35},{t0:15.2,c:['#c86bff','#9a35ea'],w:.72}];
const PF=[];const GAP=3.4;for(let i=0;i<26;i++){const l=i<8?0:i<17?1:2;PF.push([Math.sin(i*1.35)*(l==0?.7:l==1?1.5:2),i*.42,-i*GAP,LV[l].w,l])}
// hops: [take-off time, landing time, from, to]
const J=[];const go=(t,from,to,d)=>{for(let i=from;i<to;i++){J.push([t,t+d,i,i+1]);t+=d+.06}return t};
go(1.9,0,8,.55);                         // level 1 clean, reaches 8 at ~6.8
go(7.2,8,11,.5);                         // level 2: slips at 11->12 (fall 8.9)
go(10.9,8,16,.43);                       // second try reaches 16 at 14.8
go(15.6,16,19,.55);                      // level 3: falls 17.5
go(19.4,16,24,.42);                      // perfect run reaches 24 at 23.3
const FALL=[[8.9,10.7,11,12],[17.45,19.2,19,20]];
export function build({s,cam,setSun,H}){
 const c1=L.clouds(-4,16,110);s.add(c1);const c2=L.clouds(34,16,140);s.add(c2);
 const sea=new T.Mesh(new T.PlaneGeometry(700,700),new T.MeshBasicMaterial({color:'#ff6a2a'}));sea.rotation.x=-1.5708;sea.position.y=-26;s.add(sea);const lb=[...Array(60)].map(()=>{const m=new T.Mesh(new T.BoxGeometry(5+rnd()*9,.6,5+rnd()*9),new T.MeshBasicMaterial({color:rnd()>.5?'#ffa030':'#ff4a1c'}));m.position.set((rnd()-.5)*130,-26,-rnd()*150+25);m.userData.p=rnd()*6;s.add(m);return m});
 const pf=PF.map(([x,y,z,w,l],i)=>{const m=L.box(w,.45,w,LV[l].c[i%2],.08);m.position.set(x,y-.225,z);s.add(m);return m});
 const start=L.box(5,.6,4,'#fff',.1);start.position.set(0,-.32,.6);s.add(start);
 const fi=PF[25],fin=L.box(7,.6,6,'#fff',.1);fin.position.set(fi[0],fi[1]-.31,fi[2]-1.6);s.add(fin);pf[25].visible=false;
 const gate=new T.Group();for(const x of[-2,2]){const p=L.box(.4,4,.4,'#8a3ffc',.08);p.position.set(x,2,0);gate.add(p)}const ban=L.sign('النهاية',4.4,1.2,'#8a3ffc','#ffffff',190);ban.position.set(0,3.7,.22);gate.add(ban);gate.position.set(fi[0],fi[1],fi[2]-2.4);s.add(gate);
 const cup=new T.Group();for(const[w,h,y]of[[.7,.2,.1],[.25,.4,.4],[.8,.7,.9]]){const b=L.box(w,h,w,'#ffd23f',.05,{emissive:'#ffb300',emissiveIntensity:.4});b.position.y=y;cup.add(b)}cup.position.set(fi[0],fi[1],fi[2]-1.4);s.add(cup);
 const sami=L.makeChar({shirt:'#ff7a1a',pants:'#27407a',hair:'#3a2113',style:'spike',badge:'#ffd23f'});s.add(sami);
 const bird=new T.Group(),bb=L.box(.5,.45,.6,'#ffffff',.1),bk=L.box(.16,.12,.2,'#ff8a1f',.03),e1=L.box(.07,.09,.03,'#111',0),e2=e1.clone(),w1=L.box(.5,.08,.35,'#dfe6f2',.03),w2=w1.clone();bk.position.set(0,0,.38);e1.position.set(-.13,.09,.31);e2.position.set(.13,.09,.31);w1.position.x=-.45;w2.position.x=.45;bird.add(bb,bk,e1,e2,w1,w2);s.add(bird);
 const conf=[...Array(110)].map((_,i)=>{const m=new T.Mesh(new T.PlaneGeometry(.2,.28),new T.MeshBasicMaterial({color:['#ff4d6d','#ffd23f','#3b82f6','#36d399','#fff'][i%5],side:2}));m.userData={x:(rnd()-.5)*9,z:(rnd()-.5)*9,y:rnd()*9,r:rnd()*9};s.add(m);return m});
 const at=i=>PF[i],look=new T.Vector3();
 function state(t){for(const[a,b,f,g]of FALL)if(t>=a&&t<b){const p=at(f),q=at(g),d=t-a,k=Math.min(d*1.7,.93);return{x:lerp(p[0],q[0],k)+(f==11?.75:0)*k,y:lerp(p[1],q[1],k)+d*5.5-d*d*15,z:lerp(p[2],q[2],k),fall:d,i:f}}
  let last=null;for(const j of J){if(t>=j[0])last=j}
  if(!last)return{x:0,y:0,z:0,i:0};const re=t>=10.7&&t<10.9?8:t>=19.2&&t<19.4?16:null;if(re!=null){const p=at(re);return{x:p[0],y:p[1],z:p[2],i:re}}
  const[a,b,f,g]=last,p=at(f),q=at(g),k=seg(t,a,b);return{x:lerp(p[0],q[0],k),y:lerp(p[1],q[1],k)+Math.sin(k*3.1416)*1.15,z:lerp(p[2],q[2],k),air:k>0&&k<1?k:0,i:k<1?f:g,dir:Math.atan2(q[0]-p[0],q[2]-p[2])}}
 const smooth=(t)=>{let x=0,y=0,z=0,n=0;for(let d=-.5;d<=.51;d+=.1){const q=state(Math.max(0,t+d));x+=q.x;y+=q.fall!=null?at(q.i)[1]:q.y;z+=q.z;n++}return[x/n,y/n,z/n]};
 function update(t){let shake=0;sami.visible=true;sami.rotation.set(0,0,0);sami.scale.setScalar(1);conf.forEach(m=>m.visible=false);bird.visible=false;cam.fov=62;cup.visible=true;gate.rotation.x=0;const q=state(t);sami.position.set(q.x,q.y,q.z);
  lb.forEach(m=>m.position.y=-26+Math.sin(t*2+m.userData.p)*.8);pf.forEach((m,i)=>{m.position.y=PF[i][1]-.225-(q.i==i&&!q.air&&q.fall==null?.07:0)});
  const cut=t<10.7?t:Math.max(t,t<17?10.7:t<19.2?t:19.2),[sx,sy,sz]=(t>=10.7&&t<11.3)||(t>=19.2&&t<19.8)?[q.x,at(q.i)[1],q.z]:t>10.1&&t<10.7||t>18.6&&t<19.2?[at(q.i)[0],at(q.i)[1],at(q.i)[2]]:smooth(t);
  if(t<1.9){sami.position.set(0,0,0);sami.rotation.y=t<1.5?0:Math.PI*seg(t,1.5,1.75);pose(sami,t<1.5?{...P.idle(t),aR:-2.8,oR:.3+Math.sin(t*13)*.25}:P.idle(t));sami.face('happy');const k=io(seg(t,.0,1.8));cam.position.set(lerp(-3.2,0,k),lerp(1.5,4.2,k),lerp(4.6,6.6,k));look.set(0,lerp(1.4,1.2,k),lerp(-1,-4,k))}
  else if(t<23.4){sami.rotation.y=(q.dir??Math.PI);if(q.fall!=null){sami.rotation.y=Math.PI*(1-Math.min(1,q.fall*3));sami.rotation.z=q.fall*(q.i==11?2:-2.6);pose(sami,P.panic(t));sami.face('shock')}else if(q.air){pose(sami,{aL:-2.6,aR:-2.6,o:.35,lL:.7*Math.cos(q.air*3),lR:-.7*Math.cos(q.air*3),bend:.1})}else pose(sami,{bend:.2,bob:-.04});
   cam.position.set(sx*.45,sy+4.1,sz+6.6);look.set(sx*.8,sy+.9,sz-3.2);if(q.fall!=null){look.x=lerp(look.x,q.x,.7);look.y-=Math.min(q.fall*3,3.6);look.z+=Math.min(q.fall*2,2.4)}}
  else{const f=t-23.4,px=fi[0],py=fi[1],pz=fi[2];
   if(f<.55){const p=at(24),k=f/.55;sami.position.set(lerp(p[0],px,k),lerp(p[1],py,k)+Math.sin(k*3.14)*1.2,lerp(p[2],pz+.2,k));sami.rotation.y=Math.PI;pose(sami,P.cheer(t))}
   else{sami.position.set(px,py,pz+.2);if(t<26.4){sami.rotation.y=0;sami.position.y+=hop(t,12,0,.4);pose(sami,P.cheer(t));sami.face('laugh')}
    else if(t<27.7){pose(sami,{...P.idle(t),look:t>26.9?.5:0,nod:-.2});sami.face('meh')}
    else{const d=t-27.7,sq=Math.min(1,d*4);sami.rotation.x=1.45*Math.min(1,d*3);sami.position.z+=d*4.4;sami.position.y+=.25+Math.min(0,.6*d-Math.max(0,d-.45)**2*14);pose(sami,P.panic(t));sami.face('shock')}
    if(t>25.9){bird.visible=true;const k=io(seg(t,25.9,26.8)),h=t>27.45?Math.sin(seg(t,27.45,27.75)*3.14):0;bird.position.set(px+lerp(7,.0,k),py+lerp(5,1.35,k)+(k<1?0:Math.sin(t*5)*.05),pz-lerp(2,1.15,k)+h*.75);bird.rotation.y=lerp(-1.4,0,k);w1.rotation.z=Math.sin(t*26)*.6;w2.rotation.z=-w1.rotation.z;bird.scale.setScalar(1.1)}
    if(t<26.4)conf.forEach(m=>{const u=m.userData;m.visible=true;m.position.set(px+u.x,py+((u.y-t*3)%9+9)%9,pz+u.z);m.rotation.set(t*4+u.r,t*3,0)})}
   const k=io(seg(f,0,.9)),p=at(24);cam.position.set(lerp(p[0]*.45,px+.4,k),lerp(p[1]+4.1,py+2.1,k),lerp(p[2]+6.6,pz+7.2,k));look.set(px,lerp(py+.9,py+1.5,k),pz-1);if(t>27.7){const d=t-27.7;look.y-=Math.min(2.6,Math.max(0,d-.3)*3);shake=.12*Math.exp(-d*5)}}
  setSun(sami.position.x,Math.max(sami.position.y,-2),sami.position.z-3,13);cam.position.x+=Math.sin(t*61)*shake;cam.position.y+=Math.sin(t*73)*shake;for(const c of[c1,c2]){c.position.z=cam.position.z;c.position.y=cam.position.y*.8}cam.lookAt(look)}
 function hud(t){const X=(...a)=>H.text(...a),Y='#ffd23f',y=1395;
  X('99% يخسرون<br>بالمستوى الثالث!',190,108,0,t,{end:1.9,pop:0});
  const l=t<7?0:t<15.4?1:2;if(t>=1.9&&t<23.6){const c=['#5fe39a',Y,'#ff6b6b'][l],n=['سهل 😎','صعب 😬','مستحيل 💀'][l],a=[1.9,7,15.4][l];X(`المستوى ${l+1}`,185,72,a,t);X(n,275,124,a,t,{color:c})}
  const dead=t<8.95?0:t<17.5?1:2;if(t>=1.9&&t<23.6)X(`السقطات: ${dead}`,y+15,62,dead?[0,8.95,17.5][dead]:1.9,t,{color:dead?'#ff8a8a':'#fff'});
  X('سهلة مررة!',1290,84,4.2,t,{end:6.6});X('لاااا!',760,190,9.0,t,{end:10.6,color:'#ff5a5a',rot:-6});X('مرة ثانية…',1290,84,10.75,t,{end:12.2});X('مو معقول!!',760,160,17.6,t,{end:19.1,color:'#ff5a5a',rot:5});X('آخر محاولة…',1290,90,19.25,t,{end:20.8,color:Y});X('لا تتنفس 😰',1290,84,21.2,t,{end:23.2});
  if(t>=23.95&&t<24.3)H.flash(1-(t-23.95)/.35);X('فزززت!!! 🏆',200,140,23.95,t,{end:26.4,color:Y});X('أنا من الـ 1%!',y,92,24.7,t,{end:26.4});H.bubble('كواك؟',bird,.8,26.9,t,{end:27.5});X('…',200,150,26.5,t,{end:27.5});X('لااااااا!',530,150,27.75,t,{end:30,color:'#ff5a5a',rot:Math.sin(t*40)*2});X('كم مرة سقطت أنت؟ 👇',y,80,28.3,t,{end:30,color:Y})}
 return{update,hud}}
