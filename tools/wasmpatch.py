"""Replaces whole functions in a finished wasm file. patch(bytes, {function index: new body without locals}) -> bytes"""
def rd(b,i):
    v=s=0
    while True:
        c=b[i]; i+=1; v|=(c&127)<<s; s+=7
        if c<128: return v,i
def leb(v):
    o=b''
    while True:
        c=v&127; v>>=7
        if v: o+=bytes([c|128])
        else: return o+bytes([c])
def sections(b):
    i=8
    while i<len(b): k=b[i]; n,j=rd(b,i+1); yield k,i,j,j+n; i=j+n
def imports(b):
    n=0
    for k,_,i,e in sections(b):
        if k==2:
            c,i=rd(b,i)
            for _ in range(c):
                for _ in 'mn': l,i=rd(b,i); i+=l
                t=b[i]; i+=1
                if t==0: n+=1; _,i=rd(b,i)
                elif t==3: i+=2
                else:
                    if t==1: i+=1
                    f=b[i]; i+=1; _,i=rd(b,i)
                    if f&1: _,i=rd(b,i)
    return n
def types(b):
    T=[];F=[]
    for k,_,i,e in sections(b):
        if k==1:
            c,i=rd(b,i)
            for _ in range(c):
                i+=1; p,i=rd(b,i); ps=b[i:i+p]; i+=p; r,i=rd(b,i); T.append((bytes(ps),bytes(b[i:i+r]))); i+=r
        if k==3:
            c,i=rd(b,i)
            for _ in range(c): v,i=rd(b,i); F.append(v)
    return T,F
def call(i,*a): return b''.join(b'\x41'+bytes([x]) for x in a)+b'\x10'+leb(i)
def patch(b,new):
    b=bytes(b); n=imports(b); T,F=types(b)
    for f in new: print('patch',f,'takes',T[F[f-n]][0].hex(),'gives',T[F[f-n]][1].hex())
    for k,s,i,e in sections(b):
        if k==10:
            c,p=rd(b,i); out=[leb(c)]; keep=p
            for x in range(c):
                l,q=rd(b,p)
                if x+n in new: out.append(b[keep:p]); body=b'\0'+new[x+n]+b'\x0b'; out.append(leb(len(body))+body); keep=q+l
                p=q+l
            out.append(b[keep:e]); d=b''.join(out); return b[:s]+b'\x0a'+leb(len(d))+d+b[e:]
def index(sym,name):
    r=[int(l.split(':')[0]) for l in open(sym,encoding='utf8') if l.split(':',1)[1].strip().lstrip('_').startswith(name.lstrip('_'))]
    assert len(r)==1,(name,r); return r[0]
def body(b,f):
    """raw bytes of one function's body"""
    n=imports(b)
    for k,s,i,e in sections(b):
        if k==10:
            c,p=rd(b,i)
            for x in range(c):
                l,q=rd(b,p)
                if x+n==f: return bytes(b[q:q+l]),q
                p=q+l
def swap(b,f,old,new,times):
    """same-length replacement inside one function"""
    t,q=body(b,f); assert len(old)==len(new) and t.count(old)==times,('found',t.count(old),'in',f); t=t.replace(old,new); return bytes(b[:q])+t+bytes(b[q+len(t):])
