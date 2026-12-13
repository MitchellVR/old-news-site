"""Adds the Old. News. pages (/news/...) to server.py. Run once on the server PC:  py -3 apply_news_route.py
Safe to run twice. Keeps a backup server.py.before-news. Pages are read from the 'news' folder next to server.py."""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else HERE, 'server.py')
s = open(p, encoding='utf-8').read()
if 'def news_file(' in s: print('already added'); raise SystemExit
anchor = "        if u.path == '/api/info':"
assert anchor in s, 'anchor not found'
func = '''
NEWS_DIR = os.path.join(HERE, 'news')
NEWS_TYPES = {'html': 'text/html; charset=utf-8', 'json': 'application/json; charset=utf-8', 'png': 'image/png', 'pdf': 'application/pdf'}
def news_file(path):
    """Old. News. static pages: /news/, /news/<id>, /news/cards/<id>.png, /news/files/<id>.pdf, /news/feed.json"""
    rel = path[len('/news/'):] or 'index.html'
    if re.fullmatch(r'[A-Za-z0-9-]+', rel): rel += '.html'
    if not re.fullmatch(r'(?:[A-Za-z0-9-]+\\.(?:html|json)|cards/[A-Za-z0-9-]+\\.png|files/[A-Za-z0-9-]+\\.pdf)', rel): return None
    f = os.path.join(NEWS_DIR, *rel.split('/'))
    if not os.path.isfile(f): return None
    with open(f, 'rb') as h: return h.read(), NEWS_TYPES[rel.rsplit('.', 1)[1]]

class H(BaseHTTPRequestHandler):'''
assert s.count('\nclass H(BaseHTTPRequestHandler):') == 1
s = s.replace('\nclass H(BaseHTTPRequestHandler):', func, 1)
route = """        if u.path == '/news':
            self.send_response(301); self.send_header('Location', '/news/'); self.send_header('Content-Length', '0'); self.end_headers(); return
        if u.path.startswith('/news/'):
            r = news_file(u.path)
            if r is None: return self.send(404, b'Not found', 'text/plain; charset=utf-8')
            return self.send(200, r[0], r[1])
"""
s = s.replace(anchor, route + anchor, 1)
shutil.copy(p, p + '.before-news')
open(p, 'w', encoding='utf-8').write(s)
os.makedirs(os.path.join(os.path.dirname(p), 'news'), exist_ok=True)
print('added /news route to', p, '(restart the server to use it)')
