import os, re, random, shutil, numpy as np
from PIL import Image, ImageFilter
from common import *
A = os.path.join(PROJECT, 'Assets').replace('\\', '/') + '/'; rd = lambda p: open(p, encoding='utf8', newline='').read()
def wr(p, t): open(p, 'w', encoding='utf8', newline='').write(t)
def draw(OUT):
    g = 255 - np.array(Image.open(A + 'Texture2D/Help_CodeOfConduct.png').convert('L')).astype(int); m = g > 105; H, W = m.shape
    L = np.zeros(m.shape, int); n = 0
    for y, x in zip(*np.nonzero(m)):
        if L[y, x]: continue
        n += 1; st = [(y, x)]; L[y, x] = n
        while st:
            v, u = st.pop()
            for p in range(max(v - 1, 0), min(v + 2, H)):
                for q in range(max(u - 1, 0), min(u + 2, W)):
                    if m[p, q] and not L[p, q]: L[p, q] = n; st.append((p, q))
    for _ in range(5):
        for d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            r = np.roll(L, d[1], d[0]); L = np.where((L == 0) & (g > 3), r, L)
    def cut(ids, x0=0, x1=W):
        k = np.isin(L, ids); k[:, :x0] = False; k[:, x1:] = False; a = np.where(k, g, 0); ys, xs = np.nonzero(a > 60); return Image.fromarray(a[max(ys.min() - 3, 0):ys.max() + 4, max(xs.min() - 3, 0):xs.max() + 4].astype('uint8'))
    SRC = dict(A=[40, 70, 106, 147, 170, 191], B=[102, 165], C=[28, 104, 61, 87], D=[51, 209, 45], E=[55, 75, 83, 90, 39], G=[144], H=[193, 190, 168], I=[72, 108, 131, 174], J=[66], L=[110, 160], M=[41, 149], N=[63, 85, 182, 200], O=[73, 67, 192, 194, 172], P=[50, 80, 184, 201], R=[36, 62, 167, 166], S=[82, 116, 117, 142], T=[189, 26, 202], U=[48, 54, 71, 95], V=[173, 206], X=[93], Y=[53, 135])
    G = {k: [cut([i]) for i in v] for k, v in SRC.items()}; G['F'] = [cut([96], 0, 419)]
    G['W'] = [x.transpose(Image.FLIP_TOP_BOTTOM) for x in G['M']]
    def kay():
        i = G['I'][0].resize((11, 50), 3); v = G['V'][0].resize((46, 22), 3).rotate(-90, expand=True); o = np.zeros((50, 30), int); o[:, :11] = np.array(i); o[2:48, 7:29] = np.maximum(o[2:48, 7:29], np.array(v)); return Image.fromarray(o.astype('uint8'))
    G['K'] = [kay()]
    page = np.zeros((1024, 512), int); R = random.Random(11); turn = {}
    def put(im, x, y):
        a = np.array(im); h, w = a.shape; page[y:y + h, x:x + w] = np.maximum(page[y:y + h, x:x + w], a)
    def word(t, x, y, h, gap=1, real=True):
        for c in t:
            if c == ' ': x += int(h * .36); continue
            turn[c] = turn.get(c, -1) + real; im = G[c][turn[c] % len(G[c])]; hh = h + (R.randint(-2, 2) if real else 0); w = max(6, round(im.width * hh / im.height))
            if real: put(im.resize((w, hh), 3), x, y + R.randint(-2, 2))
            x += w + gap - 4
        return x
    def bold(im, k): return im.filter(ImageFilter.MaxFilter(3)) if k else im
    def title():
        x = 122; t = [(cut([1]), 0), (cut([6]), 0), (cut([12]), 0), (cut([9]), 0), (G['R'][3], 1), (cut([5]), 0), (G['L'][1], 1), (G['S'][1], 1)]
        for im, k in t: h = 82 + R.randint(-3, 3); w = round(im.width * h / im.height * (.92 if k else 1)); put(bold(im.resize((w, h), 3), k), x, 28 + R.randint(-2, 3)); x += w - 1
    ring = cut([175]); line = cut([58])
    ROWS = [('WASD', 'WALK'), ('SPACE', 'JUMP'), ('SHIFT', 'RUN'), ('CLICK', 'USE'), ('E', 'PICK UP'), ('C', 'CHAT'), ('V', 'CHANGE VIEW'), ('T', 'HOLD TO POINT'), ('F', 'HOLD FOR EMOTES'), ('TAB', 'MENU')]
    title(); y = 162
    for k, what in ROWS:
        if len(k) == 1: put(ring.resize((52, 72), 3), 62, y - 14); im = G[k][0]; w = round(im.width * 42 / im.height); put(im.resize((w, 42), 3), 88 - w // 2, y + 1)
        else: e = word(k, 30, y - 2, 49); put(line.resize((e - 30, 11), 3), 30, y + 49)
        e = word(what, 184, y - 3, 51); y += 83
    Image.fromarray(np.stack([255 - page] * 3, -1).astype('uint8')).convert('RGBA').save(OUT)
def run():
    TEX, MAT = 'b40c0217a1f04c3d9a1e5d20c0de0001', 'b40c0217a1f04c3d9a1e5d20c0de0002'; S = A + 'Activities/LockerRoom/Scenes/reccenter.unity'; t = rd(S); nl = '\r\n' if '\r\n' in t else '\n'
    if '[Poster_BrowControls]' in t: return
    draw(A + 'Texture2D/Help_BrowControls.png'); one = lambda p: re.search(r'guid: (\w+)', rd(p))[1]; tex, mat = one(A + 'Texture2D/Help_CodeOfConduct.png.meta'), one(A + 'Material/Poster 9.mat.meta')
    wr(A + 'Texture2D/Help_BrowControls.png.meta', rd(A + 'Texture2D/Help_CodeOfConduct.png.meta').replace(tex, TEX)); wr(A + 'Material/Poster BrowControls.mat', rd(A + 'Material/Poster 9.mat').replace('m_Name: Poster 9', 'm_Name: Poster BrowControls').replace(tex, TEX)); wr(A + 'Material/Poster BrowControls.mat.meta', rd(A + 'Material/Poster 9.mat.meta').replace(mat, MAT))
    new = {'3795': '903795', '5128': '905128', '10289': '910289', '8610': '908610', '15069': '915069'}; add = ''; bad = Stop('The Rec Center looks different from what this program knows.\nStart "Convert.bat unpack" to begin again.')
    for old in new:
        b = re.search(r'--- !u!\d+ &%s\r?\n.*?(?=--- !u!|\Z)' % old, t, re.S)
        if not b: raise bad
        b = b[0]
        for a, c in new.items(): b = re.sub(r'(&|fileID: )%s\b' % a, r'\g<1>' + c, b)
        add += b
    for a, b in ((r"'\[Poster_CoC\]'", "'[Poster_BrowControls]'"), (mat, MAT), (r'm_LocalRotation: {[^}]*}', 'm_LocalRotation: {x: 0.70710677, y: -0.70710677, z: 0, w: 0}'), (r'm_LocalPosition: {[^}]*}', 'm_LocalPosition: {x: 11.1, y: 1.29, z: -0.382}'), (r'm_LocalEulerAnglesHint: {[^}]*}', 'm_LocalEulerAnglesHint: {x: 180, y: 0, z: 90}')):
        add, n = re.subn(a, b, add)
        if n != 1: raise bad
    f = re.search(r'--- !u!4 &6169\r?\n.*?(?=--- !u!)', t, re.S)[0]; g = f.replace('- {fileID: 5128}', '- {fileID: 5128}' + nl + '  - {fileID: 905128}')
    if f == g: raise bad
    wr(S + '.new', t.replace(f, g).rstrip('\r\n') + nl + add.rstrip('\r\n') + nl); os.replace(S + '.new', S); print('      controls poster in the Rec Center')
