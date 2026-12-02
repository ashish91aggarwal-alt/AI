"""Render the weekly carousel: python3 render.py <week_dir> [langs] [slides]
Writes <week_dir>/en/01.png.. and hi/01.png.. at 2160x2700 and report.json (text-fit problems)."""
import sys, json, base64, io, threading, functools, http.server, socketserver, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'renderer'
week = pathlib.Path(sys.argv[1]).resolve()
langs = sys.argv[2].split(',') if len(sys.argv) > 2 else ['en', 'hi']
slides = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else list(range(1, 16))
data = json.loads((week / 'readings.json').read_text())

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
Handler = functools.partial(Q, directory=str(ROOT))
srv = socketserver.TCPServer(('127.0.0.1', 0), Handler); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as p:
    exe = '/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None
    b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch(args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 600, 'height': 700})
    pg.on('console', lambda m: print('console:', m.text) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: print('pageerror:', e))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('window.setup !== undefined')
    pg.evaluate('d => window.setup(d)', data)
    for lang in langs:
        out = week / lang; out.mkdir(exist_ok=True)
        for n in slides:
            url = pg.evaluate('([l, n]) => window.draw(l, n)', [lang, n])
            Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGB').save(out / f'{n:02d}.png', optimize=True)
            print('ok', lang, n, flush=True)
    rep = pg.evaluate('window.REPORT')
    b.close()
srv.shutdown()
(week / 'report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1))
print('REPORT', json.dumps(rep, ensure_ascii=False))
