# "REC[face]ROOM" -> "BROW[round face]REC" in the same letters, colours and place. Also the spinning loading face, two sashes and the hockey shirt.
import sys,json,os,re,math; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/port2018/link/brand','C:/RebornRec/web/tools/lib']; import numpy as np; from PIL import Image,ImageDraw,ImageFont
from browface import *; src=open(R+'link/logo/kit.py').read(); K={}; exec(src[:src.index('def face(')],K); LET=K['L']
def flat(d):   # svg path -> polygons
    T=re.findall(r'[MLQCAz]|-?\d*\.?\d+',d); P=[]; c=[]; p=(0,0); i=0; cmd=''
    while i<len(T):
        if T[i].isalpha(): cmd=T[i]; i+=1
        if cmd=='z': P.append(c); c=[]; continue
        k={'M':2,'L':2,'Q':4,'C':6,'A':7}[cmd]; v=[float(x) for x in T[i:i+k]]; i+=k; e=(v[-2],v[-1])
        if cmd in 'ML': c.append(e)
        elif cmd in 'QC':
            q=[p]+[(v[j],v[j+1]) for j in range(0,len(v),2)]
            for t in np.linspace(0,1,24)[1:]:
                z=q
                while len(z)>1: z=[((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1]) for a,b in zip(z,z[1:])]
                c.append(z[0])
        else:
            rx,ry,_,lg,sw=v[:5]; x1,y1=(p[0]-e[0])/2,(p[1]-e[1])/2; l=(x1/rx)**2+(y1/ry)**2
            if l>1: rx*=l**.5; ry*=l**.5
            f=max(0,(rx*ry)**2/((rx*y1)**2+(ry*x1)**2)-1)**.5*(-1 if lg==sw else 1); cx,cy=f*rx*y1/ry,-f*ry*x1/rx; a0=math.atan2((y1-cy)/ry,(x1-cx)/rx); a1=math.atan2((-y1-cy)/ry,(-x1-cx)/rx); da=a1-a0
            if sw and da<0: da+=2*math.pi
            if not sw and da>0: da-=2*math.pi
            ox,oy=cx+(p[0]+e[0])/2,cy+(p[1]+e[1])/2; c+=[(ox+rx*math.cos(a0+da*t),oy+ry*math.sin(a0+da*t)) for t in np.linspace(0,1,60)[1:]]
        p=e
    return P
def letters(L,W,H,k=1):
    m=np.zeros((H,W),'f4')
    for c,x,y in L:
        for part,sg in((LET[c][0],1),(LET[c][1],-1)):
            for q in flat(part):
                i=Image.new('L',(W,H)); ImageDraw.Draw(i).polygon([((x+a)*k,(y+b)*k) for a,b in q],fill=255); m=np.clip(m+sg*np.asarray(i).astype('f4')/255,0,1)
    return m
def line():   # one line: BROW (face) REC
    H=400; W=1862; y=84; m=letters([('B',4,y),('R',200,y),('O',379,y),('W',628,y),('R',1254,y),('E',1445,y),('C',1614,y)],W,H); f=one(362,.066); g=m[8:370,892:1254]; yy,xx=np.mgrid[:362,:362]; hole=((xx-172)**2+(yy-172)**2)**.5<172; g[hole]=0; m[8:370,892:1254]=np.maximum(g,f); return m
def stack():  # the logo with the new face
    b=Image.open(R+'link/logo/big.png').convert('RGBA'); a=np.asarray(b).astype('f4'); k=b.size[0]/970; ink=np.clip((a[...,2]-0xca)/(0x37-0xca),0,1)*(a[...,3]>128); cx,cy,r=774*k,206*k,171*k; yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; ink[((xx-cx)**2+(yy-cy)**2)**.5<r*1.03]=0; n=int(2*r/.95); f=one(n,.066); X,Y=int(cx-.475*n),int(cy-.475*n); ink[Y:Y+n,X:X+n]=np.maximum(ink[Y:Y+n,X:X+n],f[:ink.shape[0]-Y,:ink.shape[1]-X]); q=np.argwhere(ink>.5); (y0,x0),(y1,x1)=q.min(0),q.max(0)+1; return ink[y0:y1,x0:x1],(a[...,3]/255)[y0:y1,x0:x1]
def crop(m): q=np.argwhere(m>.5); (a,b),(c,d)=q.min(0),q.max(0)+1; return m[a:c,b:d]
LINE=crop(line()); STACK=stack()[0]
def ext(p,ink,bg): v=ink-bg; return np.clip(((p-bg)*v).sum(-1)/max(1,(v*v).sum()),0,1)
def word(a,x,y,s,kind,normal=False,ref=None,fix=None):
    h,w=a.shape[:2]; L=(2.3,4.7,.12,1.3) if kind=='line' else (2.5,1.25,.12,2.25); X0,X1,Y0,Y1=max(0,int(x-L[0]*s)),min(w,int(x+L[1]*s)),max(0,int(y-L[2]*s)),min(h,int(y+L[3]*s)); A=a if ref is None else ref; ink,bg=colours(A,x,y,s,0); p=A[Y0:Y1,X0:X1]; t=ext(p,ink,bg); on=t>.5
    r=on.sum(1)>on.shape[1]*.03; ys=np.flatnonzero(r); fy=y-Y0
    # rows and columns that belong to the logo: grow from the face until an empty gap
    def grow(v,i,j,gap):
        while True:
            q=[k for k in range(max(0,i-gap),i) if v[k]]; z=[k for k in range(j+1,min(len(v),j+gap+1)) if v[k]]
            if not q and not z: return i,j
            i=min(q or [i]); j=max(z or [j])
    y0,y1=grow(on.any(1),fy,min(len(r)-1,fy+s-1),1 if kind=='line' else max(2,int(s*.09))); c=on[y0:y1+1].any(0); x0,x1=grow(c,x-X0,min(len(c)-1,x-X0+s-1),max(2,int(s*.14)))
    box=fix or (X0+x0,Y0+y0,X0+x1+1,Y0+y1+1); M=LINE if kind=='line' else STACK; bw,bh=box[2]-box[0],box[3]-box[1]; k=min(bw/M.shape[1],bh/M.shape[0]); nw,nh=round(M.shape[1]*k),round(M.shape[0]*k); m=np.asarray(Image.fromarray((M*255).astype('u1')).resize((nw,nh),Image.LANCZOS)).astype('f4')/255
    P=max(2,round(s*.06)); a0,b0,a1,b1=max(0,box[0]-P),max(0,box[1]-P),min(w,box[2]+P),min(h,box[3]+P); q=a[b0:b1,a0:a1].copy(); hole=dil(ext(A[b0:b1,a0:a1],ink,bg)>.12,max(1,round(s*.035))); f=heal(q,hole); mm=np.zeros(hole.shape,'f4'); ox,oy=box[0]-a0+(bw-nw)//2,box[1]-b0+(bh-nh)//2; mm[oy:oy+nh,ox:ox+nw]=m
    if normal:
        amp=np.percentile(np.abs(q[...,:2]-np.median(q[...,:2],(0,1))),96); b=np.pad(mm,1,'edge'); f[...,0]-=(b[1:-1,2:]-b[1:-1,:-2])*amp; f[...,1]+=(b[2:,1:-1]-b[:-2,1:-1])*amp
    else: i2=colours(a,x,y,s,0)[0]; f=f*(1-mm[...,None])+i2*mm[...,None]
    a[b0:b1,a0:a1]=f; return box
def get(n): im=Image.open(keep(n)); return im.mode,np.asarray(im.convert('RGBA')).astype('f4').copy()
def put(n,mode,a): o=N+n; os.makedirs(os.path.dirname(o),exist_ok=True); Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(mode if mode in('RGB','RGBA') else 'RGBA').save(o)
def main():
    J=json.load(open(R+'link/logos/list.json')); T='Texture2D/'; path=lambda b:next((d+b+'.png' for d in(T,'Resources/','Sprite/') if os.path.exists(A+d+b+'.png')),None)
    for b,kind,like in(('default blank event poster','line',0),('FIST BUMP poster','line',0),('Shake hands poster','line',0),('Stop Gesture poster','line',0),('weekly challange poster','line',0),('Marker_Decal','line',0),('Marker_Mask','line',0),('LaundryHamper_tex','line',0),('LaundryHamper_Spec','line',0),('Sandbox_RCCar_tex','line',0),('Sandbox_RCCar_Spec','line',0),('Sandbox_RCCar_norm','line','Sandbox_RCCar_tex'),('Sandbox_Paintbrush_Mask','line',0),('Dry_Eraser_texture','line',0),('Poster','stack',0),('Lazer_Fanmagazine','stack',0),('RecRoom_Birthday01_Decal','stack',0),('Poster_Teleport','stack',0),('Campus_Map_V2','map',0),('DormRoom_Map_tex','map',0)):
        n=path(b)
        if not n: print('no',b); continue
        mode,a=get(n); g=J.get(n) or J.get(path(like) if like else n); r=min(1,512/max(a.shape[:2])); im=lambda q:Image.fromarray(q.clip(0,255).astype('u1'),'RGBA')
        rf_=get(path(like))[1] if like else None
        if kind=='map':
            for z in(0,1) if b!='RecNet' else (0,):
                q=find(im(a),[int(v) for v in range(8 if b=='RecNet' else 14,30)],(0,),.5,[]); print(b,q)
                if q and q[0]>.5: (word(a,*q[1:4],'line') if q[1]>600 or b=='RecNet' else swap(a,*q[1:4],0,False))
            put(n,mode,a); continue
        q=find(im(rf_ if like else a),sorted({int(round(g[2]*r*v)) for v in np.linspace(.8,1.25,10)}),(0,),.45,[]); print(b,q,end=' ')
        if q: print(word(a,q[1],q[2],q[3],kind,'norm' in b,rf_,(232,640,726,985) if 'Birthday' in b else None)); 
        if b=='DormRoom_Map_tex':
            z=find(im(a),list(range(14,34)),(0,),.55,[(q[1],q[2],q[3])]); print('compass',z)
            if z: swap(a,*z[1:4],0,False)
        put(n,mode,a)
def warp(m,q,W,H):   # square picture m onto the four corners q (tl,tr,br,bl)
    n=m.shape[0]; src=[(0,0),(n,0),(n,n),(0,n)]; M=[]; B=[]
    for (x,y),(u,v) in zip(q,src): M+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    c=np.linalg.solve(np.array(M,float),np.array(B,float)); return np.asarray(Image.fromarray((m*255).astype('u1')).transform((W,H),Image.PERSPECTIVE,list(c),Image.BICUBIC)).astype('f4')/255
def spinner():
    n='Texture2D/LoadingScreen_Anim_Tex.png'; mode,a=get(n); h,w=a.shape[:2]; o=a.copy(); a[...]=0; a[...,3]=o[0,0,3]; face=one(600,.075); lum=o[...,:3].max(-1); on=lum>40; G=5; cw,ch=w/G,h/G; print('spinner',a.shape,mode); ink=np.median(o[lum>np.percentile(lum[on],70)],0)
    for r in range(G):
        for c in range(G):
            X0,Y0,X1,Y1=int(c*cw),int(r*ch),int((c+1)*cw),int((r+1)*ch); b=on[Y0:Y1,X0:X1]; 
            if not b.any(): continue
            xs=np.flatnonzero(b.sum(0)>2); x0,x1=xs[0],xs[-1]; e=max(2,(x1-x0)//12); H=lambda i,j:(lambda y:(y[0],y[-1]))(np.flatnonzero(b[:,i:j].any(1))); l0,l1=H(x0,x0+e); r0,r1=H(x1-e,x1+1); W,Hh=X1-X0,Y1-Y0; wd=x1-x0
            full=np.sqrt(max(0,1-min(1,wd/max(1,max(l1-l0,r1-r0)))**2)); t=round(full*max(l1-l0,r1-r0)*.10); near=l1-l0>r1-r0; dx=(t if near else -t)
            q=[(x0,l0),(x1+1,r0),(x1+1,r1+1),(x0,l1+1)]
            if wd<10: q=None; m=b*1.; d=m*0
            else:
                sh=1 if near else -1; f=[(x0+(0 if near else t),l0),(x1+1-(t if near else 0),r0),(x1+1-(t if near else 0),r1+1),(x0+(0 if near else t),l1+1)]; m=warp(face,f,W,Hh); d=np.zeros_like(m)
                for k in range(1,t+1): d=np.maximum(d,warp(face,[(px+k*sh,py) for px,py in f],W,Hh))
            v=np.maximum(m,d*.55); a[Y0:Y1,X0:X1,:3]=ink[:3]*v[...,None]; a[Y0:Y1,X0:X1,3]=np.maximum(a[Y0:Y1,X0:X1,3],v*255) if o[0,0,3]<200 else 255
    put(n,mode,a)
def text(n,box,txt,font,arc=0):   # printed words: same colours, same place
    mode,a=get(n); x0,y0,x1,y1=box; p=a[y0:y1,x0:x1]; f=p.reshape(-1,4); bg=np.median(np.concatenate([p[0],p[-1]]),0); far=np.abs(f-bg).sum(1); ink=np.median(f[far>far.max()*.8],0); t=ext(p,ink,bg); q=np.argwhere(t>.5); (b0,a0),(b1,a1)=q.min(0),q.max(0)+1; W,H=a1-a0,b1-b0
    F=ImageFont.truetype('C:/Windows/Fonts/'+font,400); bb=F.getbbox(txt); g=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1])); ImageDraw.Draw(g).text((-bb[0],-bb[1]),txt,font=F,fill=255)
    if arc: # bent like the original: a flat smile the other way round
        g=g.resize((W*4,int((H-arc)*4))); A=np.asarray(g); O=np.zeros((H*4,W*4),'u1')
        for i in range(W*4): d=int(arc*4*((i/(W*2)-1)**2)); O[d:d+A.shape[0],i]=A[:O.shape[0]-d,i]
        g=Image.fromarray(O)
    k=min(W/g.size[0],H/g.size[1]) if not arc else W/g.size[0]; nw,nh=round(g.size[0]*k),round(g.size[1]*k); m=np.zeros((y1-y0,x1-x0),'f4'); ox=a0 if 'Warning' in n else a0+(W-nw)//2; oy=b0+(H-nh)//2; m[oy:oy+nh,ox:ox+nw]=np.asarray(g.resize((nw,nh),Image.LANCZOS)).astype('f4')/255; print(n,'at',(x0+a0,y0+b0,W,H),'ink',ink,'bg',bg)
    a[y0:y1,x0:x1]=bg*(1-m[...,None])+ink*m[...,None]; put(n,mode,a)
def rest():
    T='Texture2D/'; text(T+'FemaleCheerleaderSash_Texture.png',(360,155,955,295),'BROW REC','ROCKEB.TTF'); text(T+'MaleCheerleader_sash_texture.png',(250,330,790,455),'BROW REC','ROCKEB.TTF')
    n=T+'HockeyJersey_Texture.png'; text(n,(150,592,440,682),'BROW REC','ROCKEB.TTF',arc=22); a=np.asarray(Image.open(N+n).convert('RGBA')).astype('f4').copy(); dead=[]
    for _ in(0,1):
        q=find(Image.fromarray(a.astype('u1'),'RGBA').crop((620,500,1024,700)),list(range(24,48,2)),(0,),.35,dead); print('leg',q)
        if q: dead.append(q[1:4]); swap(a,q[1]+620,q[2]+500,q[3],0,False)
    put(n,'RGBA',a)
    n=T+'RecNet.png'; mode,a=get(n); w=a.shape[1]; q=find(Image.fromarray(a[:int(w*.05),:w//2].astype('u1'),'RGBA'),list(range(6,30)),(0,),.4,[]); print('recnet',a.shape,q)
    if q: b=a[:int(w*.05),:w//2].copy(); word(b,*q[1:4],'line'); a[:int(w*.05),:w//2]=b; put(n,mode,a)
def darts():
    n='Texture2D/Poster_Darts.png'; mode,a=get(n); b=a[330:480,840:1010].copy(); q=find(Image.fromarray(b.astype('u1'),'RGBA'),list(range(28,60,2)),(0,),.35,[]); print('darts',a.shape,q)
    if q: print(word(b,*q[1:4],'stack',fix=(40,29,146,92))); a[330:480,840:1010]=b; put(n,mode,a)
def big():   #   # the intro's logo board: same as before, now with the pointer (link/logo/picture.py)
    b=Image.open(R+'link/logo/big.png').convert('RGBA'); a=np.asarray(b).astype('f4').copy(); k=b.size[0]/970; O_,C_=np.array([218,92,55]),np.array([233,217,202]); cx,cy,r=774*k,206*k,171*k; yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; a[((xx-cx)**2+(yy-cy)**2)**.5<r*1.03,:3]=C_
    n=int(2*r/.95); f,o,i=masks(n,.066); X,Y=int(cx-.475*n),int(cy-.475*n); m=np.clip(np.maximum(f,o-i),0,1)[...,None]; z=a[Y:Y+n,X:X+n]; m=m[:z.shape[0],:z.shape[1]]; keep_=(yy[Y:Y+n,X:X+n]<cy+r*1.0)[...,None]; z[...,:3]=np.where(keep_|(m>0),z[...,:3]*(1-m)+O_*m,z[...,:3]); Image.fromarray(a.round().astype('u1'),'RGBA').save(R+'link/logo/big_pointer.png')
    s=open(R+'link/logo/picture.py').read().replace("'big.png'","'big_pointer.png'").replace("'RecRoomLogo.png'","'RecRoomLogo_pointer.png'"); exec(compile(s,'picture','exec'),{'__name__':'x'}); keep('Texture2D/RecRoomLogo.png'); shutil.copy(R+'link/logo/RecRoomLogo_pointer.png',N+'Texture2D/RecRoomLogo.png')
if __name__=='__main__': main(); spinner(); rest(); darts(); big()
