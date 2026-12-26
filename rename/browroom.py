# the logos the face search cannot see (a cube instead of the face, upside down, blurry): found by the letters ROOM (link/brand/room*.txt)
import sys,glob; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browword import *
t=crop(letters([('R',4,4),('O',183,4),('O',421,4),('M',658,4)],930,275)); ti=Image.fromarray((t*255).astype('u1'))
def look(c,w,up):   # letters of width w in a picture channel: (score, x, y, h)
    h=max(6,round(w*t.shape[0]/t.shape[1])); S=c.shape
    if w>=S[1] or h>=S[0]: return (0,)
    a=np.asarray(ti.rotate(180*up).resize((w,h),Image.BOX)).astype('f4'); a-=a.mean(); a/=np.sqrt((a*a).sum()); c=c-c.mean(); G,G2=rf(c),rf(c*c); o=np.conj(rf(np.ones((h,w),'f4'),S)); cut=lambda x:x[:S[0]-h+1,:S[1]-w+1]; m1=cut(irf(G*o,S)); m2=cut(irf(G2*o,S)); z=np.abs(cut(irf(G*np.conj(rf(a,S)),S)))/np.sqrt(np.maximum(m2-m1*m1/(w*h),w*h*25)); i=int(z.argmax()); y,x=divmod(i,z.shape[1]); return float(z.flat[i]),x,y,h
def fix(n,w0,skip=()):
    src=N+n if os.path.exists(N+n) else keep(n); keep(n); im=Image.open(src); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype('f4').copy(); H,W=a.shape[:2]; k=0
    while k<5:
        b=max(((*look(a[...,j] if j<3 else a[...,3],w,up),w,up) for j in(0,3) if a[...,j].std()>2 for w in range(int(w0*.92),int(w0*1.08)+1,2) for up in(0,1)),key=lambda q:q[0])
        if b[0]<.62: break
        v,x,y,h,w,up=b; m=np.asarray(ti.rotate(180*up).resize((w,h),Image.BOX)).astype('f4')/255; p=a[y:y+h,x:x+w]; ink=np.median(p[m>.9],0); X0,X1=(int(x-1.06*w),int(x+1.03*w)) if not up else (int(x-.03*w),int(x+2.06*w)); Y0,Y1=int(y-.34*h),int(y+1.3*h); X0,Y0,X1,Y1=max(0,X0),max(0,Y0),min(W,X1),min(H,Y1); q=a[Y0:Y1,X0:X1].copy(); bg=np.median(p[m<.02],0)
        cube=np.zeros(q.shape[:2],bool); c0,c1=((x-X0-int(.36*w),x-X0+1) if not up else (x-X0+w-1,x-X0+w+int(.36*w))); cube[:,max(0,c0):c1]=True
        hole=dil((ext(q,ink,bg)>.3)|cube,max(1,round(h*.08))); f=heal(q,hole); L=LINE[::-1,::-1] if up else LINE; bw=X1-X0-round(.09*w); kk=min(bw/L.shape[1],(Y1-Y0)/L.shape[0]); nw,nh=round(L.shape[1]*kk),round(L.shape[0]*kk); g=np.asarray(Image.fromarray((L*255).astype('u1')).resize((nw,nh),Image.LANCZOS)).astype('f4')/255; mm=np.zeros(hole.shape,'f4'); ox,oy=(X1-X0-nw)//2,(Y1-Y0-nh)//2; mm[oy:oy+nh,ox:ox+nw]=g; a[Y0:Y1,X0:X1]=f*(1-mm[...,None])+ink*mm[...,None]; k+=1; print(n.split('/')[-1],round(v,2),x,y,w,up)
    put(n,mode,a)
if __name__=='__main__':
    P,Q=int(sys.argv[1]),int(sys.argv[2]); c=0
    for f in sorted(glob.glob(R+'link/brand/room?.txt')):
        for l in open(f):
            if l[0]=='[' and 'Darts' not in l:
                c+=1
                if c%Q==P: s,n,(x,y,w,h,up)=json.loads(l); fix(n,w)
