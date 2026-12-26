# Which game scripts exist in the scenes we build (plus Resources)? Writes tools/used.txt: "dllguid fileID count" and per-area sizes.
import os,re,sys,collections
P='C:/RebornRec/port2018/ripped/ExportedProject/Assets'
g2p={}; 
for d,_,fs in os.walk(P):
    for f in fs:
        if f.endswith('.meta'):
            t=open(os.path.join(d,f),encoding='utf8',errors='replace').read(400); m=re.search(r'guid: ([0-9a-f]{32})',t)
            if m: g2p[m.group(1)]=os.path.join(d,f[:-5]).replace('\\','/')
TXT=('.unity','.prefab','.asset','.mat','.controller','.overridecontroller','.anim','.mixer','.playable','.shadervariants','.mask','.fontsettings','.physicmaterial','.spriteatlas','.lighting')
def deps(p):
    if not p.lower().endswith(TXT) or not os.path.isfile(p): return set(),[]
    t=open(p,encoding='utf8',errors='replace').read()
    s=re.findall(r'm_Script: \{fileID: (-?\d+), guid: ([0-9a-f]{32})',t)
    return set(re.findall(r'guid: ([0-9a-f]{32})',t)),s
def closure(roots):
    seen=set(roots); q=list(roots); scr=collections.Counter()
    while q:
        g,s=deps(q.pop()); scr.update(s)
        for x in g:
            p=g2p.get(x)
            if p and p not in seen: seen.add(p); q.append(p)
    return seen,scr
def find(n):
    for d,_,fs in os.walk(P):
        if n in fs: return os.path.join(d,n).replace('\\','/')
sc=[find(n+'.unity') for n in ('main_root','splash_screen','empty','ProfileSelection','dormroom2','reccenter','Quest_additive','Quest_Foyer','Quest_Armory','Quest_Hallway1','Quest_Hallway2','Quest_Hallway3','Quest_DeadIsland','Quest_Hallway4','Quest_Library','Quest_Hallway5','Quest_Battlefield','Quest_Cafeteria','discgolf')]; print(sc)
res=[os.path.join(d,f).replace('\\','/') for d,_,fs in os.walk(P) if '/Resources' in d.replace('\\','/') for f in fs if not f.endswith('.meta')]
size=lambda s: sum(os.path.getsize(p) for p in s if os.path.isfile(p))/1e6
# --- report
for n,r in [(os.path.basename(s),[s]) for s in sc]+[('Resources',res),('scenes',sc),('all',sc+res)]:
    seen,scr=closure(r); print(f'{n:28s} assets {len(seen):6d}  {size(seen):7.0f} MB  script types {len(scr)}')
    if n in('scenes','all'): open(f'C:/RebornRec/port2018/tools/used_{n}.txt','w').write('\n'.join(f'{g} {f} {c}' for (f,g),c in scr.items()))
dll=collections.Counter(g2p.get(g,'builtin '+g).split('/')[-1] for (f,g) in scr); print(dll)
print('res top', collections.Counter(p.split('/Resources/')[1].split('/')[0] for p in res).most_common(25), len(res))
