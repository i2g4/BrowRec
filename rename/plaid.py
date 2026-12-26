# the plaid pattern repeats: fill the hole with the same pattern from next to it
import sys; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']
from browword import *
n='Texture2D/Paintball_Launcher_Skin_Plaid_tex.png'; D={}
for l in open(R+'link/brand/done.txt'):
    if l[0]=='[': k,d=json.loads(l); D[k]=d
im=Image.open(O+n); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype('f4').copy(); _,x,y,s,rot=D[n][0]; m=s//2; H,W=a.shape[:2]
t=np.zeros((H,W),'f4'); t[y:y+s,x:x+s]=tmpl(s,rot); hole=dil(t>.04,max(2,round(s*.03))); Y,X=slice(max(0,y-m),min(H,y+s+m)),slice(max(0,x-m),min(W,x+s+m)); p=a[Y,X]; h=hole[Y,X]; best=(1e9,)
w=(~h).astype('f4'); S=(H+p.shape[0],W+p.shape[1]); E=0; F=lambda z:np.fft.rfft2(z,S)
for c in range(3): E=E+np.fft.irfft2(F(a[...,c]**2)*np.conj(F(w)),S)-2*np.fft.irfft2(F(a[...,c])*np.conj(F(w*p[...,c])),S)+(w*p[...,c]**2).sum()
hit=np.fft.irfft2(F(hole.astype('f4'))*np.conj(F(h.astype('f4'))),S); E=E[:H-p.shape[0]+1,:W-p.shape[1]+1]+(hit[:H-p.shape[0]+1,:W-p.shape[1]+1]>.5)*1e12; k=int(E.argmin()); y0,x0=divmod(k,E.shape[1]); best=(float((E.flat[k]/w.sum()/3)**.5),y0-Y.start,x0-X.start)
print('shift',best,'size',s,a.shape)
e,dy,dx=best; ink,_=colours(a,x,y,s,rot); q=a[Y.start+dy:Y.stop+dy,X.start+dx:X.stop+dx].copy(); f=np.where(h[...,None],q,p); mm=np.zeros((H,W),'f4'); mm[y:y+s,x:x+s]=np.rot90(one(s,.062),rot//90); g=mm[Y,X][...,None]; a[Y,X]=f*(1-g)+ink*g; put(n,mode,a)
v=Image.new('RGB',(1000,330)); c=lambda P:Image.open(P+n).convert('RGB').crop((X.start,Y.start,X.stop,Y.stop)).resize((320,320)); v.paste(c(O),(0,0)); v.paste(c(N),(330,0)); i=Image.open(A+'Resources/MenuIcon_RecRoomLogo01.png'); print(i.size,i.mode); i=i.convert('RGBA').resize((320,320)); b=Image.new('RGBA',i.size,(100,130,170,255)); v.paste(Image.alpha_composite(b,i).convert('RGB'),(660,0)); v.save(R+'link/brand/w7.png')
