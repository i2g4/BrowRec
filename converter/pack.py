import os,struct,json,shutil,re
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *; r=WORK+'/'; d=r+'link/Data/'; o=ROOT+'/site/public/Build/'; b=unity()+'/Editor/Data/PlaybackEngines/WebGLSupport/BuildTools/'
assert os.path.getsize(r+'link/out/build.wasm')>1000000
bad=sorted(set(l.strip() for l in open(r+'build.log',encoding='utf8',errors='ignore') if l.startswith('Shader error')))
if bad: raise SystemExit('NOT PACKED, broken effects:\n'+'\n'.join(bad[:10]))
shutil.rmtree(o,ignore_errors=True); os.makedirs(o)
fs=['Resources/unity_default_resources','Managed/mono/2.0/machine.config']
for p,_,n in os.walk(d+'Il2CppData'): fs+=[os.path.relpath(os.path.join(p,x),d).replace('\\','/') for x in n]
fs+=[x for x in os.listdir(d) if os.path.isfile(d+x) and 'CAB-' not in x]
if os.path.exists(d+'Resources/unity_builtin_extra'): fs.append('Resources/unity_builtin_extra')
h=b'UnityWebData1.0\0'; pos=len(h)+4+sum(12+len(f) for f in fs); out=h+struct.pack('<I',pos)
for f in fs: s=os.path.getsize(d+f); out+=struct.pack('<III',pos,s,len(f))+f.encode(); pos+=s
with open(o+'out.data.unityweb','wb') as w:
    w.write(out)
    for f in fs:
        with open(d+f,'rb') as i: shutil.copyfileobj(i,w,1<<20)
w=bytearray(open(r+'link/out/build.wasm','rb').read()); k=b'\x03env\x06memory\x02\x01'+b'\x80\x80\x01'*2; i=w.index(k); assert w.count(k)==1
w[i+len(k)-3:i+len(k)]=b'\x80\xfe\x01'
import wasmpatch as W; S=r+'link/out/build.js.symbols'; ix=lambda n:W.index(S,n)
effects={}
for l in open(r+'stubs.txt',encoding='utf8'):
    m=re.match(r'\d+ System\.Boolean (?:[\w.]*[./])?(\w+)::(\w+)\(UnityEngine\.Rendering\.PostProcessing\.ALHGEGNBJMA\)',l)
    if m:
        try: effects[ix(m.group(1)+'_'+m.group(2)+'_m')]=b'\x41\0'
        except AssertionError as e: print('no',e)
w=W.patch(w,{ix('Screen_get_dpi_m'):b'\x43\x00\x00\xc0\x42',
 ix('MNOKKDMEJED_GPIDADBOJJI_m1092134973'):W.call(ix('Application_get_unityVersion_m'),0,0),
 ix('ComfortSettings_CHAIGKIGIPI_m'):b'\x41\0', **effects, ix('ProfileSelectionManager_MFEJJKACKLH_m'):b'\x41\0',
 ix('PhotonVoiceNetwork_Connect_m'):b'\x41\0', ix('Thread_StartInternal_m'):b'', ix('Win32Exception_InitializeErrorMessages_m'):b'',
 ix('PostProcessLayer_OnPreCull_m'):b'', ix('PostProcessLayer_OnPreRender_m'):b'', ix('PostProcessLayer_OnPostRender_m'):b''})
open(o+'out.wasm.code.unityweb','wb').write(w)
with open(o+'out.wasm.framework.unityweb','wb') as w: 
    j=open(r+'link/out/build.js','rb').read(); import re
    for f,v in ((b'dlopen',b'1'),(b'dlsym',b'0x40000000'),(b'dlclose',b'0')): j,c=re.subn(rb'function _'+f+rb'\((.*?)\)\s*\{',lambda m:m.group()+(b'console.warn("PORT native library asked for: "+Pointer_stringify(arguments[0]));' if f==b'dlopen' else b'console.warn("PORT native function: "+Pointer_stringify(arguments[1]));' if f==b'dlsym' else b'')+b'return '+v+b';',j,1); print(f,c)
    j,c=re.subn(rb'"abort": *abort\b',b'"abort":function(n){Module.p0=(Module.p0||0)+1;if(Module.p0<20)console.warn("PORT empty native call "+n);}',j); print('abort',c)
    j=j.replace(b"(function(Module) {",b"(function(Module) {",1)
    fix=b'''(function(){var P=WebGL2RenderingContext.prototype;["compressedTexSubImage2D","compressedTexSubImage3D","compressedTexImage2D","compressedTexImage3D"].forEach(function(k){var o=P[k];if(o.port)return;var n={compressedTexSubImage2D:7,compressedTexSubImage3D:9,compressedTexImage2D:6,compressedTexImage3D:7}[k];P[k]=function(){var a=[].slice.call(arguments);if(a[n]===null||a[n]===undefined){console.warn("PORT empty picture "+k);return}return o.apply(this,a)};P[k].port=1})})();'''
    a=b"'compressedTexSubImage2D'](target, level, xoffset, yoffset, zoffset"; assert j.count(a)==1; j=j.replace(a,a.replace(b'2D',b'3D'))
    a=b"WEBAudio.audioWebEnabled = 1;"; assert j.count(a)==1; j=j.replace(a,a+b"if(!WEBAudio.audioInstances.length)WEBAudio.audioInstances.push({buffer:WEBAudio.audioContext.createBuffer(1,441,44100),error:false});")
    a=b"channel.playBuffer (WEBAudio.audioContext.currentTime + delay, sound.buffer, offset);"; assert j.count(a)==1; j=j.replace(a,a+b"channel.portEnd=WEBAudio.audioContext.currentTime+delay+sound.buffer.duration;if(sound.buffer.duration>2)console.log('PORT sound '+bufferInstance+' on '+channelInstance+' starts, '+sound.buffer.duration.toFixed(1)+'s, context '+WEBAudio.audioContext.state);")
    a=b"channel.source.stop(WEBAudio.audioContext.currentTime + delay);"; assert j.count(a)==1; j=j.replace(a,b"if(channel.portEnd>WEBAudio.audioContext.currentTime+2)console.log('PORT sound channel '+channelInstance+' stopped '+(channel.portEnd-WEBAudio.audioContext.currentTime).toFixed(1)+'s early');"+a)
    j,c=re.subn(rb'function ___cxa_throw\([^)]*\)\s*\{',lambda m:m.group()+b"Error.stackTraceLimit=40;var pS=(new Error().stack.match(/wasm-function\\[\\d+\\]:0x[0-9a-f]+/g)||[]).map(function(x){return x.replace(/.*\\[(\\d+)\\]:/,'$1:')}).join(' ');Module.pT=Module.pT||{};Module.pT[pS]=(Module.pT[pS]||0)+1;if(Module.pT[pS]===1)console.log('PORT thrown at '+pS);",j,1); print('throw log',c)
    a=b"location.href = str;"; assert j.count(a)==1; j=j.replace(a,b"(window.oldPage||function(u){console.log('PORT blocked web page '+u)})(str);")
    j=fix+j
    j,c=re.subn(rb'document\.exitFullscreen\(\)',b'(document.fullscreenElement&&document.exitFullscreen())',j); print('fs',c)
    w.write(b'(function(Module) {\n'+j+b'\n});')
json.dump({"companyName":"port","productName":"BrowRec","dataUrl":"out.data.unityweb","wasmCodeUrl":"out.wasm.code.unityweb","wasmFrameworkUrl":"out.wasm.framework.unityweb","TOTAL_MEMORY":2130706432,"graphicsAPI":["WebGL 2.0"],"webglContextAttributes":{"preserveDrawingBuffer":False},"splashScreenStyle":"Dark","backgroundColor":"#15181D"},open(o+'out.json','w'))
shutil.copy(b+'UnityLoader.js',o+'UnityLoader.js')
open(o+'rooms.txt','w').write('dormroom reccenter goldentrophy discgolflake makerroom emptydormroom spotlight')
print('packed',len(fs),'files,',[(x,os.path.getsize(o+x)) for x in os.listdir(o)])
