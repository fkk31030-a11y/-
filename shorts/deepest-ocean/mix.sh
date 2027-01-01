#!/bin/bash
# voice > sfx > music. SFX: CC0 library from .claude/skills/sound-effects
set -e; cd "$(dirname "$0")"; K=../../.claude/skills/sound-effects/sfx
python3 - "$K" > .mix.txt <<'P'
import sys
K=sys.argv[1]; W=K+"/kit/whoosh.ogg"; B=K+"/impact/kenney-sci-lowfrequency-explosion-000.ogg"; H=K+"/impact/fs-177242-cinematic-impact.ogg"; T=K+"/kit/impact.ogg"; R=K+"/kit/riser.ogg"
c=[(W,t-.05,.5) for t in (6,9.5,17.4,21,25.6,30.7,36.1,49.05)]+[(T,t,.55) for t in (3.28,4.0,4.75,14.45,39.5)]+[(B,t,.35) for t in (7.4,12.4,18.5,23.3,28.0)]+[(H,38.3,.45),(H,44.45,.7),(R,44.42-2.01,.45)]
print("\n".join(f"{f}|{int(t*1000)}|{v}" for f,t,v in c))
P
IN=(-i assets/vo.mp3 -i assets/music.mp3); FC=""; MX=""; n=2
while IFS='|' read -r f ms v; do IN+=(-i "$f"); FC+="[$n:a]aresample=48000,aformat=channel_layouts=stereo,volume=$v,adelay=$ms|$ms[s$n];"; MX+="[s$n]"; n=$((n+1)); done < .mix.txt
ffmpeg -v error -y "${IN[@]}" -filter_complex "$FC${MX}amix=inputs=$((n-2)):normalize=0[sfx];
[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=8:release=120,volume=5dB,apad,asplit[v][k];
[1:a]aresample=48000,volume='if(between(t,43.2,44.45),0.10,if(gt(t,44.45),0.5,0.62))':eval=frame[m];
[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[md];
[v][md][sfx]amix=inputs=3:normalize=0,atrim=0:49.8,afade=t=out:st=49.6:d=0.2,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[o]" -map "[o]" assets/mix.wav
rm .mix.txt
