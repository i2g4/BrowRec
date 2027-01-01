import os, sys, json, hashlib, shutil, subprocess, time, threading, urllib.request, urllib.parse, urllib.error, re, concurrent.futures as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
DONE = os.path.join(WORK, 'done.json'); done = json.load(open(DONE)) if os.path.exists(DONE) else {}
def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as i:
        while b := i.read(1 << 20): h.update(b)
    return h.hexdigest()
def ps(script, **k):
    p = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, script)] + [x for a, b in k.items() for x in ('-' + a, b)], capture_output=True, text=True, errors='replace'); print('\n'.join('      ' + l[:200] for l in p.stdout.strip().splitlines()))
    if p.returncode: raise Stop('Changing the game code failed:\n' + p.stderr.strip()[:1500])
def wipe(d):
    d = os.path.abspath(d); assert d.startswith(WORK + os.sep), d
    if os.path.exists(d): shutil.rmtree('\\\\?\\' + d)
def check():
    if len(ROOT) > 60: raise Stop(f'The folder name is too long for Unity:\n{ROOT}\nMove BrowRec somewhere shorter, like C:\\BrowRec')
    if not ROOT.isascii(): raise Stop(f'The folder name has letters that Unity cannot handle:\n{ROOT}\nMove BrowRec somewhere simple, like C:\\BrowRec')
    b = os.path.join(ROOT, 'builds'); D = [os.path.join(p, 'Recroom_Release_Data') for p, d, _ in os.walk(b) if 'Recroom_Release_Data' in d]
    if not D: raise Stop('No game found. Put the unzipped December 2018 game in the folder "builds\\2018",\nso that you have builds\\2018\\Recroom_Release_Data')
    want = json.load(open(os.path.join(HERE, 'files.json'))); why = ''
    for d in D:
        miss = [n for n, s, h in want if not os.path.exists(os.path.join(os.path.dirname(d), n)) or os.path.getsize(os.path.join(os.path.dirname(d), n)) != s]
        if miss: why = f'{len(miss)} of {len(want)} files are missing or have another size, for example {miss[0]}'; continue
        with F.ThreadPoolExecutor(4) as x: bad = [n for (n, s, h), g in zip(want, x.map(lambda q: sha(os.path.join(os.path.dirname(d), q[0])), want)) if g != h]
        if not bad: game = os.path.dirname(d); break
        why = f'{len(bad)} files are different, for example {bad[0]}'
    else: raise Stop(f'This is not the right build. BrowRec needs the one named exactly 2018-12-07T02-26-17Z (not the 2018-12-06 one).\n{why}')
    print('      game: right build,', len(want), 'files checked'); u = unity(); print('      Unity:', u); f, t = ram(); g = shutil.disk_usage(ROOT).free / 1e9; print(f'      memory {t:.0f} GB ({f:.0f} GB free), disk {g:.0f} GB free')
    if t < 6.5: raise Stop('This PC has less than 8 GB of memory. That is not enough.')
    if g < 12 and 'build' not in done: raise Stop('Please free up some disk space first: 12 GB is needed.')
    if not signed_in(): raise Stop('Unity is not signed in yet. Open Unity 2018.1.5f1 once, sign in with a free account (Personal), then close it.')
    o = os.path.join(WORK, 'game')
    for n, s, h in want:
        q = os.path.join(o, n)
        if os.path.exists(q): continue
        os.makedirs(os.path.dirname(q), exist_ok=True)
        try: os.link(os.path.join(game, n), q)
        except OSError: shutil.copyfile(os.path.join(game, n), q)
    open(os.path.join(o, 'Recroom_Release.exe'), 'ab').close()
def unpack():
    d = os.path.join(WORK, 'project'); wipe(d); os.makedirs(d); port = 8031; api = f'http://127.0.0.1:{port}'
    class N(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a): return None
    op = urllib.request.build_opener(N, urllib.request.ProxyHandler({})); S = dict(DefaultVersion='2018.1.5f1', TargetVersion='0.0.0a0', BundledAssetsExportMode='DirectExport', ScriptContentLevel='Level2', AudioExportFormat='Default', ImageExportFormat='Png', LightmapTextureExportFormat='Yaml', SpriteExportMode='Yaml', ShaderExportMode='Dummy', TextExportMode='Parse', ScriptLanguageVersion='AutoSafe', ScriptExportMode='DllExportWithRenaming')
    def post(p, **k):
        try: c = op.open(api + p, urllib.parse.urlencode(k).encode(), timeout=1800).status
        except urllib.error.HTTPError as e: c = e.code
        if c >= 400: raise Stop(f'The unpacker answered {c} to {p}')
    p = subprocess.Popen([os.path.join(TOOLS, 'AssetRipper', 'AssetRipper.GUI.Free.exe'), '--headless', '--port', str(port), '--log-path', os.path.join(WORK, 'unpack.log')], cwd=os.path.join(TOOLS, 'AssetRipper'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); err = []; ready = []
    def talk():
        try:
            for _ in range(60):
                try: op.open(api + '/', timeout=5); break
                except urllib.error.HTTPError: break
                except OSError: time.sleep(1)
            post('/Settings/Update', **S); post('/LoadFolder', path=os.path.join(WORK, 'game')); post('/Export/UnityProject', path=d)
        except BaseException as e: err.append(e)
        ready.append(1)
    threading.Thread(target=talk, daemon=True).start(); watch(p, 'unpacking the game', 1.0, lambda: ready)
    if err: raise err[0]
    if not ready or not os.path.exists(os.path.join(PROJECT, 'Assets', 'Plugins', 'Assembly-CSharp.dll')): raise Stop('Unpacking failed. See work\\unpack.log')
    wipe(os.path.join(WORK, 'unused')); done.pop('prepare', None)
def prepare():
    begun = os.path.join(WORK, 'project', 'begun.txt')
    if os.path.exists(begun): print('      the last try stopped halfway, so the game is unpacked again'); unpack(); wipe(os.path.join(WORK, 'unused'))
    open(begun, 'w').close()
    import prepare as P; P.run()
def rename():
    import rename as N; N.run()
def code(): ps('code\\patch.ps1', Game=GDATA, Unity=unity(), Project=PROJECT, Work=WORK)
def run_unity(method, log, what, *more, until=None):
    e = dict(os.environ, EMCC_CORES='1' if SMALL else '3'); lg = os.path.join(WORK, log)
    if os.path.exists(lg): os.remove(lg)
    p = gentle(subprocess.Popen([os.path.join(unity(), 'Editor', 'Unity.exe'), '-batchmode', *more, '-quit', '-buildTarget', 'WebGL', '-projectPath', PROJECT, '-executeMethod', method, '-logFile', lg], env=e)); c = watch(p, what, .6, until); s = open(lg, encoding='utf8', errors='replace').read()
    bad = list(dict.fromkeys(l[:300] for l in s.splitlines() if re.search(r'error CS\d|^Shader error|Multiple precompiled|Error building|BuilderFailed|No valid Unity Editor license|cancelled', l)))[:12]
    for l in s.splitlines():
        if re.match(r'PORT (bake \w+ in|build |shaders|start-up|refl done|bad shader)', l): print('      ' + l[5:200])
    return c, bad
def light():
    c, bad = run_unity('PortDorm.Light', 'light.log', 'reading the project and baking the light')
    if c or bad or 'PORT bake True' not in open(os.path.join(WORK, 'light.log'), encoding='utf8', errors='replace').read(): raise Stop('Unity could not finish. See work\\light.log\n' + '\n'.join(bad))
def build():
    import rooms; rooms.after_light()
    r = os.path.join(PROJECT, 'Temp', 'emcc_arguments.resp'); D = os.path.join(LINK, 'Data'); wipe(LINK)
    if os.path.exists(r): os.remove(r)
    c, bad = run_unity('Port.Build', 'build.log', 'building the game', '-nographics', until=lambda: os.path.exists(r) and os.path.getsize(r) > 500)
    if not os.path.exists(r) or bad: raise Stop('Unity could not finish. See work\\build.log\n' + '\n'.join(bad))
    for x in ('tmp', 'out'): os.makedirs(os.path.join(LINK, x))
    a = open(r, encoding='utf8').read(); s = os.path.join(PROJECT, 'Temp', 'StagingArea', 'Data')
    for i, j in ((s + '\\linkresult_wasm\\', os.path.join(LINK, 'out') + '\\'), (s + '\\', D + '\\')):
        for z in (lambda q: q, lambda q: q.replace('\\', '/'), lambda q: q.replace('\\', '\\\\')): a = a.replace(z(i), z(j))
    if 'StagingArea' in a: raise Stop('Unexpected paths in ' + r)
    open(os.path.join(LINK, 'args.resp'), 'w', encoding='ascii', newline='').write(a); shutil.move(s, D); o = os.path.join(D, 'Il2CppData', 'Resources'); os.makedirs(o, exist_ok=True); n = os.path.join(D, 'Native', 'Data', 'Resources')
    for x in os.listdir(n):
        if x.endswith('.dat'): shutil.copy(os.path.join(n, x), o)
def link():
    b = os.path.join(unity(), 'Editor', 'Data', 'PlaybackEngines', 'WebGLSupport', 'BuildTools'); f = os.path.join(b, 'Emscripten_FastComp_Win'); c = os.path.join(WORK, 'cache'); o = os.path.join(LINK, 'out')
    for x in ('tmp', 'out'): wipe(os.path.join(LINK, x)); os.makedirs(os.path.join(LINK, x))
    if not os.path.exists(c): shutil.copytree(os.path.join(f, 'cache'), c)
    n = os.path.join(WORK, 'nobin')
    os.makedirs(os.path.join(n, 'bin'), exist_ok=True); shutil.copy(os.path.join(f, 'binaryen', 'bin', 'wasm.js'), os.path.join(n, 'bin'))
    e = dict(os.environ, EM_CONFIG=os.path.join(b, 'emscripten.config'), LLVM=f, NODE=os.path.join(unity(), 'Editor', 'Data', 'Tools', 'nodejs', 'node.exe'), EMSCRIPTEN=os.path.join(b, 'Emscripten'), EMSCRIPTEN_TMP=os.path.join(LINK, 'tmp'), EM_CACHE=c, EMSCRIPTEN_NATIVE_OPTIMIZER=os.path.join(f, 'optimizer.exe'), BINARYEN=n, EMCC_SKIP_SANITY_CHECK='1', EMCC_WASM_BACKEND='0', EM_EXCLUSIVE_CACHE_ACCESS='1', EMCC_CORES=CORES, BINARYEN_CORES='2' if SMALL else '4'); e.pop('EMCC_DEBUG', None)
    with open(os.path.join(LINK, 'link.log'), 'w') as g: watch(gentle(subprocess.Popen([os.path.join(b, 'Emscripten_Win', 'python', '2.7.5.3_64bit', 'python.exe'), '-E', os.path.join(b, 'Emscripten', 'emcc'), '@' + os.path.join(LINK, 'args.resp')], cwd=LINK, env=e, stdout=g, stderr=g)), 'turning the code into web code, part 1', .5)
    if not os.path.exists(o + '\\build.wasm'):
        if not os.path.exists(o + '\\build.asm.js'): raise Stop('Making the web code failed. See work\\link\\link.log')
        y = os.path.join(WORK, 'binaryen'); x = y + '\\asm2wasm.exe'
        if not os.path.exists(x):
            shutil.copytree(os.path.join(f, 'binaryen', 'bin'), y, dirs_exist_ok=True); z = bytearray(open(x, 'rb').read()); h = int.from_bytes(z[0x3c:0x40], 'little'); assert z[h + 24:h + 26] == b'\x0b\x02'; z[h + 96:h + 104] = (512 << 20).to_bytes(8, 'little'); open(x, 'wb').write(z)
        with open(os.path.join(LINK, 'wasm.log'), 'w') as g: watch(gentle(subprocess.Popen([x, o + '\\build.asm.js', '--total-memory=1073741824', '-O3', f'--mem-init={o}\\build.js.mem', '--mem-base=1024', '--wasm-only', f'--symbolmap={o}\\build.js.symbols', '-o', o + '\\build.wasm'], env=e, stdout=g, stderr=g)), 'turning the code into web code, part 2', .5)
    if not os.path.exists(o + '\\build.wasm') or os.path.getsize(o + '\\build.wasm') < 10**6: raise Stop('Making the web code failed. See work\\link\\wasm.log')
def finish():
    for s in ('light.py', 'pack.py'):
        p = subprocess.run([sys.executable, '-W', 'ignore', '-I', os.path.join(HERE, s)], capture_output=True, text=True, encoding='utf8', errors='replace'); open(os.path.join(WORK, s[:-3] + '.txt'), 'w', encoding='utf8').write(p.stdout + p.stderr)
        if p.returncode: raise Stop(f'The last step failed ({s}):\n' + p.stderr[-1500:])
STEPS = [('check', 'Checking the game, Unity and this PC', check, 1), ('unpack', 'Unpacking the game', unpack, 0), ('prepare', 'Preparing the project', prepare, 0), ('rename', 'Changing the name and logo to BrowRec', rename, 0), ('code', 'Changing the code so it works in a browser', code, 0), ('light', 'Baking the light (Unity)', light, 0), ('build', 'Building the game (Unity)', build, 0), ('link', 'Making the web code', link, 0), ('finish', 'Finishing touches', finish, 0)]
def main():
    os.makedirs(WORK, exist_ok=True); t0 = time.time(); redo = sys.argv[1] if len(sys.argv) > 1 else None
    if redo:
        for n in [s[0] for s in STEPS][[s[0] for s in STEPS].index(redo):]: done.pop(n, None)
    print('\n  BrowRec converter: Dorm Room, Rec Center, Golden Trophy, Disc Golf Lake, Create Room and playing with others\n')
    if done and done.get('rooms') != ROOMS: print('  This version has more rooms than the one you made, so the game is made again.\n'); done.clear()
    done['rooms'] = ROOMS
    for i, (n, text, f, always) in enumerate(STEPS, 1):
        if n in done and not always: print(f'  [{i}/{len(STEPS)}] {text}: already done'); continue
        print(f'  [{i}/{len(STEPS)}] {text}'); t = time.time(); f(); [done.pop(q[0], None) for q in STEPS[i:] if not always]; done[n] = round(time.time() - t); json.dump(done, open(DONE, 'w'))
    print(f'\n  Done in {(time.time() - t0) / 60:.0f} minutes.' + ('' if AGAIN != 'Convert.bat' else ' Double-click Play.bat to play alone, or Play Online.bat to play with others!') + '\n')
if __name__ == '__main__':
    try: main()
    except Stop as e: print(f'\n  STOPPED\n  ' + str(e).replace('\n', '\n  ') + '\n'); sys.exit(1)
    except KeyboardInterrupt: print('\n  Stopped. Start ' + AGAIN + ' again to go on.\n'); sys.exit(1)
