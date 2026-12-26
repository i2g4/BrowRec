# any old square face still in the FINISHED pictures? normal, thin outline and eye patch; every layer, all 4 directions. usage: leftover.py PART PARTS [only this name]
import sys,glob,os,json; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
part,parts=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]; only=open(only[0][1:]).read().split() if only and only[0][0]=='@' else only   # @file = a list of names
f=np.asarray(t0.resize((400,400),Image.BICUBIC)).astype('f4')/255; ln=np.clip(dil(f>.5,5).astype('f4')-(f>.5),0,1)
a=np.asarray(Image.open((O if os.path.exists(O+'Texture2D/PaintballShield_PirateSkin_Spec.png') else A)+'Texture2D/PaintballShield_PirateSkin_Spec.png').convert('RGBA')).astype('f4')[632:786,685:839,:3].mean(-1); a=(a-a.min())/(np.percentile(a,97)-a.min()); pt=(a<.4).astype('f4')
if part==0: Image.fromarray(np.hstack([np.asarray(Image.fromarray((x*255).astype('u1')).resize((300,300))) for x in(f,ln,pt)])).save(R+'link/brand/pt.png')
SZ=(16,17.6,19.4,21.3,23.4,25.8,28.4,31.2); LV=(512,256,128,64); TT={}
def tm(x,s,rot,S):
    q=np.asarray(Image.fromarray((x*255).astype('u1')).rotate(rot).resize((s,s),Image.BOX)).astype('f4'); q-=q.mean(); return np.conj(rf(q/np.sqrt((q*q).sum()),(S,S)))
for S in LV:
    for z in SZ:
        s=round(z); TT[S,s]=(np.conj(rf(np.ones((s,s),'f4'),(S,S))),[(k,r,tm(x,s,r,S)) for k,x,rs in(('face',f,(0,90,180,270)),('line',ln,(0,)),('patch',pt,(0,))) for r in rs])
fs=sorted(p.replace('\\','/')[len(A):] for d in('Texture2D/','Resources/','Sprite/') for p in glob.glob(A+d+'*.png'))
if only: fs=[x for x in fs if any(o in x for o in only)]
out=open(R+f'link/brand/left{part}.txt','w')
for k,n in enumerate(fs):
    if k%parts!=part or '_norm' in n.lower(): continue
    try: im=Image.open(A+n).convert('RGBA')
    except Exception: continue
    if min(im.size)<40: continue
    H=[]
    for S in LV:
        r=S/max(im.size)
        if r>1: continue
        g0=np.asarray(im.resize((max(1,round(im.size[0]*r)),max(1,round(im.size[1]*r))),Image.BOX)).astype('f4')
        for c in chans(g0):
            h,w=c.shape; g=np.zeros((S,S),'f4'); g[:h,:w]=c-c.mean(); G,G2=rf(g),rf(g*g)
            for (S2,s),(o,L) in TT.items():
                if S2!=S or s>min(h,w): continue
                cut=lambda x:x[:h-s+1,:w-s+1]; m1=cut(irf(G*o,(S,S))); m2=cut(irf(G2*o,(S,S))); den=np.sqrt(np.maximum(m2-m1*m1/(s*s),s*s*12))
                for kd,rt,q in L:
                    z=np.abs(cut(irf(G*q,(S,S))))/den
                    for _ in range(24 if only else 4):
                        i=int(z.argmax()); v=float(z.flat[i])
                        if v<.55: break
                        y,x=divmod(i,z.shape[1]); H.append((round(v,2),round(x/r),round(y/r),round(s/r),rt,kd)); z[max(0,y-s//2):y+s//2,max(0,x-s//2):x+s//2]=0
    keepers=[]
    for q in sorted(H,reverse=True):
        if all(abs(q[1]+q[3]/2-p[1]-p[3]/2)>.4*p[3] or abs(q[2]+q[3]/2-p[2]-p[3]/2)>.4*p[3] for p in keepers): keepers.append(q)
    if keepers: out.write(json.dumps([keepers[0][0],n,keepers[:150 if only else 16]])+'\n'); out.flush()
out.write('"done"\n')
