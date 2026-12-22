"""Builds the game from game.src.html.

  python3 build.py preview   # level 1 in 3D -> out/preview3d.html (for a private Claude artifact; levels 2-3 closed, all towers open)
  python3 build.py           # full game -> ../index.html (levels 2-3 still use the old painted maps from world.py)

Art: blender/sprites3d.py and blender/scene.py render it, blender/pack3d.py packs it into art3d/ (committed), this file inlines it.
The output is one self-contained file (pictures are data URIs), so the same file
works on GitHub Pages and pasted into a Claude artifact. Never hand-edit ../index.html.
"""
import base64, json, os, sys, datetime
from zoneinfo import ZoneInfo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def uri(path): return "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()

if __name__ == "__main__":
    preview = "preview" in sys.argv[1:]
    art = json.load(open("art3d/meta.json"))
    imgs = {n: uri(f"art3d/{n}.webp") for n in [*art["sheets"], *("icon_" + i for i in art["icons"]), "occ_workshop"]}
    bgs, maps = [uri("art3d/bg_workshop.webp")], {}
    if not preview:
        if not os.path.exists("out/maps.json"):
            import runpy; runpy.run_path("world.py", run_name="__main__")
        bgs += [uri(f"out/{n}.webp") for n in ("lake", "forest")]; maps = json.load(open("out/maps.json"))
    ver = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d.%H%M")
    html = open("game.src.html").read()
    for a, b in [("__BGS__", json.dumps(bgs)), ("__ART__", json.dumps(art, separators=(",", ":"))), ("__IMAGES__", json.dumps(imgs)), ("__MAPS__", json.dumps(maps)), ("__PREVIEW__", json.dumps(preview)), ("__VERSION__", ver)]:
        assert a in html, a; html = html.replace(a, b)
    os.makedirs("out", exist_ok=True); out = "out/preview3d.html" if preview else "../index.html"
    open(out, "w").write(html); print("wrote", out, len(html) // 1024, "KB, version", ver)
