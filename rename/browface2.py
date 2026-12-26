# second round of faces: the ones the first search missed (eye patches, gold outlines, see-through layers, more than a few per picture) and all bump pictures.
# The hole is filled with the picture's own material from the best matching place next to it. jobs: link/brand/jobs.json {picture: [[x,y,size,turn,kind],...]}
import sys,json,os,math; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *; from PIL import ImageDraw
import face as FC
pt=Image.open(R+'link/brand/pt.png').crop((600,0,900,300))
def tk(kind,s,rot): return np.asarray(pt.rotate(rot).resize((s,s),Image.BOX if s<300 else Image.BICUBIC)).astype('f4')/255 if kind=='patch' else tmpl(s,rot)
def patchmask(n):   # the eye patch on the right eye, with room for the pointer
    k=max(4,math.ceil(900/n)); N_=n*k; q=Image.new('L',(N_,N_)); d=ImageDraw.Draw(q); yb=FC.CY-.25*FC.RD*2; d.rounded_rectangle([(FC.CX+.02)*N_,(yb-.06)*N_,(FC.CX+.27)*N_,(FC.CY+.07)*N_],.06*N_,fill=255); d.rectangle([0,0,N_,yb*N_],fill=0); g=np.asarray(q.resize((n,n),Image.BOX)).astype('f4')/255
    f,o,i=masks(n,edge=.052); return g*(1-o)
def hole_of(kind,s,rot,W,H,x,y,grow): t=np.zeros((H,W),'f4'); y0,x0=max(0,y),max(0,x); y1,x1=min(H,y+s),min(W,x+s); t[y0:y1,x0:x1]=tk(kind,s,rot)[y0-y:y1-y,x0-x:x1-x]; return dil(t>.04,max(2,round(s*grow)))
def borrow(a,hole,allh,box,s,B,I,row=False,col=False):   # material from the best matching place, its colours bent to fit the edge
    H,W=hole.shape; X0,Y0,X1,Y1=box; p=a[Y0:Y1,X0:X1]; h=hole[Y0:Y1,X0:X1]; bad=allh[Y0:Y1,X0:X1]; gap=np.abs(I-B).max() if I is not None else 0; w=(~bad&((np.abs(p-B).max(-1)<.55*gap)|(gap<30))).astype('f4'); far=round(3.2*s); ax0,ay0,ax1,ay1=max(0,X0-far),max(0,Y0-far),min(W,X1+far),min(H,Y1+far); b=a[ay0:ay1,ax0:ax1]; bh=allh[ay0:ay1,ax0:ax1].astype('f4')
    S=(b.shape[0]+p.shape[0],b.shape[1]+p.shape[1]); F=lambda z:np.fft.rfft2(z,S); cut=lambda z:np.fft.irfft2(z,S)[:b.shape[0]-p.shape[0]+1,:b.shape[1]-p.shape[1]+1]; Fw=np.conj(F(w)); hh=h.astype('f4'); Fh=np.conj(F(hh)); E=0
    for c in range(p.shape[-1]): m=float(p[...,c][~bad].mean()) if (~bad).any() else 0; q=b[...,c]-m; r=(p[...,c]-m)*w; E=E+cut(F(q*q)*Fw)-2*cut(F(q)*np.conj(F(r)))+(r*r).sum(); v=float(B[c])-m; E=E+(.1 if gap>60 else .7)*(cut(F(q*q)*Fh)-2*v*cut(F(q)*Fh)+v*v*hh.sum())   # and no bones or edges inside the hole
    LB,LP=b[...,:3].mean(-1),p[...,:3].mean(-1); LB=LB-LP.mean(); LP=LP-LP.mean(); sw=max(1,w.sum()); V=cut(F(LB*LB)*Fw)/sw-(cut(F(LB)*Fw)/sw)**2; vt=float((LP*LP*w).sum()/sw-((LP*w).sum()/sw)**2)   # as grainy as the material around the logo
    if row: dy=np.arange(E.shape[0])+ay0-Y0; E=np.where((np.abs(dy)<=.1*s)[:,None],E,E+1e14)   # sideways grain: only from left and right
    elif col: dx=np.arange(E.shape[1])+ax0-X0; E=np.where((np.abs(dx)<=2)[None],E,E+1e14)
    elif vt>6:
        okv=(V>.6*vt)&(V<2.2*vt)
        if okv.sum()>50: E=np.where(okv,E,E+1e13)
    ring=~bad; d=np.abs(p-B).max(-1); lim=1e9 if col else .75*gap if row and gap>60 else min(.45*gap,max(14,2.2*np.percentile(d[ring],72))) if gap>60 and ring.any() else max(14,2.1*np.percentile(d[ring],72)) if ring.any() else 40; todo=h.copy(); f=p.copy(); E=E.copy(); n=0; r=max(3,s//25)   # dots from the best places first, never from another line, bone or edge
    H2,W2=E.shape; first=None
    for _ in range(60):
        if not todo.any(): break
        i=int(E.argmin()); y,x=divmod(i,W2); E[max(0,y-r):y+r+1,max(0,x-r):x+r+1]=1e18; q=b[y:y+p.shape[0],x:x+p.shape[1]]; good=todo&(bh[y:y+p.shape[0],x:x+p.shape[1]]<.5)&(np.abs(q-B).max(-1)<lim); 
        if good.sum()<.03*h.sum() and todo.sum()>.1*h.sum(): continue
        f[good]=q[good]; todo&=~good; n+=1; first=first or (x+ax0-X0,y+ay0-Y0)
    if todo.any(): f=heal(f,todo,(np.abs(f-B).max(-1)>lim)&~todo)
    return f,(n,int(todo.sum()*100/max(1,h.sum())))+(first or ())
def columns(p,h):   # stripes that run up and down: every column is filled from above and below
    f=p.copy(); Y=np.arange(p.shape[0])
    for x in range(p.shape[1]):
        k=~h[:,x]
        if h[:,x].any() and k.any():
            for c in range(p.shape[2]): f[h[:,x],x,c]=np.interp(Y[h[:,x]],Y[k],p[k,x,c])
    return f
def draw(n,a,jobs,ink=None,line=None,grow=None,row=False):
    H,W=a.shape[:2]; nm='_norm' in n.lower(); grow=grow or (.075 if nm else .045); allh=np.zeros((H,W),bool); hs=[]; o=a.copy()
    opt=[(j+({},))[5] for j in jobs]; jobs=[j[:5] for j in jobs]
    for (x,y,s,rot,kind),op in zip(jobs,opt):
        h=hole_of(kind,s,rot,W,H,x,y,max(grow,.09) if s<75 and not nm else op.get('grow',grow))
        if 1:
            t=np.zeros((H,W),'f4'); y0,x0,y1,x1=max(0,y),max(0,x),min(H,y+s),min(W,x+s); t[y0:y1,x0:x1]=tk(kind,s,rot)[y0-y:y1-y,x0-x:x1-x]; vis=~dil(np.abs(o[...,:3]-np.array(op['over'][:3])).max(-1)<op['over'][3],2) if op.get('over') else True; i=(t>.6)&vis; z=np.zeros((H,W),bool); z[y0:y1,x0:x1]=True; b=z&vis&~dil(t>.08,max(1,round(s*.02))); b=b if b.sum()>20 else z&vis&~i; I0,B0=np.median(o[i],0),np.median(o[b],0); k=np.abs(I0-B0).max(); h=h&(dil(t>.3,1)|(np.abs(o-B0).max(-1)>max(8 if s<75 else 12,(.12 if s<75 else .3)*k))) if not nm else h&(dil(np.abs(o-B0)[...,:2].max(-1)>14,1)); h=dil(h,max(1,round(s*.008)))
        if op.get('fill'): h=np.zeros((H,W),bool); g=round(s*.03); h[max(0,y-g):y+s+g,max(0,x-g):x+s+g]=True
        if op.get('cut'): h[:max(0,y+op['cut'][0])]=False; h[y+op['cut'][1]:]=False
        if op.get('over'): h&=~dil(np.abs(o[...,:3]-np.array(op['over'][:3])).max(-1)<op['over'][3],1)
        hs.append(h); allh|=h
    for (x,y,s,rot,kind),h,op in zip(jobs,hs,opt):
        ink_,line_=op.get('ink',ink),op.get('line',line); pad=round(s*.22); box=(max(0,x-pad),max(0,y-pad),min(W,x+s+pad),min(H,y+s+pad)); X0,Y0,X1,Y1=box
        t=tk(kind,s,rot); yy,xx=np.mgrid[y:y+s,x:x+s]; ok=(yy>=0)&(yy<H)&(xx>=0)&(xx<W); px=o[yy.clip(0,H-1),xx.clip(0,W-1)]; ins=ok; ok=ok&~dil(np.abs(px[...,:3]-np.array(op['over'][:3])).max(-1)<op['over'][3],2) if op.get('over') else ok; I=np.median(px[(~dil(t<.6,max(1,round(s*.014))) if (~dil(t<.6,max(1,round(s*.014)))&ok).sum()>25 else t>.6)&ok],0) if ink_ is None else np.array(ink_,'f4'); I=(lambda v:np.median(v[v[:,:3].sum(1)<=np.percentile(v[:,:3].sum(1),25)],0))(px[(t>.5)&ok]) if op.get('dark') else I; B=np.median(px[~dil(t>.08,max(1,round(s*.02)))&ok],0)
        f,info=(columns(o[Y0:Y1,X0:X1],h[Y0:Y1,X0:X1]),None) if op.get('col') else (heal(o[Y0:Y1,X0:X1],h[Y0:Y1,X0:X1]),None) if op.get('fill') or op.get('free') else borrow(o,h,allh,box,s,B,None if nm else I,row,op.get('col')); st=.062 if s>40 else .07; q=one(s,st)
        if kind=='patch': q=np.maximum(q,patchmask(s))
        q=np.rot90(q,rot//90); m=np.zeros((H,W),'f4'); m[yy[ins],xx[ins]]=q[ins]; m=m[Y0:Y1,X0:X1]; p=o[Y0:Y1,X0:X1]
        if nm:
            g=dil(t>.5,2)&~(t<-1); amp=np.percentile(np.abs(px[...,:2][g&ok]-B[:2]),90); b=np.pad(gauss(m,max(.6,s*.009)),1,'edge'); gx=(b[1:-1,2:]-b[1:-1,:-2])/2; gy=(b[2:,1:-1]-b[:-2,1:-1])/2; k=1/max(.05,np.percentile(np.abs(np.stack([gx,gy]))[:,m>.3],92)) if (m>.3).any() else 1
            # which way is up: compare with the old picture's own slopes
            bo=np.pad(gauss(t,max(.6,s*.009)),1,'edge'); ox=(bo[1:-1,2:]-bo[1:-1,:-2])/2; oy=(bo[2:,1:-1]-bo[:-2,1:-1])/2; sx=np.sign((ox*(px[...,0]-B[0])).sum()) or 1; sy=np.sign((oy*(px[...,1]-B[1])).sum()) or 1; f=f.copy(); f[...,0]+=gx*k*sx*amp*.8; f[...,1]+=gy*k*sy*amp*.8
        else:
            if op.get('fill'): f=np.where(h[Y0:Y1,X0:X1][...,None],o[min(H-1,round(y+.6*s)),max(0,round(x-.12*s))],f)
            if op.get('fill'):   # the round face gets the old face's own fill
                D_=np.zeros((H,W),'f4'); yy2,xx2=np.mgrid[:s,:s]; rr=np.clip((FC.RD-.01)*s-np.hypot(xx2-FC.CX*s,yy2-FC.CY*s),0,1); _,o2,i2=masks(s); rr=np.rot90(np.maximum(rr,np.maximum(o2,i2)),rot//90); D_[yy[ok],xx[ok]]=rr[ok]; D_=D_[Y0:Y1,X0:X1][...,None]; f=f*(1-D_)+B*D_
            e=np.linalg.norm(I-B); T5=t>.5; k=max(1,round(s*.012)); band=dil(T5,k+1)&dil(~T5,k)&ok; u=(I-B)/max(1,e) if e>12 else np.zeros(4); r=px-B; r=r-(r@u)[...,None]*u; far=np.linalg.norm(r[...,:3],axis=-1); odd=band&(far>55)   # a thin line of another colour around the old one
            if line_ is not None or odd.sum()>.22*band.sum():
                c=np.array(line_,'f4') if line_ is not None else np.median(px[odd],0); g=np.clip(gauss(dil(m>.4,k).astype('f4'),.5),0,1)[...,None]; f=f*(1-g)+c*g
            f=f*(1-m[...,None])+I*m[...,None]
        z=h[Y0:Y1,X0:X1]|(dil(m>.02,2)); z=z|(D_[...,0]>0) if op.get('fill') and not nm else z
        if op.get('over'): z&=~dil(np.abs(p[...,:3]-np.array(op['over'][:3])).max(-1)<op['over'][3],1)
        if op.get('cut'): z=z.copy(); z[:max(0,y+op['cut'][0]-Y0)]=False; z[max(0,y+op['cut'][1]-Y0):]=False   # only these rows; the rest is something in front
        a[Y0:Y1,X0:X1]=np.where(z[...,None],f,a[Y0:Y1,X0:X1]); print(os.path.basename(n),x,y,s,rot,kind,info and [round(v,1) for v in info])
    return a
if __name__=='__main__':
    J=json.load(open(R+'link/brand/jobs.json')); part,parts=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3:]
    for k,(n,q) in enumerate(sorted(J.items())):
        if k%parts!=part or (only and not any(o in n for o in only)): continue
        keep(n); src=O+n if q.get('fresh') or not os.path.exists(R+'link/brand/first/'+n) else R+'link/brand/first/'+n   # always from the clean copy, never from an earlier try
        im=Image.open(src); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype('f4').copy(); a=draw(n,a,[tuple(z) for z in q['faces']],q.get('ink'),q.get('line'),q.get('grow'),q.get('row',False))
        os.makedirs(os.path.dirname(N+n),exist_ok=True); Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(mode if mode in('RGB','RGBA') else 'RGBA').save(N+n+'.tmp','PNG'); os.replace(N+n+'.tmp',N+n)
