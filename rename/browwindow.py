import sys; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
c,e='Texture2D/Windows texture.png','Texture2D/Windows texture_Emissive.png'
for n in(c,e): keep(n)
load=lambda p:np.asarray(Image.open(p).convert('RGBA')).copy(); o,oe,n=load(O+c),load(O+e),load(N+c); n[560:591,195:405]=o[560:591,195:405]; b=(slice(560,790),slice(200,400)); assert (o[b]==oe[b]).all(); oe[b]=n[b]
for p,a in((c,n),(e,oe)):
    q=Image.fromarray(a,'RGBA').convert(Image.open(O+p).mode); [q.save(P+p) for P in(N,A)]
