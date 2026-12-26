import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *; from PIL import ImageDraw
n='Texture2D/banners_texture.png'; B=R+'link/brand/before_br/banners_texture.png'; im=Image.open(B); a=np.asarray(im.convert('RGBA')).astype('f4').copy(); H,W=a.shape[:2]
for sx0,sx1,bl,bb,se in((143.5,153.6,106,806,856),(479.5,489.5,441,152.7,203.5),(469,479.3,428.5,789.6,841)):
    t=sx1-sx0; X0,Y0,X1,Y1=int(bl-44),int(bb-20),int(sx1+3),int(se+6); p=a[Y0:Y1,X0:X1]; h,w=p.shape[:2]; yy,xx=np.mgrid[Y0:Y1,X0:X1]+.5; g=p[...,:3]; ink=(g.min(-1)>105)&(np.ptp(g,axis=-1)<45); ic=np.median(p[ink],0); solid=dil(~ink,2); cloth=~dil(ink,3)&(np.ptp(g,axis=-1)>45); bg=np.median(p[cloth],0)
    ok=ink|dil(ink,2)|(np.abs(p-bg).max(-1)<60); below=(yy>bb+.3)&(xx<sx0-.5)&~((xx<bl-30)&(yy>se-5)); leg=dil(ink,2)&below; f=heal(p.copy(),leg,dil(ink&~below,1)|~ok)
    k=8; big=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(big); U=lambda x,y:((x-X0)*k,(y-Y0)*k); l=bl-4; top=bb-t; bot=se-1
    d.rounded_rectangle([*U(l,top),*U(sx1,bot)],radius=15*k,fill=255); d.rounded_rectangle([*U(l+t,bb),*U(sx1-t,bot-t)],radius=6*k,fill=0); d.rectangle([*U(sx0+1,top-2),*U(w+X0,h+Y0)],fill=0)
    m=np.asarray(big.resize((w,h),Image.BOX)).astype('f4')/255*ok; m[(yy<bb-1)&~dil(~ink,2)]=0; f=f*(1-m[...,None])+ic*m[...,None]; a[Y0:Y1,X0:X1]=np.where((ok&(xx<sx0+2)&(yy>bb-t-1))[...,None],f,p)
r=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(im.mode); [r.save(q+n) for q in(N,A)]
S=Image.new('RGB',(1640,1000))
for i,(x,y) in enumerate(((60,730),(400,80),(400,715))):
    for j,z in enumerate((im,r)): S.paste(z.convert('RGB').crop((x,y,x+190,y+140)).resize((540,398),Image.BICUBIC),(i*547,j*410))
S.save(R+'shots/banner.png')
