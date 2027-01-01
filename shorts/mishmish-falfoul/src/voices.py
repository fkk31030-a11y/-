import json,subprocess,soundfile as sf,numpy as np
B=json.load(open('tts/el/best.json')); P={'m':(.90,1.02),'f':(1.22,1.06),'s':(1.04,1.0)}
B['f6'][1]='NAiT'; B['m3'][1]='kIzn' if B['m3'][1] not in('kIzn',) else B['m3'][1]
o={}; env={}
for k,(q,g,tx,d) in B.items():
    p,t=P[k[0]]; subprocess.run(['ffmpeg','-v','error','-y','-i',f'tts/el/{k}_{g}.wav','-af',f'rubberband=pitch={p}:tempo={t}:formant=shifted',f'ep2/v/{k}.wav'],check=True)
    a,s=sf.read(f'ep2/v/{k}.wav'); a=a/np.abs(a).max()*.9; sf.write(f'ep2/v/{k}.wav',a,s); o[k]=dict(text=tx,dur=round(len(a)/s,2))
    n=s/24; e=np.array([np.sqrt((a[int(i*n):int((i+1)*n)]**2).mean()) for i in range(int(len(a)/n))]+[0,0]); e=e/np.percentile(e,92); e=np.clip((e-.12)/.88,0,1.1)**.8; e=np.convolve(np.pad(e,1),[.2,.6,.2],'valid'); env[k]=[round(float(x),3) for x in e]
    print(k,g,o[k]['dur'],tx)
json.dump(o,open('ep2/lines.json','w'),ensure_ascii=False); json.dump(env,open('ep2/env_mix.json','w'))
