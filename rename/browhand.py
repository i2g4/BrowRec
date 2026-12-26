# four pictures where the old face is part of the artwork: each one gets its own way of closing the gap. usage: browhand.py
import sys; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *; import browface2 as B2, face as FC
T='Texture2D/'
def load(n): im=Image.open(O+n); im.load(); return im.mode,np.asarray(im.convert('RGBA')).astype('f4')
def save(n,mode,a): Image.fromarray(a.round().clip(0,255).astype('u1')).convert(mode if mode in('RGB','RGBA') else 'RGBA').save(N+n+'.tmp','PNG'); os.replace(N+n+'.tmp',N+n); print('made',n)
def put(a,x,y,m,col): s=m.shape[0]; w=a[y:y+s,x:x+s]; w[...,:3]=w[...,:3]*(1-m[...,None])+np.array(col[:3],'f4')*m[...,None]
def stacked(n,box,face,thr=.35):   # the whole two-row logo REC/ROOM -> BROW/REC. box = where it is, face = where the old face is
    import browword as W
    mode,a=load(n); o=a.copy(); x0,y0,x1,y1=box; q=o[y0:y1,x0:x1,:3]; edge=np.concatenate([o[y0-6:y0-2,x0:x1,:3].reshape(-1,3),o[y1+2:y1+6,x0:x1,:3].reshape(-1,3)]); bg=np.median(edge,0); far=np.abs(q-bg).sum(-1); ink=np.median(q[far>=np.percentile(far,82)],0)
    P=6; w=slice(y0-P,y1+P),slice(x0-P,x1+P); d=ink-bg; t=((o[w][...,:3]-bg)*d).sum(-1)/(d*d).sum(); h=dil(t>thr,2); f=heal(o[w],h); a[w]=f; M=W.STACK; k=min((x1-x0)/M.shape[1],(y1-y0)/M.shape[0]); nw,nh=round(M.shape[1]*k),round(M.shape[0]*k); m=np.asarray(Image.fromarray((M*255).astype('u1')).resize((nw,nh),Image.LANCZOS)).astype('f4')/255
    X,Y=x0+(x1-x0-nw)//2,y0+(y1-y0-nh)//2; r=a[Y:Y+nh,X:X+nw]; r[...,:3]=r[...,:3]*(1-m[...,None])+ink*m[...,None]; print('stacked',n,'ink',ink.round(),'bg',bg.round(),nw,nh); save(n,mode,a)
def poster(): stacked(T+'Poster_DiscGolf.png',(758,861,954,968),None)
def potion():
    n=T+'Consumables_Potion_Pirate_HighFive_Tex.png'; mode,a=load(n); o=a.copy(); x0,x1,y0,y1=434,633,588,800; h=np.zeros(o.shape[:2],bool); h[y0:y1,x0:x1]=True; h[770:y1,x0:x0+10]=False; h[768:y1,x1-9:x1]=False   # the corners belong to the bones
    tan=np.median(o[560:584,470:600],(0,1)); q=o[y0:y1,x0:x1,:3]; dark=np.percentile(q.reshape(-1,3),3,axis=0); gray=np.median(q[60:110,110:150],(0,1)); print('tan',tan[:3],'dark',dark,'gray',gray)
    bone=(np.abs(o[...,:3]-gray).max(-1)<22)&~h; a[h]=tan; c=dil(bone,6)&h; c[:768]=False; a[c,:3]=dark
    s=200; K=3; m=np.maximum(one(s*K,.05),B2.patchmask(s*K)*1.); big=np.pad(m>.5,24); d=dil(big,14); r=lambda z:np.asarray(Image.fromarray((z*255).astype('u1')).resize((s+16,s+16),Image.BOX)).astype('f4')/255
    x,y=434-8+2,592-8-4; put(a,x,y,r(d),dark); put(a,x,y,r(big),gray); save(n,mode,a)
def rainbow():
    n=T+'Basket_Ball_UV_Update_Rainbow_Tex.png'; mode,a=load(n); o=a.copy(); x,y,s=378,510,264; h=np.zeros(o.shape[:2],bool); m=22; w=slice(y-m,y+s+m),slice(x-m,x+s+m); h[w]=dil(o[...,:3].max(-1)[w]<70,3)
    for yy,xx in zip(*np.nonzero(h)):   # the stripes run at 45 degrees: take the colour from the nearest clean spot along the stripe
        for k in range(1,120):
            if not h[yy-k,xx+k]: a[yy,xx]=o[yy-k,xx+k]; break
            if not h[yy+k,xx-k]: a[yy,xx]=o[yy+k,xx-k]; break
    put(a,x,y,one(s),(0,0,0)); save(n,mode,a)
def door():
    x,y,s=780,220,165; g=9; X0,X1,Y0,Y1=x-g,x+s+g,y-g,y+s+g; yy,xx=np.mgrid[:s+2*g,:s+2*g]; cx=cy=g+FC.CX*s; disc=np.hypot(xx-cx,yy-cy)<FC.RD*s-1; strap=np.abs(xx-(g+s/2))<.37*s; up=yy<cy; left=xx<cx
    f,p,i=masks(s); ptr=np.pad(np.maximum(p,i),g)>.02
    for k in('Texture','Emissive','Spec','Normal'):
        n=T+f'LoungeDoor_{k}.png'; mode,a=load(n); o=a.copy(); cur=np.asarray(Image.open(N+n).convert('RGBA')).astype('f4'); u=o.shape[1]/1024
        if o.shape[1]!=1024: print('size',n,o.shape); 
        t,b=o[Y0-3:Y0,X0:X1].mean(0),o[Y1:Y1+3,X0:X1].mean(0); l,r=o[Y0:Y1,X0-3:X0].mean(1),o[Y0:Y1,X1:X1+3].mean(1)
        col=np.where(up[...,None],t[None],b[None]); row=np.where(left[...,None],l[:,None],r[:,None]); out=np.where(strap[...,None],col,row)
        H=np.ones(o.shape[:2],bool); H[:]=False; H[Y0:Y1,X0:X1]=True; w=slice(Y0-8,Y1+8),slice(X0-8,X1+8); z=o[w]; lum=z[...,:3].mean(-1); ink=(lum<np.median(lum)-28) if k!='Normal' else np.abs(z[...,:2]-np.median(z[...,:2],(0,1))).max(-1)>14
        inner=heal(z,H[w]|dil(ink,2))[8:-8,8:-8]; out=np.where(disc[...,None],inner,out)
        if k=='Normal': keep=dil(disc|ptr,2)[...,None]; out=np.where(keep,cur[Y0:Y1,X0:X1],out); a[Y0:Y1,X0:X1]=out
        else:
            q=o[y:y+s,x:x+s,:3]; v=q.sum(-1); c=q[v<=np.percentile(v,3)].mean(0); a[Y0:Y1,X0:X1]=out; put(a,x,y,masks(s)[1]*0+np.clip(p*1.,0,1),0*c) if False else None
            z=a[y:y+s,x:x+s]; z[:]=np.where((i>.5)[...,None],inner[g:-g,g:-g],z); put(a,x,y,one(s,.05),c)
        save(n,mode,a)
def profile():   # the default profile picture the page hands out
    p,b=R+'site/profile.png',R+'link/brand/profile_before.png'
    if not os.path.exists(b): shutil.copy2(p,b)
    q=np.asarray(Image.open(b).convert('RGB')).astype('f4'); bg,ink=q[128,128],q[4,128]; m=np.pad(one(232,.07),12)[...,None]; Image.fromarray((bg*(1-m)+ink*m).round().astype('u1')).save(p); print('made profile',bg,ink)
def boxes():   # four cardboard boxes, same cardboard, other writing: together they show the cardboard without any writing
    N4=[T+f'Cardboard_box_{b}_texture.png' for b in('Clothes','Other_Stuff','School_Supplies','Trophie')]; Q=[load(n) for n in N4]; x0,x1,y0,y1=66,222,690,838; w=slice(y0,y1),slice(x0,x1)
    st=np.stack([q[1][w][...,:3] for q in Q]); g=st[...,1]-.0*st[...,0]; ok=(g>=g.max(0)-10)[...,None]; clean=(st*ok).sum(0)/ok.sum(0); H,W=clean.shape[:2]; print('same cardboard?',np.abs(st-clean).mean(-1).reshape(4,-1).mean(1).round(1))
    lum=clean.mean(-1); bg=np.median(np.concatenate([lum[:,:8],lum[:,-9:]],1),1)[:,None]; tq=np.asarray(Image.fromarray((tmpl(300)*255).astype('u1')).rotate(270).resize((136,126),Image.BOX)).astype('f4')/255; t=np.zeros((H,W),'f4'); best=(-9,)
    for dy in range(4,20):
        for dx in range(3,18):
            if dy+126>H or dx+136>W: continue
            z=lum-bg; v=-(z[dy:dy+126,dx:dx+136]*(tq-tq.mean())).sum()
            if v>best[0]: best=(v,dy,dx)
    _,dy,dx=best; t[dy:dy+126,dx:dx+136]=tq; print('old face at',x0+dx,y0+dy); h=dil(t>.1,3); X=np.arange(W); f=clean.copy()
    for y in range(H):
        k=~h[y]
        for c in range(3): f[y,h[y],c]=np.interp(X[h[y]],X[k],clean[y,k,c])
    dark=np.median((clean-f)[t>.6*t.max()],0); n=132; m=np.zeros((H,W),'f4'); r=np.rot90(one(n,.07),3); Y,X_=dy+63-n//2,dx+68-n//2; m[Y:Y+n,X_:X_+n]=r; new=f+dark*1.0*m[...,None]; print('ink',dark.round())
    for (mode,a),n in zip(Q,N4):
        q=a[w][...,:3]; red=np.clip((np.abs(q-clean).max(-1)-12)/40,0,1)[...,None]; q[:]=q+(new-clean)*(1-red); a[w][...,:3]=q; save(n,mode,a)
def headset():   # the face with the headset: the old one is tilted and taller than wide, so its whole place gets cleared first
    n=T+'Screens_Mic_Reminder.png'; mode,a=load(n)
    for x0,x1 in((163,391),(648,876)):
        y0,y1=308,598; bg=a[y0+100,(x0+x1)//2].copy(); inkc=a[330:560,x0:x1].reshape(-1,4); inkc=np.median(inkc[inkc[:,3]>250],0) if a[...,3].min()<200 else np.median(inkc[inkc[:,:3].sum(1)>720],0); print('bg',bg,'ink',inkc); hb=np.zeros(a.shape[:2],bool); hb[y0:y1,x0:x1]=True; hb[y0:y0+12,x1-16:x1]=x0>500; hb[y0:y0+12,x0:x0+16]=x0<500; a[hb]=bg   # the corners touch the headband
        s=234; X,Y=round((x0+x1)/2-.475*s),round((y0+y1)/2-.475*s); m=one(s,.066)[...,None]; r=a[Y:Y+s,X:X+s]; r[:]=r*(1-m)+inkc*m
        if bg[3]<5: r[...,:3]=inkc[:3]   # see-through picture: only the see-throughness may fade, not the colour
    save(n,mode,a)
def car():   # the toy car stores two HALF faces and mirrors them, so they become half round faces without the pointer (it would show up twice)
    old=load(T+'Sandbox_RCCar_tex.png')[1]
    for k in('tex','Spec'):
        n=T+f'Sandbox_RCCar_{k}.png'; mode,a=load(n); b=np.asarray(Image.open(N+n).convert('RGBA')).astype('f4').copy(); b[290:410,290:400]=a[290:410,290:400]
        for x0,x1,y0,y1,cx,d in((316,374,354,385,344.5,54),(659,762,354,405,710.5,96)):
            w=slice(y0,y1),slice(x0,x1); q=old[w]; h=np.abs(q-q[-1,q.shape[1]//2]).max(-1)>14; h=dil(h,1); big=np.abs(q-q[-1,q.shape[1]//2]).max(-1)>60; z=a[w]; ink=np.median(z[big&(np.abs(z-z[-1,z.shape[1]//2]).max(-1)>.8*np.percentile(np.abs(z-z[-1,z.shape[1]//2]).max(-1)[big],60))],0); bg=np.median(z[~h],0)
            c=z.copy(); c[h]=bg; b[w]=c; S=round(d/.95); m=np.rot90(masks(S,.068,ptr=False)[0],3); X=round(cx-.525*S); Y=round(355.5-.475*S); m=m[356-Y:]; r=b[356:356+m.shape[0],X:X+S]; M=m[...,None]; r[:]=r*(1-M)+ink*M; print(k,'ink',ink,'bg',bg)
        save(n,mode,b)
if __name__=='__main__': [globals()[k]() for k in(sys.argv[1:] or ['poster','potion','rainbow','door','profile','boxes','headset','car'])]
