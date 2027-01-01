import os, re, json, glob, struct, lzma, hashlib, wave, shutil, ctypes as C
from common import *
import numpy as np
from PIL import Image
A = os.path.join(PROJECT, 'Assets').replace('\\', '/'); B = os.path.join(HERE, 'brand'); OLD = os.path.join(WORK, 'unused', 'oldname').replace('\\', '/')
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
def put(p, f):
    q = p + '.new'; f(q); os.replace(q, p)
def pictures():
    raw = lzma.decompress(open(os.path.join(B, 'pictures.bin'), 'rb').read()); k = 4 + struct.unpack_from('<I', raw)[0]; n = same = 0
    for name, old, new, w, h, r, x in json.loads(raw[4:k]):
        runs = np.frombuffer(raw, '<u4', r // 4, k); d = np.frombuffer(raw, 'u1', x, k + r); k += r + x; p = f'{A}/{name}'
        if not os.path.exists(p): raise Stop(f'A picture is missing in the project: {name}\nStart "Convert.bat unpack" to begin again.')
        if not w:
            b = open(p, 'rb').read(); s = sha(b)
            if s not in (old, new):
                e = os.path.splitext(p); p = next((q for q in sorted(glob.glob(glob.escape(re.sub(r'_\d+$', '', e[0])) + '*' + e[1])) if os.path.getsize(q) == x and sha(open(q, 'rb').read()) in (old, new)), p); b = open(p, 'rb').read(); s = sha(b)
            if s == new: same += 1; continue
            if s != old or len(b) != x: raise Stop(f'{name} is not the original file.\nStart "Convert.bat unpack" to begin again.')
            put(p, lambda q: open(q, 'wb').write((np.frombuffer(b, 'u1') ^ d).tobytes())); n += 1; continue
        with Image.open(p) as i: m = i.mode; a = np.array(i.convert('RGBA'))
        s = sha(a.tobytes())
        if s == new: same += 1; continue
        if s != old: raise Stop(f'{name} is not the original picture.\nStart "Convert.bat unpack" to begin again.')
        f = np.repeat(np.arange(len(runs)) % 2 == 1, runs); f = np.concatenate([f, np.zeros(w * h - len(f), bool)]).reshape(h, w); a[f] ^= d.reshape(4, -1).T
        if sha(a.tobytes()) != new: raise Stop(f'Changing the picture {name} went wrong.')
        put(p, lambda q: Image.fromarray(a, 'RGBA').convert(m).save(q, 'PNG')); n += 1
    print('      pictures', n, '(already done: %d)' % same if same else '')
class Sound:
    def __init__(s):
        s.d = C.WinDLL(glob.glob(os.path.join(glob.escape(TOOLS), 'lib', 'fmod_toolkit', '**', 'x64', 'fmod.dll'), recursive=True)[0]); s.y = C.c_void_p()
        s.ok(s.d.FMOD_System_Create(C.byref(s.y), C.c_uint(0x20306))); s.ok(s.d.FMOD_System_SetOutput(s.y, 2)); s.ok(s.d.FMOD_System_Init(s.y, 1, 0, None))
    def ok(s, r):
        if r: raise Stop(f'The sound reader answered {r}.')
    def load(s, p):
        o, a, c = C.c_void_p(), C.c_void_p(), C.c_void_p(); t, f, h, b, r = (C.c_int() for _ in range(5)); n, l, m = (C.c_uint() for _ in range(3)); z = C.c_float(); d = s.d
        s.ok(d.FMOD_System_CreateSound(s.y, p.encode('utf8'), 0x4100, None, C.byref(o))); s.ok(d.FMOD_Sound_GetFormat(o, C.byref(t), C.byref(f), C.byref(h), C.byref(b))); s.ok(d.FMOD_Sound_GetDefaults(o, C.byref(z), C.byref(r))); s.ok(d.FMOD_Sound_GetLength(o, C.byref(n), 4))
        s.ok(d.FMOD_Sound_Lock(o, 0, n, C.byref(a), C.byref(c), C.byref(l), C.byref(m))); v = C.string_at(a, l.value); d.FMOD_Sound_Unlock(o, a, c, l, m); d.FMOD_Sound_Release(o)
        if z.value != 44100 or f.value not in (2, 5): raise Stop(f'Unexpected sound file: {p}')
        return np.frombuffer(v, 'i2' if f.value == 2 else 'f4').reshape(-1, h.value).astype(float) / (32768 if f.value == 2 else 1)
def cut(v, get):
    a = get(v['name']); n = v['len']; o = np.zeros((n, a.shape[1])); F = 264; M = {}
    for s, e, l in v['keep']:
        e = min(e, n, len(a) - l); q = a[s + l:e + l].copy()
        if len(q) < 2 * F: continue
        if s > 0: q[:F] *= np.linspace(0, 1, F)[:, None]
        if e < n: q[-F:] *= np.linspace(1, 0, F)[:, None]
        o[s:e] += q
    for s, e, g, f in v.get('mute', []): m = np.full(e - s, float(g)); m[:f] = np.linspace(1, g, f); m[-f:] = np.linspace(g, 1, f); o[s:e] *= m[:, None]
    for s, e, d, g, f in v.get('add', []): q = a[s:e] * g; w = np.linspace(0, 1, f)[:, None]; q[:f] *= w; q[-f:] *= w[::-1]; o[d:d + len(q)] += q
    for at, n, i, k, bits in v['words']:
        y = np.zeros(n + 8192)
        for d, c, s, l, g in bits:
            if c not in M: M[c] = get(v['from'][c]).mean(1)
            y[4096 + d:4096 + d + l] += M[c][s:s + l] * np.hanning(l + 1)[:l] * g
        y = y[4096:4096 + n]; y[:i] *= np.linspace(0, 1, i); y[-k:] *= np.linspace(1, 0, k); o[at:at + n] += y[:, None]
    return np.clip(o, -.99, .99)
def voices():
    s = Sound(); L = json.load(open(os.path.join(B, 'voices.json'), encoding='utf8')); have = {}; n = 0
    def find(name): return next((p for d in ('AudioClip', 'Resources') for p in (f'{OLD}/{name}.ogg', f'{A}/{d}/{name}.ogg') if os.path.exists(p)), None)
    def get(name):
        if name not in have:
            p = find(name)
            if not p: raise Stop(f'A sound is missing in the project: {name}\nStart "Convert.bat unpack" to begin again.')
            have[name] = s.load(p)
        return have[name]
    os.makedirs(OLD, exist_ok=True); out = {v['name']: cut(v, get) for v in L}
    for name, y in out.items():
        p = next((q for d in ('AudioClip', 'Resources') for q in (f'{A}/{d}/{name}',) if os.path.exists(q + '.ogg') or os.path.exists(q + '.wav')))
        def save(q):
            with wave.open(q, 'wb') as w: w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).round().astype('<i2').tobytes())
        put(p + '.wav', save)
        if os.path.exists(p + '.ogg.meta'): os.replace(p + '.ogg.meta', p + '.wav.meta')
        if os.path.exists(p + '.ogg'): os.replace(p + '.ogg', f'{OLD}/{name}.ogg')
        n += 1
    print('      spoken lines and songs', n)
KEY = re.compile(r'^\s*(- )?(m_Text|m_text|Message|defaultMessage|[A-Za-z]*Message|Description|Title|message|description|title|Tooltip\w*|Name|FriendlyName|DisplayName): '); NAME = re.compile(r'#?(?:REC ROOM|Rec Room|RecRoom)')
def texts():
    n = 0
    for d, _, fs in os.walk(A):
        for f in fs:
            p = os.path.join(d, f)
            if not f.endswith(('.unity', '.prefab', '.asset')) or os.path.getsize(p) > 400e6: continue
            b = open(p, 'rb').read()
            if not re.search(rb'Rec Room|RecRoom|REC ROOM', b): continue
            L = b.decode('utf8', 'surrogateescape').split('\n'); on = False; c = 0
            for i, l in enumerate(L):
                if re.match(r'\s*(- )?[A-Za-z_]\w*:( |$)', l) or l.startswith('---'): on = bool(KEY.match(l)) and not re.search(r'm_TypeName|assembly|Path|https?:|/r/', l)
                if on and NAME.search(l) and not re.search(r'RecRoom[.A-Z]\w*[.,+]|Recroom-', l): L[i] = NAME.sub(lambda m: '#BrowRec' if m[0][0] == '#' else 'BROWREC' if m[0] == 'REC ROOM' else 'BrowRec', l); c += L[i] != l
            if c: put(p, lambda q: open(q, 'wb').write('\n'.join(L).encode('utf8', 'surrogateescape'))); n += c
    print('      written lines', n)
def run():
    import poster; pictures(); voices(); texts(); poster.run()
