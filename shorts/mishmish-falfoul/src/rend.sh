S=/tmp/claude-0/s/053201007761/scratchpad/toon; cd $S/ep2
for i in 0 1 2 3; do ( for p in "$((i*6)) 1128 24" "$i 1128 4"; do FURQ=.5 FURW=1.5 RX=648 SPP=4 xvfb-run -a blender -b -P scene.py -- fr $p; done > r$i.log 2>&1 ) & done; wait; ls fr | wc -l
