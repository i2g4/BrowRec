# the BrowRec face: round, with a real mouse pointer. Everything in units of the box (0..1), drawn big and shrunk
import sys; sys.path.insert(0,'C:/RebornRec/web/tools/lib'); import numpy as np; from PIL import Image,ImageDraw
import math
PTR=[(0,0),(0,16.6),(3.75,13.0),(6.3,19.0),(9.0,17.85),(6.5,12.0),(11.75,12.0)]   # the classic arrow pointer
CX,CY,RD=.475,.475,.475      # circle; the pointer sticks out a little at the bottom right
def bez(a,b,c,n=40): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in np.linspace(0,1,n)]
def masks(n,st=.062,ss=None,ptr=True,scale=.0225,tip=(.565,.515),edge=.03,gap=.022):
    """n = size in pixels, st = stroke. gives (face lines, pointer outline, pointer inside) as 0..1 pictures"""
    k=max(4,math.ceil(900/n)) if ss is None else ss; N=n*k; P=lambda p:(p[0]*N,p[1]*N)
    f=Image.new('L',(N,N)); d=ImageDraw.Draw(f); r=RD; w=max(1,round(st*N))
    d.ellipse([(CX-r)*N,(CY-r)*N,(CX+r)*N,(CY+r)*N],outline=255,width=w)
    yb=CY-.25*r*2; h=math.sqrt(max(0,(r-st/2)**2-(yb-CY)**2)); d.line([P((CX-h,yb)),P((CX+h,yb))],fill=255,width=w)
    for x in(-.145,.145): d.line([P((CX+x,yb)),P((CX+x,CY+.045))],fill=255,width=w)
    ys=CY+.13; h=math.sqrt((r-st/2)**2-(ys-CY)**2); q=bez((CX-h,ys),(CX,ys+.27),(CX+h,ys)); d.line([P(p) for p in q],fill=255,width=w,joint='curve')
    o=Image.new('L',(N,N)); i=Image.new('L',(N,N))
    if ptr:
        pts=[(tip[0]+x*scale,tip[1]+y*scale) for x,y in PTR]; do,di=ImageDraw.Draw(o),ImageDraw.Draw(i)
        def fat(dr,e):
            dr.polygon([P(p) for p in pts],fill=255); w2=round(2*e*N); dr.line([P(p) for p in pts+pts[:2]],fill=255,width=w2,joint='curve')
            for p in pts: dr.ellipse([p[0]*N-e*N,p[1]*N-e*N,p[0]*N+e*N,p[1]*N+e*N],fill=255)
        fat(do,edge); di.polygon([P(p) for p in pts],fill=255)
        q=Image.new('L',(N,N)); fat(ImageDraw.Draw(q),edge+gap); f.paste(0,(0,0),q)      # a thin gap so the pointer never melts into the lines
    g=lambda m:np.asarray(m.resize((n,n),Image.BOX)).astype('f4')/255
    return g(f),g(o),g(i)
def one(n,st=.062,**kw):
    """everything in the line colour as one mask: face + pointer outline. The pointer inside stays background, so it always fits the picture's own colours"""
    f,o,i=masks(n,st,**kw); return np.clip(np.maximum(f,o-i),0,1)
def paint(bg,ink,inner,outline,n,st=.062,**kw):
    """flat picture (tests, icons)"""
    f,o,i=masks(n,st,**kw); a=np.zeros((n,n,4),'f4')+np.array(bg,'f4')
    for m,c in((f,ink),(o,outline),(i,inner)): a=a*(1-m[...,None])+np.array(c,'f4')*m[...,None]
    return Image.fromarray(a.round().astype('u1'),'RGBA')
if __name__=='__main__':
    O=(238,104,44,255); W=(255,255,255,255); v=Image.new('RGBA',(1360,480),(70,80,110,255)); x=10
    for bg,ink,inn,out in((O,W,O,W),((233,217,202,255),(218,90,52,255),O,W),((30,34,60,255),W,O,W),((199,195,68,255),(74,38,10,255),O,W)): v.alpha_composite(paint(bg,ink,bg,ink,320),(x,10)); v.alpha_composite(paint(bg,ink,bg,ink,64),(x,350)); v.alpha_composite(paint(bg,ink,bg,ink,32),(x+90,350)); x+=335
    v.save('C:/RebornRec/port2018/link/brand/face.png')
