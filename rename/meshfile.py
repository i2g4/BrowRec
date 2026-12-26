# reads and writes Unity .asset meshes (float channels, 16-bit indices), and nothing else in the file
import re,sys; sys.path[:0]=['C:/RebornRec/web/tools/lib']; import numpy as np
class M:
    def __init__(s,p):
        s.p=p; s.t=open(p,encoding='utf8',newline='').read(); t=s.t; s.n=int(re.search(r'm_VertexCount: (\d+)',t).group(1)); s.f=int(re.search(r'm_IndexFormat: (\d)',t).group(1)); s.idx=np.frombuffer(bytes.fromhex(re.search(r'm_IndexBuffer: (\w*)',t).group(1)),'<u4' if s.f else '<u2').copy()
        s.ch=[tuple(map(int,c)) for c in re.findall(r'- stream: (\d+)\s+offset: (\d+)\s+format: (\d+)\s+dimension: (\d+)',t)]; s.raw=bytearray(bytes.fromhex(re.search(r'_typelessdata: (\w*)',t).group(1)))
        sz={0:4,1:2,2:1,11:4}; k={}
        for st,o,f,d in s.ch:
            if d: k[st]=max(k.get(st,0),o+sz[f]*(d&15)+(-(sz[f]*(d&15))%4))
        s.str=k; s.off={}; a=0
        for st in sorted(k): s.off[st]=a; a=(a+k[st]*s.n+15)//16*16
        s.sub=[dict(first=int(a)//(4 if s.f else 2),count=int(b),base=int(e),v0=int(c),vn=int(d)) for a,b,e,c,d in re.findall(r'firstByte: (\d+)\s+indexCount: (\d+)\s+topology: \d+\s+baseVertex: (-?\d+)\s+firstVertex: (\d+)\s+vertexCount: (\d+)',t)]
    def get(s,c):   # 0 place, 1 normal, 2 tangent, 3 color, 4 uv, 5 uv2
        st,o,f,d=s.ch[c]; d&=15; assert d and f==0,(c,f,d); a=np.ndarray((s.n,s.str[st]//4),'<f4',s.raw,s.off[st]); return a[:,o//4:o//4+d]
    def save(s,p=None):
        t=re.sub(r'm_IndexBuffer: \w*',lambda m:'m_IndexBuffer: '+s.idx.tobytes().hex(),s.t,count=1); t=re.sub(r'_typelessdata: \w*',lambda m:'_typelessdata: '+bytes(s.raw).hex(),t,count=1); open(p or s.p,'w',encoding='utf8',newline='').write(t)
