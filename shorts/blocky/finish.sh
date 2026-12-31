#!/bin/bash
# finish.sh <name> <silent.mp4> <mix.wav> <out.mp4> : two-pass loudness to -14.5 LUFS, then mux
set -e; m=$(ffmpeg -nostats -i "$3" -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}'); g=$(python3 -c "print(-14.3-($m))")
ffmpeg -v error -y -i "$2" -i "$3" -map 0:v -map 1:a -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p -af "volume=${g}dB,alimiter=limit=0.78:level=0:attack=3:release=60" -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$4"
echo "$1 $(ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv=p=0 "$4"|tr '\n' ' ') $(ffmpeg -nostats -i "$4" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):' | tail -2 | tr '\n' ' ')"
