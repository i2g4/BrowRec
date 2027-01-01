import os, re, collections
from common import *
A = PROJECT.replace('\\', '/') + '/Assets'
SCENES = ('main_root', 'splash_screen', 'empty', 'ProfileSelection', 'dormroom2', 'reccenter', 'Quest_additive', 'Quest_Foyer', 'Quest_Armory', 'Quest_Hallway1', 'Quest_Hallway2', 'Quest_Hallway3', 'Quest_DeadIsland', 'Quest_Hallway4', 'Quest_Library', 'Quest_Hallway5', 'Quest_Battlefield', 'Quest_Cafeteria', 'discgolf', 'Basement', 'Spotlight', 'DormBlank')
TXT = ('.unity', '.prefab', '.asset', '.mat', '.controller', '.overridecontroller', '.anim', '.mixer', '.playable', '.shadervariants', '.mask', '.fontsettings', '.physicmaterial', '.spriteatlas', '.lighting')
g2p = {}; cache = {}
def scan():
    g2p.clear()
    for d, _, fs in os.walk(A):
        for f in fs:
            if f.endswith('.meta'):
                m = re.search(r'guid: ([0-9a-f]{32})', open(os.path.join(d, f), encoding='utf8', errors='replace').read(400))
                if m: g2p[m[1]] = os.path.join(d, f[:-5]).replace('\\', '/')
def deps(p):
    if p not in cache:
        if not p.lower().endswith(TXT) or not os.path.isfile(p): cache[p] = (set(), [])
        else: t = open(p, encoding='utf8', errors='replace').read(); cache[p] = (set(re.findall(r'guid: ([0-9a-f]{32})', t)), re.findall(r'm_Script: \{fileID: (-?\d+), guid: ([0-9a-f]{32})', t))
    return cache[p]
def closure(roots):
    seen = set(roots); q = list(roots); scr = collections.Counter()
    while q:
        g, s = deps(q.pop()); scr.update(s)
        for x in g:
            p = g2p.get(x)
            if p and p not in seen: seen.add(p); q.append(p)
    return seen, scr
def scenes():
    have = {os.path.basename(p)[:-6]: p for p in g2p.values() if p.endswith('.unity')}; bad = [n for n in SCENES if n not in have]
    if bad: raise Stop('Scenes missing after unpacking: ' + ', '.join(bad))
    return [have[n] for n in SCENES]
def resources(): return [p for p in g2p.values() if '/Resources/' in p and os.path.isfile(p)]
