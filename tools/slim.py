# Leaves other activities' items out of the Dorm Room build and gives resources their original [Name]s back.
# usage: slim.py          -> only report      slim.py apply -> move/rename (moves go to ripped/unused, nothing is deleted)
import os,re,sys,shutil
sys.argv,ARG=[sys.argv[0]],sys.argv[1:]
src=open('C:/RebornRec/port2018/tools/used.py').read().split('# --- report')[0]; exec(src)
X=re.compile(r'arena|quest|recroyale|battleroyale|paintball|dodgeball|paddle|bowling|discgolf|disc_golf|charades|consumable|potion|crossbow|bow_|arrow|soccer|splash_store|lootchest|loottool|holotar|nodevis|node_|shape_|gizmo|dolly|sandboxset|rccar|grenade|encounter|enemy|costume|jumbotron|glider|die_|dart_|playingcard|pokerchip|pingpong|basketball|microphone|stagelight|greenscreen|flagtool|merch|reccenter|creationcontext|particleemitter|sandbox|whip|makerpen|shapecontainer|swingingaxe|snapping|imposterradio|goblin|pirate',re.I)
base=set(closure(sc)[0]); pre=[p for p in res if p.endswith('.prefab')]
out=[p for p in pre if X.search(os.path.basename(p))]; added={x.split('\t')[1].lower() for x in open('C:/RebornRec/port2018/link/addback.txt',encoding='utf8').read().split('\n') if '\t' in x}; out=[p for p in out if p.replace('\\','/').lower() not in added]; out_ok=[p for p in out] # what addback.py brought back stays
keep=[p for p in res if p not in out]
print('prefabs',len(pre),'left out',len(out),'of which scenes point at',len([p for p in out if p in base]))
print('scenes point at (kept if direct):',[os.path.basename(p) for p in out if p in base][:60])
print('KEPT prefabs:',[os.path.basename(p)[:-7] for p in keep if p.endswith('.prefab')])
gone={k for k,v in g2p.items() if v in set(out)}
for g in gone: del g2p[g]
for n,r in [('scenes',sc),('all',sc+keep)]:
    seen,scr=closure(r); print(f'{n:8s} assets {len(seen)} {size(seen):.0f} MB script types {len(scr)}')
    open(f'C:/RebornRec/port2018/tools/used_{n}.txt','w').write('\n'.join(f'{g} {f} {c}' for (f,g),c in scr.items()))
if ARG==['apply']:
    U='C:/RebornRec/port2018/ripped/unused'
    for p in out:
        d=U+p[len(P):]; os.makedirs(os.path.dirname(d),exist_ok=True)
        for e in('','.meta'): shutil.move(p+e,d+e)
    names=open('C:/RebornRec/port2018/tools/resnames.txt').read().split('\n'); br={n.replace('[','_').replace(']','_'):n for n in names if '[' in n}; k=0
    for p in keep:
        r,ext=os.path.splitext(p[len(P)+len('/Resources/'):]); 
        if r.lower() in br and '[' not in r:
            q=''.join(a if b not in '[]' else b for a,b in zip(r,br[r.lower()])); 
            for e in('','.meta'): os.rename(f'{P}/Resources/{r}{ext}{e}',f'{P}/Resources/{q}{ext}{e}')
            k+=1
    print('moved',len(out),'renamed',k)
