"""peek.py [-old] NAME.. : where functions sit in the call table, so a running page can call them:  peek(NAME,args..). Writes link/acts/live.js"""
import sys,re,json; sys.path.insert(0,'C:/RebornRec/port2018/tools'); import wasmpatch as W, calls as C
r='C:/RebornRec/port2018/'; b=open(r+('site/public' if '-old' in sys.argv else 'site/stage')+'/Build/out.wasm.code.unityweb','rb').read(); T,F=W.types(b); n=W.imports(b); ex={}; el={}
for k,s,i,e in W.sections(b):
    if k==7:
        c,i=W.rd(b,i)
        for _ in range(c):
            l,i=W.rd(b,i); nm=b[i:i+l].decode(); i+=l; t=b[i]; v,i=W.rd(b,i+1)
            if t==0: ex[nm]=v
    if k==9:
        c,i=W.rd(b,i)
        for _ in range(c):
            _,i=W.rd(b,i); o=b[i]; assert o in(0x41,0x23),o; v,i=W.rd(b,i+1); i+=1; off=v if o==0x41 else 0; m,i=W.rd(b,i)
            for q in range(m): v,i=W.rd(b,i); el.setdefault(v,[]).append(off+q)
dyn={}
def base(sig):
    if sig not in dyn:
        t,q=W.body(b,ex['dynCall_'+sig]); L=list(C.ops(b,q,q+len(t)))
        if not any(o==65 for s,o,a in L): t,q=W.body(b,[a for s,o,a in L if o==16][0]); L=list(C.ops(b,q,q+len(t)))
        K=[a for s,o,a in L if o==65][-2:]; dyn[sig]=(K,[hex(o) for s,o,a in L])
    return dyn[sig]
S={0x7f:'i',0x7d:'f',0x7c:'d',0x7e:'j'}; N={v:k for k,v in C.N.items()}; out={}
for w in [x for x in sys.argv[1:] if x!='-old']:
    c=[k for k in N if k==w or re.sub(r'_m\d+$','',k)==w]
    if len(c)!=1: print('?',w,c[:4]); continue
    f=N[c[0]]; p,g=T[F[f-n]]; sig=(S[g[0]] if g else 'v')+''.join(S[x] for x in p); K,ops=base(sig) if 'dynCall_'+sig in ex else ([],'no dyncall')
    print(w,sig,'func',f,'table',el.get(f,[])[:3],'dyncall numbers',K,'' if len(K)==2 else ops); out[w]=[sig,el.get(f,[None])[0],K]
js='''(()=>{const F=%s,M=()=>window.game.Module,T=()=>M().wasmTable||M().asmLibraryArg&&M().asmLibraryArg.table||window.TBL;
window.P={F,call(n,...a){const[s,i,k]=F[n];return M()['dynCall_'+s](i-k[1],...a)},v3(n,...a){const m=M(),p=P.buf||(P.buf=m._malloc?m._malloc(64):m.asm._malloc(64));P.call(n,p,...a);return [0,1,2].map(i=>+m.HEAPF32[(p>>2)+i].toFixed(3))},
str(s){const m=M(),p=m._malloc(s.length+1);for(let i=0;i<s.length;i++)m.HEAPU8[p+i]=s.charCodeAt(i);m.HEAPU8[p+s.length]=0;return P.call('il2cpp_string_new',p)},
hook(n,f){const t=T(),i=F[n][1],o=t.get(i),k=F[n][0].length-1;const by=[0,97,115,109,1,0,0,0,1,4+k,1,96,k,...[...F[n][0].slice(1)].map(c=>c=="f"?125:c=="d"?124:127),0,2,7,1,1,101,1,102,0,0,7,5,1,1,102,0,0];const w=new WebAssembly.Instance(new WebAssembly.Module(new Uint8Array(by)),{e:{f:(...a)=>{try{f(...a)}catch(e){P.err=String(e)}return o(...a)}}});t.set(i,w.exports.f)},self:{}};return 'peek ready '+!!T()})()'''%json.dumps(out)
open(r+('link/live_old.js' if '-old' in sys.argv else 'link/live.js'),'w').write(js.replace('\n',' '))
