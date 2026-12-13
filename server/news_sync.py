"""Old. News.: fetch the latest public pages from GitHub into the 'news' folder next to this file.
Run by autostart (every 10 minutes) or by hand:  py -3 news_sync.py
Downloads https://github.com/MitchellVR/old-news-site (branch main, folder news/) only when feed.json changed.
Only .html .json .png .pdf files with simple names are accepted. Standard library only."""
import io, json, os, re, shutil, sys, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = 'MitchellVR/old-news-site'
DEST = os.path.join(HERE, 'news')
OK = re.compile(r'(?:[A-Za-z0-9-]+\.(?:html|json)|cards/[A-Za-z0-9-]+\.png|files/[A-Za-z0-9-]+\.pdf)')

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'old-news-sync'}), timeout=60) as r: return r.read()

try:
    remote = json.loads(get(f'https://raw.githubusercontent.com/{REPO}/main/news/feed.json'))
except Exception as e:
    print('no feed yet:', e); sys.exit(0)
try:
    local = json.load(open(os.path.join(DEST, 'feed.json'), encoding='utf-8'))
except Exception:
    local = {}
if local.get('built') == remote.get('built'):
    print('up to date', remote.get('built')); sys.exit(0)
z = zipfile.ZipFile(io.BytesIO(get(f'https://codeload.github.com/{REPO}/zip/refs/heads/main')))
tmp = DEST + '.new'
shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
n = 0
for name in z.namelist():
    parts = name.split('/', 2)  # <repo>-main/news/<rel>
    if len(parts) < 3 or parts[1] != 'news' or not parts[2] or name.endswith('/'): continue
    rel = parts[2]
    if not OK.fullmatch(rel): continue
    out = os.path.join(tmp, *rel.split('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f: f.write(z.read(name))
    n += 1
if not os.path.exists(os.path.join(tmp, 'index.html')):
    print('download incomplete, keeping current pages'); shutil.rmtree(tmp, ignore_errors=True); sys.exit(1)
old = DEST + '.old'
shutil.rmtree(old, ignore_errors=True)
if os.path.exists(DEST): os.replace(DEST, old)
os.replace(tmp, DEST)
shutil.rmtree(old, ignore_errors=True)
print('updated', n, 'files, built', remote.get('built'))
