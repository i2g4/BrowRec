import os, re, math, struct, uuid
from common import *
A = PROJECT.replace('\\', '/') + '/Assets/'; Q = 'Activities/Quest/Campaigns/Goblin_1/Scenes/'
QUEST = {18: 'Foyer', 19: 'Armory', 20: 'Hallway1', 21: 'Hallway2', 22: 'Hallway3', 23: 'DeadIsland', 24: 'Hallway4', 25: 'Library', 26: 'Hallway5', 27: 'Battlefield', 28: 'Cafeteria'}
GOLF = 'Activities/DiscGolf/Maps/Discgolf/discgolf.unity'; MAKER = 'Activities/Basement/Scene/Basement.unity'; DORM = 'Activities/Dormroom/Scenes/dormroom2.unity'; LOGIN = 'Activities/ProfileSelection/Scene/ProfileSelection.unity'
def rd(p): return open(A + p, encoding='utf8', errors='surrogateescape', newline='').read().replace('\r\n', '\n')
def wr(p, s): os.makedirs(os.path.dirname(A + p), exist_ok=True); open(A + p, 'w', encoding='utf8', errors='surrogateescape', newline='\n').write(s)
def gid(p): return re.search(r'guid: (\w+)', open(A + p + '.meta', encoding='utf8').read())[1]
def blocks(s): p = re.split(r'(?m)^(?=--- !u!)', s); return p[0], p[1:]
def names(B): return {re.match(r'--- !u!1 &(\d+)', b)[1]: re.search(r'm_Name: ?(.*)', b)[1].strip().strip("'") for b in B if b.startswith('--- !u!1 &')}
def owner(b, N): m = re.search(r'm_GameObject: \{fileID: (\d+)', b); return N.get(m[1], '') if m else ''
def modes(p, stay):
    head, B = blocks(rd(p)); ix = {re.match(r'--- !u!\d+ &(\d+)', b)[1]: b for b in B}; out = set(); par = []
    for k, b in ix.items():
        if 'modeName:' in b and not stay(b):
            go = re.search(r'm_GameObject: \{fileID: (\d+)', b)[1]; c = re.findall(r'component: \{fileID: (\d+)', ix[go]); t = [x for x in c if x != k][0]; assert len(c) == 2 and 'm_Children: []' in ix[t]
            par.append((re.search(r'm_Father: \{fileID: (\d+)', ix[t])[1], t)); out |= {go, k, t}
    for f, t in par: ix[f] = re.sub(r'm_Children:(\n  m_Father)', r'm_Children: []\1', ix[f].replace(f'  - {{fileID: {t}}}\n', ''))
    wr(p, head + ''.join(re.sub(r'\{fileID: (\d+)\}', lambda m: '{fileID: 0}' if m[1] in out else m[0], b) for k, b in ix.items() if k not in out)); return len(par)
def fog():
    import UnityPy; g = lambda x: '%.7g' % x; n = 0
    for lv, r in QUEST.items():
        p = f'{Q}RoomScenes/Quest_{r}.unity'; s = rd(p)
        for o in UnityPy.load(os.path.join(GDATA, f'level{lv}')).objects:
            if o.type.name != 'MonoBehaviour': continue
            b = o.get_raw_data()
            if len(b) != 212 or struct.unpack_from('<iq', b, 16) != (1, 3400): continue
            room = struct.unpack_from('<iq', b, 32)[1]; w = struct.unpack_from('<42i', b, 44); f = struct.unpack_from('<42f', b, 44)[32:]
            m = re.search(r'--- !u!114 &%d\n(?:(?!--- ).*\n)*' % o.path_id, s); q = m[0].rstrip('\n').split('\n'); assert 'fileID: -1361261758,' in m[0], r; q = q[:[i for i, x in enumerate(q) if 'm_EditorClassIdentifier' in x][0] + 1]
            q += [f'  room: {{fileID: {room}}}', f'  hasCustomLightingSettings: {w[0]}', f'  hasCustomFogSettings: {w[32]}', '  customFogSettings:', f'    fog: {w[33]}', f'    fogMode: {w[34]}', f'    fogColor: {{r: {g(f[3])}, g: {g(f[4])}, b: {g(f[5])}, a: {g(f[6])}}}', f'    fogStartDistance: {g(f[7])}', f'    fogEndDistance: {g(f[8])}', f'    fogDensity: {g(f[9])}']
            s = s[:m.start()] + '\n'.join(q) + '\n' + s[m.end():]; n += 1
        wr(p, s)
    return n
def screens():
    dll = re.search(r'guid: (\w+)', open(A + 'Plugins/RecRoomCode.dll.meta', encoding='utf8').read())[1]; M = 'MonoBehaviour/'; ids = []
    move = lambda n: f'\n    Animation: {{fileID: 11400000, guid: {gid(M + n + ".asset")}, type: 2}}\n    FadeInTime: 0.2\n    FadeOutTime: 0.2\n    LoopFadeTime: 0.2\n    PlaySpeed: 1\n    IsMirrored: 0'
    for name, cls, body in (('PlayerDeathScreenController', 1930256750, '  deadAnimation:' + move('Screens_Emotes_Sad_01') + '\n  walkSpeedMultiplier: 0.5'),
        ('ReviveTeammateScreenController', -1780471194, '  highFiveReviveAnimation:' + move('Screens_FistBump_Accept') + '\n  handshakeReviveAnimation:' + move('Screens_FistBump_WaitLoop') + '\n  maxReviveDistance: 1\n  walkSpeedMultiplier: 0\n  tooltipHeight: 1')):
        g = uuid.uuid5(uuid.NAMESPACE_URL, 'browrec/' + name.lower()).hex; ids.append(g)
        wr(M + name + '.asset', f'%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_PrefabParentObject: {{fileID: 0}}\n  m_PrefabInternal: {{fileID: 0}}\n  m_GameObject: {{fileID: 0}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {{fileID: {cls}, guid: {dll}, type: 3}}\n  m_Name: {name}\n  m_EditorClassIdentifier: \n{body}\n')
        wr(M + name + '.asset.meta', f'fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: 11400000\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')
    p = Q + 'Quest_additive.unity'; s, n = re.subn(r'(  screenControllers:\n)  - \{.*\}\n  - \{.*\}\n', lambda m: m[1] + ''.join(f'  - {{fileID: 11400000, guid: {g}, type: 2}}\n' for g in ids), rd(p)); assert n == 1, n; wr(p, s)
class Sc:
    def __init__(s, p):
        t = rd(p); s.head, L = blocks(t); s.B = {}
        for b in L: m = re.match(r'--- !u!(\d+) &(\d+)([^\n]*)\n', b); s.B[m[2]] = [m[1], b[m.end():], m[3]]
        s.N = {k: re.search(r'm_Name: ?(.*)', b[1])[1].strip().strip("'") for k, b in s.B.items() if b[0] == '1'}; s.C = {k: re.findall(r'component: \{fileID: (\d+)', b[1]) for k, b in s.B.items() if b[0] == '1'}
        s.T = {g: next(c for c in cs if s.B[c][0] in ('4', '224')) for g, cs in s.C.items()}; s.G = {t: g for g, t in s.T.items()}
    def dad(s, t): return re.search(r'm_Father: \{fileID: (\d+)', s.B[t][1])[1]
    def tree(s, g):
        r = [g]
        for k in re.findall(r'- \{fileID: (\d+)', re.search(r'm_Children:(.*?)m_Father', s.B[s.T[g]][1], re.S)[1]): r += s.tree(s.G[k])
        return r
    def one(s, n): r = [g for g in s.N if s.N[g] == n]; assert len(r) == 1, (n, len(r)); return r[0]
    def drop(s, g):
        t = s.T[g]; d = s.dad(t); gone = {y for x in s.tree(g) for y in (x, *s.C[x])}
        if d != '0': s.B[d][1] = s.B[d][1].replace(f'  - {{fileID: {t}}}\n', '')
        for x in gone: del s.B[x]
        for x in [x for x in s.N if x in gone]: del s.N[x], s.C[x]; s.G.pop(s.T.pop(x))
        return gone
    def put(s, t, what, v): s.B[t][1] = re.sub(rf'm_{what}: .*', f'm_{what}: {{{v}}}', s.B[t][1])
def write(p, out, where):
    out = re.sub(r'reflectionProbes:\n    - \{fileID: 0\}\n', 'reflectionProbes: []\n', out)
    out = re.sub(r'    availableMoods:\n(?:    - .*\n)+    defaultMood: .*\n', '    availableMoods: []\n    defaultMood: {fileID: 0}\n', out).replace('overrideFarClip: 1', 'overrideFarClip: 0').replace('overrideShadowDistance: 1', 'overrideShadowDistance: 0')
    out = out.replace('Hanging out in the Maker Room', 'Hanging out in ' + where).replace('In the Maker Room with you', 'In ' + where + ' with you')
    ids = re.findall(r'^--- !u!\d+ &(\d+)', out, re.M); bad = {x for x in re.findall(r'\{fileID: (\d+)\}', out)} - set(ids) - {'0'}; assert len(ids) == len(set(ids)) and not bad, sorted(bad)[:9]; wr(p, out); n = p.split('/')[-1][:-6]
    wr(p + '.meta', f'fileFormatVersion: 2\nguid: {uuid.uuid5(uuid.NAMESPACE_URL, "browrec/" + n.lower()).hex}\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')
def slot(old, scene, name, most):
    f = 'Resources/AGRoomRuntimeConfig.asset'; s = rd(f)
    if f'  - Name: {name}\n' in s: return
    i = s.index(f'  - Name: {old}\n'); j = min(x for x in (s.find('  - Name:', i + 9), s.find('\n  Rooms:', i) + 1, len(s)) if x > 0); n = s[i:j]
    for a, b in ((f'Name: {old}', f'Name: {name}'), ('SceneName: ' + old.replace(' ', ''), 'SceneName: ' + scene), ('MaxPlayers: 1', f'MaxPlayers: {most}'), ('ReleaseStatus: 0', 'ReleaseStatus: 2'), ('EmptyOnSandboxClone: 1', 'EmptyOnSandboxClone: 0')): assert n.count(a) == 1, (old, a); n = n.replace(a, b)
    wr(f, s[:i] + n + s[j:])
def pasted(new, off, lost): return lambda b: re.sub(r'\{fileID: (\d+)\}', lambda r: '{fileID: %d}' % (int(r[1]) + off) if r[1] in new else (r[0] if r[1] == '0' else (lost.append(r[1]), '{fileID: 0}')[1]), b)
def spotlight():
    m = Sc(MAKER); p = Sc(LOGIN); gone = set()
    for g in [g for g in m.N if m.N[g].startswith('[Sandbox_') or m.N[g] == '[BasementLighting]']:
        if g in m.N: gone |= m.drop(g)
    sp = sorted(g for g in m.N if m.N[g].startswith('DefaultSpawnPoint')); assert len(sp) == 8; at = lambda x, y, z: f'x: {x}, y: {y}, z: {z}'
    for i, g in enumerate(sp):
        a = math.pi * (1 + i / 7); x, z = 2.6 * math.cos(a), .5 + 2.6 * math.sin(a); yaw = math.atan2(-x, .5 - z); m.put(m.T[g], 'LocalPosition', at(round(x - 24.860367, 4), .05, round(z - 18.952658, 4))); m.put(m.T[g], 'LocalRotation', f'x: 0, y: {math.sin(yaw / 2):.6f}, z: 0, w: {math.cos(yaw / 2):.6f}')
    m.put(m.T[m.one('TeleportFloor')], 'LocalPosition', at(0, -.5, 0)); off = max(map(int, m.B)) + 1000; new = {}; par = p.dad(p.T[p.one('Spotlight')]); xyz = lambda t: [float(v) for v in re.findall(r'[xyz]: (-?[\d.eE-]+)', re.search(r'm_LocalPosition: (.*)', p.B[t][1])[1])]; q = xyz(par)
    for n in ('Spotlight', 'Floor', '[StageLight]', 'Reflection Probe'):
        g = p.one(n); t = p.T[g]
        if p.dad(t) == par: p.put(t, 'LocalPosition', at(*[round(a + b, 6) for a, b in zip(xyz(t), q)]))
        p.put(t, 'Father', 'fileID: 0')
        for x in p.tree(g):
            for k in (x, *p.C[x]): new[k] = p.B[k]
    lost = []; mv = pasted(new, off, lost); out = m.head
    for k, (c, b, e) in m.B.items():
        if c in ('104', '157'): b = re.sub(r'm_Sun: \{fileID: .*', 'm_Sun: {fileID: 0}', next(v[1] for v in p.B.values() if v[0] == c))
        out += f'--- !u!{c} &{k}{e}\n' + re.sub(r'\{fileID: (\d+)\}', lambda r: '{fileID: 0}' if r[1] in gone else r[0], b).replace('friendlyName: Maker Room', 'friendlyName: Spotlight')
    for k, (c, b, e) in new.items(): out += f'--- !u!{c} &{int(k) + off}{e}\n{mv(b)}'
    write('Activities/Spotlight/Scene/Spotlight.unity', out, 'the Spotlight room'); slot('Art Testing', 'Spotlight', 'Spotlight', 40)
def dormblank():
    d = Sc(DORM); m = Sc(MAKER); gone = set()
    for n in ('Systems', '[Menu_DormRoomMirrorAvatarEditMenu]', '[Menu_DormChangingRoomMirror]', '[CommunityBoard]', 'MessageBoard', 'MessageBoardPosters', 'FAQButton', 'PrivacyPolicyButton', 'ReRunTutorialButton', 'TeachableMoments', '[NewUserExperience]', '[PerfCam]', '[Dart]', '[Dart] (1)', 'MirrorHolder', 'BulletinBoard', '[OutfitDrawerMenu]', 'DrawerAttentionPoint'): gone |= d.drop(d.one(n))
    for g in d.tree(d.one('[DormOutfitHanger]_drawer')):
        for c in list(d.C[g]):
            if d.B[c][0] in ('114', '54', '95', '82'): del d.B[c]; gone.add(c); d.C[g].remove(c); d.B[g][1] = d.B[g][1].replace(f'  - component: {{fileID: {c}}}\n', '')
    off = max(map(int, d.B)) + 1000; new = {}; free = [max(int(x) for v in d.B.values() for x in re.findall(r'viewIdField: (\d+)', v[1]))]
    for n in ('[RoleManager]', '[GameManager]', '[Basement_SceneManager]', 'Killzone', 'FieldBounds'):
        g = m.one(n); m.put(m.T[g], 'Father', 'fileID: 0')
        for x in m.tree(g):
            for k in (x, *m.C[x]): new[k] = m.B[k]
    m.put(m.T[m.one('[Basement_SceneManager]')], 'LocalPosition', 'x: 0, y: 0, z: 0'); sp = sorted(g for g in m.N if m.N[g].startswith('DefaultSpawnPoint')); assert len(sp) == 8
    for g, (x, z) in zip(sp, [(-2.965, -1.123), (-2.3, -.5), (-2.3, .4), (-1.5, -1.1), (-1.5, -.2), (-1.5, .7), (-.7, -.7), (-.7, .2)]): m.put(m.T[g], 'LocalPosition', f'x: {x}, y: 0.05, z: {z}'); m.put(m.T[g], 'LocalRotation', 'x: 0, y: 0.5716373, z: 0, w: 0.8205065')
    def view(r): free[0] += 1; return f'viewIdField: {free[0]}'
    lost = []; mv = pasted(new, off, lost); out = d.head
    for k, (c, b, e) in d.B.items(): out += f'--- !u!{c} &{k}{e}\n' + re.sub(r'\{fileID: (\d+)\}', lambda r: '{fileID: 0}' if r[1] in gone else r[0], b)
    for k, (c, b, e) in new.items(): out += f'--- !u!{c} &{int(k) + off}{e}\n' + re.sub(r'viewIdField: [1-9]\d*', view, mv(b)).replace('friendlyName: Maker Room', 'friendlyName: Dorm Room')
    v = re.findall(r'viewIdField: ([1-9]\d*)', out); assert len(v) == len(set(v)); write('Activities/DormBlank/Scene/DormBlank.unity', out, 'a Dorm Room'); slot('Animation Recording Studio', 'DormBlank', 'Empty Dorm Room', 8)
def missing():
    grey = gid('Material/Paintball_Metal_Grey_Mat.mat'); wood = gid('Material/DormRoom_BunkBedDresser_mat.mat'); k = 0
    for p in [Q + 'Quest_additive.unity'] + [f'{Q}RoomScenes/Quest_{r}.unity' for r in QUEST.values()]:
        head, B = blocks(rd(p)); N = names(B)
        for i, b in enumerate(B):
            if p.endswith('Foyer.unity') and b.startswith('--- !u!1 &') and "m_Name: '[LeaderboardProjector]'" in b: b = b.replace('m_IsActive: 1', 'm_IsActive: 0')
            if '0000000deadbeef' in b: b = re.sub(r'\{fileID: 2100000, guid: 0000000deadbeef\w+, type: \d\}', '{fileID: 2100000, guid: %s, type: 2}' % (wood if owner(b, N) == 'LadderShort' else grey), b); b = re.sub(r'\{fileID: -?\d+, guid: 0000000deadbeef\w+, type: \d\}', '{fileID: 0}', b); k += 1
            B[i] = b
        wr(p, head + ''.join(B))
    return k
def ladder():
    f = 'Activities/Dormroom/BakeMeshes/563.asset'; p = Q + 'RoomScenes/Quest_Cafeteria.unity'
    if not os.path.exists(A + f + '.meta'): return
    head, B = blocks(rd(p)); N = names(B); g = gid(f)
    for i, b in enumerate(B):
        if '\nMeshFilter:' in b[:60] and owner(b, N) == 'LadderShort': B[i] = b.replace('m_Mesh: {fileID: 0}', f'm_Mesh: {{fileID: 4300000, guid: {g}, type: 2}}')
    wr(p, head + ''.join(B))
def lake():
    n = 'Shader/Shader Forge_DistortAnim'; s = rd(n + '.shader'); assert s.count('"Shader Forge/DistortAnim"') == 1; g = uuid.uuid5(uuid.NAMESPACE_URL, 'browrec/distortanimlake').hex; wr(n + 'Lake.shader', s.replace('"Shader Forge/DistortAnim"', '"Shader Forge/DistortAnimLake"'))
    wr(n + 'Lake.shader.meta', rd(n + '.shader.meta').replace(gid(n + '.shader'), g)); f = 'Material/DiscGolf_Water_Mat.mat'; m = rd(f); assert gid(n + '.shader') in m; wr(f, m.replace(gid(n + '.shader'), g))
def after_light(): ladder(); dormblank()
def lamps():
    n = 0
    for f in os.listdir(A + 'Texture2D'):
        if f.endswith('Cookie.png.meta'): s = rd('Texture2D/' + f); wr('Texture2D/' + f, s.replace('enableMipMap: 1', 'enableMipMap: 0')); n += 1
    return n
def font():
    p = 'GameObject/_MessagesScreenItem_.prefab'; s = rd(p); f = 'm_Font: {fileID: 10102, guid: 0000000000000000e000000000000000, type: 0}'
    if f in s: wr(p, s.replace(f, 'm_Font: {fileID: 12800000, guid: %s, type: 3}' % gid('Font/FuturaT_Bold.ttf')))
def run():
    font()
    g = modes(GOLF, lambda b: 'f6f7256c-e438-4299-b99e-d20bef8cf7e0' in b); stay = {'2-Team Sandbox', '4-Team Sandbox', 'FFA Sandbox', 'Disc Golf', 'Co-op Catch'}
    m = modes(MAKER, lambda b: re.search(r'modeName: ?(.*)', b)[1].strip().strip("'") in stay); f = fog(); screens(); k = missing(); c = lamps(); lake(); spotlight(); dormblank()
    print(f'      other rooms: game modes left out {g} and {m}, mist {f}, missing pieces {k}, lamps {c}, made Spotlight and the empty Dorm Room')
