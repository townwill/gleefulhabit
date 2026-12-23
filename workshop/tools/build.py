"""Builds the game from game.src.html.

  python3 build.py preview   # the 3D levels (1-2) -> out/preview3d.html (level 3 closed, all towers open)
  python3 build.py pages     # the same level 1 preview for GitHub Pages -> out/pages/ (goes in /workshop3d/ on main; own saves 'wd3-*', own icon)
  python3 build.py           # full game -> ../index.html (level 3 still uses the old painted map from world.py)

Art: blender/sprites3d.py and blender/scene.py render it, blender/pack3d.py packs it into art3d/ (committed), this file inlines it.
The output is one self-contained file (pictures are data URIs), so the same file
works on GitHub Pages and pasted into a Claude artifact. Never hand-edit ../index.html.
"""
import base64, json, os, sys, datetime
from zoneinfo import ZoneInfo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def uri(path): return "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()

if __name__ == "__main__":
    pages = "pages" in sys.argv[1:]; preview = pages or "preview" in sys.argv[1:]
    art = json.load(open("art3d/meta.json"))
    imgs = {n: uri(f"art3d/{n}.webp") for n in [*art["sheets"], *("icon_" + i for i in art["icons"]), "occ_workshop", "occ_lake"]}
    bgs, maps = [uri("art3d/bg_workshop.webp"), uri("art3d/bg_lake.webp")], {}
    if not preview:
        if not os.path.exists("out/maps.json"):
            import runpy; runpy.run_path("world.py", run_name="__main__")
        bgs += [uri(f"out/{n}.webp") for n in ("forest",)]; maps = json.load(open("out/maps.json"))
    ver = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d.%H%M")
    html = open("game.src.html").read()
    for a, b in [("__BGS__", json.dumps(bgs)), ("__ART__", json.dumps(art, separators=(",", ":"))), ("__IMAGES__", json.dumps(imgs)), ("__MAPS__", json.dumps(maps)), ("__PREVIEW__", json.dumps(preview)), ("__VERSION__", ver)]:
        assert a in html, a; html = html.replace(a, b)
    if pages:  # same site as the pixel game, so keep saves and names apart
        html = html.replace("'wd-", "'wd3-").replace('content="Workshop Defense"', 'content="Workshop 3D"').replace("<title>Workshop Defense</title>", "<title>Workshop Defense 3D</title>")
        from PIL import Image
        os.makedirs("out/pages", exist_ok=True); m = Image.open("art3d/icon_elf2.webp").convert("RGBA"); k = 158 / max(m.size); m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
        ic = Image.new("RGB", (180, 180), (196, 42, 48)); ic.paste(m, ((180 - m.width) // 2, (180 - m.height) // 2), m); ic.save("out/pages/apple-touch-icon.png"); ic.resize((32, 32), Image.LANCZOS).save("out/pages/favicon-32.png")
    os.makedirs("out", exist_ok=True); out = "out/pages/index.html" if pages else "out/preview3d.html" if preview else "../index.html"
    open(out, "w").write(html); print("wrote", out, len(html) // 1024, "KB, version", ver)
