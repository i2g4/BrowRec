# zooms in on every find of leftover.py, measures it exactly, makes a numbered sheet. usage: triage.py [threshold] -> triage.txt + tri*.png
import sys,glob,os,json; sys.argv=[sys.argv[0],'x']+sys.argv[1:]; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']
from browface import *; from PIL import ImageDraw
thr=float(sys.argv[2]) if len(sys.argv)>2 else .62; J=[]
for f in glob.glob(R+'link/brand/left?.txt'): J+=[json.loads(l) for l in open(f) if l[0]=='[']
pt=Image.open(R+'link/brand/pt.png'); pt=[pt.crop((300*i,0,300*i+300,300)) for i in range(3)]; K={'face':pt[0],'line':pt[1],'patch':pt[2]}
Q=128; TC={}
def tc(z,rot):
    if (z,rot) not in TC:
        L=[]
        for kd,ti in K.items(): t=np.asarray(ti.rotate(rot).resize((z,z),Image.BOX)).astype('f4'); t-=t.mean(); t/=np.sqrt((t*t).sum()); L.append((kd,np.conj(rf(t,(Q,Q)))))
        TC[z,rot]=(np.conj(rf(np.ones((z,z),'f4'),(Q,Q))),L)
    return TC[z,rot]
def score(im,x,y,s,rot):   # exact place: bring the find to 64 pixels, try sizes and shifts
    m=round(s*.35); k=64/s; w=min(Q,round((s+2*m)*k)); a=np.asarray(im.crop((x-m,y-m,x+s+m,y+s+m)).resize((w,w),Image.BOX if k<1 else Image.BICUBIC)).astype('f4'); best=(0,)
    for ch in chans(a):
        d=ch-ch.mean(); G,G2=rf(d,(Q,Q)),rf(d*d,(Q,Q))
        for z in range(54,78,3):
            o,L=tc(z,rot); c=w-z+1; m1=irf(G*o,(Q,Q))[:c,:c]; m2=irf(G2*o,(Q,Q))[:c,:c]; den=np.sqrt(np.maximum(m2-m1*m1/(z*z),z*z*12))
            for kd,t in L:
                v=np.abs(irf(G*t,(Q,Q))[:c,:c])/den; i=int(v.argmax())
                if v.flat[i]>best[0]: yy,xx=divmod(i,c); best=(float(v.flat[i]),round(x-m+xx/k),round(y-m+yy/k),round(z/k),rot,kd)
    return best
F=[]; J.sort(key=lambda q:q[1]); PART=sys.argv[3] if len(sys.argv)>3 else None
if PART!='all':
    part,parts=map(int,PART.split('/')); out=open(R+f'link/brand/trip{part}.txt','w')
    for k,(_,n,H) in enumerate(J):
        if k%parts!=part: continue
        im=Image.open(A+n).convert('RGBA'); got=[]
        for v,x,y,s,rot,kd in H[:150]:
            if v<.58 or s<14: continue
            b=score(im,x,y,s,rot)
            if b[0]>=thr and all(abs(b[1]-g[1])>.4*g[3] or abs(b[2]-g[2])>.4*g[3] for g in got): got.append(b); out.write(json.dumps((round(b[0],2),n)+tuple(b[1:]))+'\n'); out.flush()
    out.write('"done"\n'); sys.exit()
for f in glob.glob(R+'link/brand/trip*.txt'): F+=[tuple(json.loads(l)) for l in open(f) if l[0]=='[']
F.sort(reverse=True); open(R+'link/brand/triage.txt','w').write('\n'.join(json.dumps(q) for q in F)); print(len(F),'finds in',len({q[1] for q in F}),'pictures')
for pg in range(0,min(len(F),420),140):
    v=Image.new('RGB',(1540,1210),(40,60,110)); dr=ImageDraw.Draw(v)
    for k,(sc,n,x,y,s,rot,kd) in enumerate(F[pg:pg+140]):
        c=Image.open(A+n).convert('RGBA'); m=s//4; c=c.crop((x-m,y-m,x+s+m,y+s+m)).resize((100,100)); q=np.asarray(c).astype('f4'); rgb=q[...,:3]; al=q[...,3:]/255; c=Image.fromarray((rgb*al+np.array([100,130,170])*(1-al)).astype('u1')); X,Y=k%14*110,k//14*121; v.paste(c,(X,Y)); dr.text((X,Y+100),f'{pg+k} {sc}{kd[0]}{rot//90}',fill='white'); dr.text((X,Y+109),os.path.basename(n)[:18],fill='white')
    v.save(R+f'link/brand/tri{pg//140}.png')
