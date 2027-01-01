import os, re, json, glob, shutil
from common import *
import assets as Q, UnityPy
A = Q.A; NOW = os.path.join(PROJECT, 'Port'); UNUSED = os.path.join(WORK, 'unused').replace('\\', '/')
rd = lambda f: open(f, encoding='utf8', errors='surrogateescape', newline='').read()
def wr(f, s): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf8', errors='surrogateescape', newline='').write(s)
def aside(p):
    d = UNUSED + p[len(A):]; os.makedirs(os.path.dirname(d), exist_ok=True)
    for e in ('', '.meta'):
        if os.path.exists(p + e): os.replace(p + e, d + e)
def code():
    man = os.path.join(GDATA, 'Managed'); pl = A + '/Plugins'; n = 0
    for f in os.listdir(pl):
        if f.endswith('.dll') and f != 'Assembly-CSharp.dll' and os.path.exists(os.path.join(man, f)) and f != 'System.Runtime.CompilerServices.Unsafe.dll': shutil.copyfile(os.path.join(man, f), f'{pl}/{f}'); n += 1
    os.replace(pl + '/Assembly-CSharp.dll', pl + '/RecRoomCode.dll'); os.replace(pl + '/Assembly-CSharp.dll.meta', pl + '/RecRoomCode.dll.meta')
    for d, _, fs in os.walk(A):
        for f in fs:
            if f.endswith(('.unity', '.prefab', '.asset', '.controller')):
                p = os.path.join(d, f); b = open(p, 'rb').read()
                if b', Assembly-CSharp' in b: open(p, 'wb').write(b.replace(b', Assembly-CSharp', b', RecRoomCode'))
    for f in ('Port', 'PortBake', 'PortCeil', 'PortRefl'): os.makedirs(A + '/Editor', exist_ok=True); shutil.copy(os.path.join(HERE, 'unity', f + '.cs'), A + '/Editor/')
    os.makedirs(A + '/Plugins/WebGL', exist_ok=True); shutil.copy(os.path.join(HERE, 'code', 'BrowNet.jslib'), A + '/Plugins/WebGL/')
    os.makedirs(A + '/PortShim', exist_ok=True); shutil.copy(os.path.join(HERE, 'code', 'PortShim.cs'), A + '/PortShim/')
    wr(A + '/PortShim/PortShim.asmdef', '{ "name": "PortShim", "references": [], "includePlatforms": [], "excludePlatforms": [] }\n')
    wr(A + '/link.xml', '<linker>\n  <assembly fullname="UnityEngine.TerrainPhysicsModule" preserve="all"/>\n  <assembly fullname="UnityEngine.TerrainModule" preserve="all"/>\n</linker>\n')
    m = os.path.join(PROJECT, 'Packages', 'manifest.json'); j = json.load(open(m, encoding='utf8'))
    for x in ('package-manager-ui', 'ads', 'analytics', 'purchasing', 'textmeshpro', 'standardevents'): j['dependencies']['com.unity.' + x] = 'exclude'
    json.dump(j, open(m, 'w', encoding='utf8'), indent=2); print('      code files', n)
def cube(o, lv):
    t = o.read_typetree(); raw = bytes(t['image data'])
    if not raw: from UnityPy.helpers.ResourceReader import get_resource_data; d = t['m_StreamData']; raw = bytes(get_resource_data(d['path'], o.assets_file, d['offset'], d['size']))
    if t['m_TextureFormat'] != 24 or t['m_Width'] != 128: return 0
    os.makedirs(NOW + '/refl', exist_ok=True); open(f"{NOW}/refl/{lv}_{t['m_Name']}.bc6", 'wb').write(raw); return 1
def lists():
    os.makedirs(NOW, exist_ok=True); env = UnityPy.load(os.path.join(GDATA, 'globalgamemanagers.assets')); L = []
    for o in env.objects:
        if o.type.name == 'MonoScript':
            t = o.read_typetree()
            if t['m_ExecutionOrder']: L.append((t['m_ExecutionOrder'], t['m_AssemblyName'], (t['m_Namespace'] + '.' if t['m_Namespace'] else '') + t['m_ClassName']))
    wr(NOW + '/order.txt', '\n'.join(f'{a}|{c}|{n}' for n, a, c in sorted(set(L)))); names = []
    for o in UnityPy.load(os.path.join(GDATA, 'globalgamemanagers')).objects:
        if o.type.name == 'ResourceManager': names = [c[0] for c in o.read_typetree()['m_Container']]
    for lv, tag in (('4', ''), ('5', '_reccenter')):
        env = UnityPy.load(os.path.join(GDATA, 'level' + lv), os.path.join(GDATA, f'sharedassets{lv}.assets')); gi = []; objs = {}; probes = []
        for o in env.objects: objs.setdefault(o.assets_file.name.lower(), {})[o.path_id] = o
        lev = objs['level' + lv]; s = [o for o in lev.values() if o.type.name == 'LightmapSettings'][0].read_typetree()
        for q in s['m_EnlightenSceneMapping']['m_Renderers']:
            k = q['renderer']['m_PathID']
            if k in lev: t = lev[k].read_typetree(); b = t['m_StaticBatchInfo']; gi.append((t['m_GameObject']['m_PathID'], b['firstSubMesh'], b['subMeshCount'], t['m_StaticBatchRoot']['m_PathID']))
        gi = sorted(set(gi)); wr(f'{NOW}/gi{tag}.txt', '\n'.join(' '.join(map(str, x)) for x in gi)); refl = 0
        for o in objs[f'sharedassets{lv}.assets'].values():
            if o.type.name == 'LightProbes': probes = o.read_typetree()['m_Data']['m_Positions']
            if o.type.name == 'Cubemap': refl += cube(o, lv)
        wr(f'{NOW}/probes{tag}.txt', '\n'.join(f"{v['x']} {v['y']} {v['z']}" for v in probes)); print('      room', 'Rec Center' if tag else 'Dorm Room', ' lit objects', len(gi), ' light points', len(probes), ' reflections', refl)
        if not (gi and probes and refl): raise Stop('Something is missing in the game files.')
    for lv in ('7', '70'):
        for o in UnityPy.load(os.path.join(GDATA, f'sharedassets{lv}.assets')).objects:
            if o.type.name == 'Cubemap': cube(o, lv)
    print('      start order', len(L))
    if not (L and names): raise Stop('Something is missing in the game files.')
    return names
OTHER = re.compile(r'arena|quest|recroyale|battleroyale|paintball|dodgeball|paddle|bowling|discgolf|disc_golf|charades|consumable|potion|crossbow|bow_|arrow|soccer|splash_store|lootchest|loottool|holotar|nodevis|node_|shape_|gizmo|dolly|sandboxset|rccar|grenade|encounter|enemy|costume|jumbotron|glider|die_|dart_|playingcard|pokerchip|pingpong|basketball|microphone|stagelight|greenscreen|flagtool|merch|reccenter|creationcontext|particleemitter|sandbox|whip|makerpen|shapecontainer|swingingaxe|snapping|imposterradio|goblin|pirate', re.I)
def slim(names):
    clean = lambda n: n.replace('[', '_').replace(']', '_'); stay = {(x if x[0] == '_' else f'_{x}_').lower() for x in open(os.path.join(HERE, 'items.txt'), encoding='utf8').read().split()}
    Q.scan(); sc = Q.scenes(); res = Q.resources(); out = {p for p in res if p.endswith('.prefab') and OTHER.search(os.path.basename(p)) and clean(os.path.basename(p)[:-7]).lower() not in stay}
    for g in [k for k, v in Q.g2p.items() if v in out]: del Q.g2p[g]
    ps = {Q.g2p[g] for f in glob.glob(os.path.join(glob.escape(PROJECT), 'ProjectSettings', '*.asset')) if 'EditorBuild' not in f for g in re.findall(r'guid: ([0-9a-f]{32})', rd(f)) if g in Q.g2p}
    sh = [p for p in Q.g2p.values() if p.lower().endswith(('.shader', '.cginc', '.shadervariants', '.compute'))]; keep = [p for p in res if p not in out]
    use, _ = Q.closure(sc + keep + list(ps) + sh); n = 0
    for p in list(Q.g2p.values()) + list(out):
        r = p[len(A):]
        if not os.path.isfile(p) or p in use or r.startswith(('/Plugins/', '/Editor/', '/PortShim/', '/link.xml')): continue
        aside(p); n += 1
    br = {clean(x): x for x in names if '[' in x}; k = 0
    for p in keep:
        r, e = os.path.splitext(p.split('/Resources/', 1)[1]); w = br.get(r.lower())
        if w and '[' not in r:
            q = ''.join(b if b in '[]' else a for a, b in zip(r, w)); base = p[:len(p) - len(r + e)]; k += 1
            for m in ('', '.meta'): os.replace(base + r + e + m, base + q + e + m)
    print(f'      left out {n} files that these rooms do not need, names restored {k}'); wr(NOW + '/scenes.txt', '\n'.join(p[len(A) - 6:] for p in sc))
def block(s):
    i = s.find('Properties'); j = s.index('{', i); d = 0
    for k in range(j, len(s)):
        d += (s[k] == '{') - (s[k] == '}')
        if d == 0: return i, k + 1
def shaders():
    n = 0; own = {os.path.basename(f).lower().replace('[', '_').replace(']', '_'): f for f in glob.glob(os.path.join(glob.escape(HERE), 'shaders', '*.shader'))}
    for f in glob.glob(glob.escape(A) + '/**/*.shader', recursive=True):
        q = own.get(os.path.basename(f).lower().replace('[', '_').replace(']', '_'))
        if not q: continue
        s = rd(f); r = rd(q); m = re.search(r'PROPERTIES([^\n]*)', r); c = m[1].split(); a, b = block(s)
        p = re.sub(r'(\w+)(\s*\("[^"]*",\s*)Vector\)', lambda x: x[1] + x[2] + ('Color)' if x[1] in c else 'Vector)'), s[a:b]); wr(f, r[:m.start()] + p + r[m.end():]); n += 1
    print('      effects rewritten', n)
def used():
    Q.scan(); Q.cache.clear(); _, scr = Q.closure(Q.scenes() + Q.resources()); wr(os.path.join(WORK, 'used.txt'), '\n'.join(f'{g} {f} {c}' for (f, g), c in scr.items())); print('      kinds of scripts used', len(scr))
def run():
    import rooms
    code(); rooms.run(); names = lists(); slim(names); shaders(); used()
