import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
S=27; BLOCK=None; Z=(0,206,474,416),(0,425,722,637),(560,661,1024,1024); L=[]
for y,xs in((222,(-10,96,200,306,410)),(274,(40,147,252,357,462)),(326,(-10,96,200,306,410)),(380,(40,147,252,357,462))): L+=[(x,y,270,0) for x in xs]
for y in(413,518,623): L+=[(x,y,0,1) for x in(67,174,278,385,489,596,700)]
for y in(464,568): L+=[(x,y,0,1) for x in(15,119,226,330,437,541,648)]
for y in(650,754,860,964): L+=[(x,y,0,2) for x in(629,736,839,946)]
for y in(700,805,911,1015): L+=[(x,y,0,2) for x in(577,681,787,891,997)]
for n in('PaintBallPistol_Texture_vitton_Cream','PaintBallPistol_Texture_vitton_spec'):
    f='Texture2D/'+n+'.png'; os.makedirs(O+'Texture2D',exist_ok=True)
    if not os.path.exists(O+f): shutil.copyfile(A+f,O+f)
    im=Image.open(O+f).convert('RGBA'); a=np.asarray(im).astype('f4').copy(); H,W=a.shape[:2]; bg=a[900,20].copy(); ink=np.median(a[463:640,:720][np.abs(a[463:640,:720]-bg).max(-1)>70],0); e=(((a-bg)*(ink-bg)).sum(-1)/((ink-bg)**2).sum()).clip(0,1); off=np.abs(a-(bg+(ink-bg)*e[...,None])).max(-1)>26; BLOCK=off if BLOCK is None else BLOCK; off=off|BLOCK; k=0
    for x,y,rot,z in L:
        x0,y0,x1,y1=Z[z]; c=slice(max(y0,y-4),min(y1,y+30)),slice(max(x0,x-4),min(x1,x+30))
        if c[0].start>=c[0].stop or c[1].start>=c[1].stop: continue
        ok=~off[c]; old=(e[c]>.4)&ok
        if old.sum()<14: continue
        ys,xs=np.nonzero(old); full=old.sum()>150
        ox,oy=x-1,y-1; m=np.zeros((H+80,W+80),'f4'); m[oy+40:oy+40+S,ox+40:ox+40+S]=np.rot90(one(S,.078),rot//90); m=m[40:-40,40:-40]; q=np.where(ok[...,None],bg+(ink-bg)*m[c][...,None],a[c])
        if not full and z==2 and c[1].stop-c[1].start==34 and c[0].stop-c[0].start==34 and xs.max()<19 and not off[c].any(): q[:,xs.max()+2:]=a[c][:,xs.max()+2:]
        a[c]=q; k+=1
    r=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA')
    for p in(N,A): r.save(p+f)
    print(n,k,'faces')
