import sys, os, re, json, time, threading, socket, ssl, http.client, webbrowser, urllib.parse as U
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OPEN = '--open' in sys.argv; A = [x for x in sys.argv[1:] if x != '--open'] + [''] * 4
PORT = int(A[0] or 8081); WORLD = U.urlsplit(A[1] or 'http://localhost:8090'); KEYFILE = os.path.abspath(A[2] or os.path.join(HERE, 'key.txt')); FIRST = A[3]
PUBLIC = os.path.join(ROOT, 'site', 'public'); BUILD = os.path.join(ROOT, 'site', 'stage', 'Build'); BUILD = BUILD if os.path.exists(os.path.join(BUILD, 'out.json')) else os.path.join(PUBLIC, 'Build'); LOG = open(re.sub(r'\.txt$', '', KEYFILE) + '.log', 'w', buffering=1, encoding='utf8')
SAFE = WORLD.scheme == 'https'; NET = (WORLD.hostname, WORLD.port or (443 if SAFE else 80)); SSL = ssl.create_default_context() if SAFE else None; keylock = threading.Lock(); alive = {'at': 0, 'is': b''}
if not SAFE and WORLD.hostname not in ('localhost', '127.0.0.1'): raise SystemExit('A server on the internet must start with https://')
PLACES = {'76d98498-60a1-430c-ab76-b54a29b7a163': 'dormroom', 'cbad71af-0831-44d8-b8ef-69edafa841f6': 'reccenter', '91e16e35-f48f-4700-ab8a-a1b79e50e51b': 'goldentrophy', 'f6f7256c-e438-4299-b99e-d20bef8cf7e0': 'discgolflake', 'a75f7547-79eb-47c6-8986-6767abcb4f92': 'makerroom', 'a95c349c-0f96-4c2d-a4c8-4969ffa8ea44': 'emptydormroom', '42699ed2-0c1b-4f3d-93a2-ce01dfce7a79': 'spotlight'}
def rooms():
    try: return set(open(os.path.join(BUILD, 'rooms.txt'), encoding='ascii').read().lower().split())
    except OSError: return set(PLACES.values())
def have(body):
    try: b = json.loads(body) if body[:1] == b'{' else dict(U.parse_qsl(body.decode('utf8')))
    except ValueError: return True
    n = str(b.get('RoomName') or '').lower(); mine = rooms()
    if not n or n in PLACES.values(): return not n or n in mine
    try:
        r = ask('GET', '/ext/api.local/api/rooms/v2/name/' + U.quote(n, safe=''))[1]; d = ask('GET', '/ext/api.local/api/rooms/v4/details/%d' % r['RoomId'])[1]; return all(PLACES.get(x['RoomSceneLocationId']) in mine for x in d['Scenes'])
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException): return True
def key():
    try: return open(KEYFILE, encoding='ascii').read().strip()
    except OSError: return ''
def keep(k):
    with keylock: open(KEYFILE + '.new', 'w', encoding='ascii').write(k); os.replace(KEYFILE + '.new', KEYFILE)
def line(): return http.client.HTTPSConnection(*NET, timeout=30, context=SSL) if SAFE else http.client.HTTPConnection(*NET, timeout=30)
def ask(how, path, d=None):
    c = line()
    try: c.request(how, path, json.dumps(d) if d is not None else None, {'Authorization': 'BrowRec ' + key(), 'Content-Type': 'application/json', 'User-Agent': 'BrowRec'}); r = c.getresponse(); return r.status, json.loads(r.read() or b'{}')
    finally: c.close()
def page(name): return open(os.path.join(HERE, name), encoding='utf8').read()
def game(owner):
    d = open(os.path.join(PUBLIC, 'index.html'), encoding='utf8').read(); d = d.replace('<style>', '<script>' + page('lost.js') + '</script><style>', 1)
    f = os.path.join(HERE, 'patch_%d.js' % os.path.getsize(os.path.join(BUILD, 'out.wasm.code.unityweb')))
    if os.path.exists(f): d = d.replace('<head>', '<head><script>' + open(f, encoding='utf8').read() + '</script>', 1)
    return d.replace('<div id="bar"', '<a href="/players" target="_blank" style="color:#ff8a3d">Codes and players</a><div id="bar"', 1) if owner else d
class C(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'; extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.wasm': 'application/wasm', '.js': 'text/javascript', '.json': 'application/json', '.unityweb': 'application/octet-stream'}
    def __init__(s, *a): s.up = None; super().__init__(*a, directory=PUBLIC)
    def setup(s):
        super().setup(); o = s.wfile; w = o.write
        class Bites:
            def __getattr__(t, n): return getattr(o, n)
            def write(t, b):
                b = memoryview(b)
                for i in range(0, len(b), 16384): w(b[i:i + 16384])
                return len(b)
        s.wfile = Bites()
    def finish(s):
        if s.up: s.up.close()
        super().finish()
    def mine(s):
        here = (f'localhost:{PORT}', f'127.0.0.1:{PORT}'); o = s.headers.get('Origin'); good = s.headers.get('Host', '') in here and (not o or o in ['http://' + x for x in here]) and (s.command == 'GET' or bool(o))
        if not good: s.close_connection = True; s.send_error(403)
        return good
    def give(s, d, kind='application/json', code=200):
        d = d if isinstance(d, bytes) else d.encode(); s.send_response(code); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(d))); s.end_headers(); s.wfile.write(d)
    def html(s, d): s.give(d, 'text/html; charset=utf-8')
    def pass_on(s, body=None):
        h = {k: v for k, v in s.headers.items() if k.lower() in ('content-type', 'accept')}; h['Authorization'] = 'BrowRec ' + key(); h['User-Agent'] = 'BrowRec'
        for go in (1, 2):
            old = s.up is not None
            if not old: s.up = line()
            try: s.up.request(s.command, s.path, body, h); r = s.up.getresponse(); d = r.read(); break
            except (OSError, http.client.HTTPException):
                s.up.close(); s.up = None
                if not old or go == 2: return s.give('{}', code=502)
        if r.will_close: s.up.close(); s.up = None
        if r.status == 200 and re.match(r'/ext/api\.local/api/rooms/v\d/(hot|baserooms|search)', s.path):
            try: l = json.loads(d); d = json.dumps([x for x in l if x['Name'].lower() not in set(PLACES.values()) - rooms()]).encode() if isinstance(l, list) else d
            except (ValueError, KeyError, TypeError, AttributeError): pass
        if s.path == '/mp/alive': alive.update({'at': time.time(), 'is': d} if r.status == 200 else {'at': 0})
        if r.status == 404 and s.path.startswith('/ext/img.local/'): return s.give(open(os.path.join(ROOT, 'site', 'profile.png'), 'rb').read(), 'image/png')
        s.give(d, r.headers.get('Content-Type', 'application/json'), r.status)
    def picture(s):
        f = os.path.join(HERE, 'pictures', os.path.basename(U.unquote(s.path.split('?')[0])).split('.')[0] + '.jpg')
        if s.path.startswith('/ext/img.local/') and re.fullmatch(r'\w+\.jpg', os.path.basename(f)) and os.path.exists(f): s.give(open(f, 'rb').read(), 'image/jpeg'); return True
    def tunnel(s):
        s.close_connection = True
        try: u = socket.create_connection(NET, 15); u = SSL.wrap_socket(u, server_hostname=WORLD.hostname) if SAFE else u
        except OSError: return s.send_error(502)
        u.settimeout(None); u.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); s.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        keep_ = ('upgrade', 'connection', 'sec-websocket-key', 'sec-websocket-version'); head = [f'GET {s.path} HTTP/1.1', f'Host: {WORLD.netloc}', f'Origin: {WORLD.scheme}://{WORLD.netloc}', 'Authorization: BrowRec ' + key()] + [f'{k}: {v}' for k, v in s.headers.items() if k.lower() in keep_]
        def back():
            try:
                while True:
                    b = u.recv(65536)
                    if not b: break
                    s.connection.sendall(b)
            except OSError: pass
            for x in (u, s.connection):
                try: x.shutdown(socket.SHUT_RDWR)
                except OSError: pass
        try:
            u.sendall(('\r\n'.join(head) + '\r\n\r\n').encode()); t = threading.Thread(target=back, daemon=True); t.start()
            while True:
                b = s.rfile.read1(65536)
                if not b: break
                u.sendall(b)
        except OSError: pass
        try: u.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        t.join(5); u.close(); alive['at'] = 0
    def do_GET(s):
        if not s.mine(): return
        p = s.path.split('?')[0]
        if p.startswith('/photon/') or p == '/live': return s.tunnel()
        if p == '/mp/alive' and time.time() - alive['at'] < 15: return s.give(alive['is'], 'text/plain')
        if s.picture(): return
        if p.startswith('/ext/') or p in ('/mp/alive', '/account/me', '/admin/page'): return s.pass_on()
        if p in ('/', '/index.html', '/players'):
            try: code, me = ask('GET', '/account/me') if key() else (401, {})
            except (OSError, ValueError, http.client.HTTPException): return s.html(page('signin.html').replace('<body>', '<body class="off">'))
            if code != 200 or me.get('state') != 'in': return s.html(page('signin.html'))
            if p == '/players': return s.html(page('players.html')) if me['owner'] else s.send_error(404)
            return s.html(game(me['owner']))
        super().do_GET()
    def do_POST(s):
        if not s.mine(): return
        try: n = int(s.headers.get('Content-Length') or 0)
        except ValueError: n = -1
        if not 0 <= n <= 20_000_000 or s.headers.get('Transfer-Encoding'): s.close_connection = True; return
        b = s.rfile.read(n); p = s.path.split('?')[0]
        if re.fullmatch(r'/ext/api\.local/api/gamesessions/v\d/joinroom', p) and not have(b): return s.give(json.dumps({'Result': 20, 'GameSession': None, 'RoomDetails': None}))
        if p.startswith('/ext/') or p in ('/admin/code', '/admin/stop', '/admin/decide', '/admin/ban'): return s.pass_on(b)
        if p == '/log': LOG.write('PAGE ' + b.decode('utf8', 'replace')[:3000] + '\n'); return s.give('', code=204)
        if p.startswith('/mp/'): return s.give('', code=204)
        if p == '/join':
            try: q = json.loads(b); code, r = ask('POST', '/account/join', {'code': str(q.get('code', ''))[:60], 'name': str(q.get('name', ''))[:60]})
            except (OSError, ValueError, AttributeError, http.client.HTTPException): return s.give(json.dumps({'ok': False, 'why': 'The BrowRec server is off right now. Try again later.'}))
            if r.get('key'): keep(r.pop('key'))
            return s.give(json.dumps(r))
        s.send_error(404)
    def do_HEAD(s): s.close_connection = True; s.send_error(405)
    def end_headers(s): s.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def translate_path(s, path): return os.path.join(BUILD, os.path.basename(path.split('?')[0])) if path.startswith('/Build/') else super().translate_path(path)
    def log_message(s, *a): pass
class S(ThreadingHTTPServer):
    allow_reuse_address = False; daemon_threads = True
    def handle_error(s, *a):
        if not isinstance(sys.exc_info()[1], ConnectionError): super().handle_error(*a)
if __name__ == '__main__':
    if FIRST and not key() and os.path.exists(FIRST):
        code, r = ask('POST', '/account/join', {'code': open(FIRST).read()})
        if r.get('key'): keep(r['key'])
        print('  first code:', 'ok' if r.get('ok') else r.get('why'))
    try: s = S(('127.0.0.1', PORT), C)
    except OSError:
        if OPEN: webbrowser.open(f'http://localhost:{PORT}/')
        raise SystemExit('  It is already running.')
    print(f'\n  BrowRec with other players: http://localhost:{PORT}/\n  Keep this window open while you play. Close it to stop.\n', flush=True)
    if OPEN: threading.Timer(.5, webbrowser.open, [f'http://localhost:{PORT}/']).start()
    try: s.serve_forever()
    except KeyboardInterrupt: pass
