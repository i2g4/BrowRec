import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
B=R+'link/brand/before_br/'; Q=4
z=np.asarray(Image.open(B+'Basketball_Texture_Vitton.png').convert('RGB')).astype('f4')[84:158,160:242].mean(-1); z=((z.max()-z)/(z.max()-z.min())).clip(0,1); old=np.asarray(Image.fromarray((z*255).astype('u1')).resize((82*Q,74*Q),Image.BICUBIC)).astype('f4')/255
H,W=old.shape; yy,xx=np.mgrid[:H,:W]; ys,xs=np.nonzero(old>.5); K=4.444/Q; X=lambda v:v/K; Y=lambda v:v/K-4*Q
line=lambda x0,y0,x1,y1:X(x0)+(yy-Y(y0))*(X(x1)-X(x0))/(Y(y1)-Y(y0))
right=xx>line(187,140,137,320); right&=yy>Y(137); r2=old*right; r1=old*~right
top=r1*(yy<Y(146)); dy=int(round(Y(222)-Y(146)+0)); dx=int(round(dy*50/212)); low=np.roll(np.roll(top,dy,0),-dx,1); b=np.maximum(top,low)
gap=dil(r2>.5,int(1.9*Q)); new=np.maximum(np.where(gap,0,b),r2)
FACE=np.asarray(t0.resize((280,300),Image.BICUBIC)).astype('f4')/255
def scale(m,w): return np.asarray(Image.fromarray((m*255).astype('u1')).resize((w,round(m.shape[0]*w/m.shape[1])),Image.BOX)).astype('f4')/255
def get(n): return np.asarray(Image.open(A+'Texture2D/'+n+'.png').convert('RGBA')).astype('f4').copy()
HOW=None; INK={}
def split(z,ink,side=0):
    if HOW: return HOW(z,ink)
    u,cn=np.unique((z.reshape(-1,4)/6).round(),axis=0,return_counts=True); bgs=[]
    for k in np.argsort(-cn):
        c=u[k]*6
        if cn[k]<.012*z.shape[0]*z.shape[1] or len(bgs)>3: break
        if side*(c[:3].mean()-ink[:3].mean())<0: continue
        if np.abs(c-ink).max()>30 and all(np.abs(c-b).max()>12 for b in bgs): q=z.reshape(-1,4); bgs.append(np.median(q[np.abs(q-c).max(-1)<7],0))
    E=np.zeros(z.shape[:2],'f4'); V=np.full(z.shape[:2],1e9); G=np.zeros_like(z)
    for b in bgs: d=ink-b; e=((z-b)*d).sum(-1)/(d*d).sum(); off=np.abs(z-(b+d*e.clip(0,1)[...,None])).max(-1); g=off<V-.5; V[g]=off[g]; E[g]=e.clip(0,1)[g]; G[g]=b
    return E,V<14,heal(G,E>.12) if len(bgs)>1 else G
def errs(E,v,t):
    H_,W_=E.shape; h,w=t.shape; S=(H_,W_); u=lambda a,b:irf(rf(a.astype('f4'))*np.conj(rf(b.astype('f4'),S)),S)[:H_-h+1,:W_-w+1]; seen=u(v,t*t); q=(u(v*E*E,np.ones_like(t))-2*u(v*E,t)+seen)/np.maximum(seen,1); q[seen<.2*(t*t).sum()]=9; return q
def do(n,mates,old_,new_,sizes,ink,rot=0,zone=None,thr=.3,side=1,at=None):
    a=get(n); z=zone or (0,0,a.shape[1],a.shape[0]); P=24 if max(sizes)<100 else 80; Z=slice(z[1],z[3]),slice(z[0],z[2]); E,v,_=split(a[Z],np.array(ink,'f4'),side); E,v=np.pad(E,P),np.pad(v,P); rt=lambda m:np.rot90(m,rot//90)
    best=min((float(np.sort(errs(E,v,rt(scale(old_,w))).ravel())[2]),w) for w in sizes); w=best[1]; t=rt(scale(old_,w)); q=errs(E,v,t); h_,w_=t.shape; L=[]
    if at:
        k=np.full_like(q,9)
        for x,y in at: c=slice(max(0,y-z[1]+P-h_//2-4),y-z[1]+P-h_//2+5),slice(max(0,x-z[0]+P-w_//2-4),x-z[0]+P-w_//2+5); k[c]=q[c]
        q=k
    while q.min()<thr: i=int(q.argmin()); y,x=divmod(i,q.shape[1]); L.append((round(float(q.min()),2),x,y)); q[max(0,y-h_//2):y+h_//2,max(0,x-w_//2):x+w_//2]=9
    if not L: print(n,rot,'none, best',best); return []
    print(n,'rot',rot,'size',w,'found',len(L),'worst',[g[0] for g in L[-5:]])
    s=max(h_,w_); m=rt(scale(new_,w)) if new_ is not None else rt(one(s,.078)); K=3; M=np.zeros((max(h_,m.shape[0])+2*K,max(w_,m.shape[1])+2*K),'f4'); T=M.copy(); put=lambda C,c:C.__setitem__((slice((C.shape[0]-c.shape[0])//2,(C.shape[0]-c.shape[0])//2+c.shape[0]),slice((C.shape[1]-c.shape[1])//2,(C.shape[1]-c.shape[1])//2+c.shape[1])),c); put(M,m); put(T,t); oy,ox=(M.shape[0]-h_)//2,(M.shape[1]-w_)//2; near=dil((T>.03)|(M>.03),1)
    for nn in (n,)+mates:
        a=get(nn); inkc=np.array(ink,'f4')
        if nn!=n: on=np.zeros(E.shape,bool); [on[y:y+h_,x:x+w_].__ior__((t>.9)&(E[y:y+h_,x:x+w_]>.9)&v[y:y+h_,x:x+w_]) for _,x,y in L]; inkc=INK.setdefault(nn,np.median(a[Z][on[P:-P,P:-P]],0))
        _,vv,G=split(a[Z],inkc,side if nn==n else 0); vv=np.pad(vv,P)&v; G=np.pad(G,((P,P),(P,P),(0,0))); f=np.pad(a[Z],((P,P),(P,P),(0,0)))
        for _,x,y in L:
            y0,x0=y-oy,x-ox; c=slice(max(0,y0),y0+M.shape[0]),slice(max(0,x0),x0+M.shape[1]); mm=M[max(0,-y0):,max(0,-x0):]; nn_=near[max(0,-y0):,max(0,-x0):]; g=f[c]; mm,nn_=mm[:g.shape[0],:g.shape[1]],nn_[:g.shape[0],:g.shape[1]]; f[c]=np.where((nn_&vv[c])[...,None],G[c]+(inkc-G[c])*mm[...,None],g)
        a[Z]=f[P:-P,P:-P]; r=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA')
        for d in(N,A): r.save(d+'Texture2D/'+nn+'.png')
    return [(x-P+z[0]+(w_-s)//2,y-P+z[1]+(h_-s)//2,s) for _,x,y in L]
if __name__=='__main__':
    Image.fromarray((np.concatenate([old,b,new],1)*255).astype('u1')).save(R+'shots/br.png')
    for n in() if 'show' in sys.argv else('Basketball_Texture_Vitton','Basketball_Texture_Vitton_spec','PaintBallPistol_Texture_vitton_Cream','PaintBallPistol_Texture_vitton_spec','Quest_SciFi_Pistol_tex_vitton','Quest_SciFi_Pistol_tex_vitton_Spec','CrossBow_Bow_Texture_Vitton','CrossBow_Bow_Texture_Vitton_Spec'): (len(sys.argv)<2 or {'B':'ball','P':'pistol','Q':'scifi','C':'bow'}[n[0]] in sys.argv) and shutil.copyfile(B+n+'.png',A+'Texture2D/'+n+'.png')
    I=(155,124,75,255); inkof=lambda n,b:np.median((lambda q:q[(q[:,0]-q[:,2]>65)&(q[:,0]<175)])(get(n)[b[1]:b[3],b[0]:b[2]].reshape(-1,4)),0); part=sys.argv[1:]; go=lambda k:not part or k in part
    if go('ball'): do('Basketball_Texture_Vitton',('Basketball_Texture_Vitton_spec',),old,new,(82,),inkof('Basketball_Texture_Vitton',(160,84,240,158)))
    if go('pistol'):
        for zn,rot in(((0,206,474,416),270),((0,425,722,637),0),((560,661,1024,1024),0)): do('PaintBallPistol_Texture_vitton_Cream',('PaintBallPistol_Texture_vitton_spec',),old,new,(32,33,34),inkof('PaintBallPistol_Texture_vitton_Cream',zn),rot,zn)
    if go('scifi'): n='Quest_SciFi_Pistol_tex_vitton'; k=inkof(n,(0,0,250,250)); do(n,(n+'_Spec',),old,new,(50,51,52),k); do(n,(n+'_Spec',),FACE,None,range(33,39),k)
    if go('bow'):
        n='CrossBow_Bow_Texture_Vitton'; at=[(x,y) for x in(39,103,168,232) for y in(46,110,177,241)]+[(x,y) for x in(6,70,134,199,263) for y in(78,144,209,275)]
        for zn,rot,w,f,th,sd in(((0,418,1024,740),0,(49,50,51),range(33,39),.3,1),((0,20,268,296),270,range(18,26),range(13,19),.8,-1)): k=inkof(n,zn); do(n,(n+'_Spec',),old,new,w,k,rot,zn,.3,sd); do(n,(n+'_Spec',),FACE,None,f,k,rot,zn,th,sd,at if rot else None)
    if not part or 'show' in part:
     S=Image.new('RGB',(1640,1640)); L=[('Basketball_Texture_Vitton',180,0,820,640),('Quest_SciFi_Pistol_tex_vitton',0,0,800,800),('PaintBallPistol_Texture_vitton_Cream',0,200,480,680),('CrossBow_Bow_Texture_Vitton',0,20,300,320)]
     for i,(n,*b_) in enumerate(L): S.paste(Image.open(A+'Texture2D/'+n+'.png').convert('RGB').crop(b_).resize((816,816),Image.BICUBIC),(i%2*822,i//2*822))
     S.save(R+'shots/br.png')
