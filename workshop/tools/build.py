"""Builds workshop/index.html from game.src.html.

  python3 world.py   # repaint the three maps (out/*.webp + out/maps.json); only needed after map changes
  python3 build.py   # bake sprites, maps and APP_VERSION (Pacific time) into ../index.html

The output is one self-contained file (pictures are data URIs), so the same file
works on GitHub Pages and pasted into a Claude artifact. Never hand-edit ../index.html.
"""
import base64, io, json, os, datetime
from zoneinfo import ZoneInfo
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import hd

GAME = {'naughty': 'naughty', 'imp': 'imp', 'bandit': 'raccoon', 'truck': 'truck', 'ghost': 'ghost2', 'yeti': 'yeti',
        'krampus': 'krampus', 'elf': 'elf', 'mortar': 'mortar', 'cocoa': 'cocoa', 'reindeer': 'reindeer', 'coin': 'coin', 'present': 'present'}

def uri(data, mime): return f"data:{mime};base64," + base64.b64encode(data).decode()

if __name__ == "__main__":
    if not os.path.exists("out/maps.json"):
        import runpy; runpy.run_path("world.py", run_name="__main__")
    spr, sz = {}, {}
    for k, v in GAME.items():
        im = hd.hd(v); b = io.BytesIO(); im.save(b, "PNG"); spr[k] = uri(b.getvalue(), "image/png"); sz[k] = [im.width, im.height]
    bgs = [uri(open(f"out/{n}.webp", "rb").read(), "image/webp") for n in ("workshop", "lake", "forest")]
    maps = json.load(open("out/maps.json"))
    ver = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d.%H%M")
    html = open("game.src.html").read()
    for a, b in [("__BGS__", json.dumps(bgs)), ("__SPRITES__", json.dumps(spr)), ("__SIZES__", json.dumps(sz)), ("__MAPS__", json.dumps(maps)), ("__VERSION__", ver)]:
        assert a in html, a; html = html.replace(a, b)
    open("../index.html", "w").write(html)
    print("wrote ../index.html", len(html) // 1024, "KB, version", ver)
