import os, sys, json, hashlib, zipfile, tarfile, io, shutil, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(os.path.dirname(HERE), 'tools'); sys.stdout.reconfigure(errors='replace', line_buffering=True)
L = json.load(open(os.path.join(HERE, 'tools.json'))); note = os.path.join(T, 'have.json'); have = json.load(open(note)) if os.path.exists(note) else []
todo = [x for x in L if x['sha256'] not in have]
if todo: print(f'\n  Getting {len(todo)} free tools (once)')
for x in todo:
    try: b = urllib.request.urlopen(urllib.request.Request(x['url'], headers={'User-Agent': 'python-urllib'}), timeout=60).read()
    except Exception as e: sys.exit(f"\n  STOPPED\n  Could not download {x['name']}: {e}\n  Check your internet connection and start {os.environ.get('BROWREC_START') or 'Convert.bat'} again.\n")
    if hashlib.sha256(b).hexdigest() != x['sha256']: sys.exit(f"\n  STOPPED\n  {x['name']} is not the file it should be, so it was not used.\n")
    d = os.path.join(T, x['to']); os.makedirs(d, exist_ok=True)
    if x['name'].endswith('.tar.gz'):
        with tarfile.open(fileobj=io.BytesIO(b)) as t:
            for m in t.getmembers():
                p = m.name.split('/')
                if m.isfile() and p[1:] and '..' not in p and p[-1].endswith('.py') and 'tpk_ar' in p[1:-1]:
                    q = os.path.join(d, *p[p.index('tpk_ar', 1):]); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(t.extractfile(m).read())
    else: zipfile.ZipFile(io.BytesIO(b)).extractall(d)
    have.append(x['sha256']); json.dump(have, open(note, 'w')); print(f"      {x['name']}  {len(b) / 1e6:.1f} MB, checked")
