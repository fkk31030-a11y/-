// node render.js <out.mp4> [workers] [firstFrame] [endFrame]   |   node render.js --stills t1,t2,... <dir>
const {chromium}=require('playwright'),fs=require('fs'),{spawn,execFileSync}=require('child_process'),path=require('path');
const FPS=30,DUR=49.8,TOT=Math.round(FPS*DUR),caps=fs.readFileSync(path.join(__dirname,'captions.json'),'utf8');
(async()=>{const b=await chromium.launch();const pg=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error(e));await p.addInitScript('window.CAPS='+caps);await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>window.ready());return p};
if(process.argv[2]=='--stills'){const p=await pg(),d=process.argv[4];let i=0;for(const t of process.argv[3].split(',')){await p.evaluate(t=>frame(t),+t);await p.screenshot({path:`${d}/s${String(i++).padStart(2,'0')}.jpg`,type:'jpeg',quality:85})}await b.close();return}
const out=process.argv[2],W=+(process.argv[3]||4),A=+(process.argv[4]||0),Z=+(process.argv[5]||TOT),parts=[];
await Promise.all([...Array(W)].map(async(_,w)=>{const a=A+Math.floor((Z-A)*w/W),z=A+Math.floor((Z-A)*(w+1)/W),f=`${out}.part${w}.mp4`;parts[w]=f;const p=await pg();
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','1',f],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(t=>frame(t),i/FPS);const s=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r))}));await b.close();
fs.writeFileSync(out+'.txt',parts.map(p=>`file '${path.resolve(p)}'`).join('\n'));execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]);parts.forEach(p=>fs.unlinkSync(p));fs.unlinkSync(out+'.txt')})();
