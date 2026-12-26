# posters, screens and banners where the old name or face is part of a drawing. Every one is measured by hand. usage: browposter.py [name ...]
import sys; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browhand import *; import browword as W; from PIL import ImageDraw,ImageFilter; import math
def rs(m,w,h): return np.asarray(Image.fromarray((m.clip(0,1)*255).astype('u1')).resize((max(1,round(w)),max(1,round(h))),Image.LANCZOS)).astype('f4')/255
def lay(shape,m,cx,cy,w,h,ang=0):   # the mask at a place, size and tilt (degrees, clockwise)
    K=3; q=Image.fromarray((m.clip(0,1)*255).astype('u1')).resize((round(w*K),round(h*K)),Image.LANCZOS).rotate(-ang,Image.BICUBIC,expand=True); q=q.resize((max(1,round(q.size[0]/K)),max(1,round(q.size[1]/K))),Image.BOX); L=Image.new('L',(shape[1],shape[0])); L.paste(q,(round(cx-q.size[0]/2),round(cy-q.size[1]/2))); return np.asarray(L).astype('f4')/255
def ink(a,m,col): a[...,:3]=a[...,:3]*(1-m[...,None])+np.asarray(col,'f4')[...,:3]*m[...,None]; a[...,3]=np.maximum(a[...,3],255*m)
def sad(n):   # the round face, unhappy, no pointer
    k=4; N_=n*k; P=lambda p:(p[0]*N_,p[1]*N_); st=.062; w=round(st*N_); f=Image.new('L',(N_,N_)); d=ImageDraw.Draw(f); X,Y,r=.5,.5,.475; d.ellipse([(X-r)*N_,(Y-r)*N_,(X+r)*N_,(Y+r)*N_],outline=255,width=w); yb=Y-.25*r*2; h=math.sqrt((r-st/2)**2-(yb-Y)**2); d.line([P((X-h,yb)),P((X+h,yb))],fill=255,width=w)
    for x in(-.145,.145): d.line([P((X+x,yb)),P((X+x,Y+.045))],fill=255,width=w)
    ys=Y+.30; h=math.sqrt((r-st/2)**2-(ys-Y)**2); d.line([P(p) for p in FC.bez((X-h,ys),(X,ys-.27),(X+h,ys))],fill=255,width=w,joint='curve'); return np.asarray(f.resize((n,n),Image.BOX)).astype('f4')/255
def glyph(c): m=W.letters([(c,10,10)],300,300); return W.crop(m)
def text(s): return W.crop(W.letters([(c,x,10) for c,x in s],2200,290))
BROW=text([('B',4),('R',200),('O',379),('W',628)]); REC=text([('R',4),('E',195),('C',364)]); ALL=text([('B',4),('R',200),('O',379),('W',628),('R',905),('E',1096),('C',1265)])
def clear(a,box,test,grow=2):   # wipes the pixels that pass the test, inside the box
    x0,y0,x1,y1=box; h=np.zeros(a.shape[:2],bool); h[y0:y1,x0:x1]=dil(test(a[y0:y1,x0:x1]),grow); P=14; w=slice(max(0,y0-P),y1+P),slice(max(0,x0-P),x1+P); a[w]=heal(a[w],h[w])
lum=lambda q:q[...,:3].mean(-1)
def profilelogo():
    n=T+'ProfileLogo.png'; mode,a=load(n); c=np.median(a[36:42,60:200],(0,1)); a[26:232,34:222]=a[20,128]; ink(a,lay(a.shape,one(400,.066),131,131,204,204),c); save(n,mode,a)
def camera():
    for k in('Camera_Vid_idle_texture','Camera_gif_idle_texture'): n=T+k+'.png'; mode,a=load(n); a[8:326,106:404,:3]=0; ink(a,lay(a.shape,one(600,.066),263,172,316,316),(255,255,255)); save(n,mode,a)
def select():
    n=T+'Select View stream_Texture.png'; mode,a=load(n); a[44:322,66:252,:3]=0; ink(a,lay(a.shape,one(600,.07),166,189,196,280),(255,255,255)); save(n,mode,a)
def stream():
    n=T+'Stream_not_availble_Texture.png'; mode,a=load(n); a[58:424,130:374,:3]=0; ink(a,lay(a.shape,sad(600),252,240,250,356),(255,255,255)); save(n,mode,a)
def agegate():
    n=T+'AgeGate_DisplayMirror.png'; mode,a=load(n); clear(a,(196,34,270,116),lambda q:lum(q)<175,3); ink(a,lay(a.shape,one(300,.07),234,77,74,74),(12,12,14)); save(n,mode,a)
def merch():
    n=T+'MerchBooth_Poster.png'; mode,a=load(n); o=a.copy(); red=np.median(a[960:990,316:322],(0,1))
    # the bump of the old face above the letters: purple dots from the right, moved by the best fitting step
    b=(364,934,407,953); src=min(range(40,78),key=lambda s:np.abs(o[934:953,356:363,:3]-o[934:953,356+s:363+s,:3]).mean()+np.abs(o[934:953,408:414,:3]-o[934:953,408+s:414+s,:3]).mean()); a[934:953,364:407]=o[934:953,364+src:407+src]
    y0,y1=953,1003; q=a[y0:y1,306:499]; white=(q[...,:3].min(-1)>205); r=(q[...,0]>q[...,2]+45); f=dil(r,2)|white; q[f]=(255,255,255,255); q[8:42,8:185]=(255,255,255,255); m=lay(a.shape,W.LINE,402.5,973,181,46); w=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(.7))).astype('f4')/255; ink(a,w,(255,255,255)); ink(a,m,red)
    # the token: same silver, the face pressed in again
    box=(338,68,462,216); w=np.zeros(a.shape[:2],bool); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; ang=math.radians(9); u=(X-400)*math.cos(ang)+(Y-146)*math.sin(ang); v=-(X-400)*math.sin(ang)+(Y-146)*math.cos(ang); w=(np.abs(u)<52)&(np.abs(v)<72)
    g=np.median(o[w],0); hi=np.percentile(o[w][:,:3],88,axis=0); lo=np.percentile(o[w][:,:3],10,axis=0); dots=o[262:262+150,20:20+130,:3]; e=lay(a.shape,np.ones((50,50)),400,146,104,144,9); e=np.asarray(Image.fromarray((e*255).astype('u1')).filter(ImageFilter.GaussianBlur(6))).astype('f4')/255; ink(a,e,(lo+hi)/2*.88)
    m=lay(a.shape,one(400,.085),402,148,100,136,9); ink(a,np.roll(m,(2,2),(0,1))*.75,lo); ink(a,np.roll(m,(-1,-1),(0,1))*.8,(238,238,248)); ink(a,m,hi); c,s=np.mgrid[:a.shape[0],:a.shape[1]]; t=(np.sin(X*2*np.pi/5.2)*np.sin(Y*2*np.pi/5.2))*7; a[...,:3]+=(t*e)[...,None]; save(n,mode,a)
def nothrow():
    n=T+'Poster_NoThrowing.png'; mode,a=load(n); c=np.median(a[975:985,404:408],(0,1)); clear(a,(397,914,483,993),lambda q:q[...,0]-q[...,2]>34,2); clear(a,(397,914,483,993),lambda q:lum(q)<72,2); ink(a,lay(a.shape,W.STACK,441,953,72,82),c)
    clear(a,(160,370,219,470),lambda q:q[...,0]>105,2); ink(a,lay(a.shape,one(300,.085),191,421,53,84,-3),(222,232,222)); save(n,mode,a)
def banner():
    n=T+'Quest_Welcom_Banners_Optimized.png'; mode,a=load(n); q=a[300:400,225:500]; d=(lum(q)<110); lab=np.zeros(d.shape,int); k=0
    for y,x in zip(*np.nonzero(d)):
        if lab[y,x]: continue
        k+=1; S=[(y,x)]; lab[y,x]=k
        while S:
            i,j=S.pop()
            for p,r in((i+1,j),(i-1,j),(i,j+1),(i,j-1),(i+1,j+1),(i-1,j-1),(i+1,j-1),(i-1,j+1)):
                if 0<=p<d.shape[0] and 0<=r<d.shape[1] and d[p,r] and not lab[p,r]: lab[p,r]=k; S.append((p,r))
    h=np.zeros(a.shape[:2],bool)
    for z in range(1,k+1):
        yy,xx=np.nonzero(lab==z)
        if yy.min()+300<350 and xx.min()+225>232 and yy.max()+300<376: h[yy+300,xx+225]=True
    c=np.median(a[h],0); w=slice(290,410),slice(215,510); a[w]=heal(a[w],dil(h,2)[w])
    for m,cx,cy,ww,hh,g in((BROW,270,335,84,30,7),(one(300,.075),330,345,42,42,8),(sad(300),378,345,40,40,-8),(REC,436,335,72,30,-7)): ink(a,lay(a.shape,m,cx,cy,ww,hh,g),c)
    save(n,mode,a)
def arc(a,s,pts,h,wide,col):   # letters one by one along a curve. pts = three points of the middle line
    G=[glyph(c) for c in s]; ws=[g.shape[1]/g.shape[0]*h*wide for g in G]; gap=h*.05; tot=sum(ws)+gap*(len(s)-1); P=np.array(FC.bez(*pts,n=600)); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; at=(L[-1]-tot)/2; M=np.zeros(a.shape[:2],'f4')
    for g,w in zip(G,ws):
        i=np.searchsorted(L,at+w/2).clip(1,598); t=P[i+1]-P[i-1]; M=np.maximum(M,lay(a.shape,g,*P[i],w,h,math.degrees(math.atan2(t[1],t[0])))); at+=w+gap
    if col is not None: ink(a,M,col)
    return M
def goldposter():
    n=T+'QUEST POSTER.png'; mode,a=load(n); o=a.copy(); q=o[20:145,140:445]; t=lambda q:(q[...,1]<92)&(q[...,0]-q[...,1]>38); d=t(q); cols=[]
    for x in range(140,446): v=o[20:145,max(0,x-12):x+13]; k=t(v); cols.append(np.median(v[k],0) if k.sum()>20 else [120,40,15,255])
    Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; up=np.interp(X[0],[140,220,300,380,445],[70,48,30,20,14]); dn=np.interp(X[0],[140,220,300,380,445],[152,122,102,88,86]); band=(Y>up)&(Y<dn)&(X>=138)&(X<=456); h=np.zeros(d.shape,bool); full=np.zeros(a.shape[:2],bool); full[14:156,130:458]=t(o[14:156,130:458]); h=dil(full&band,3); w=slice(5,165),slice(120,470); a[w]=heal(a[w],h[w])
    col=np.zeros(a.shape,'f4'); col[:,140:446]=np.array(cols)[None]; arc(a,'BROWREC',((148,117),(282,56),(442,49)),40,1.2,col); save(n,mode,a)
def scifi():
    n=T+'QUEST Scifi POSTER.png'; mode,a=load(n); o=a.copy(); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; mag=np.median(o[205:215,100:110],(0,1)); r=np.hypot((X-155)/1.0,(Y-176)/.86); white=o[...,1]>45; top=white&(r<100)&(Y<174)&~((X>214)&(Y>148)); faces=white&((r<62)|((r<76)&(X<110)&(Y<195))); h=dil((top|faces)&(r<98),2); a[h]=mag
    keep_=np.zeros(h.shape,bool); keep_[150:290,:]=True; low=white&(r>=62)&~((X<110)&(Y<195))&(r<100)&(Y>=158); a[low&~dil(top,1)]=o[low&~dil(top,1)]
    arc(a,'BROWREC',((79,166),(118,74),(214,130)),23,1.0,(255,255,255)); ink(a,lay(a.shape,one(400,.07),124,186,56,56,-20),(255,255,255)); ink(a,lay(a.shape,sad(400),184,167,52,52,-8),(255,255,255))
    pink=np.median(o[925:928,524:530],(0,1)); q=o[912:948,515:955]; hot=(q[...,0]>200)&(q[...,1]<130); pink=np.median(q[hot],0); clear(a,(550,908,803,952),lambda q:q[...,0]-q[...,1]>14,3); sh=lay(a.shape,text([('B',4),('R',245),('O',470),('W',765),('R',1090),('E',1325),('C',1540)]),675,930,222,20); K=np.zeros(sh.shape,'f4')   # leaning like the rest
    for y in range(905,955): K[y]=np.roll(sh[y],round((930-y)*.18))
    g=np.asarray(Image.fromarray((K*255).astype('u1')).filter(ImageFilter.GaussianBlur(4))).astype('f4')/255; ink(a,(g*.75).clip(0,1),pink*[.75,.6,.8,1]); ink(a,K,np.minimum(pink*[1,1.5,1.25,1],255)); save(n,mode,a)
def weekly():
    n=T+'weekly challange poster.png'; k=N+n; im=Image.open(k if os.path.exists(k) else A+n); mode=im.mode; b=R+'link/brand/first/'+n; im=Image.open(b if os.path.exists(b) else A+n); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype('f4').copy(); o=a.copy(); c=np.percentile(o[318:332,308:326,:3].reshape(-1,3),8,axis=0); clear(a,(305,310,416,340),lambda q:lum(q)<128,2); clear(a,(340,308,366,339),lambda q:np.ones(q.shape[:2],bool),0); ink(a,lay(a.shape,W.LINE,360,324,106,21),c)
    p=np.percentile(o[360:392,280:308,:3].reshape(-1,3),85,axis=0); d=np.percentile(o[356:396,276:314,:3].reshape(-1,3),5,axis=0); clear(a,(265,349,321,401),lambda q:lum(q)<np.mean(p)-22,1); ink(a,lay(a.shape,np.ones((40,40)),294,374,46,46,4),p); ink(a,lay(a.shape,one(300,.075),296,377,42,46,4),d); save(n,mode,a)
def window():
    n=T+'Windows texture.png'; mode,a=load(n); o=a.copy(); x0,x1,y0,y1=212,383,584,772; q=o[y0:y1,x0:x1]; dark=np.percentile(q[...,:3].reshape(-1,3),3,axis=0); t=lum(q)<110; mid=(x0+x1)//2; f=heal(o[y0:y1,x0:x1],dil(t,4)); a[y0:y1,x0:x1]=f; m=lay(a.shape,one(600,.085),mid+3,(y0+y1)//2+2,168,168); K=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(.6))).astype('f4')/255
    # the lines between the panes go on until they meet the circle
    Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; disc=np.hypot(X-(mid-1),Y-((y0+y1)/2-2))<80; L=np.zeros(a.shape[:2],bool)
    for y in range(y0,y1):
        for x,s in((x0-1,1),(x1,-1)):
            if lum(o[y,x:x+1])[0]<110: L[y,x0:mid] |= s>0; L[y,mid:x1] |= s<0
    for x in range(x0,x1):
        if lum(o[y1,x:x+1])[0]<110: L[(y0+y1)//2:y1,x]=True
    ink(a,(L&~disc)*1.,dark); ink(a,K,dark); ink(a,m,np.percentile(q[...,:3].reshape(-1,3),70,axis=0)); save(n,mode,a)
if __name__=='__main__':
    for k in(sys.argv[1:] or 'profilelogo camera select stream agegate merch nothrow banner goldposter scifi weekly window'.split()):
        try: globals()[k]()
        except Exception as e: import traceback; traceback.print_exc(limit=-2)
