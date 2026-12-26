# every spoken "Rec Room" -> "BrowRec" (made from existing Coach lines). Originals are kept in link/voice/orig, new ones go to link/voice/new; `apply` copies them into the project
import sys,subprocess,os,shutil,json,re; sys.path.insert(0,'C:/RebornRec/web/tools/lib'); import numpy as np
B='C:/RebornRec/port2018/'; V=B+'link/voice/'; R=44100
S={s['n']:s['f'] for s in json.load(open(B+'link/coach/sounds.json',encoding='utf8'))}
W=json.load(open(B+'link/coach/words.json',encoding='utf8')); L=W['lines']
load=lambda f,ch=2:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
def f0(x):
    x=x.mean(1) if x.ndim>1 else x; P=[]
    for i in range(0,len(x)-2048,1024):
        w=x[i:i+2048]*np.hanning(2048)
        if np.sqrt((w*w).mean())<.015: continue
        a=np.fft.irfft(abs(np.fft.rfft(w,4096))**2)[:1024]; lo,hi=R//420,R//80; k=lo+int(a[lo:hi].argmax())
        if a[k]>.45*a[0]: P.append(R/k)
    return float(np.median(P)) if P else 0
loud=lambda x:np.sqrt(np.sort((x[:len(x)//882*882].reshape(-1,882)**2).mean(1))[-12:].mean())
SKIP={'AmyVO_NUX11_36','AnnounceNewUpdate'}   # first: already done by tools/browwelcome.py, second: another voice (tools/browannounce.py)
def shift(c,k):   # other pitch, same length, same kind of voice
    if abs(k-1)<.02: return c
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(R),'-i','-','-af','rubberband=pitch=%.4f:formant=preserved:pitchq=quality:window=short'%k,'-f','f32le','-'],input=np.concatenate([c,np.zeros(R//5)]).astype(np.float32).tobytes(),capture_output=True).stdout,np.float32).astype(float)
    return y[:len(c)].copy()
def fade(c,i,o):
    c=c.copy(); i,o=int(i*R),int(o*R); c[:i]*=np.linspace(0,1,i); c[-o:]*=np.linspace(1,0,o); return c
def rec(f,s,e): return load(B+'link/'+f+'.wav',1)[:,0][int(s*R):int(e*R)]
def pieces(kind,x,p,rl):   # x = this line's own "Rec Room", p = its pitch, rl = how long its own "Rec" is
    k=min(1.28,max(.9,p/193)) if p else 1
    if kind=='A': return fade(shift(rec('coach_browrec_welcome',.06,.71),k**.7),.006,.03)
    if kind=='B': return fade(shift(rec('coach_browrec',.06,.60),k**.7),.006,.03)
    b=fade(shift(rec('coach_browrec_welcome',.09,.372),k),.006,.02); r=x[:int(rl*R)].mean(1); b*=loud(r)/loud(b); r=fade(r,.012,.02); g=int(.012*R)   # C: "Brow" + the line's own "Rec"
    y=np.zeros(len(b)+len(r)-g); y[:len(b)]+=b; y[len(b)-g:]+=r; return y
def words(i): return sorted((x for x in W['words'] if x[1]==i),key=lambda x:x[2])
def make(n,i,kind,out):
    a=load(V+'orig/'+n+'.ogg'); w=words(i); z=lambda q:re.sub(r'\W','',q[0].lower()); J=[k for k in range(len(w)-1) if z(w[k]) in('rec','wreck') and z(w[k+1]).startswith('room')]; assert J,n
    p=f0(a); o=[]; at=0
    for k in J:
        s=max(w[k-1][3] if k else 0,w[k][2]-.012); e=min(w[k+2][2] if k+2<len(w) else len(a)/R,w[k+1][3]+.03); x=a[int(s*R):int(e*R)]; c=pieces(kind,x,f0(x) or p,w[k][3]-s+.02); c=c*min(3,max(.3,loud(x.mean(1))/loud(c)))
        g=int(.006*R); l=a[at:int(s*R)].copy()
        if len(l)>g: l[-g:]*=np.linspace(1,0,g)[:,None]
        if at: l[:g]*=np.linspace(0,1,g)[:,None]
        o+=[l,np.repeat(c[:,None],2,1)]; at=int(e*R)
    r=a[at:].copy(); g=min(len(r),int(.006*R)); r[:g]*=np.linspace(0,1,g)[:,None]; y=np.concatenate(o+[r])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(R),'-i','-','-c:a','libvorbis','-q:a','7',out],input=np.clip(y,-.99,.99).astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    kind=sys.argv[1]; os.makedirs(V+kind,exist_ok=True)
    for i,(n,t) in enumerate(L):
        if n in SKIP or not re.search(r'rec[- ]?room',t,re.I): continue
        if not os.path.exists(V+'orig/'+n+'.ogg'): shutil.copy(S[n],V+'orig/'+n+'.ogg')
        make(n,i,kind,V+kind+'/'+n+'.ogg')
