import sys,os; sys.path.insert(0,'C:/RebornRec/web/tools/lib'); import types; _a,_c=types.ModuleType('archspec'),types.ModuleType('archspec.cpu'); _c.host=lambda:types.SimpleNamespace(family=types.SimpleNamespace(name='x86_64'),features={'avx2','sse4_1'}); _a.cpu=_c; sys.modules.update({'archspec':_a,'archspec.cpu':_c})
import UnityPy,etcpak,numpy as np; from PIL import Image
R='C:/RebornRec/port2018/'; A=R+'ripped/ExportedProject/Assets/Texture2D/'; D=R+'link/Data/data.unity3d'; J=dict(x.strip().split('=',1) for x in(open(sys.argv[1][1:]) if sys.argv[1][0]=='@' else sys.argv[1:])); W=[]
e=UnityPy.load(D)
def mips(p,n):
    a=np.asarray(p.transpose(Image.FLIP_TOP_BOTTOM).convert('RGBA')).astype('f4'); out=[a]
    while len(out)<n: a=out[-1]; h,w=a.shape[:2]; q=a.reshape(max(1,h//2),min(2,h),max(1,w//2),min(2,w),4); out.append(q.mean((1,3)))
    return [x.round().astype('u1') for x in out]
for o in e.objects:
    if o.type.name!='Texture2D' or o.peek_name() not in J: continue
    d=o.read(); nm=d.m_Name; f=int(d.m_TextureFormat); assert f in(10,12) and not d.m_StreamData.size; old=bytes(d.image_data); new=bytearray(old); pos=0; ch=0; bs=8 if f==10 else 16
    P,Q=Image.open(os.path.join(R,J[nm])),Image.open(next(q for q in(A+nm+'.png',A+'../SandboxMachine/'+nm+'.png') if os.path.exists(q))); assert P.size==Q.size
    if P.size!=(d.m_Width,d.m_Height): P,Q=[z.convert('RGBA').resize((d.m_Width,d.m_Height),Image.LANCZOS) for z in(P,Q)]
    if 'norm' in nm.lower() and old[:1]: P,Q=[Image.merge('RGBA',(Image.new('L',z.size,255),z.getchannel('G'),z.getchannel('G'),z.getchannel('R'))) for z in(P.convert('RGBA'),Q.convert('RGBA'))]
    for a,b in zip(mips(P,d.m_MipCount),mips(Q,d.m_MipCount)):
        h,w=b.shape[:2]; bh,bw=max(1,(h+3)//4),max(1,(w+3)//4); pad=lambda z:np.pad(z,((0,bh*4-h),(0,bw*4-w),(0,0)),'edge')
        a,b=pad(a),pad(b); c=(etcpak.compress_bc1 if f==10 else etcpak.compress_bc3)(b[...,[0,1,2,3]].tobytes(),bw*4,bh*4); df=(a!=b).reshape(bh,4,bw,4,4).any((1,3,4))
        for y,x in zip(*np.nonzero(df)): i=(y*bw+x)*bs; new[pos+i:pos+i+bs]=c[i:i+bs]; ch+=1
        pos+=bh*bw*bs
    assert pos==len(old),(pos,len(old)); t=o.read_typetree(); assert bytes(t['image data'])==old; t['image data']=bytes(new); o.save_typetree(t); W.append(nm); print(nm,'blocks changed',ch,'of',len(old)//bs)
assert set(W)==set(J),('missing',set(J)-set(W))
b=e.file.save(packer='original'); open(D+'.new','wb').write(b); print('written',len(b),'- now: mv link/Data/data.unity3d.new link/Data/data.unity3d')
