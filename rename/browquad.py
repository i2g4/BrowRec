import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
from browword import warp,LINE
f0=np.asarray(t0.resize((280,300),Image.BICUBIC)).astype('f4')/255; TALL=np.asarray(Image.fromarray((f0*255).astype('u1')).resize((300,300),Image.BICUBIC)).astype('f4')/255; K=4
def lay(m,q,W,H,k=K): return np.asarray(Image.fromarray((warp(m,[(x*k,y*k) for x,y in q],W*k,H*k)*255).astype('u1')).resize((W,H),Image.BOX)).astype('f4')/255
box=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
CARD=[(216.1,291.7),(216.1,205.2),(312.7,205.2),(312.7,291.7)]
J={'Sandbox_RC_Car_Package_Texture':[[(232.7,553.9),(265.7,547),(282.3,586.8),(249.1,597)],[(819,628),(898,604),(926,698),(850,718)],[(331,229.5),(367,242.3),(322.5,255.8),(287.5,243.9),'as is'],[(237.9,863.2),(237.9,881.1),(218.9,881.1),(218.9,863.2)],[(345.2,955.2),(342,939.5),(360.9,935.8),(364.4,951.1)],[(538.6,935.8),(540.9,951.4),(522.4,955.2),(520,939.5)]],
 'RecRoom_Birthday01_Decal':[box(343,550,25,27)],
 'Darts_Case_Full_Texture':[[(905.6,261.7),(913,309.5),(860.6,316.3),(853.2,267.8)],[(929.8,313),(936.2,264.2),(989.3,270.3),(983.2,319.8)]],
 **{'Cardboard_box_%s_texture'%n:[CARD] for n in('Trophie','Clothes','Other_Stuff','School_Supplies')}}
def turned(x,y,w,h,rot): tl,tr,br,bl=box(x,y,w,h); return {0:[tl,tr,br,bl],90:[bl,tl,tr,br],270:[tr,br,bl,tl]}[rot]
def grad(m,b=1.): q=np.pad(gauss(m,b),1,'edge'); return (q[1:-1,2:]-q[1:-1,:-2])/2,(q[2:,1:-1]-q[:-2,1:-1])/2
def one_face(a,q,faint=False,log='',bump=False):
    fixed=len(q)>4; q=q[:4]; H,W=a.shape[:2]; X0,X1=int(max(0,min(p[0] for p in q)-14)),int(min(W,max(p[0] for p in q)+14)); Y0,Y1=int(max(0,min(p[1] for p in q)-14)),int(min(H,max(p[1] for p in q)+14)); p=a[Y0:Y1,X0:X1]; h,w=p.shape[:2]; q=[(x-X0,y-Y0) for x,y in q]; C=chans(p)+[p[...,0]]; med=np.median(p.reshape(-1,p.shape[-1]),0); C=[np.hypot(p[...,0]-med[0],p[...,1]-med[1])] if bump else C; shape=(lambda t:np.hypot(*grad(t,1.2))) if bump else (lambda t:t); size=max(np.hypot(q[0][0]-q[1][0],q[0][1]-q[1][1]),np.hypot(q[1][0]-q[2][0],q[1][1]-q[2][1])); white=np.ones((300,300),'f4')
    def score(q):
        t=shape(lay(TALL,q,w,h,2)); i=lay(white,q,w,h,2)>.5; i=dil(i,3 if bump else 2); t=t[i]-t[i].mean(); b=0
        for c in C: v=c[i]-c[i].mean(); b=max(b,abs((v*t).sum())/np.sqrt((v*v).sum()*(t*t).sum()+1e-6))
        return b
    s=s0=score(q); st=0 if fixed else max(1.,size*.05)
    while st>.2:
        moved=False
        for mv in [[(dx,dy)]*4 for dx,dy in((st,0),(-st,0),(0,st),(0,-st))]+[[(dx,dy) if i==j else (0,0) for i in range(4)] for j in range(4) for dx,dy in((st,0),(-st,0),(0,st),(0,-st))]:
            z=[(x+u,y+v) for (x,y),(u,v) in zip(q,mv)]; v=score(z)
            if v>s+1e-4: q,s,moved=z,v,True
        if not moved: st/=2
    t=lay(TALL,q,w,h); i=t>.75 if (t>.75).sum()>8 else t>.5; ins=lay(white,q,w,h)>.5; b=ins&~dil(t>.08,1); b=b if b.sum()>8 else ins&(t<.2); ink,bg=np.median(p[i],0),np.median(p[b],0); print(log,'fit %.2f -> %.2f'%(s0,s),'size %.0f'%size,'ink',ink.round()[:3],'under',bg.round()[:3])
    if bump:
        gx,gy=grad(t); D=p[...,:2]-bg[:2]; sx=np.sign((gx*D[...,0]).sum()) or 1; sy=np.sign((gy*D[...,1]).sum()) or 1; e=np.hypot(gx,gy)>.12; amp=np.percentile(np.hypot(D[...,0],D[...,1])[e],70); f=heal(p.copy(),dil(t>.04,4 if size>45 else 2)); mid=[sum(v)/4 for v in zip(*q)]; z=.97; Q=[(mid[0]+(x-mid[0])*z,mid[1]+(y-mid[1])*z) for x,y in q]; mx,my=grad(lay(one(400,.066),Q,w,h)); k=amp/max(.02,np.percentile(np.hypot(mx,my)[np.hypot(mx,my)>.05],70)); f[...,0]+=mx*k*sx; f[...,1]+=my*k*sy; a[Y0:Y1,X0:X1]=f; return s
    hole=dil(t>.04,2 if size<40 else 3)
    if faint: hole=dil(ins,5)
    if fixed: hole=dil(ins,2)&(np.abs(p-bg).max(-1)>14)
    if size<30 and not faint and p[...,3].min()<235: f=np.where(hole[...,None],bg,p)
    else: f=heal(p.copy(),hole,None if faint else (dil(ins,3)==False)&(np.abs(p-bg).max(-1)>60))
    mid=lambda a_,b_,r:(a_[0]+(b_[0]-a_[0])*r,a_[1]+(b_[1]-a_[1])*r); tl,tr,br,bl=q; Q=[mid(tl,bl,.03),mid(tr,br,.03),mid(br,tr,.03),mid(bl,tl,.03)]; m=lay(one(400,.062 if size>45 else .075),Q,w,h)
    if faint:
        ink=np.percentile(p[ins],2,axis=0); r=np.random.RandomState(8); n=gauss(r.randn(h,w).astype('f4'),4); n=(n-n.min())/(n.max()-n.min()); f+=(r.randn(h,w,1)*.7); m=m*(.12+.75*np.clip((n-.42)*2.6,0,1))
    a[Y0:Y1,X0:X1]=f*(1-m[...,None])+ink*m[...,None]; return s
if __name__=='__main__':
    T=[]
    for n,qs in J.items():
        if len(sys.argv)>1 and sys.argv[1] not in n: continue
        p='Texture2D/'+n+'.png'; b=R+'link/brand/before_quad/'; os.makedirs(b,exist_ok=True)
        if not os.path.exists(O+p): shutil.copyfile(A+p,O+p)
        if not os.path.exists(b+n+'.png'): shutil.copyfile(A+p,b+n+'.png')
        im=Image.open(b+n+'.png'); a=np.asarray(im.convert('RGBA')).astype('f4').copy()
        for q in qs: one_face(a,q,'Card' in n,n)
        if 'RC_Car' in n:
            x0,y0,x1,y1=62,693,181,720; q=a[y0:y1,x0:x1]; bg=np.median(q[1:3].reshape(-1,4),0); q[:]=bg; ink=np.array([14,14,14,255.]); ww=116; hh=round(ww*LINE.shape[0]/LINE.shape[1]); m=np.asarray(Image.fromarray((LINE*255).astype('u1')).resize((ww,hh),Image.LANCZOS)).astype('f4')[...,None]/255; oy=(y1-y0-hh)//2; print('word',ww,hh); q[oy:oy+hh,1:1+ww]=q[oy:oy+hh,1:1+ww]*(1-m)+ink*m
            from PIL import ImageDraw; g=Image.new('L',(60,100)); ImageDraw.Draw(g).polygon([(x-615,y-500) for x,y in((662,513),(669.5,511),(669,540),(653,578),(624,592),(628,570),(642,536))],fill=255); g=np.asarray(g)>0; t=a[500:600,615:675]; l=g&(t[...,:3].mean(-1)>62); l=dil(l,1)&g; t[:]=heal(t.copy(),l,~g)
        r=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(im.mode); [r.save(P+p) for P in(N,A)]
