import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; import browbr; from browbr import *
Q=R+'link/brand/before_br/'
def rows(z,hole):
    f=z.copy(); H_=len(z); up=np.where(~hole,np.arange(H_)[:,None],-10**6); up=np.maximum.accumulate(up,0); dn=np.where(~hole,np.arange(H_)[:,None],10**6); dn=np.minimum.accumulate(dn[::-1],0)[::-1]; y=np.arange(H_)[:,None]; near=np.where(y-up<=dn-y,up,dn); near=np.where((near<0)|(near>=H_),y,near); return np.take_along_axis(f,near[...,None].clip(0,H_-1),0)
def how(kind):
    def f(z,ink):
        c=z[...,:3]; k=ink[:3]
        if kind=='pen': core=(np.abs(c-k).max(-1)<22) if k.max()-k.min()>60 or k.mean()<90 else np.abs(c-k).max(-1)<14; dark=(c[...,0]<110)&(np.median(c[...,0])>110)
        else: core=(np.abs(c-k).max(-1)<48); dark=c[...,2]>90
        hole=dil(core,2); G=heal(z,hole,dark) if kind=='pen' else rows(z,hole)
        if kind=='shirt': s=(slice(20,212),slice(0,318)); G[s]=heal(z[s],hole[s])
        d=k-G[...,:3]; E=(((c-G[...,:3])*d).sum(-1)/np.maximum((d*d).sum(-1),1)).clip(0,1); return E*hole,~dil(dark,1),G
    return f
def back(n,src=None): b=Q+n+'.png'; os.path.exists(b) or shutil.copyfile(A+'Texture2D/'+n+'.png',b); shutil.copyfile(src or b,A+'Texture2D/'+n+'.png')
FAT=gauss(np.pad(FACE,14),9); FAT=(FAT*3).clip(0,1); NEW=np.pad(one(400,.105),20)
w=sys.argv[1:]
if not w or 'pen' in w:
    n='MakerPen_Skin_Luxury_Tex'; m='MakerPen_Skin_Luxury_Spec'; back(n); back(m); browbr.HOW=how('pen'); k=np.array((157,125,76,255.)); do(n,(m,),old,new,range(58,70),k,90,None,.35); do(n,(m,),FACE,None,range(43,52),k,90,None,.35)
if not w or 'shirt' in w:
    n='MobsterTorso_Fashion_Gold_tex'; back(n,O+'Texture2D/'+n+'.png'); browbr.HOW=how('shirt'); k=np.array((146,0,0,255.)); L=do(n,(),old,new,range(40,49),k,0,None,.5)
    P=128; C=[(x+z/2,y+z/2) for x,y,z in L]; mid=lambda q:np.median([(c[q]-C[0][q]+P/2)%P-P/2 for c in C])+C[0][q]; ox,oy=mid(0)%P,mid(1)%P
    at=[(int(round(ox+P*i+dx)),int(round(oy+P*j+dy))) for i in range(-1,9) for j in range(-1,9) for dx,dy in((P/2,0),(0,P/2))]; do(n,(),FAT,NEW,(34,35,36,37,38),k,0,None,.86,1,[c for c in at if -12<c[0]<1036 and -12<c[1]<1036])
if not w or 'sleeve' in w: n='MobsterWrist_Fashion_Gold_tex'; back(n,O+'Texture2D/'+n+'.png'); browbr.HOW=how('sleeve'); k=np.array((146,0,0,255.)); do(n,(),old,new,range(170,192,3),k,0,None,.5); do(n,(),FAT,NEW,range(126,142,2),k,0,None,1.1,1,[(472,335),(984,335)])
if not w or 'show' in w:
    S=Image.new('RGB',(1640,1640))
    for i,(n,b) in enumerate((('MakerPen_Skin_Luxury_Tex',(0,0,1024,1024)),('MakerPen_Skin_Luxury_Spec',(0,560,460,1020)),('MobsterTorso_Fashion_Gold_tex',(0,0,1024,1024)),('MobsterWrist_Fashion_Gold_tex',(0,180,1024,1024)))): S.paste(Image.open(A+'Texture2D/'+n+'.png').convert('RGB').crop(b).resize((816,816),Image.LANCZOS),(i%2*822,i//2*822))
    S.save(R+'shots/l13.png')
