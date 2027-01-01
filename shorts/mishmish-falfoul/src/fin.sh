cd /tmp/claude-0/s/053201007761/scratchpad/toon/ep2
python3 - <<'P'
import json
C=json.load(open('cap/c.json')); inp=' -loop 1 -framerate 24 -t 3 -i cap/badge.png'; f="[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:.5:5:5:0,eq=saturation=1.06[u];[u][2:v]overlay=0:'110-260*pow(max(0,(t-1.9)/.3),2)':enable='lt(t,2.2)'[v0];"
for i,(k,a,b,t) in enumerate(C):
    inp+=f" -loop 1 -framerate 24 -t 47 -i cap/{i}.png"
    f+=f"[v{i}][{i+3}:v]overlay=0:'1430+34*pow(max(0,1-(t-{a})/.14),2)':enable='between(t,{a},{b})'[v{i+1}];"
f+=f"[v{len(C)}]format=yuv420p[o]"
open('ff.sh','w').write(f'ffmpeg -v error -y -framerate 24 -i fr/%05d.jpg -i mix.wav{inp} -filter_complex "{f}" -map "[o]" -map 1:a -t 47 -r 24 -c:v libx264 -preset medium -crf 18 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart ep2.mp4')
P
bash ff.sh
