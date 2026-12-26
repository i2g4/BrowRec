"""Wait for the download, then load the build in AssetRipper and export a Unity project. Stops AssetRipper if free RAM drops below 1.2 GB."""
import ctypes, os, subprocess, sys, threading, time, urllib.parse, urllib.request
ROOT = r'C:\RebornRec\port2018'; API = 'http://127.0.0.1:8031'
class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tot', 'free', 'a', 'b', 'c', 'd', 'e')]
def free():
    m = M(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free / 2**30
low = [99.0]; stop = threading.Event()
def watch():
    while not stop.wait(1):
        f = free(); low[0] = min(low[0], f)
        if f < 1.2:
            subprocess.run(['taskkill', '/F', '/IM', 'AssetRipper.GUI.Free.exe'], capture_output=True); print('STOPPED: low memory', flush=True); os._exit(2)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
op = urllib.request.build_opener(NoRedirect)
def post(p, **k):
    t = time.time()
    try: c = op.open(API + p, urllib.parse.urlencode(k).encode(), timeout=1500).status
    except urllib.error.HTTPError as e: c = e.code
    print(p, c, round(time.time() - t), 's, lowest free RAM', round(low[0], 1), 'GB', flush=True)
log = sys.argv[1]; t0 = time.time()
while True:
    s = open(log).read()
    if 'verified' in s: break
    if time.time() - t0 > 900: sys.exit('download not finished')
    time.sleep(2)
print(s.strip().splitlines()[1:4], flush=True)
if 'verified 254 of 254' not in s: sys.exit('some files missing')
threading.Thread(target=watch, daemon=True).start()
post('/LoadFolder', path=ROOT + r'\game'); post('/Export/UnityProject', path=ROOT + r'\ripped'); stop.set()
