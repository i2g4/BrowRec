import sys; sys.path[:0]=['C:/RebornRec/port2018/link/brand','C:/RebornRec/web/tools/lib']; import numpy as np; from PIL import Image
from face import one
R='C:/RebornRec/port2018/'; F='Texture2D/MenuIcon_Sprites_2(HR).png'; X,Y,W,H=880,0,144,146; K=8
im=Image.open(R+'link/brand/before_bag.png').convert('RGBA'); a=np.asarray(im).copy(); c=a[Y:Y+H,X:X+W].astype('f4')
Q=[(28.0,52.6),(94.0,46.8),(94.0,121.5),(28.0,113.0)]
def coef(dst,src):
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,src): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.linalg.solve(np.array(A,'f8'),np.array(b,'f8'))
n=900; big=[(x*K,y*K) for x,y in Q]; T=lambda m:np.asarray(Image.fromarray((m*255).astype('u1')).transform((W*K,H*K),Image.PERSPECTIVE,tuple(coef(big,[(0,0),(n,0),(n,n),(0,n)])),Image.BICUBIC).resize((W,H),Image.BOX)).astype('f4')/255
m=T(one(n,.056)); yy,xx=np.mgrid[:H,:W]; old=(xx>=27)&(xx<=78)&(yy>=43+(78-xx)*.09)&(yy<=121-(78-xx)*.13)
c[old]=(255,253,255,255); c[...,3]*=1-m; a[Y:Y+H,X:X+W]=c.round().astype('u1')
o=Image.fromarray(a,'RGBA')
for p in('link/brand/new/','ripped/ExportedProject/Assets/'): o.save(R+p+F)
v=Image.new('RGBA',(1500,740),(20,150,200,255)); z=o.crop((X,Y,X+W,Y+H)); q=im.crop((X,Y,X+W,Y+H))
for i,t in enumerate((q,z)): v.alpha_composite(t.resize((W*5,H*5),Image.BICUBIC),(20+i*740,5))
v.convert('RGB').save(R+'shots/bag.png'); print('bag done')
