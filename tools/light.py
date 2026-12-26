# Browsers have no Enlighten (live bounced light), so the light probes hold no light and everything in shade is black.
# Fills every probe of the built scenes with the scene's own ambient light. usage: light.py [strength]   reads link/data.orig3d, writes data.unity3d
import sys,os,shutil; sys.path.insert(0,r'C:\RebornRec\web\tools\lib'); import UnityPy
d=r'C:\RebornRec\port2018\link\Data'; o=r'C:\RebornRec\port2018\link\data.orig3d'; n=d+r'\data.unity3d'; k=float(sys.argv[1]) if len(sys.argv)>1 else 1.0; W=(1,1,1)
if not os.path.exists(o): shutil.copyfile(n,o)
e=UnityPy.load(o); f=e.file; names=list(f.files)
def amb(t):
    if t['m_AmbientMode']==0: p=t['m_AmbientProbe']; return [p[x] for x in p]
    s,q,g=t['m_AmbientSkyColor'],t['m_AmbientEquatorColor'],t['m_AmbientGroundColor']; r=[]
    for c in 'rgb': r+=[(s[c]+g[c]+4*q[c])/6,(s[c]-g[c])/2]+[0]*7
    return r
SEEN={}; objs=[(a,x) for a in f.files.values() if hasattr(a,'objects') for x in a.objects.values()]
for a,x in objs:
    if x.type.name!='RenderSettings': continue
    t=x.read_typetree(); l=[y for b,y in objs if b is a and y.type.name=='LightmapSettings'][0]; lt=l.read_typetree()
    pp=lt['m_LightProbes']; c=[v*(k*W[i//9] if i%9==0 else k) for i,v in enumerate(amb(t))] # flatter and a bit warmer than plain sky light, like light bouncing off the wood
    if t['m_AmbientMode']==0 and max(abs(v) for v in c)<50: t['m_AmbientProbe']={q:v for q,v in zip(t['m_AmbientProbe'],c)}; x.save_typetree(t)
    if not pp['m_PathID'] or not (max(abs(v) for v in c)<50): continue
    ext=a.externals[pp['m_FileID']-1].name; tgt=[y for b,y in objs if y.path_id==pp['m_PathID'] and y.type.name=='LightProbes' and getattr(b,'name','').lower().endswith(ext.lower())]
    for y in tgt:
        p=y.read_typetree(); m=len(p['m_Data']['m_Positions'])
        if p['m_BakedCoefficients'] and id(y) not in SEEN: print(ext,'already has baked light',len(p['m_BakedCoefficients'])); continue
        L=SEEN.get(id(y)); SEEN[id(y)]=max(L or 0,sum(c[::9]))
        if L is not None and sum(c[::9])<=L: continue # the 11 quest rooms share one list: a dark room must not switch off the light of the others
        p['m_BakedCoefficients']=[{f'sh[{i:2d}]':v for i,v in enumerate(c)} for _ in range(m)]; p['m_BakedLightOcclusion']=[{'m_Occlusion[0]':1.0,'m_Occlusion[1]':1.0,'m_Occlusion[2]':1.0,'m_Occlusion[3]':1.0,**{}} for _ in range(0)]
        y.save_typetree(p); print(a.name if hasattr(a,'name') else '?',ext,'probes',m,[round(v,2) for v in c[::9]])
# the foot shadow projector paints the whole floor black in the browser (reason not found), so it stays off
for a,x in objs:
    if x.type.name=='AudioClip': # sounds the game loads at the last moment came out as sound 0 (Coach); short ones are now loaded together with their object
        t=x.read_typetree()
        if not t['m_PreloadAudioData'] and t['m_Length']<10: t['m_PreloadAudioData']=True; x.save_typetree(t); snd=globals().get('snd',0)+1
    if x.type.name=='Projector': t=x.read_typetree(); t['m_Enabled']=0; x.save_typetree(t); print('projector off')
# the converter loses the masks that say which bones an animation may move (without them "close the hand" drags the whole hand 53 cm away); take them from the original game
G={}; P={}
for q in ('resources.assets','sharedassets*.assets','globalgamemanagers.assets'):
    for g in __import__('glob').glob(r'C:\RebornRec\port2018\game\**\\'+q,recursive=True)+__import__('glob').glob(r'C:\RebornRec\port2018\game_golf\**\\'+q,recursive=True):
        for x in UnityPy.load(g).objects:
            if x.type.name=='AnimatorController': t=x.read_typetree(); G.setdefault((t['m_Name'],len(t['m_Controller']['m_LayerArray'])),t)
            elif x.type.name=='Sprite': t=x.read_typetree(); P.setdefault(t['m_Name'],[]).append(t)
for a,x in objs:
    if x.type.name!='AnimatorController': continue
    t=x.read_typetree(); g=G.get((t['m_Name'],len(t['m_Controller']['m_LayerArray']))); c=0
    if not g: print('no original for',t['m_Name']); continue
    for u,v in zip(t['m_Controller']['m_LayerArray'],g['m_Controller']['m_LayerArray']):
        for m in('m_SkeletonMask','m_BodyMask'):
            if u['data'][m]!=v['data'][m]: u['data'][m]=v['data'][m]; c+=1
    if c: t['m_ControllerSize']=max(t['m_ControllerSize'],g['m_ControllerSize']); x.save_typetree(t); print('mask back:',t['m_Name'],c)
# the converter cuts the empty margin off every picture, so menu icons came out too big and off-centre; give them their original size and centre back
c=k2=0; rc=lambda t:[t['m_RD']['textureRect'][z] for z in('x','y','width','height')]; gap=lambda u,v:max(abs(i-j) for i,j in zip(rc(u),rc(v)))
for a,x in objs:
    if x.type.name!='Sprite': continue
    t=x.read_typetree(); L=P.get(t['m_Name'])
    if not L: continue
    g=min(L,key=lambda u:gap(u,t))
    if gap(g,t)>4: k2+=1; print('picture left alone:',t['m_Name'],[round(z,1) for z in rc(t)],[round(z,1) for z in rc(g)]); continue
    n0=[t[z] for z in('m_Rect','m_Offset','m_Border','m_Pivot','m_PixelsToUnits')]+[t['m_RD']['textureRectOffset'],t['m_RD']['uvTransform']]
    for z in('m_Rect','m_Offset','m_Border','m_Pivot','m_PixelsToUnits'): t[z]=g[z]
    if gap(g,t)<=.6:
        for z in('textureRectOffset','uvTransform'): t['m_RD'][z]=g['m_RD'][z]
    else: q=t['m_RD']['textureRect']; t['m_RD']['textureRectOffset']={'x':q['x']-g['m_Rect']['x'],'y':q['y']-g['m_Rect']['y']} # trimmed a few pixels differently
    if n0!=[t[z] for z in('m_Rect','m_Offset','m_Border','m_Pivot','m_PixelsToUnits')]+[t['m_RD']['textureRectOffset'],t['m_RD']['uvTransform']]: x.save_typetree(t); c+=1
print('pictures with their margin back',c,'left alone',k2)
# our own bake photographed only the sky for the reflections (green edge on heads, pale floors); use the original's pictures (link/refl, made by refl_dump.py + ReflDecode.cs)
import array,math; z=0
def rgbm(path): # float pixels -> colour + brightness, the way the game reads it (up to 5 times white, gamma)
    v=array.array('f'); v.frombytes(open(path,'rb').read()); out=bytearray(len(v))
    for i in range(0,len(v),4):
        c=[min(5.0,max(0.0,x)**(1/2.2)) for x in v[i:i+3]]; m=max(1,math.ceil(max(c)*51)); out[i:i+4]=bytes([min(255,round(x*255*51/m)) for x in c]+[min(255,m)])
    return bytes(out)
for a,x in objs:
    if x.type.name!='Cubemap' or not getattr(a,'name','').startswith('sharedassets'): continue
    t=x.read_typetree(); q=r'C:\RebornRec\port2018\link\refl'+'\\'+{'18':'7'}.get(a.name[12:].split('.')[0],a.name[12:].split('.')[0])+'_'+t['m_Name']+'.f32'
    if t['m_LightmapFormat']!=5 or not os.path.exists(q): continue
    b=rgbm(q); assert len(b)%6==0; t['m_TextureFormat']=4; t['m_CompleteImageSize']=len(b)//6; t['image data']=b; t['m_StreamData']={'offset':0,'size':0,'path':''}; x.save_typetree(t); z+=1
print('reflections from the original:',z)
# the converter's sound format loses the first hundredth of a second (the whole pop of the confetti gun); short sounds get the game's own files back, browsers play those as they are
A={}; nn=0
for p0,_,q in os.walk(r'C:\RebornRec\port2018\ripped\ExportedProject\Assets'):
    for w in q:
        if w.endswith('.ogg'): A.setdefault(w[:-4],[]).append(p0+'\\'+w)
with open(d+r'\original.resource','wb') as w:
    for a,x in objs:
        if x.type.name!='AudioClip': continue
        t=x.read_typetree(); q=A.get(t['m_Name'],[])
        if len(q)!=1 or t['m_Length']>=10: continue
        b=open(q[0],'rb').read(); assert b[:4]==b'OggS'; r=t['m_Resource']; r['m_Source']='original.resource'; r['m_Offset']=w.tell(); r['m_Size']=len(b); w.write(b); w.write(b'\0'*(-len(b)%16)); x.save_typetree(t); nn+=1
print('sounds from the original:',nn,'%.1f MB'%(os.path.getsize(d+r'\original.resource')/1e6),'more than one file:',[k for k,v in A.items() if len(v)>1][:5])
print('sounds loaded early:',globals().get('snd',0))
open(n,'wb').write(f.save(packer='original')); print(os.path.getsize(o),os.path.getsize(n))
