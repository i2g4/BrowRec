# heal.py [apply]: puts back settings that Unity erased on 21 Dec when it re-saved files whose code was missing. Source: the untouched extraction ripped6.
import re,os,sys,collections,shutil
A='C:/RebornRec/port2018/ripped/ExportedProject/Assets'; B='C:/RebornRec/port2018/ripped6/ExportedProject/Assets'; apply=sys.argv[1:]==['apply']
def guids(R):
    d={}
    for p,_,fs in os.walk(R):
        for f in fs:
            if f.endswith('.meta'):
                m=re.search(r'guid: ([0-9a-f]{32})',open(p+'/'+f,encoding='utf8',errors='replace').read(400))
                if m: d[(p+'/'+f)[len(R)+1:-5].replace('\\','/').replace('[','_').replace(']','_').lower()]=m[1]
    return d
ga,gb=guids(A),guids(B); bypath={gb[k]:ga[k] for k in gb if k in ga}; nameb={v:k for k,v in gb.items()}
files={}
for p,_,fs in os.walk(A):
    for f in fs:
        if f.endswith(('.prefab','.asset','.controller')): q=(p+'/'+f).replace('\\','/'); files[q[len(A)+1:].replace('[','_').replace(']','_').lower()]=q
fb={}
for p,_,fs in os.walk(B):
    for f in fs: 
        if f.endswith(('.prefab','.asset','.controller')): q=(p+'/'+f).replace('\\','/'); fb[q[len(B)+1:].replace('[','_').replace(']','_').lower()]=q
def blocks(t): return {m[1]:m[0] for m in re.finditer(r'^--- !u!\d+ &(-?\d+)[^\n]*\n(?:(?!--- !u!).*\n?)*',t,re.M)}
def fields(b):
    L=b.split('\n'); o=collections.OrderedDict(); k='#'; o[k]=[]
    for l in L:
        m=re.match(r'  (\w[^:]*):',l)
        if m and not l.startswith('   '): k=m[1]; o[k]=[]
        o[k].append(l)
    return o
G=re.compile(r'guid: ([0-9a-f]{32})'); norm=lambda s:re.sub(r'\s+',' ',s)
learn=collections.defaultdict(collections.Counter); work=[]; zero=collections.Counter(); short=collections.Counter(); ex={}
for k,q in files.items():
    if k not in fb: continue
    ta=open(q,encoding='utf8',errors='replace').read()
    if 'MonoBehaviour:' not in ta: continue
    a=blocks(ta); b=blocks(open(fb[k],encoding='utf8',errors='replace').read()); todo={}
    for i in a:
        if i not in b or 'MonoBehaviour:' not in b[i]: continue
        x,y=fields(a[i]),fields(b[i])
        for n in y:
            if n in('#',): continue
            u=norm(' '.join(y[n]))
            if n not in x: todo.setdefault(i,[]).append(n); continue
            v=norm(' '.join(x[n])); g,h=G.findall(u),G.findall(v)
            if len(g)==len(h) and len(re.findall('fileID',u))==len(re.findall('fileID',v)):
                for c,d in zip(g,h): learn[c][d]+=1
            fu,fv=re.findall(r'fileID: (-?\d+)',u),re.findall(r'fileID: (-?\d+)',v)
            if len(fu)==len(fv):
                z=sum(c!='0' and d=='0' for c,d in zip(fu,fv))
                if z: zero[k]+=z; ex.setdefault(k,(i,n)); todo.setdefault(i,[]).append(n)
            elif len(fu)>len(fv): short[k]+=1; ex.setdefault(k,(i,n,len(fu),len(fv))); todo.setdefault(i,[]).append(n)
            elif len(u.split(': '))>len(v.split(': ')): short[k]+=1; ex.setdefault(k,(i,n,'parts')); todo.setdefault(i,[]).append(n)
    if todo: work.append((k,q,ta,a,b,todo))
best={c:d.most_common(1)[0][0] for c,d in learn.items()}; both=[c for c in best if c in bypath]; print('link numbers learned',len(best),'by file name',len(bypath),'agree',sum(best[c]==bypath[c] for c in both),'of',len(both))
print('disagree',[(nameb.get(c),learn[c].most_common(2)) for c in both if best[c]!=bypath[c]][:6])
print('files to heal',len(work),'zeroed links',sum(zero.values()),'shorter',sum(short.values())); print([(k,ex[k]) for k in ex][:14])
unk=collections.Counter(); n=0
for k,q,ta,a,b,todo in work:
    def tr(m):
        c=m[1]
        if c.startswith('0000000000000000'): return m[0]
        d=best.get(c) or bypath.get(c)
        if not d: unk[nameb.get(c,c)]+=1; return m[0]
        return 'guid: '+d
    for i,ns in todo.items():
        x,y=fields(a[i]),fields(b[i]); ns=[f for f in ns if f not in x or all(c.startswith('0000000000000000') or c in best or c in bypath for c in G.findall(' '.join(y[f])))]
        if not ns: continue
        o=list(x['#'])
        for f in y:
            if f=='#': continue
            o+=[G.sub(tr,l) for l in y[f]] if f in ns or f not in x else x[f]
        for f in x:
            if f not in y: o+=x[f]
        new='\n'.join(l for l in o).rstrip('\n')+'\n'; ta=ta.replace(a[i],new); n+=len(ns)
    if apply and ta!=open(q,encoding='utf8',errors='replace').read():
        d='C:/RebornRec/port2018/link/before_heal/'+k; os.makedirs(os.path.dirname(d),exist_ok=True)
        if not os.path.exists(d): shutil.copy(q,d)
        open(q,'w',encoding='utf8',newline='\n').write(ta)
print('settings put back',n,'unknown links',len(unk),unk.most_common(8)); print([k.split('/')[-1] for k,*_ in work][:80])
