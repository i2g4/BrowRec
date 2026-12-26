"""Local web server for the browser version of Rec Room (Dec 2018). Only this PC can reach it.
Hands out the page, and plays the part of the old Rec Room servers (/ext/<host>/...)."""
import sys, os, json, re, threading, webbrowser, datetime, urllib.parse as U
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = 8043 if '--test3' in sys.argv else 8042 if '--test2' in sys.argv else 8041 if '--test' in sys.argv else 8040; URL = f'http://localhost:{PORT}/'
TEST = PORT != 8040; SAVE = os.path.join(HERE, f'test_save{PORT if PORT != 8041 else str()}.json' if TEST else 'save.json'); LOG = open(os.path.join(HERE, f'test{PORT if PORT != 8041 else str()}.log' if TEST else 'server.log'), 'w', buffering=1, encoding='utf8'); lock = threading.Lock()
save = {'settings': {'Recroom.OOBE': '100'}, 'avatar': {'OutfitSelections': '', 'HairColor': '', 'SkinColor': '', 'FaceFeatures': ''}, 'name': 'Player'}
if os.path.exists(SAVE): save.update(json.load(open(SAVE, encoding='utf8')))
def keep():
    with lock:
        json.dump(save, open(SAVE + '.new', 'w', encoding='utf8')); os.replace(SAVE + '.new', SAVE)
def player(): return {'Id': 1, 'Username': save['name'], 'DisplayName': save['name'], 'Bio': '', 'XP': 0, 'Level': 10, 'RegistrationStatus': 2, 'Developer': False, 'CanReceiveInvites': False, 'ProfileImageName': 'DefaultProfileImage', 'JuniorProfile': False, 'ForceJuniorImages': False, 'PendingJunior': False, 'HasBirthday': True, 'AvoidJuniors': False,
    'PlayerReputation': {'Noteriety': 0, 'CheerGeneral': 0, 'CheerHelpful': 0, 'CheerGreatHost': 0, 'CheerSportsman': 0, 'CheerCreative': 0, 'CheerCredit': 20, 'SubscriberCount': 0, 'SubscribedCount': 0, 'SelectedCheer': None}, 'PlatformIds': [{'Platform': 0, 'PlatformId': '1'}], 'PlatformId': {'Platform': 0, 'PlatformId': '1'}}
PHOTOS = os.path.join(HERE, 'test_photos' if TEST else 'photos')
def photo(body): # the camera sends a form with one JPEG in it: keep it on this PC and tell the game its name
    i = body.find(b'\xff\xd8\xff'); j = body.rfind(b'\xff\xd9')
    if i < 0 or j < i: return {'ImageName': 'DefaultProfileImage'}
    os.makedirs(PHOTOS, exist_ok=True); n = f'photo_{datetime.datetime.now():%Y%m%d_%H%M%S_%f}.jpg'; open(os.path.join(PHOTOS, n), 'wb').write(body[i:j+2]); return {'ImageName': n}
DORM = '76d98498-60a1-430c-ab76-b54a29b7a163'
room = {'Room': {'RoomId': 1, 'Name': 'DormRoom', 'Description': 'Your private room', 'CreatorPlayerId': 1, 'ImageName': 'DormRoom', 'State': 0, 'Accessibility': 2, 'SupportsLevelVoting': False, 'IsAGRoom': True, 'CloningAllowed': False, 'SupportsScreens': True, 'SupportsWalkVR': True, 'SupportsTeleportVR': True},
    'Scenes': [{'RoomSceneId': 1, 'RoomId': 1, 'RoomSceneLocationId': DORM, 'Name': 'Home', 'IsSandbox': False, 'DataBlobName': '', 'MaxPlayers': 1, 'CanMatchmakeInto': True, 'DataModifiedAt': '2018-12-06T00:00:00Z'}], 'CoOwners': [], 'InvitedCoOwners': [], 'Hosts': [], 'InvitedHosts': [], 'CheerCount': 0, 'FavoriteCount': 0, 'VisitCount': 0, 'Tags': []}
session = {'GameSessionId': 1, 'PhotonRegionId': 'offline', 'PhotonRoomId': 'dorm-1', 'Name': 'DormRoom', 'RoomId': 1, 'RoomSceneId': 1, 'RoomSceneLocationId': DORM, 'IsSandbox': False, 'DataBlobName': '', 'PlayerEventId': None, 'Private': True, 'GameInProgress': False, 'MaxCapacity': 1, 'IsFull': True}
def make_room(i, name, desc, place, most): # another room, same shape as the dorm's answers
    r = json.loads(json.dumps(room)); r['Room'].update(RoomId=i, Name=name, Description=desc, ImageName=name); r['Scenes'][0].update(RoomSceneId=i, RoomId=i, RoomSceneLocationId=place, MaxPlayers=most)
    g = dict(session, GameSessionId=i, PhotonRoomId=f'{name.lower()}-1', Name=name, RoomId=i, RoomSceneId=i, RoomSceneLocationId=place, MaxCapacity=most, IsFull=False); return r, g
ROOMS = {'dormroom': (room, session), 'reccenter': make_room(2, 'RecCenter', 'A social hub to meet and mingle with friends new and old.', 'cbad71af-0831-44d8-b8ef-69edafa841f6', 12), 'goldentrophy': make_room(3, 'GoldenTrophy', 'The goblin king stole the Golden Trophy. Team up and get it back!', '91e16e35-f48f-4700-ab8a-a1b79e50e51b', 4),
    'discgolflake': make_room(4, 'DiscGolfLake', 'A leisurely stroll through the grass. Throw your disc into the goal. Sounds easy, right?', 'f6f7256c-e438-4299-b99e-d20bef8cf7e0', 4)}
def find_room(path): # .../name/RecCenter or .../2
    k = path.rstrip('/').split('/')[-1].lower(); return next((r for n, (r, g) in ROOMS.items() if k in (n, str(r['Room']['RoomId']))), {})
state = {'session': None}
def presence(): return {'PlayerId': 1, 'IsOnline': True, 'PlayerType': 1, 'GameSession': state['session']}
def join(b):
    by_id = next((n for n, (r, g) in ROOMS.items() if g['GameSessionId'] == b.get('GameSessionId')), 'dormroom')
    want = str(b.get('RoomName') or by_id).lower(); want = os.environ['START'] if TEST and want == 'dormroom' and os.environ.get('START') else want # tests can begin in another room
    r, g = ROOMS.get(want, ROOMS['dormroom']); state['session'] = g; return {'Result': 0, 'GameSession': g, 'RoomDetails': r}
def setting(b):
    for x in b if isinstance(b, list) else [b]:
        if isinstance(x, dict) and x.get('Key'): save['settings'][x['Key']] = str(x.get('Value', ''))
    keep(); return {}
def group(b): return {'Group': int(b.get('Group', 0)), 'IsCompleted': False, 'ClearedAt': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
def avatar(b): save['avatar'].update({k: v for k, v in b.items() if k in save['avatar']}); keep(); return {}
ok = {'Success': True, 'Message': ''}; login = lambda b: {'Error': '', 'Player': player(), 'Token': 'local', 'FirstLoginOfTheDay': False, 'AnalyticsSessionId': 1}
R = [(r'^$', lambda b: {'API': 'http://api.local/', 'Notifications': 'http://notify.local/', 'Images': 'http://img.local/'}),
 (r'api/versioncheck', {'ValidVersion': True}), (r'api/config/v1/amplitude', {'AmplitudeKey': 'x'}),
 (r'api/config/v2', {'MessageOfTheDay': 'Welcome to BrowRec!  Be excellent to each other!', 'CdnBaseUri': 'http://cdn.local/', 'MatchmakingParams': {'PreferFullRoomsFrequency': 1.0, 'PreferEmptyRoomsFrequency': 0.0}, 'ServerMaintenance': {'StartsInMinutes': 0}, 'LevelProgressionMaps': [{'Level': i, 'RequiredXp': 100 * i} for i in range(31)],
   'DailyObjectives': [[{'type': 100, 'score': 1}, {'type': 101, 'score': 1}, {'type': 102, 'score': 1}] for _ in range(7)], 'PhotonConfig': {'CrcCheckEnabled': False, 'EnableServerTracingAfterDisconnect': False}}),
 (r'platformlogin/v1/getcachedlogins', lambda b: [player()]), (r'platformlogin/v1/(removecachedlogin|logout)', {}), (r'platformlogin/v1/refreshlogin', {'Token': 'local'}), (r'platformlogin/v1/registeraccount', ok), (r'platformlogin/', login),
 (r'gamesessions/v3/', join), (r'gamesessions/', {}), (r'presence/v3/heartbeat', lambda b: {'Error': '', 'Presence': presence()}), (r'presence/v2/list', lambda b: []), (r'presence/', {}),
 (r'settings/v2/?$', lambda b: [{'Key': k, 'Value': v} for k, v in save['settings'].items()]), (r'settings/v2/', setting),
 (r'avatar/v2/set', avatar), (r'avatar/v2$', lambda b: save['avatar']), (r'avatar/v3/saved/set', {}), (r'avatar/v2/gifts/', {}),
 (r'players/v1/list', lambda b: [player()]), (r'players/v2/listByPlatformId', []), (r'players/v1/phonelastfour', {'PhoneNumber': ''}), (r'players/v1/getByUsername', lambda b: player()), (r'players/v\d/(bio|displayname|phone)', ok),
 (r'playerevents/v1/all', {'Created': [], 'Responses': []}), (r'objectives/v1/myprogress', {'Objectives': [], 'ObjectiveGroups': []}), (r'objectives/v1/(clear|complete)group', group),
 (r'challenge/v1/getCurrent', {'Success': False, 'Message': ''}), (r'images/v2/named', []), (r'images/v1/slideshow', {'ValidTill': '2099-01-01T00:00:00Z', 'Images': []}), (r'quickPlay/', {'RoomName': None, 'TargetPlayerId': None}), (r'royale/v1/current', {'TotalXP': 0, 'Level': 1, 'RankIdx': 0, 'RankName': '', 'CurrentLevelXPThreshold': 0, 'NextLevelXPThreshold': 100, 'NextLevelAcornReward': 0}),
 (r'communityboard/', {'FeaturedPlayer': {'Id': 1, 'TitleOverride': '', 'UrlOverride': ''}, 'FeaturedRoomGroup': {'Name': '', 'FeaturedRooms': []}, 'CurrentAnnouncement': {'Message': '', 'MoreInfoUrl': ''}, 'InstagramImages': [], 'Videos': []}),
 (r'storefronts/v1/balanceAddType/', {'CurrencyType': 2, 'BalanceAddType': 100, 'RateLimitType': 0, 'BaseAward': 0, 'BonusAwardMin': 0, 'BonusAwardMax': 0, 'RateLimit': 0, 'MaxPartialMultiplier': 0, 'IgnorePartialMultiplier': False, 'BalanceInGiftBox': False}),
 (r'chat/v2/myChats', []), (r'rooms/v1/hot', lambda b: [r['Room'] for r, g in ROOMS.values()] if 'original' in b.get('?', '') else []), (r'rooms/v2/personaldetails', {'IsCheering': False, 'IsBookmarked': False}),
 (r'storefronts/v3/balance', {'Balance': 0, 'CurrencyType': 2}), (r'storefronts/v3/giftdropstore', {'StorefrontType': 0, 'NextUpdate': '2030-01-01T00:00:00Z', 'StoreItems': []}), (r'rooms/v1/filters', {'PinnedFilters': [], 'PopularFilters': []}), (r'rooms/v4/details/[1234]$', lambda b: find_room(b['path'])), (r'rooms/v2/(name/)?(DormRoom|RecCenter|GoldenTrophy|DiscGolfLake|[1234])/?$', lambda b: find_room(b['path'])['Room']), (r'rooms/v2/instancedetails', {'GameSessionCount': 0, 'PlayerCount': 0}),
 (r'PlayerReporting/v1/(hile|mod)', {'ReportCategory': 0, 'Duration': 0, 'GameSessionId': 0, 'Message': ''}), (r'PlayerReporting/', ok),
 (r'gameconfigs/v1/all', [{'Key': 'Door.%s.%s' % (d, k), 'Value': v} for d in ('Featured', 'Sports', 'Quests', 'Creative', 'Shooters') for k, v in (('Title', d), ('Query', '#' + d.lower()))]), # names on the Rec Center's doors
 (r'(gameconfigs|equipment|consumables|messages|relationships|checklist|playersubscriptions|avatar|rooms|storefronts|groups|events)/', [])]
class H(SimpleHTTPRequestHandler):
    def setup(s): # Windows loses the rest of one big send now and then (stuck at 64 KB): send in small bites
        super().setup(); w=s.wfile.write
        class Bites:
            def __getattr__(t,n): return getattr(s0,n)
            def write(t,b):
                b=memoryview(b)
                for i in range(0,len(b),16384): w(b[i:i+16384])
                return len(b)
        s0=s.wfile; s.wfile=Bites()
    protocol_version = 'HTTP/1.1'
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.wasm': 'application/wasm', '.js': 'text/javascript', '.json': 'application/json', '.unityweb': 'application/octet-stream', '.data': 'application/octet-stream'}
    def __init__(self, *a): super().__init__(*a, directory=os.path.join(HERE, 'public'))
    def mine(self):  # refuse other host names and other sites' pages
        o = self.headers.get('Origin'); good = self.headers.get('Host', '') in (f'localhost:{PORT}', f'127.0.0.1:{PORT}') and (not o or o in (f'http://localhost:{PORT}', f'http://127.0.0.1:{PORT}'))
        if not good: self.close_connection = True; self.send_error(403)
        return good
    def api(self, body=b''):
        p = U.unquote(self.path[5:]); host, _, rest = p.partition('/'); path = rest.split('?')[0]; b = {}
        try: b = json.loads(body) if body[:1] in (b'{', b'[') else dict(U.parse_qsl(body.decode('utf8', 'replace')))
        except Exception: pass
        if isinstance(b, dict): b['path'] = path
        if isinstance(b, dict) and '?' in rest: b['?'] = rest.split('?', 1)[1].lower()
        out, known = {}, False
        if host in ('api.local', 'ns.rec.net'):
            for rx, a in R:
                if re.search(rx, path, re.I) and (rx != '^$' or host == 'ns.rec.net'):
                    try: out = a(b) if callable(a) else a; known = True
                    except Exception as e: LOG.write(f'!! {path} {e!r}\n')
                    break
        if host == 'api.local' and re.search(r'images/v\d+/upload', path, re.I): out, known = photo(body), True
        code = 200 if host in ('api.local', 'ns.rec.net', 'api.amplitude.com') else 404; known = known or host == 'api.amplitude.com'
        LOG.write(f"{datetime.datetime.now():%H:%M:%S} {self.command} {host}/{rest[:200]} {'ok' if known else 'UNKNOWN' if code == 200 else 'outside, ignored'} {body[:1500]!r}\n")
        d = json.dumps(out).encode() if code == 200 else b''; kind = 'application/json'
        if host == 'img.local':  # a photo made with the camera, or else the default profile picture
            n = os.path.basename(path); f = os.path.join(PHOTOS, n); own = re.fullmatch(r'photo_[0-9_]+\.jpg', n) and os.path.exists(f)
            d = open(f if own else os.path.join(HERE, 'profile.png'), 'rb').read(); code = 200; kind = 'image/jpeg' if own else 'image/png'
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)
    def do_GET(self):
        if not self.mine(): return
        self.api() if self.path.startswith('/ext/') else super().do_GET()
    def do_HEAD(self):
        if self.mine(): super().do_HEAD()
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > 20_000_000 or not self.mine(): self.close_connection = True; return
        body = self.rfile.read(n)
        if self.path == '/log': LOG.write('PAGE ' + body.decode('utf8', 'replace')[:3000] + '\n'); self.send_response(204); self.send_header('Content-Length', '0'); return self.end_headers()
        self.api(body) if self.path.startswith('/ext/') else self.send_error(404)
    do_PUT = do_DELETE = do_POST
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def translate_path(self, path): # tests only: '--jump' serves a copy of the code that skips to the end of the tutorial
        if TEST and path.startswith('/Build/') and os.path.exists(os.path.join(HERE, 'stage', 'Build', 'out.json')): # tests play the newest build; the player's own copy changes only with tools/promote.sh
            if not ('--jump' in sys.argv and 'out.wasm.code' in path): return os.path.join(HERE, 'stage', 'Build', os.path.basename(path.split('?')[0]))
        return os.path.join(HERE, '..', 'link', 'test_jump.wasm') if TEST and '--jump' in sys.argv and 'out.wasm.code' in path else super().translate_path(path)
    def log_message(self, *a): pass
class S(ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True
if __name__ == '__main__':
    try: s = S(('127.0.0.1', PORT), H)
    except OSError: 
        if '--no-browser' in sys.argv: print('It is already running.'); sys.exit()
        print('It is already running. Opening the page...'); webbrowser.open(URL); sys.exit()
    print(f'\n  BrowRec is running at {URL}\n  Keep this window open while you play. Close it to stop.\n')
    if '--no-browser' not in sys.argv: threading.Timer(.5, webbrowser.open, [URL]).start()
    try: s.serve_forever()
    except KeyboardInterrupt: pass
