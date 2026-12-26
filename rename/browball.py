import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
NM=('Basketball_Texture_Vitton','Basketball_Texture_Vitton_spec'); X=[np.asarray(Image.open(O+'Texture2D/'+n+'.png').convert('RGBA')).astype('f4') for n in NM]; a=X[0]; M=48
BG=[np.median(x.reshape(-1,4),0) for x in X]; core=a[...,0]<118; hid=dil(core,3); LN=[np.median(x[~dil(~core,4)],0) for x in X]
pad=lambda z,v:np.pad(z,((M,M),(M,M))+((0,0),)*(z.ndim-2),constant_values=v); ph=pad(hid,True); pa=np.stack([np.pad(a[...,c],M,constant_values=BG[0][c]) for c in range(4)],-1); ps=np.stack([np.pad(X[1][...,c],M,constant_values=BG[1][c]) for c in range(4)],-1)
EL={'faceA':(68,124,37,37),'RR':(201,120,42,38),'hands':(66,255,47,37),'faceB':(195,254,37,37),'b1':(131,64,22,22),'b2':(6,64,22,22),'b3':(131,190,22,22),'b4':(6,190,22,22)}
cutb=lambda z,cx,cy,rx,ry:z[cy-ry+M:cy+ry+M,cx-rx+M:cx+rx+M]
new=[np.zeros((1024+2*M,1024+2*M,4),'f4')+b for b in BG]; old=[n.copy() for n in new]
for k,(ex,ey,rx,ry) in EL.items():
    S=[(ex+256*i,ey+256*j) for i in range(-1,5) for j in range(-1,5)]; S=[(x,y) for x,y in S if -rx<x<1024+rx and -ry<y<1024+ry]
    inside=lambda x,y,m=0:rx+m<=x+M and x+rx+m<=1024+M and ry+m<=y+M and y+ry+m<=1024+M
    cl=[(x,y) for x,y in S if rx+7<=x<=1024-rx-7 and ry+7<=y<=1024-ry-7 and not cutb(ph,x,y,rx+7,ry+7).any()]; assert cl,k; x0,y0=cl[0]; sp=cutb(pa,x0,y0,rx+7,ry+7); sp2=cutb(ps,x0,y0,rx+7,ry+7); e=np.abs(sp-BG[0]).max(-1)>30; ys,xs=np.nonzero(e)
    cx,cy=x0-rx-7+(xs.min()+xs.max()+1)//2,y0-ry-7+(ys.min()+ys.max()+1)//2; A0,S0=cutb(pa,cx,cy,rx,ry).copy(),cutb(ps,cx,cy,rx,ry).copy(); inkc=[np.median(z[np.abs(A0-BG[0]).max(-1)>75],0) for z in(A0,S0)]; w0,h0=xs.max()-xs.min()+1,ys.max()-ys.min()+1; sh=[]
    for x,y in S:
        best=(1e9,)
        for dy in range(-11,12):
            for dx in range(-11,12):
                if not(M-rx>=0 and 0<=x+dx-rx+M and x+dx+rx+M<=1024+2*M and 0<=y+dy-ry+M and y+dy+ry+M<=1024+2*M): continue
                v=~cutb(ph,x+dx,y+dy,rx,ry); n=v.sum()
                if n<.14*v.size: continue
                er=float((np.abs(cutb(pa,x+dx,y+dy,rx,ry)-A0).sum(-1)*v).sum()/n)+.02*(abs(dx)+abs(dy)); best=min(best,(er,dx,dy))
        sh.append(best)
    good=[b[1:] for b in sh if b[0]<14]; md=tuple(int(round(np.median([g[i] for g in good]))) for i in(0,1)); print(k,'pieces',len(S),'found',len(good),'size',w0,h0,'usual shift',md,'worst',max((round(b[0]) for b in sh if b[0]<1e8),default=0))
    for (x,y),b in zip(S,sh):
        dx,dy=b[1:] if b[0]<14 else md; x+=dx; y+=dy
        if x-rx+M<0 or y-ry+M<0 or x+rx>1024+M or y+ry>1024+M: continue
        for i,z in enumerate((A0,S0)):
            sl=(slice(y-ry+M,y+ry+M),slice(x-rx+M,x+rx+M)); on=np.abs(z-BG[i]).max(-1)>3; old[i][sl]=np.where(on[...,None],z,old[i][sl])
            if k[:4]=='face':
                s=w0+1; m=np.zeros((2*ry,2*rx),'f4'); m[ry-s//2:ry-s//2+s,rx-s//2:rx-s//2+s]=one(s,.066); new[i][sl]=new[i][sl]*(1-m[...,None])+inkc[i]*m[...,None]
            else: new[i][sl]=np.where(on[...,None],z,new[i][sl])
U=slice(M,M+1024); old=[z[U,U] for z in old]; new=[z[U,U] for z in new]
d=LN[0]-old[0]; al=(((a-old[0])*d).sum(-1)/np.maximum(1,(d*d).sum(-1))).clip(0,1); al[~dil(core,2)]=0; al[~dil(~core,1)]=1
big=(slice(488,794),slice(366,656)); al[big]=0; s=262; m=np.zeros((1024,1024),'f4'); m[506:506+s,374:374+s]=one(s,.075); k=np.maximum(al,m)[...,None]
for i,n in enumerate(NM):
    r=Image.fromarray((new[i]*(1-k)+LN[i]*k).clip(0,255).round().astype('u1'),'RGBA')
    for p in(N,A): r.save(p+'Texture2D/'+n+'.png')
