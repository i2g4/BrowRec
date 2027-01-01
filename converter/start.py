import os, sys, json, shutil, subprocess, webbrowser, winreg, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
GET = 'https://download.unity3d.com/download_unity/732dbf75922d/'; UNITY = GET + 'Windows64EditorInstaller/UnitySetup64-2018.1.5f1.exe'; WEB = GET + 'TargetSupportInstaller/UnitySetup-WebGL-Support-for-Editor-2018.1.5f1.exe'; ME = 'Start BrowRec.bat'; WANT = json.load(open(os.path.join(HERE, 'files.json'))); MARK = 'Recroom_Release_Data'
def say(t=''): print('\n'.join('  ' + l if l else '' for l in t.split('\n')))
def ask(t):
    try: return input('\n  ' + t + ' ').strip()
    except EOFError: raise Stop('Closed.')
def yes(t): return ask(t + ' (Enter = yes, n = no)').lower() not in ('n', 'no')
def pc():
    if len(ROOT) > 60 or not ROOT.isascii(): raise Stop(f'BrowRec is in a folder that Unity cannot work with:\n{ROOT}\n\nMove the whole folder somewhere short and simple, like C:\\BrowRec, and start it there.')
    t = ram()[1]; g = shutil.disk_usage(ROOT).free / 1e9; old = os.path.exists(os.path.join(WORK, 'project'))
    if t < 6.5: raise Stop(f'This PC has {t:.0f} GB of memory. Making the game needs at least 8 GB, so it would not work here.')
    need = (16 if old else 28) if SMALL else (6 if old else 18)
    if g < need: raise Stop(f'There is only {g:.0f} GB free on this drive. Free up some space first: {need} GB is needed.')
    say(f'This PC: fine ({t:.0f} GB memory, {g:.0f} GB free space)')
    if SMALL: say('It has less than 16 GB of memory, so making the game takes a lot longer. That can be hours.')
def in_folder(d):
    return sum(not os.path.isfile(os.path.join(d, n)) or os.path.getsize(os.path.join(d, n)) != s for n, s, h in WANT)
def part():
    d = os.path.join(ROOT, 'builds', '2018'); gone = sum(not os.path.exists(os.path.join(d, n)) for n, s, h in WANT); return gone if gone == in_folder(d) and gone < len(WANT) // 2 else 0
def in_zip(f):
    try:
        with zipfile.ZipFile(f) as z: L = {i.filename.replace('\\', '/'): i.file_size for i in z.infolist()}
    except (OSError, zipfile.BadZipFile, NotImplementedError): return None
    P = {n[:n.index(MARK + '/')] for n in L if MARK + '/' in n}; best = None
    for p in P:
        r = p, sum(L.get(p + n.replace('\\', '/')) != s for n, s, h in WANT); best = r if best is None or r[1] < best[1] else best
    return best
def look(p):
    if os.path.isfile(p):
        r = in_zip(p) if p.lower().endswith('.zip') else None; return [('zip', p, *r)] if r else []
    o = []; deep = p.rstrip('\\/').count(os.sep) + 4
    if os.path.basename(p.rstrip('\\/')) == MARK: p = os.path.dirname(p.rstrip('\\/'))
    for r, ds, fs in os.walk(p):
        if MARK in ds: o.append(('folder', r, '', in_folder(r)))
        ds[:] = [] if r.count(os.sep) >= deep else [d for d in ds if d != MARK and not d.startswith('.') and os.path.join(r, d) not in (WORK, TOOLS)]
        for f in fs:
            if f.lower().endswith('.zip') and os.path.getsize(os.path.join(r, f)) > 100e6: o += look(os.path.join(r, f))
    return o
def places():
    H = os.path.expanduser('~'); L = [os.path.join(H, x) for x in ('Downloads', 'Desktop', 'Documents')]
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as k:
            for n in ('{374DE290-123F-4565-9164-39C4925E467B}', 'Desktop', 'Personal'):
                try: L.append(os.path.expandvars(winreg.QueryValueEx(k, n)[0]))
                except OSError: pass
    except OSError: pass
    return [p for p in dict.fromkeys(os.path.normpath(x) for x in L) if os.path.isdir(p)]
def bring(kind, p, inside, _):
    d = os.path.join(ROOT, 'builds', '2018'); d = d if not os.path.exists(d) or in_folder(d) < len(WANT) // 2 else os.path.join(ROOT, 'builds', 'game'); z = zipfile.ZipFile(p) if kind == 'zip' else None; t = time.time()
    if z: N = {i.filename.replace('\\', '/'): i for i in z.infolist()}
    say('Copying the game (about 2.5 GB). Your own copy is not changed.')
    for i, (n, s, h) in enumerate(WANT):
        q = os.path.join(d, n); os.makedirs(os.path.dirname(q), exist_ok=True)
        if os.path.isfile(q) and os.path.getsize(q) == s: continue
        if time.time() - t > 10: t = time.time(); print(f'      {100 * i // len(WANT)}%')
        try:
            if z:
                with z.open(N[inside + n.replace('\\', '/')]) as a, open(q, 'wb') as b: shutil.copyfileobj(a, b, 1 << 20)
            else: shutil.copyfile(os.path.join(p, n), q)
        except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as e: raise Stop(f'Could not copy {n}:\n{e}\nIs the ZIP complete, and is there enough space?')
    if z: z.close()
def game():
    if any(not x[3] for x in look(os.path.join(ROOT, 'builds')) if x[0] == 'folder'): return say('Game: found, right build')
    say('Looking for your copy of the game in Downloads, Desktop and Documents...'); F = [x for p in places() + [os.path.join(ROOT, 'builds')] for x in look(p)]
    for x in [x for x in F if not x[3]]:
        say(f'Found it: {x[1]}')
        if yes('Use this one?'): return bring(*x)
    old = part(); F = [x for x in F if x[3] and not (old and os.path.abspath(x[1]).startswith(os.path.join(ROOT, 'builds')))]
    if F: say('I found Rec Room, but it is another build or not complete: ' + F[0][1])
    if old: say(f'\nThe new rooms need {old} more files from your copy of Rec Room.\nPlease use the same ZIP or folder as last time. It is the build named exactly 2018-12-07T02-26-17Z.')
    else: say('\nBrowRec needs your own copy of one Rec Room build from December 2018.\nIts name is exactly 2018-12-07T02-26-17Z. The one that starts with 2018-12-06 is a different build.\nBrowRec does not come with the game, and it cannot download it.')
    while True:
        p = ask('Drag the game folder or ZIP into this window and press Enter:').strip('"').strip()
        if not p: continue
        if not os.path.exists(p): say('I cannot find that. Try dragging it in again.'); continue
        if p.lower().endswith(('.rar', '.7z')): say('I cannot open this kind of file. Unpack it first, then drag the folder in.'); continue
        F = look(p); G = [x for x in F if not x[3]]
        if G: return bring(*G[0])
        say(f'That is Rec Room, but {min(x[3] for x in F)} of the {len(WANT)} files that BrowRec needs are missing or different.\nIt has to be the build named exactly 2018-12-07T02-26-17Z, not the one that starts with 2018-12-06.\nIs it the right one? Then download it again, and use it without mods.' if F else f'There is no Rec Room in there. The right folder has "{MARK}" in it.')
def editor():
    opened = set()
    while True:
        try: u = unity(); break
        except Stop as e:
            web = 'WebGL part is missing' in str(e); say('\nUnity 2018.1.5f1 is here, but without its WebGL part.' if web else '\nYou need Unity 2018.1.5f1. It is free, and it has to be exactly this version.')
            L = [WEB] if web else [UNITY, WEB]; new = [x for x in L if x not in opened]
            if new:
                a = ask('Press Enter to download ' + ('it' if web else 'its two parts') + ' from Unity with your browser (or drag the Unity folder in here):').strip('"').strip()
                if os.path.isdir(a): open(os.path.join(ROOT, 'unity.txt'), 'w', encoding='utf8').write(a); continue
                for x in new: webbrowser.open(x); opened.add(x); time.sleep(1.5)
            say('The page can stay white. Look in the downloads of your browser (Ctrl+J).\n' + ('Open UnitySetup-WebGL-Support and click through it. Do not change the folder.' if web else '1. Open UnitySetup64 first (600 MB) and click through it.\n2. Then open UnitySetup-WebGL-Support (140 MB) and do the same.\nDo not change the folder in either one.') + '\nNo download? Copy this into your browser:\n' + '\n'.join(L))
            p = ask('Press Enter when it is installed (or drag the Unity folder in here):').strip('"').strip()
            if p and os.path.isdir(p): open(os.path.join(ROOT, 'unity.txt'), 'w', encoding='utf8').write(p)
    started = False
    while not signed_in():
        say('\nUnity is installed, but not signed in yet.\nIt opens now. Sign in with a free account (Personal), then close Unity.')
        if not started: subprocess.Popen([os.path.join(u, 'Editor', 'Unity.exe')]); started = True
        ask('Press Enter when that is done:')
    say('Unity: fine')
def convert():
    say('\nEverything is ready. Now the game gets turned into a web page. This happens only once.\n' + ('Your PC has less than 16 GB of memory, so this can take hours. Windows uses your disk as extra memory.\nClose everything else, plug in your laptop, and let it run. If it stops, start it again: it goes on where it was.' if SMALL else 'It takes about an hour on a fast PC, and longer on a slower one.\nClose your browser and your games, because it needs a lot of memory.')); ask('Press Enter to start:')
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    e = dict(os.environ, BROWREC_START=ME)
    for f in ('get_tools.py', 'convert.py'):
        if subprocess.run([sys.executable, '-W', 'ignore', '-I', os.path.join(HERE, f)], env=e).returncode: sys.exit(1)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
def ready():
    try: d = json.load(open(os.path.join(WORK, 'done.json')))
    except (OSError, ValueError): return False
    if 'finish' not in d or not os.path.exists(os.path.join(ROOT, 'site', 'public', 'Build', 'out.json')): return False
    if d.get('rooms') == ROOMS: return True
    say('This version has more rooms: Golden Trophy, Disc Golf Lake, and Create Room with the Maker Room,\nan empty Dorm Room and Spotlight. To get them, your PC has to make the game one more time.'); return not yes('Do that now?')
def play():
    known = os.path.exists(os.path.join(ROOT, 'online', 'key.txt')); say('\n1 = play with others' + ('' if known else ' (needs a code from the BrowRec Discord)') + '\n2 = play alone')
    while (a := ask('Type 1 or 2 and press Enter:')) not in ('1', '2'): pass
    c = [os.path.join('online', 'client.py'), '8081', 'https://server.browrec.workers.dev', os.path.join('online', 'key.txt'), '', '--open'] if a == '1' else [os.path.join('site', 'serve.py')]
    subprocess.run([sys.executable, '-I'] + c, cwd=ROOT)
def main():
    say('\nBrowRec\n')
    if not ready(): pc(); game(); editor(); convert()
    play()
if __name__ == '__main__':
    try: main()
    except Stop as e: say('\nSTOPPED\n' + str(e) + f'\n\nWhen that is fixed, double-click "{ME}" again.\n'); sys.exit(1)
    except KeyboardInterrupt: say(f'\nStopped. Double-click "{ME}" to go on.\n'); sys.exit(1)
