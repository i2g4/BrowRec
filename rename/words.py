# looks for the old lettering (the row "ROOM" of the logo) in every picture, 4 directions, both light and dark. usage: words.py PART PARTS
import sys,glob,json; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
part,parts=int(sys.argv[1]),int(sys.argv[2]); a=np.asarray(Image.open(O+'Texture2D/Poster_DiscGolf.png').convert('RGB')).astype('f4')[923:966,760:952].mean(-1); a=(np.percentile(a,95)-a)/(np.percentile(a,95)-np.percentile(a,5)); a=a.clip(0,1)
if part==0: Image.fromarray((a*255).astype('u1')).resize((768,172)).save(R+'link/brand/room_t.png')
LV=(512,256); W=(34,40,47,55,65); TT={}
for S in LV:
    for w in W:
        h=round(w*a.shape[0]/a.shape[1])
        for r in(0,):
            q=np.asarray(Image.fromarray((a*255).astype('u1')).resize((w,h),Image.BOX).rotate(r,expand=True)).astype('f4'); q-=q.mean(); hh,ww=q.shape; TT[S,w,r]=(hh,ww,np.conj(rf(np.ones(q.shape,'f4'),(S,S))),np.conj(rf(q/np.sqrt((q*q).sum()),(S,S))))
fs=sorted(p.replace('\\','/')[len(A):] for d in('Texture2D/','Resources/','Sprite/') for p in glob.glob(A+d+'*.png')); out=open(R+f'link/brand/word{part}.txt','w')
for k,n in enumerate(fs):
    if k%parts!=part or '_norm' in n.lower(): continue
    try: im=Image.open(A+n).convert('RGBA')
    except Exception: continue
    if max(im.size)<60: continue
    H=[]; seen=set()
    for S in LV:
        r=min(1,S/max(im.size)); 
        if r==1 and S!=min(L for L in LV if L>=max(im.size)): continue
        g0=np.asarray(im.resize((max(1,round(im.size[0]*r)),max(1,round(im.size[1]*r))),Image.BOX)).astype('f4')
        for c in chans(g0)[:1]+([g0[...,3]] if g0[...,3].min()<235 else []):
            h,w=c.shape; g=np.zeros((S,S),'f4'); g[:h,:w]=c-c.mean(); G,G2=rf(g),rf(g*g)
            for (S2,w0,rt),(hh,ww,o,q) in TT.items():
                if S2!=S or hh>h or ww>w: continue
                cut=lambda x:x[:h-hh+1,:w-ww+1]; m1=cut(irf(G*o,(S,S))); m2=cut(irf(G2*o,(S,S))); z=np.abs(cut(irf(G*q,(S,S))))/np.sqrt(np.maximum(m2-m1*m1/(hh*ww),hh*ww*16)); i=int(z.argmax()); v=float(z.flat[i])
                if v>.6: y,x=divmod(i,z.shape[1]); H.append((round(v,2),round(x/r),round(y/r),round(ww/r),round(hh/r),rt))
    if H: out.write(json.dumps([n,sorted(H,reverse=True)[:6]])+'\n'); out.flush()
out.write('"done"\n')
