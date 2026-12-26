import sys,glob,json; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; part,parts=int(sys.argv[1]),int(sys.argv[2]); from browface import *
B=R+'link/brand/before_br/'
def cut(n,b): z=np.asarray(Image.open(B+n+'.png').convert('RGB')).astype('f4')[b[1]:b[3],b[0]:b[2]].mean(-1); z=(z-z.min())/(z.max()-z.min()); return z if z[0,0]<.5 else 1-z
TP={'curly':cut('banners_texture',(408,92,582,206)),'slant':cut('Basketball_Texture_Vitton',(163,87,239,154))}
def fit(x,s,rot): k=s/x.shape[1]; return np.asarray(Image.fromarray((x*255).astype('u1')).resize((round(s),max(6,round(x.shape[0]*k))),Image.BOX if k<1 else Image.BICUBIC).rotate(rot,expand=True)).astype('f4')
SZ=(18,21,24.5,28.5,33,38); TT={}
def tf(S):
    if S not in TT:
        TT[S]=[]
        for s in SZ:
            for k,x in TP.items():
                for rot in(0,90,270): t=fit(x,s,rot); h,w=t.shape; t=t-t.mean(); TT[S].append((k,rot,h,w,np.conj(rf(np.ones((h,w),'f4'),S)),np.conj(rf(t/np.sqrt((t*t).sum()),S))))
    return TT[S]
out=open(R+f'link/brand/rr{part}.txt','w'); fs=sorted(p.replace('\\','/')[len(A):] for d in('Texture2D/','Resources/','Sprite/') for p in glob.glob(A+d+'*.png'))
for i_,n in enumerate(fs):
    if i_%parts!=part or 'norm' in n.lower(): continue
    try: im=Image.open(A+n).convert('RGBA')
    except Exception: continue
    if min(im.size)<30: continue
    H=[]; M=max(im.size)
    for lv in(1024,512,256,128):
        if lv>M and lv>128: continue
        r=min(1,lv/M); g=np.asarray(im.resize((max(1,round(im.size[0]*r)),max(1,round(im.size[1]*r))),Image.BOX)).astype('f4'); L=chans(g)
        for c in L[:1]+(L[-1:] if len(L)>1 and im.getextrema()[3][0]<235 else []):
            sh=c.shape; S=(sh[0]+(-sh[0]%16),sh[1]+(-sh[1]%16)); c=c-c.mean(); G,G2=rf(c,S),rf(c*c,S)
            for k,rot,h,w,o,q in tf(S):
                if h>=sh[0] or w>=sh[1]: continue
                u=lambda z:irf(z,S)[:sh[0]-h+1,:sh[1]-w+1]; m1=u(G*o); z=np.abs(u(G*q))/np.sqrt(np.maximum(u(G2*o)-m1*m1/(h*w),h*w*20)); i=int(z.argmax()); v=float(z.flat[i])
                if v>.62: y,x=divmod(i,z.shape[1]); H.append((round(v,3),round(x/r),round(y/r),round(w/r),round(h/r),k,rot))
    if len(TT)>12: TT.clear()
    kp=[]
    for q in sorted(H,reverse=True):
        if all(abs(q[1]+q[3]/2-p[1]-p[3]/2)>.4*p[3] or abs(q[2]+q[4]/2-p[2]-p[4]/2)>.4*p[4] for p in kp): kp.append(q)
    for q in kp[:3]: out.write(json.dumps([n]+list(q))+'\n')
    out.flush()
out.write('"done"\n')
