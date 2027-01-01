import os, sys, ctypes, subprocess, time
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); WORK = os.path.join(ROOT, 'work'); TOOLS = os.path.join(ROOT, 'tools')
PROJECT = os.path.join(WORK, 'project', 'ExportedProject'); LINK = os.path.join(WORK, 'link'); GDATA = os.path.join(WORK, 'game', 'Recroom_Release_Data')
sys.path.insert(0, os.path.join(TOOLS, 'lib')); sys.path.insert(1, HERE)
AGAIN = os.environ.get('BROWREC_START') or 'Convert.bat'
class Stop(Exception):
    def __str__(s): return super().__str__().replace('Convert.bat', AGAIN)
def signed_in(): return any(os.path.exists(os.path.join(os.environ.get('ProgramData', r'C:\ProgramData'), 'Unity', x)) for x in ('Unity_lic.ulf', 'Unity_v2018.x.ulf'))
def unity():
    note = os.path.join(ROOT, 'unity.txt'); L = [open(note, encoding='utf-8-sig').read().strip().strip('"')] if os.path.exists(note) else []
    pf = [os.environ.get('ProgramFiles', r'C:\Program Files'), r'C:\Program Files', 'D:\\', 'C:\\']
    for p in pf: L += [os.path.join(p, *x) for x in (('Unity', 'Hub', 'Editor', '2018.1.5f1'), ('Unity 2018.1.5f1',), ('Unity',), ('Unity2018.1.5f1',))]
    for p in L:
        if p.lower().endswith('unity.exe'): p = os.path.dirname(p)
        if os.path.basename(p).lower() == 'editor': p = os.path.dirname(p)
        d = os.path.join(p, 'Editor', 'Data')
        if os.path.exists(os.path.join(p, 'Editor', 'Unity.exe')) and version(os.path.join(p, 'Editor', 'Unity.exe')).startswith('2018.1.5'):
            if not os.path.isdir(os.path.join(d, 'PlaybackEngines', 'WebGLSupport', 'BuildTools')): raise Stop(f'Unity 2018.1.5f1 is in {p}, but its WebGL part is missing.\nInstall "WebGL Build Support" for Unity 2018.1.5f1 and try again.')
            return p
    raise Stop('Unity 2018.1.5f1 was not found.\nInstall that exact version, with "WebGL Build Support".\nAlready installed in an unusual place? Make a text file "unity.txt" next to Convert.bat with the folder in it.')
def version(f):
    v = ctypes.windll.version; n = v.GetFileVersionInfoSizeW(f, None)
    if not n: return ''
    b = ctypes.create_string_buffer(n); v.GetFileVersionInfoW(f, 0, n, b); p = ctypes.c_void_p(); l = ctypes.c_uint()
    if not v.VerQueryValueW(b, '\\', ctypes.byref(p), ctypes.byref(l)): return ''
    d = ctypes.cast(p, ctypes.POINTER(ctypes.c_uint32 * 13)).contents; return f'{d[2] >> 16}.{d[2] & 65535}.{d[3] >> 16}'
class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tot', 'free', 'a', 'b', 'c', 'd', 'e')]
def ram():
    m = M(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free / 2**30, m.tot / 2**30
SMALL = ram()[1] < 13 or os.environ.get('BROWREC_SMALL') == '1'
CORES = '1' if SMALL else '2'
ROOMS = 2
def gentle(p):
    if not SMALL: return p
    k = ctypes.WinDLL('kernel32'); k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]; k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]; h = int(p._handle)
    k.SetProcessAffinityMask(h, (1 << max(1, min(4, (os.cpu_count() or 2) // 2))) - 1); k.SetPriorityClass(h, 0x4000); return p
def kill(p): subprocess.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], capture_output=True)
def watch(p, what, least, until=None):
    t = time.time(); low = 99; said = 0
    try:
        while p.poll() is None:
            time.sleep(1); f = ram()[0]; low = min(low, f); s = int(time.time() - t)
            if until and until(): time.sleep(1); kill(p); p.wait(); break
            if f < least and not SMALL: kill(p); raise Stop(f'This PC ran out of free memory during: {what}.\nClose other programs (browser, games) and start Convert.bat again. It goes on where it stopped.')
            if s - said >= 30: said = s; print(f'      still busy: {what} ({s // 60} min {s % 60:02d} s)')
    except BaseException:
        if p.poll() is None: kill(p)
        raise
    print(f'      {what}: {(time.time() - t) / 60:.1f} min, least free memory {low:.1f} GB'); return p.returncode
