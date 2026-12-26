import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browbr import *
Q=R+'link/brand/before_quad/'
def gift(n,ink):
    if not os.path.exists(Q+n+'.png'): shutil.copyfile(A+'Texture2D/'+n+'.png',Q+n+'.png')
    shutil.copyfile(Q+n+'.png',A+'Texture2D/'+n+'.png'); a=get(n); z=a[ink[1]:ink[3],ink[0]:ink[2]].reshape(-1,4); v=z.mean(-1); k=np.median(z[v>=np.percentile(v,95)],0); print(n,'ink',k)
    hits=[]
    for rot in(0,270):
        hits+=do(n,(),FACE,None,(21,22,23,24),k,rot,None,.42,-1)
    scraps(n,k,hits)
def scraps(n,k,hits):
    a=get(n); E,v,G=split(a,k,-1); on=(E>.22)&v; H_,W_=on.shape; lab=np.zeros((H_,W_),'i4'); thick=~dil(~(E>.35),1); f=a.copy(); c=0
    round_=np.zeros_like(on); yy,xx=np.mgrid[:H_,:W_]
    for x,y,z in hits: round_|=np.hypot(xx-x-z/2+.5,yy-y-z/2+.5)<z/2+.8;
    for y0,x0 in zip(*np.nonzero(on)):
        if lab[y0,x0]: continue
        c+=1; st=[(y0,x0)]; lab[y0,x0]=c; P=[]
        while st:
            y,x=st.pop(); P.append((y,x))
            for yy in(y-1,y,y+1):
                for xx in(x-1,x,x+1):
                    if 0<=yy<H_ and 0<=xx<W_ and on[yy,xx] and not lab[yy,xx]: lab[yy,xx]=c; st.append((yy,xx))
        P=np.array(P); ys,xs=P[:,0],P[:,1]
        if len(P)>330 or np.ptp(ys)>34 or np.ptp(xs)>34 or thick[ys,xs].sum()>.12*len(P) or round_[ys,xs].mean()>.4 or (100<ys.mean()<150 and 400<xs.mean()<566): continue
        lab[ys,xs]=-1
    w=dil(lab==-1,1)&v&~round_&~((lab>0)); f[w]=G[w]; print(n,'new faces',len(hits),'wiped pixels',int((lab==-1).sum())); r=Image.fromarray(f.clip(0,255).round().astype('u1'),'RGBA')
    for p in(N,A): r.save(p+'Texture2D/'+n+'.png')
def ball():
    n='Basketball_Texture_Vitton_norm'; a=np.asarray(Image.open(Q+n+'.png').convert('RGBA')).astype('f4').copy(); c=[np.asarray(Image.open(p+'Basketball_Texture_Vitton.png').convert('RGBA')).astype('f4') for p in(O+'Texture2D/',A+'Texture2D/')]; bg=np.median(c[0].reshape(-1,4),0); ink=np.median(c[0][84:158,160:242].reshape(-1,4)[np.abs(c[0][84:158,160:242].reshape(-1,4)-bg).max(-1)>75],0); d=ink-bg
    M=[]
    for q in c: e=((q-bg)*d).sum(-1)/(d*d).sum(); dark=q[...,:3].mean(-1)<ink[:3].mean()-25; M.append((e.clip(0,1)*~dil(dark,2),dil(dark,3)))
    G=[(lambda q:((q[1:-1,2:]-q[1:-1,:-2])/2,(q[2:,1:-1]-q[:-2,1:-1])/2))(np.pad(gauss(m,1.),1,'edge')) for m,_ in M]; nb=np.median(a.reshape(-1,4),0); D=a[...,:2]-nb[:2]; ok=~(M[0][1]|M[1][1]); ok&=~dil(~ok,3); s=[np.sign((G[0][i]*D[...,i])[ok].sum()) for i in(0,1)]; g=np.hypot(*G[0]); on=(g>.15)&ok; k=np.median(np.hypot(D[...,0],D[...,1])[on]/g[on]); ch=dil(np.abs(M[0][0]-M[1][0])>.06,3); print('ball',s,k,'fits',np.corrcoef((G[0][0]*s[0])[ok],D[...,0][ok])[0,1].round(2))
    f=a.copy(); hid=M[1][1]|M[0][1]; f[ch]=nb; f[...,0]+=np.where(ch&~hid,G[1][0]*k*s[0],0); f[...,1]+=np.where(ch&~hid,G[1][1]*k*s[1],0); r=Image.fromarray(f.clip(0,255).round().astype('u1'),'RGBA')
    for p in(N,A): r.save(p+'Texture2D/'+n+'.png')
if __name__=='__main__':
    w=sys.argv[1] if len(sys.argv)>1 else ''
    if w in('','ball'): ball()
    if w in('','a'): gift('GiftBox_Special_Spec',(526,946,552,974))
    if w in('','b'): gift('GiftBox_Token_Watch_Visual_Spec',(400,516,426,544))
