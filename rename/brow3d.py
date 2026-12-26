# the 3D "REC ROOM" sign -> BrowRec, in the same place and size. Same number of points as before, so the copies melted into the Rec Center are swapped in place.
import sys; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from meshfile import *; import browword as W; from PIL import Image,ImageDraw; import math,collections
R='C:/RebornRec/port2018/'; A=R+'ripped/ExportedProject/Assets/'; O=R+'link/brand/orig/Mesh/'
def trace(m):   # outlines of the shape between pixels, ink on the left
    m=np.pad(m,2); H,Wd=m.shape; h=m>.5; E={}
    def put(a,b): E.setdefault(a,[]).append(b)
    ys,xs=np.nonzero(h[:-1,:-1]!=h[1:,:-1]); 
    for y,x in zip(ys,xs): put(*(((x+1,y+1),(x,y+1)) if h[y,x] else ((x,y+1),(x+1,y+1)))) 
    ys,xs=np.nonzero(h[:-1,:-1]!=h[:-1,1:])
    for y,x in zip(ys,xs): put(*(((x+1,y),(x+1,y+1)) if h[y,x] else ((x+1,y+1),(x+1,y))))
    out=[]
    while E:
        a=next(iter(E)); L=[a]; c=a
        while True:
            n=E[c]; k=0
            if len(n)>1 and len(L)>1: d=(L[-1][0]-L[-2][0],L[-1][1]-L[-2][1]); k=max(range(len(n)),key=lambda i:d[0]*(n[i][1]-c[1])-d[1]*(n[i][0]-c[0]))
            b=n.pop(k); 
            if not n: del E[c]
            if b==a: break
            L.append(b); c=b
        P=np.array(L,float); K=9; w=np.hanning(K+2)[1:-1]; w/=w.sum(); 
        if len(P)>60: out.append(np.stack([np.convolve(np.r_[P[-(K//2):,i],P[:,i],P[:K//2,i]],w,'valid') for i in(0,1)],1)-2)
    return out
def simp(P,t):   # fewer points, at most t away from the real line
    def dp(a,b):
        st=[(a,b)]; keep=set()
        while st:
            a,b=st.pop()
            if b-a<2: continue
            u=P[b%len(P)]-P[a]; l=np.hypot(*u); v=P[a+1:b]-P[a]; d=np.abs(u[0]*v[:,1]-u[1]*v[:,0])/l if l>1e-9 else np.hypot(*v.T); i=int(d.argmax())
            if d[i]>t: k=a+1+i; keep.add(k); st+=[(a,k),(k,b)]
        return keep
    i=int(np.hypot(*(P-P.mean(0)).T).argmax()); P=np.roll(P,-i,0); j=int(np.hypot(*(P-P[0]).T).argmax()); return P[sorted({0,j}|dp(0,j)|dp(j,len(P)))]
area=lambda P:.5*float(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]))
def inside(p,P):
    x,y=p; a,b=P,np.roll(P,-1,0); c=(a[:,1]>y)!=(b[:,1]>y); return bool(np.sum(c&(x<(b[:,0]-a[:,0])*(y-a[:,1])/np.where(c,b[:,1]-a[:,1],1)+a[:,0]))%2)
def ears(V,poly):   # triangles of a simple outline (positive area); V = all points, poly = indices
    P=list(poly); T=[]; X=lambda a,b,c:(V[b][0]-V[a][0])*(V[c][1]-V[a][1])-(V[b][1]-V[a][1])*(V[c][0]-V[a][0])
    while len(P)>3:
        best=None
        for i in range(len(P)):
            a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; z=X(a,b,c)
            if z<=1e-9: continue
            q=[p for p in P if p not in(a,b,c)]; Q=V[q]; s=lambda u,w:(V[w][0]-V[u][0])*(Q[:,1]-V[u][1])-(V[w][1]-V[u][1])*(Q[:,0]-V[u][0])
            if len(q) and np.any((s(a,b)>=-1e-9)&(s(b,c)>=-1e-9)&(s(c,a)>=-1e-9)): continue
            l=max(np.hypot(*(V[a]-V[b])),np.hypot(*(V[b]-V[c])),np.hypot(*(V[c]-V[a]))); k=z/l/l
            if best is None or k>best[0]: best=(k,i)
        if best is None:
            i=min(range(len(P)),key=lambda i:abs(X(P[i-1],P[i],P[(i+1)%len(P)]))); 
            if abs(X(P[i-1],P[i],P[(i+1)%len(P)]))>1e-6: raise Exception('stuck with %d left'%len(P))
            P.pop(i); continue
        i=best[1]; T.append((P[i-1],P[i],P[(i+1)%len(P)])); P.pop(i)
    T.append(tuple(P)); return T
def cross(p,q,a,b): 
    f=lambda u,v,w:(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]); return f(p,q,a)*f(p,q,b)<0 and f(a,b,p)*f(a,b,q)<0
def build(tol):
    L=[simp(P,tol) for P in trace(W.STACK)]; L=[P for P in L if abs(area(P))>400]; s=np.sign(area(max(L,key=lambda P:abs(area(P))))); L=[P if s>0 else P[::-1] for P in L]; V=np.concatenate(L); st=np.cumsum([0]+[len(P) for P in L]); idx=[list(range(st[i],st[i+1])) for i in range(len(L))]
    outer=[i for i in range(len(L)) if area(L[i])>0]; T=[]
    for o in outer:
        H=[h for h in range(len(L)) if area(L[h])<0 and min((abs(area(L[q])),q) for q in outer if inside(L[h][0],L[q]))[1]==o]; poly=idx[o][:]
        for h in sorted(H,key=lambda h:-L[h][:,0].max()):
            rest=[idx[q] for q in H]; edges=[(poly[k-1],poly[k]) for k in range(len(poly))]+[(r[k-1],r[k]) for r in rest for k in range(len(r))]; C=sorted((np.hypot(*(V[a]-V[b])),i,j) for i,a in enumerate(poly) for j,b in enumerate(idx[h])); 
            for d,i,j in C:
                a,b=poly[i],idx[h][j]
                if any(cross(V[a],V[b],V[u],V[w]) for u,w in edges): continue
                mid=(V[a]+V[b])/2
                if d>1e-6 and W.STACK[int(np.clip(mid[1],0,W.STACK.shape[0]-1)),int(np.clip(mid[0],0,W.STACK.shape[1]-1))]<.5: continue
                r=idx[h]; poly=poly[:i+1]+r[j:]+r[:j+1]+poly[i:]; break
            else: raise Exception('no bridge')
        T+=ears(V,poly)
    return L,V,T
def flat(H,V):   # the flat map most points agree on
    b=None; g=np.random.default_rng(1)
    for _ in range(300):
        i=g.choice(len(H),3,replace=False)
        if abs(np.linalg.det(H[i]))<.2: continue
        S=np.linalg.solve(H[i],V[i]); k=np.abs(H@S-V).max(1)<.003
        if b is None or k.sum()>b.sum(): b=k
    S,_,_,_=np.linalg.lstsq(H[b],V[b],rcond=None); assert b.mean()>.95,b.mean(); return S
def main():
    tol=2.
    while True:
        L,V,T=build(tol); n=len(V)
        if n<=690 and len(T)<=741 and sum(1 for _ in T): break
        tol*=1.15
    want=float((W.STACK>.5).sum()); got=sum(abs((V[b]-V[a])[0]*(V[c]-V[a])[1]-(V[b]-V[a])[1]*(V[c]-V[a])[0])/2 for a,b,c in T); print('outlines',len(L),'points',n,'triangles',len(T),'tolerance %.2f'%tol,'area %.4f of the drawing'%(got/want)); assert abs(got/want-1)<.004
    m=M(O+'RecRoomLogo.asset'); P,N,G,U,U2=[m.get(c).copy() for c in(0,1,2,4,5)]; nv=[1660,1436]; lo,hi=P.min(0),P.max(0); y1=hi[1]; y0=lo[1]
    c0,c1=V.min(0),V.max(0); k=min((hi[0]-lo[0])/(c1-c0)[0],(hi[2]-lo[2])/(c1-c0)[1]); q=(V-(c0+c1)/2)*k; X=(lo[0]+hi[0])/2-q[:,0]; Z=(lo[2]+hi[2])/2+q[:,1]; print('size',(c1-c0)*k,'old',(hi-lo)[[0,2]])
    I=m.idx.astype(int); I0=I.copy(); wind=lambda t,p,nn:np.sign(np.sum(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])*nn[t[:,0]],1).sum()); sgn=wind(I0.reshape(-1,3),P,N)
    pp=np.zeros_like(P); nn=np.zeros_like(N); 
    # fronts and backs
    b=1660; f=[]
    for s,y in((1,y1),(-1,y0)):
        pp[b:b+n]=np.c_[X,np.full(n,y),Z]; nn[b:b+n]=(0,s,0); t=np.array(T)+b; t=t if wind(t,pp,nn)==sgn else t[:,::-1]; f.append(t); b+=n
    assert b<=3096; pp[b:]=pp[1660]; nn[b:]=nn[1660]
    # sides: round corners are smooth, sharp ones get their own points
    a=0; side=[]
    for l in L:
        k0=len(l); q=np.c_[(lo[0]+hi[0])/2-(l[:,0]-(c0+c1)[0]/2)*k,(lo[2]+hi[2])/2+(l[:,1]-(c0+c1)[1]/2)*k]; e=np.roll(q,-1,0)-q; en=np.c_[e[:,1],-e[:,0]]; en/=np.hypot(*en.T)[:,None]+1e-12; mid=q[0]+e[0]/2; px=lambda p:((c0+c1)/2+[-(p[0]-(lo[0]+hi[0])/2)/k,(p[1]-(lo[2]+hi[2])/2)/k]); z=px(mid+en[0]*8*k); inn=0<=z[1]<W.STACK.shape[0] and 0<=z[0]<W.STACK.shape[1] and W.STACK[int(z[1]),int(z[0])]>.5
        if inn: en=-en
        sharp=[float(en[i-1]@en[i])<math.cos(math.radians(38)) for i in range(k0)]; A_=[]; B_=[]
        for i in range(k0):
            w=en[i-1]+en[i]; w/=np.hypot(*w)+1e-12
            for g in((en[i-1],en[i]) if sharp[i] else (w,)):
                pp[a]=(q[i][0],y1,q[i][1]); pp[a+1]=(q[i][0],y0,q[i][1]); nn[a]=nn[a+1]=(g[0],0,g[1]); a+=2
            A_.append(a-2-(2 if sharp[i] else 0)); B_.append(a-2)
        for i in range(k0): j=(i+1)%k0; u,v=B_[i],A_[j]; side+=[(u,v,u+1),(v,v+1,u+1)]
    assert a<=1660,a; pp[a:1660]=pp[0]; nn[a:1660]=nn[0]; t=np.array(side); bad=np.sum(np.cross(pp[t[:,1]]-pp[t[:,0]],pp[t[:,2]]-pp[t[:,0]])*nn[t[:,0]],1)*sgn<0; t[bad]=t[bad][:,::-1]; f=np.concatenate(f)
    new=I.copy(); s0,s1=m.sub; new[:]=0; new[s0['first']:s0['first']+s0['count']]=0; assert t.size<=s0['count'] and f.size<=s1['count'],(t.size,f.size); new[s0['first']:s0['first']+t.size]=t.ravel(); new[s1['first']:s1['first']+s1['count']]=1660; new[s1['first']:s1['first']+f.size]=f.ravel(); print('used',a,b,t.size,f.size)
    # texture places of the fronts follow the old flat map; the sides take the nearest old point
    for F in(U,U2):
        old=F.copy(); used=set(I0[s1['first']:s1['first']+s1['count']].tolist())
        for sg,o in((1,1660),(-1,1660+n)):
            w=[i for i in used if N[i][1]*sg>.9]; H=np.c_[P[w][:,0],P[w][:,2],np.ones(len(w))]; S=flat(H,old[w]); F[o:o+n]=np.c_[pp[o:o+n][:,0],pp[o:o+n][:,2],np.ones(n)]@S
        F[b:]=F[1660]; D=((pp[:a,None,:]-P[None,:1660,:])**2).sum(2)+.3*((nn[:a,None,:]-N[None,:1660,:])**2).sum(2); F[:a]=old[D.argmin(1)]; F[a:1660]=F[0]
    G[1660:]=np.median(G[1660:],0); G[:1660]=np.c_[np.zeros((1660,1)),np.ones((1660,1)),np.zeros((1660,1)),np.ones((1660,1))]
    for c,v in((0,pp),(1,nn),(2,G),(4,U),(5,U2)): m.get(c)[:]=v
    m.idx[:]=new; m.save(A+'Mesh/RecRoomLogo.asset')
    # the two copies: where the old points went, the new ones go too
    base=M(O+'RecRoomLogo.asset').get(0); H=np.c_[base,np.ones(len(base))]; w=M(O+'Combined Mesh (root_ scene)_reccenter1.asset'); Q=w.get(0); v0=44147; S,_,_,_=np.linalg.lstsq(H,Q[v0:v0+3096],rcond=None); assert np.abs(H@S-Q[v0:v0+3096]).max()<.001
    c=w.sub[41],w.sub[42]; assert [x['count'] for x in c]==[4194,4446] and ((w.idx[c[0]['first']:c[0]['first']+8640].astype(int)+c[0]['base']-v0)==I0).all(); o=Q.copy(); oi=w.idx.copy(); Rn=S[:3]/np.linalg.norm(S[:3],axis=1)[:,None]
    Q[v0:v0+3096]=np.c_[pp,np.ones(3096)]@S; w.get(1)[v0:v0+3096]=nn@Rn; w.idx[c[0]['first']:c[0]['first']+8640]=new+v0-c[0]['base']; w.save(A+'Mesh/Combined Mesh (root_ scene)_reccenter1.asset')
    z=M(A+'Mesh/Combined Mesh (root_ scene)_reccenter1.asset'); q=np.abs(z.get(0)-o).max(1)>0; assert not q[:v0].any() and not q[v0+3096:].any(); q=z.idx!=oi; f0=c[0]['first']; assert not q[:f0].any() and not q[f0+8640:].any(); print('melted-in copy done, rest of the room untouched')
    w=M(O+'1416.asset'); Q=w.get(0); L3=S[:3]/.86682737*.8415764; q=base@L3; t=(Q.min(0)+Q.max(0))/2-(q.min(0)+q.max(0))/2; assert max(np.sqrt(((Q-(x+t))**2).sum(1)).min() for x in q)<1e-4
    k=w.sub[1]['v0']; assert a<=k and k+(b-1660)<=3096; order=np.r_[np.arange(k),1660+np.arange(3096-k)].clip(0,3095); order[k+b-1660:]=1660; p2=pp[order]@L3+t; n2=nn[order]@Rn; back=lambda i:np.where(i>=1660,i-1660+k,i)
    Q[:]=p2; w.get(1)[:]=n2; w.get(2)[:]=G[order]; w.get(4)[:]=U[order]; w.get(5)[:]=U2[order]; w.idx[:]=back(new); w.save(A+'Activities/LockerRoom/BakeMeshes/1416.asset'); print('third copy done')
main()
