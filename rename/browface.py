# the square Rec Room face -> the round BrowRec face with the pointer, in the colours of every picture itself.  browface.py PART PARTS   (originals: link/brand/orig, results: link/brand/new)
import sys,json,os,shutil; sys.path[:0]=['C:/RebornRec/port2018/link/brand','C:/RebornRec/web/tools/lib']; import numpy as np; from PIL import Image; from face import one,masks; Image.MAX_IMAGE_PIXELS=None
R='C:/RebornRec/port2018/'; A=R+'ripped/ExportedProject/Assets/'; O=R+'link/brand/orig/'; N=R+'link/brand/new/'
t0=Image.open(A+'Texture2D/REC_ROOM_FACE_LOGO.png' if not os.path.exists(O+'Texture2D/REC_ROOM_FACE_LOGO.png') else O+'Texture2D/REC_ROOM_FACE_LOGO.png').convert('L'); t0=t0.crop(t0.point(lambda v:255*(v<128)).getbbox()).point(lambda v:255-v)
def tmpl(s,rot=0): return np.asarray(t0.rotate(rot).resize((s,s),Image.BOX if s<t0.size[0] else Image.BICUBIC)).astype('f4')/255
rf,irf=np.fft.rfft2,np.fft.irfft2
def ncc(c,s,rot=0):   # correlation map of the face at size s; sign tells light-on-dark or dark-on-light
    h,w=c.shape; S=(h,w); a=tmpl(s,rot); a=a-a.mean(); a/=np.sqrt((a*a).sum()); c=c-c.mean(); G=rf(c); G2=rf(c*c); o=np.conj(rf(np.ones((s,s),'f4'),S)); k=np.conj(rf(a,S)); cut=lambda x:x[:h-s+1,:w-s+1]
    n=cut(irf(G*k,S)); m1=cut(irf(G*o,S)); m2=cut(irf(G2*o,S)); return np.abs(n)/np.sqrt(np.maximum(m2-m1*m1/(s*s),s*s*20))
def chans(a): L=[a[...,:3].mean(-1),a[...,0]-a[...,2],a[...,1]-a[...,0]]; return [c for c in L+([a[...,3]] if a[...,3].min()<235 else []) if c.std()>1.5]
def find(im,sizes,rots,thr,dead):   # best place in a small copy, then exact place and size in the full picture
    m=max(im.size); r=min(1,512/m); sm=im.resize((max(1,round(im.size[0]*r)),max(1,round(im.size[1]*r))),Image.BOX); a=np.asarray(sm).astype('f4'); best=(0,)
    for ci,c in enumerate(chans(a)):
        for s in sizes:
            if s>min(c.shape)-1: break
            for rot in rots:
                q=ncc(c,s,rot)
                for x,y,z in dead:
                    g=z*r*.5; q[max(0,int(y*r-g)):int(y*r+g)+1,max(0,int(x*r-g)):int(x*r+g)+1]=0
                i=int(q.argmax()); 
                if q.flat[i]>best[0]: y,x=divmod(i,q.shape[1]); best=(float(q.flat[i]),x/r,y/r,s/r,rot,ci)
    if best[0]<thr: return None
    v,x,y,s,rot,ci=best; p=int(s*.12)+4; X,Y=max(0,int(x-p)),max(0,int(y-p)); cr=im.crop((X,Y,min(im.size[0],int(x+s+p)),min(im.size[1],int(y+s+p)))); C=chans(np.asarray(cr).astype('f4')); b2=(0,)
    for c in C:
        for z in sorted({int(round(s*k)) for k in np.linspace(.92,1.08,17)}):
            if z<8 or z>min(c.shape): continue
            q=ncc(c,z,rot); i=int(q.argmax())
            if q.flat[i]>b2[0]: yy,xx=divmod(i,q.shape[1]); b2=(float(q.flat[i]),X+xx,Y+yy,z,rot)
    return b2 if b2[0]>=thr*.95 else None
def dil(m,k):
    for _ in range(k): n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; m=n
    return m
def heal(a,hole,bad=None):   # fills the hole from its edges, coarse to fine. bad = stays as it is, but its colour may not spread (other ink next to the hole)
    A0=a; un=hole if bad is None else hole|bad
    if un.all(): un=hole
    def go(a,un):
        if un.any() and (~un).any(): a=np.where(un[...,None],a[~un].mean(0),a)
        if min(a.shape[:2])>4 and un.any():
            k=(~un).astype('f4'); h,w=un.shape; H,W=(h+1)//2,(w+1)//2; pad=np.pad(a*k[...,None],((0,H*2-h),(0,W*2-w),(0,0))); pk=np.pad(k,((0,H*2-h),(0,W*2-w))); s=pad.reshape(H,2,W,2,-1).sum((1,3)); n=pk.reshape(H,2,W,2).sum((1,3)); lo=go(s/np.maximum(n,1)[...,None],n==0); a=np.where(un[...,None],np.repeat(np.repeat(lo,2,0),2,1)[:h,:w],a)
        for _ in range(14): q=np.pad(a,((1,1),(1,1),(0,0)),'edge'); a=np.where(un[...,None],(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/4,a)
        return a
    return np.where(hole[...,None],go(a,un),A0)
def gauss(m,r):
    if r<.3: return m
    k=int(r*3)+1; g=np.exp(-.5*(np.arange(-k,k+1)/r)**2); g/=g.sum(); q=np.pad(m,k,'edge'); q=np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),1,q); return np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),0,q)
# pictures with their own way of drawing (the player went through all of them): thick paint, glow, raised metal
STYLE={'ArtistTorso_tex':dict(st=.1,rough=.022),'MobsterWrist_Fashion_Gold_tex':dict(st=.1,soft=.02),'DiscGolfDisc_Laser_Emit':dict(glow=1),'Token_Tex':dict(raised=1),'Token_Spec':dict(raised=1),'Merch_Token_Watch_Icon':dict(raised=1),'RecRoyale_Frontier_Tier_Poster_Sprite':dict(raised=1),'GiftBox_Token_Watch_Visual_Tex':dict(raised=1),'GiftBox_Token_Watch_Visual_Spec':dict(raised=1),'NUX_Dummy_tex':dict(st=.075),'RecCenter_CafeAssets_tex':dict(all=.05,tall=(-.03,-.19,1.06,1.2)),'RecCenter_CafeAssets_spec':dict(all=.05,tall=(-.03,-.19,1.06,1.2)),'Shield_RockSkin_Tex':dict(all=.07),'Paintball_Launcher_Skin_Plaid_tex':dict(all=.05)}
for q in('','_Wood','_Wood_Spec','_PirateSkin','_PirateSkin_Spec','_Spec','_Wood_spec'): STYLE['PaintballShield_Texture'+q]=dict(all=.075)   # two-coloured lines: take everything away
def colours(a,x,y,s,rot):
    t=tmpl(s,rot); p=a[y:y+s,x:x+s]; i=t>.92; b=~dil(t>.08,max(1,round(s*.012))); i=i if i.sum()>20 else t>.6; b=b if b.sum()>20 else t<.05; return np.median(p[i],0),np.median(p[b],0)
def swap(a,x,y,s,rot,normal,sty={}):
    h,w=a.shape[:2]; pad=max(4,round(s*(.3 if sty.get('glow') else .13))); X0,Y0,X1,Y1=max(0,x-pad),max(0,y-pad),min(w,x+s+pad),min(h,y+s+pad); p=a[Y0:Y1,X0:X1].copy(); S=(slice(y-Y0,y-Y0+s),slice(x-X0,x-X0+s)); t=np.zeros(p.shape[:2],'f4'); t[S]=tmpl(s,rot); ink,bg=colours(a,x,y,s,rot); raised=sty.get('raised')
    e=np.clip(((p-bg)*(ink-bg)).sum(-1)/max(1,((ink-bg)**2).sum()),0,1); near=dil(t>.04,max(2,round(s*sty.get('all',.075 if normal or raised else .06)))); core=dil(t>.04,1)
    raised_=raised; raised=raised or 'all' in sty; hole=near if normal or raised else core|(near&dil(e>.1,1)); off=np.sqrt(((p-(bg+(ink-bg)*e[...,None]))**2).sum(-1))>max(30,.75*np.sqrt(((ink-bg)**2).sum())); hole=hole if normal or raised else hole&~off; bad=((e>.3)|off)&~hole if not normal and not raised else None; f=heal(p,hole,bad); raised=raised_; st=sty.get('st',.062 if s>40 else .07); q=np.rot90(one(s,st),rot//90)
    if sty.get('rough'):   # hand-painted edges
        r=np.random.RandomState(5); u=lambda:gauss(r.randn(s,s),s*.05)*s*sty['rough']*s*.18; dx,dy=u(),u(); k=sty['rough']*s*1.2; dx*=k/max(.01,abs(dx).max()); dy*=k/max(.01,abs(dy).max()); yy,xx=np.mgrid[:s,:s]; q=q[np.clip((yy+dy).round().astype(int),0,s-1),np.clip((xx+dx).round().astype(int),0,s-1)]; q=gauss(q,.6)
    if sty.get('soft'): q=np.clip(gauss(q,s*sty['soft'])*1.25,0,1)
    m=np.zeros_like(t); m[S]=q
    if normal:
        amp=np.percentile(np.abs(p[...,:2]-np.median(p[...,:2],(0,1))),96); b=np.pad(gauss(m,max(.5,s*.008)),1,'edge'); gx=(b[1:-1,2:]-b[1:-1,:-2])/2; gy=(b[2:,1:-1]-b[:-2,1:-1])/2; f[...,0]-=gx*2.4*amp; f[...,1]+=gy*2.4*amp
    elif sty.get('glow'):
        lo=np.percentile(p.reshape(-1,p.shape[-1]),3,axis=0); f[:]=lo; g=np.maximum(m,np.clip(gauss(m,s*.035)*.75+gauss(m,s*.08)*.35,0,.8)); yy,xx=np.mgrid[:m.shape[0],:m.shape[1]]; edge=np.minimum.reduce([xx,yy,m.shape[1]-1-xx,m.shape[0]-1-yy])/max(1,pad*.4); w_=np.clip(edge,0,1)[...,None]; f=(lo*(1-g[...,None])+ink*g[...,None])*w_+p*(1-w_)
    elif raised:   # light comes from the top left: a dark edge below, a light edge above
        d=max(1,round(s*.018)); sh=gauss(np.roll(m,(d,d),(0,1)),d*.6)*(1-m); li=gauss(np.roll(m,(-d,-d),(0,1)),d*.6)*(1-m); c=np.abs(ink-bg)[:3].mean(); k=max(18,c*.9); f[...,:3]+=(li*k*.45-sh*k*1.3)[...,None]; f=f*(1-m[...,None])+ink*m[...,None]
    else: f=f*(1-m[...,None])+ink*m[...,None]
    a[Y0:Y1,X0:X1]=f
def keep(n):
    o=O+n; os.makedirs(os.path.dirname(o),exist_ok=True)
    if not os.path.exists(o): shutil.copy(A+n,o)
    return o
WORD={'default blank event poster','DormRoom_Map_tex','Campus_Map_V2','Dry_Eraser_texture','FIST BUMP poster','Marker_Decal','Marker_Mask','LaundryHamper_tex','LaundryHamper_Spec','Poster','Lazer_Fanmagazine','weekly challange poster','Sandbox_RCCar_tex','Sandbox_RCCar_Spec','Sandbox_RCCar_norm','Shake hands poster','StopGesture poster','Sandbox_Paintbrush_Mask','RecRoom_Birthday01_Decal','LoadingScreen_Anim_Tex','RecRoomLogo','Poster_Teleport','SlideshowLocal2','CoopQuests_poster'}  # words around it: tools/browword.py
if __name__=='__main__' and sys.argv[1]!='redo':
    J=json.load(open(R+'link/logos/list.json')); part,parts=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:] ; out=open(R+f'link/brand/log{part}.txt','w')
    have={json.loads(l)[0] for l in open(R+'link/brand/done.txt')} if os.path.exists(R+'link/brand/done.txt') and not only else set()
    for k,(n,b) in enumerate(sorted((n,b) for n,b in J.items() if n not in have)):
        base=os.path.splitext(os.path.basename(n))[0]
        if (only and base not in only) or (not only and k%parts!=part) or base in WORD or base.startswith('Rec_Royale_Backpack') and 0: continue
        im=Image.open(keep(n)); mode=im.mode; im=im.convert('RGBA'); a=np.asarray(im).astype('f4').copy(); r=min(1,512/max(im.size)); s0=b[2]*r; big='FACE_LOGO' in n or 'Crown_Rec' in n
        sizes=sorted({int(round(s0*g)) for g in np.linspace(.8,1.25,10)}) if not big else list(range(200,480,14)); rots=(0,90,180,270) if 'MakerPen' in n else (0,); done=[]; dead=[]; thr=.5
        for _ in range(14):
            q=find(Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA'),sizes,rots,thr if not done else max(.56,done[0][0]*.82),dead)
            if not q: break
            v,x,y,s,rot=q; dead.append((x,y,s)); swap(a,x,y,s,rot,'norm' in n.lower()); done.append((round(v,2),x,y,s,rot)); 
            if big: break
        if done: o=N+n; os.makedirs(os.path.dirname(o),exist_ok=True); Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(mode if mode in('RGB','RGBA') else 'RGBA').save(o)
        out.write(json.dumps([n,done])+'\n'); out.flush()
    out.write('"done"\n')

# after looking at every result: how many of the finds in a picture are real faces
MAX={'MenuIcon_Sprites_2(HR)':1,'MobsterWrist_Fashion_Gold_tex':1,'Shirt_FuschiaMarine_tex':1,'Shirt_VampireHunter_Spec':1,'UnlockAllItems':0,'RecCenter_CafeAssets_spec':1,'RecCenter_CafeAssets_tex':1}
def real(base,d):
    if base.startswith('GiftBox_Texture'): return d[:2]
    if base.startswith('Grenade_PirateSkin'): return d[:1]
    if base.startswith('PaintBallPistol_Texture') : return [q for q in d if q[0]>.65]
    return d[:MAX.get(base,99)]
def redo(part,parts,only=()):
    D={}
    for l in open(R+'link/brand/done.txt'):
        if l[0]=='[': n,d=json.loads(l); D[n]=d
    if 'Texture2D/GiftBox_Token_Watch_Visual_Spec.png' in D: D['Texture2D/GiftBox_Token_Watch_Visual_Tex.png']=D['Texture2D/GiftBox_Token_Watch_Visual_Spec.png']; keep('Texture2D/GiftBox_Token_Watch_Visual_Tex.png')   # same places
    for k,(n,d) in enumerate(sorted(D.items())):
        if k%parts!=part: continue
        base=os.path.splitext(os.path.basename(n))[0]
        if only and base not in only: continue
        d=real(base,d) if base not in WORD else []; o=N+n
        if not d:
            if os.path.exists(o): os.remove(o)
            continue
        im=Image.open(O+n); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype('f4').copy()
        for v,x,y,s,rot in d:
          T_=STYLE.get(base,{}).get('tall')
          if T_:   # the face is stretched in the picture: straighten, draw, stretch back
            x0,y0,w_,h_=int(x+T_[0]*s),int(y+T_[1]*s),int(T_[2]*s),int(T_[3]*s); m=s//5; bx=(max(0,x0-m),max(0,y0-m),min(a.shape[1],x0+w_+m),min(a.shape[0],y0+h_+m)); f_=h_/w_; c=Image.fromarray(a[bx[1]:bx[3],bx[0]:bx[2]].clip(0,255).round().astype('u1'),'RGBA'); W_=c.size[0]; H_=round(c.size[1]/f_); b=np.asarray(c.resize((W_,H_),Image.BICUBIC)).astype('f4').copy(); swap(b,x0-bx[0],round((y0-bx[1])/f_),min(w_,W_-x0+bx[0]),rot,'norm' in n.lower(),STYLE[base]); a[bx[1]:bx[3],bx[0]:bx[2]]=np.asarray(Image.fromarray(b.clip(0,255).round().astype('u1'),'RGBA').resize(c.size,Image.BICUBIC)); continue
          swap(a,x,y,s,rot,'norm' in n.lower() or base.endswith('Rock_Skin_norm'),STYLE.get(base,{}))
        os.makedirs(os.path.dirname(o),exist_ok=True); Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(mode if mode in('RGB','RGBA') else 'RGBA').save(o)
if __name__=='__main__' and sys.argv[1]=='redo': redo(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:])
