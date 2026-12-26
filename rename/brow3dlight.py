# the baked light of the 3D sign above the merch booth (copy 1416): holes between the old letters are filled, the sides get light by direction. Run after brow3d.py.
import sys,subprocess,struct; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from meshfile import *
R='C:/RebornRec/port2018/'; A=R+'ripped/ExportedProject/Assets/Activities/LockerRoom/'; S=2048; K,OX,OY=.03326665610074997*S,.5044971704483032*S,.9191814064979553*S
raw=subprocess.run(['ffmpeg','-v','error','-i',R+'link/lightmap.before_sign.exr','-f','rawvideo','-pix_fmt','gbrapf16le','-'],capture_output=True).stdout; T=np.frombuffer(raw,'<f2').reshape(4,S,S).copy(); T0=T.copy()   # G B R A, first row = top
o=M(R+'link/brand/orig/Mesh/1416.asset'); P,N,U=o.get(0),o.get(1),o.get(5); s0,s1=o.sub; F=o.idx[s1['first']:s1['first']+s1['count']].astype(int).reshape(-1,3); D=o.idx[s0['first']:s0['first']+s0['count']].astype(int).reshape(-1,3)
from importlib import util; src=open(R+'tools/brow3d.py').read(); i=src.index('def flat('); exec(src[i:src.index('def main')])
px=lambda uv:np.c_[OX+uv[:,0]*K,OY+uv[:,1]*K]; Q=px(U); x0,y0=int(OX)-1,int(OY)-1; n=int(K)+4; gx,gy=np.meshgrid(np.arange(x0,x0+n)+.5,np.arange(y0,y0+n)+.5)
def cover(tr,grow=0):
    c=np.zeros(gx.shape,bool)
    for a,b,d in Q[tr]:
        w=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(w)<1e-9: continue
        e=[((v[0]-u[0])*(gy-u[1])-(v[1]-u[1])*(gx-u[0]))/w for u,v in((a,b),(b,d),(d,a))]; c|=(e[0]>=-1e-6)&(e[1]>=-1e-6)&(e[2]>=-1e-6)
    return c
at=lambda x,y:T0[:3,S-1-np.clip(np.floor(y).astype(int),0,S-1),np.floor(x).astype(int)].astype('f8'); L=at(gx,gy); new=L.copy()
m=M(A+'BakeMeshes/1416.asset'); U2=m.get(5); MP,MN=m.get(0),m.get(1); report=[]
for sg in(1,-1):
    tr=F[N[F[:,0]][:,0]*sg>.9]; v=np.unique(tr); mp=flat(np.c_[P[v][:,1:],np.ones(len(v))],U[v]); c=cover(tr); med=np.median(L.max(0)[c]); c&=L.max(0)>med*.4; w=np.nonzero(MN[:,0]*sg>.9)[0]; U2[w]=np.c_[MP[w][:,1:],np.ones(len(w))]@mp; q=px(U2[w]); lo,hi=q.min(0)-2,q.max(0)+2; box=(gx>lo[0])&(gx<hi[0])&(gy>lo[1])&(gy<hi[1])&((gy>1912.8)==(sg>0))   # front and back lie next to each other
    new[:,c&box]=L[:,c&box]
    for _ in range(3):   # pixels at the rim that took light from their neighbours do not count
        yy,xx=np.nonzero(c); bad=[]
        for y,x in zip(yy,xx):
            k=((yy-y)**2+(xx-x)**2<=49); md=np.median(L[:,yy[k],xx[k]],1)
            if np.abs(L[:,y,x]/md-1).max()>.09: bad.append((y,x))
        for y,x in bad: c[y,x]=False
    yy,xx=np.nonzero(c); 
    for y,x in zip(*np.nonzero(box&~c)): d=(yy-y)**2+(xx-x)**2; k=np.exp(-d/(2*max(1.6,d.min()**.5*.8)**2)); new[:,y,x]=(L[:,yy,xx]*k).sum(1)/k.sum()
    report.append((sg,int(c.sum()),int((box&~c).sum()),'light',np.round(med,3),'after',np.round(new.max(0)[box].min(),3),np.round(new.max(0)[box].max(),3),'box',lo.round(1),hi.round(1)))
# sides: average old light for every direction, on a round patch where the direction is the place
v=np.unique(D); l=at(*Q[v].T); g=l.max(0)>np.median(l.max(0))*.25; v=v[g]; l=l[:,g]; dn=N[v][:,1:]; cx,cy,r=OX+.825*K,OY+.17*K,8.
q=np.concatenate([px(U2[np.nonzero(MN[:,0]*s>.9)[0]]) for s in(1,-1)]); assert q[:,0].max()+2<cx-r-2,(q[:,0].max(),cx-r)
for y,x in zip(*np.nonzero((np.abs(gx-cx)<r+3)&(np.abs(gy-cy)<r+3))):
    e=np.array([gx[y,x]-cx,gy[y,x]-cy]); h=np.hypot(*e); k=np.exp(((dn@(e/max(h,1e-6)))-1)*(9*min(1,h/r))); new[:,y,x]=(l*k).sum(1)/k.sum()
w=np.nonzero(np.abs(MN[:,0])<.5)[0]; e=MN[w][:,1:]; e=e/np.maximum(np.hypot(*e.T)[:,None],1e-6); U2[w]=np.c_[(cx+e[:,0]*r-OX)/K,(cy+e[:,1]*r-OY)/K]
for r_ in report: print(*r_)
print('sides',l.max(0).min().round(3),l.max(0).max().round(3)); 
yi=S-1-np.arange(y0,y0+n); T[:3,yi[0]-n+1:yi[0]+1,x0:x0+n]=new[:,::-1]; ch0=(T!=T0).any(0); yy,xx=np.nonzero(ch0); print('changed spots',len(yy),'x',xx.min(),xx.max(),'y from below',S-1-yy.max(),S-1-yy.min()); assert xx.min()>=OX-1.5 and xx.max()<=OX+K+.5 and S-1-yy.max()>=OY-1.5 and S-1-yy.min()<=OY+K+.5
m.save()
src=open(R+'link/ceilfix.py').read(); src=src[src.index('at=lambda n,t,d'):]; A_=A; A=T; sys.argv=['',R+'link/lm_sign.exr',A_+'Scenes/reccenter/Lightmap-0_comp_light.exr']; exec(src)
chk=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-f','rawvideo','-pix_fmt','gbrapf16le','-'],capture_output=True).stdout,'<f2').reshape(4,S,S); assert (chk==T).all() or np.array_equal(np.nan_to_num(chk),np.nan_to_num(T)); print('light picture saved and read back the same')
from PIL import Image; z=lambda t:np.kron((np.clip(t[[2,0,1]]/max(1e-6,np.percentile(new,98)),0,1)**.45*255).astype('u1').transpose(1,2,0)[::-1],np.ones((9,9,1),'u1')); Image.fromarray(np.concatenate([z(L),z(new)],1)).save(R+'link/brand/t12.png')
