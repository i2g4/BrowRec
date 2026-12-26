# Moves every asset the chosen scenes never use to ripped/unused (nothing deleted). Keeps all shaders, code and project settings references.
import os,re,shutil,glob
src=open('C:/RebornRec/port2018/tools/used.py').read().split('# --- report')[0]; exec(src)
ps=set(); 
for f in glob.glob(P+'/../ProjectSettings/*.asset'):
    if 'EditorBuild' in f: continue
    ps|={g2p[g] for g in re.findall(r'guid: ([0-9a-f]{32})',open(f,encoding='utf8',errors='replace').read()) if g in g2p}
sh=[p for p in g2p.values() if p.lower().endswith(('.shader','.cginc','.shadervariants','.compute'))]
keep,_=closure(sc+res+list(ps)+sh); U='C:/RebornRec/port2018/ripped/unused'; n=b=0
allf=[p for p in g2p.values() if os.path.isfile(p)]
for p in allf:
    r=p[len(P):]
    if p in keep or r.startswith(('/Plugins/','/Editor/','/PortShim/','/link.xml')): continue
    b+=os.path.getsize(p); n+=1; os.makedirs(os.path.dirname(U+r),exist_ok=True)
    for e in('','.meta'): shutil.move(p+e,U+r+e)
print('moved',n,'files',round(b/1e6),'MB; left',len(allf)-n)
import collections; c=collections.Counter(); 
for p in allf:
    if os.path.isfile(p): c[p[len(P)+1:].split('/')[0]]+=os.path.getsize(p)/1e6
print({k:round(v) for k,v in c.most_common(15)})
