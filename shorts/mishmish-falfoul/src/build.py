# assembles scene.py = episode 1's sets and characters (unchanged) + episode 2's props and acting
import sys
S=sys.argv[1]; s=open(S+'/ep1/toon.py').read(); i=s.index('# ---------- shots'); j=s.index("sc.render.engine='BLENDER_EEVEE'")
a=s[:i].replace("D='%s/'"%S,"D='%s/ep2/'"%S); k=a.index("T0=dict("); a=a[:k]+a[a.index('\n',k)+1:]
a=a.replace("def talk(w,t):",open(S+'/ep2/times.py').read()+"def talk(w,t):")
open(S+'/ep2/scene.py','w').write(a+open(S+'/ep2/props.py').read()+open(S+'/ep2/fur.py').read()+open(S+'/ep2/act2.py').read()+s[j:].replace("l_.name in('key','rim')","l_.name=='key'"))
