import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
from browquad import lay,TALL,box
J=[('PaintBallMachineGun_Texture_Wood_Normal',570,389,131,147,0,'groove'),('PaintBallMachineGun_Texture_PSPlus_Normal',594,399,131,144,0,'ridge'),('PaintBallMachineGun_Texture_Wood_Spec',571,391,130,143,0,'spec'),
('PaintBallPistol_Texture_wood_Normal',79,462,117,128,0,'n'),('PaintBallPistol_Texture_wood_Normal',525,462,117,128,0,'n'),('PaintBall_Pistol_Skin_Gold_Norm',79,463,116,126,0,'n'),('PaintBall_Pistol_Skin_Gold_Norm',525,463,116,126,0,'n'),
('PaintBallShotGun_Texture_Wood_normal',841,310,95,104,0,'n'),('Paintball_ShotGun_Skin_Gold_Norm',841,310,95,104,0,'n'),('PaintBall_MachineGun_Skin_Gold_Norm',594,402,131,144,0,'n')]; SEEN=set()
def go(n,x,y,w,h,s,kind,pad=9):
    p='Texture2D/'+n+'.png'; keep(p); im=Image.open((N if n in SEEN else O)+p); SEEN.add(n); a=np.asarray(im.convert('RGBA')).astype('f4').copy(); X0,Y0,X1,Y1=x-pad-6,y-pad-6,x+w+pad+6,y+h+pad+6; P=a[Y0:Y1,X0:X1]; bg=np.median(P.reshape(-1,4),0); old=P.copy(); H,W=P.shape[:2]
    hole=np.zeros((H,W),bool); hole[6:-6,6:-6]=True; f=heal(P.copy(),hole); s=s or round(w*1.05); m=np.zeros((H,W),'f4'); ox,oy=round(pad+6+w/2-s/2),round(pad+6+h/2-s/2); m[oy:oy+s,ox:ox+s]=one(s,.066)
    def slopes(m,b): q=np.pad(gauss(m,b),1,'edge'); return (q[1:-1,2:]-q[1:-1,:-2])/2,(q[2:,1:-1]-q[:-2,1:-1])/2
    t=lay(TALL,box(pad+6,pad+6,w,h),W,H)
    if 'Gold' in n: f=heal(old.copy(),dil(t>.03,3))
    if kind=='spec': sh=np.clip(gauss(m,2.6)*1.5,0,1)*(1-m); lo=np.percentile(old[hole],3,axis=0); f=f*(1-sh[...,None])+lo*sh[...,None]
    else:
        gx,gy=slopes(m,1.); ox_,oy_=slopes(t,1.); sx=np.sign((ox_*(old[...,0]-bg[0])).sum()) or 1; sy=np.sign((oy_*(old[...,1]-bg[1])).sum()) or 1; amp=np.percentile(np.abs(old[...,:2]-bg[:2])[t>.3],85); amp=max(amp,75) if 'wood_N' in n else amp; k=amp/np.percentile(np.abs(gx)[np.abs(gx)>.02],85); print(n,'sign',sx,sy,'strength',amp)
        f[...,0]+=gx*k*sx; f[...,1]+=gy*k*sy
    a[Y0:Y1,X0:X1]=f; q=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(im.mode); [q.save(D+p) for D in(N,A)]; return [z.convert('RGB').crop((X0-20,Y0-20,X1+20,Y1+20)).resize((480,int(480*(H+40)/(W+40)))) for z in(im,q)]
def car():
    n='Texture2D/Sandbox_RCCar_norm.png'; keep(n); im=Image.open(R+'link/brand/before_quad/Sandbox_RCCar_norm.png'); a=np.asarray(im.convert('RGBA')).astype('f4').copy(); t=[np.asarray(Image.open(q+'Texture2D/Sandbox_RCCar_tex.png').convert('RGBA')).astype('f4') for q in(O,N)]; c=(slice(212,296),slice(766,1022)); M=[]
    for q in t: q=q[c][...,:3].mean(-1); b=np.median(q); k=np.percentile(np.abs(q-b),99); M.append((np.abs(q-b)/k).clip(0,1)*(np.abs(q-b)>.25*k))
    P=a[c]; bg=np.median(P.reshape(-1,4),0); on=np.hypot(P[...,0]-bg[0],P[...,1]-bg[1])>22; hole=dil(on,3); f=heal(P.copy(),hole); r=np.random.RandomState(3); (ox,oy),(nx,ny)=[(lambda q:((q[1:-1,2:]-q[1:-1,:-2])/2,(q[2:,1:-1]-q[:-2,1:-1])/2))(np.pad(gauss(m,1.),1,'edge')) for m in M]; D=P[...,:2]-bg[:2]; sx=np.sign((ox*D[...,0]).sum()); sy=np.sign((oy*D[...,1]).sum()); amp=np.percentile(np.hypot(D[...,0],D[...,1])[on],70); g=np.hypot(nx,ny); amp=max(amp,75) if 'wood_N' in n else amp; k=amp/np.percentile(g[g>.05],70); print('car',sx,sy,amp); f[...,0]+=nx*k*sx; f[...,1]+=ny*k*sy; a[c]=f; q=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(im.mode); [q.save(d+n) for d in(N,A)]; return [z.convert('RGB').crop((760,205,1024,305)).resize((820,310)) for z in(im,q)]
if __name__=='__main__':
    S=Image.new('RGB',(1640,1040)); [S.paste(z,(i*820,730)) for i,z in enumerate(car())]
    for i,j in enumerate(J):
        if len(sys.argv)>1 and sys.argv[1] not in j[0]: continue
        for k,z in enumerate(go(*j)): S.paste(z.resize((160,172)),(i*163,k*180))
    S.save(R+'shots/bump.png')
