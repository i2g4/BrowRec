import sys,glob,json; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; part,parts=int(sys.argv[1]),int(sys.argv[2]); from browface import *
MODE=os.environ.get('MODE','')
def cut(p,box,al=False):
    z=Image.open(p).convert('RGBA'); z=np.asarray(z).astype('f4')[box[1]:box[3],box[0]:box[2]]; z=z[...,3] if al else z[...,:3].mean(-1); z=(z-z.min())/(z.max()-z.min()); return 1-z if al else z
C_=R+('link/brand/orig/' if os.path.exists(R+'link/brand/orig/Texture2D/PaintBallMachineGun_Texture_caution.png') else 'ripped/ExportedProject/Assets/')+'Texture2D/PaintBallMachineGun_Texture_caution.png'
f0=np.asarray(t0.resize((280,300),Image.BICUBIC)).astype('f4')/255
TP={'thin':cut(C_,(572,392,700,533)),'tall':f0[:,::1],'bag':cut(R+'link/brand/before_bag.png',(908,45,958,120),True)}
def edges(x,b=1.6): g=np.pad(gauss(x,b),6); gy,gx=np.gradient(g); return np.hypot(gx,gy)
def slope(q): q=q[...,:2]; q=np.hypot(*np.moveaxis(q-np.median(q,(0,1)),-1,0)); return (q/max(1,np.percentile(q,99.7))).clip(0,1)*255
if MODE=='norm': TP={'tall':edges(f0[::2,::2]),'square':edges(np.asarray(t0.resize((150,150),Image.BICUBIC)).astype('f4')/255)}; TP={k:v/v.max() for k,v in TP.items()}; TP.update({k:slope(np.asarray(Image.open(R+'link/brand/shape/PaintBallMachineGun_Texture_'+f+'.png').convert('RGBA')).astype('f4'))[b[1]:b[3],b[0]:b[2]]/255 for k,f,b in(('groove','Wood_Normal',(570,388,702,536)),('ridge','PSPlus_Normal',(592,400,728,546)))})
def fit(x,s,rot): h,w=x.shape; k=s/max(h,w); q=Image.fromarray((x*255).astype('u1')).resize((max(6,round(w*k)),max(6,round(h*k))),Image.BOX if k<1 else Image.BICUBIC); return np.asarray(q.rotate(rot,expand=True)).astype('f4')
SZ=(18,20,22,24.3,27,30,33.5); TT={}
def tf(S):
    if S not in TT:
        TT[S]=[]
        for s in SZ:
            for k,x in TP.items():
                for rot in((0,90,270) if k!='bag' else (0,)): t=fit(x,round(s),rot); h,w=t.shape; t=t-t.mean(); TT[S].append((k,rot,h,w,np.conj(rf(np.ones((h,w),'f4'),S)),np.conj(rf(t/np.sqrt((t*t).sum()),S))))
    return TT[S]
FO=sys.argv[3] if len(sys.argv)>3 else A; out=open(R+f'link/brand/'+(('tall'+MODE) if FO==A else 'tallchk')+f'{part}.txt','w'); fs=sorted(p.replace('\\','/')[len(FO):] for d in('Texture2D/','Resources/','Sprite/') for p in glob.glob(FO+d+'*.png'))
for i_,n in enumerate(fs):
    lo=n.lower(); mate=('_spec' in lo or 'specular' in lo) and any(os.path.exists(A+n[:lo.rindex('_spec')]+e+'.png') for e in('','_tex','_Tex','_Texture','_texture'))
    kind='norm' if 'norm' in lo else 'spec' if mate else ''
    if i_%parts!=part or (FO==A and kind!=MODE): continue
    try: im=Image.open(FO+n).convert('RGBA')
    except Exception: continue
    if min(im.size)<30: continue
    if MODE=='norm': q_=slope(np.asarray(im).astype('f4')); im=Image.merge('RGBA',[Image.fromarray(q_.astype('u1'))]*3+[Image.new('L',im.size,255)])
    H=[]; M=max(im.size)
    for lv in(1024,512,256,128,64):
        if lv>M and lv>64 or (lv==1024 and M<1024): continue
        r=min(1,lv/M); g=np.asarray(im.resize((max(1,round(im.size[0]*r)),max(1,round(im.size[1]*r))),Image.BOX)).astype('f4'); L=chans(g); L=L[:1]+[c for c in L[1:] if lv<1024][:1]+(L[-1:] if len(L)>1 and im.getextrema()[3][0]<235 else [])
        for c in (L if lv<1024 or len(L)<3 else [L[0],L[-1]]):
            sh=c.shape; S=(sh[0]+(-sh[0]%16),sh[1]+(-sh[1]%16)); c=c-c.mean(); G,G2=rf(c,S),rf(c*c,S)
            for k,rot,h,w,o,q in tf(S):
                if lv==1024 and (k not in('tall','groove') or not 19<=max(h,w)<=28): continue
                if h>=sh[0] or w>=sh[1]: continue
                u=lambda z:irf(z,S)[:sh[0]-h+1,:sh[1]-w+1]; m1=u(G*o); z=np.abs(u(G*q))/np.sqrt(np.maximum(u(G2*o)-m1*m1/(h*w),h*w*12)); i=int(z.argmax()); v=float(z.flat[i])
                if v>(.52 if MODE=='norm' else .6): y,x=divmod(i,z.shape[1]); H.append((round(v,3),round(x/r),round(y/r),round(w/r),round(h/r),k,rot))
    if len(TT)>12: TT.clear()
    kp=[]
    for q in sorted(H,reverse=True):
        if all(abs(q[1]+q[3]/2-p[1]-p[3]/2)>.4*p[3] or abs(q[2]+q[4]/2-p[2]-p[4]/2)>.4*p[4] for p in kp): kp.append(q)
    for q in kp[:6]: out.write(json.dumps([n]+list(q))+'\n')
    out.write(json.dumps({'n':i_})+'\n'); out.flush()
out.write('"done"\n')
