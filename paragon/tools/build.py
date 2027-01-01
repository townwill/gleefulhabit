"""Build paragon/index.html (Then and Now: The Paragon).

SPOILER RULE: Will plays this blind. Never describe the plot, clues or endings
to him, in chat, commits, pull requests or CLAUDE.md. The story code is kept
packed in tools/story.pack so it can't be read by accident.

  python3 paragon/tools/build.py open    unpack story.pack into tools/open/ (git-ignored)
  python3 paragon/tools/build.py         repack tools/open/ if it is there, then build

Edit tools/page.src.html (page, look, room link) and, after "open", the files
in tools/open/: engine.js (3D engine), rooms.js (rooms), case.js (story), game.js (rules, rooms).
Never hand-edit paragon/index.html. three.js r150 is inlined from tools/vendor/.
"""
import base64, datetime, json, os, sys, zlib
from zoneinfo import ZoneInfo
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'open'); PK = os.path.join(H, 'story.pack')
F = ['engine.js', 'rooms.js', 'case.js', 'game.js']
if sys.argv[1:] == ['open']:
    os.makedirs(O, exist_ok=True)
    for n, t in zip(F, json.loads(zlib.decompress(base64.b64decode(open(PK).read())))):
        open(os.path.join(O, n), 'w').write(t)
    sys.exit('unpacked into ' + O)
if os.path.isdir(O):
    raw = json.dumps([open(os.path.join(O, n)).read() for n in F], ensure_ascii=False)
    b = base64.b64encode(zlib.compress(raw.encode(), 9)).decode()
    open(PK, 'w').write('\n'.join(b[i:i+120] for i in range(0, len(b), 120)) + '\n')
raw = zlib.decompress(base64.b64decode(open(PK).read()))
e, rooms, case, rules = json.loads(raw); assert e.count('/*ROOMS*/') == 1
raw = json.dumps([e.replace('/*ROOMS*/', rooms), case, rules], ensure_ascii=False).encode()
three = open(os.path.join(H, 'vendor', 'three.min.js')).read()
assert '</script' not in three.lower()
html = open(os.path.join(H, 'page.src.html')).read()
ver = datetime.datetime.now(ZoneInfo('America/Los_Angeles')).strftime('%Y-%m-%d.%H%M')
for k in ('/*THREE*/', '/*PACK*/', '__VERSION__'): assert html.count(k) == 1, k
html = html.replace('/*THREE*/', three).replace('/*PACK*/', base64.b64encode(raw).decode()).replace('__VERSION__', ver)
open(os.path.join(H, '..', 'index.html'), 'w').write(html)
print('built paragon/index.html', ver, len(html) // 1024, 'KB')
