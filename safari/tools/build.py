"""Build safari/index.html (Savanna Defenders) from tools/game.src.html.

Usage: python3 safari/tools/build.py
Inlines every sprite in tools/spr (webp + the two ground tiles) as data URIs
with their meta (META), stamps APP_VERSION (Pacific time, YYYY-MM-DD.HHMM) and
writes safari/index.html. The same file works as a Claude artifact.
Re-cut the art first with tools/cut_sheets.py if a Gemini sheet changed.
"""
import base64, json, os, datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); SPR = os.path.join(HERE, 'spr')
meta = json.load(open(os.path.join(SPR, 'meta.json')))
src = {k: 'data:image/webp;base64,' + base64.b64encode(open(f'{SPR}/{k}.webp','rb').read()).decode() for k in meta}
for t in ('tile_grass', 'tile_dirt'):
    src[t] = 'data:image/jpeg;base64,' + base64.b64encode(open(f'{SPR}/{t}.jpg','rb').read()).decode(); meta[t] = {'w':1,'h':1}
html = open(os.path.join(HERE, 'game.src.html')).read()
ver = datetime.datetime.now(ZoneInfo('America/Los_Angeles')).strftime('%Y-%m-%d.%H%M')
assert '/*SPRITES*/' in html and '__VERSION__' in html
html = html.replace('/*SPRITES*/', 'const SPR_SRC=' + json.dumps(src) + ';const META=' + json.dumps(meta) + ';').replace('__VERSION__', ver)
open(os.path.join(HERE, '..', 'index.html'), 'w').write(html)
print('built safari/index.html', ver, len(html)//1024, 'KB')
