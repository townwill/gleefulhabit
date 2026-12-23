"""Builds the game from game.src.html + levels.js (levels, waves, all story text).

  python3 build.py pages     # GitHub Pages -> out/pages/ (index.html + art/), goes in /workshop3d/ on main; own saves 'wd3-*'
  python3 build.py preview   # one self-contained file -> out/preview3d.html (pictures inside, for a private Claude artifact)

Both have the balance panel and the "Open all" button (LAB). Art: blender/*.py render it, blender/pack3d.py packs it into art3d/ (committed).
On Pages the pictures are separate files in art/ (named with a fingerprint, so only changed ones download again) and load per level.
"""
import base64, hashlib, json, os, shutil, sys, datetime
from zoneinfo import ZoneInfo
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LAB = True

if __name__ == "__main__":
    pages = "pages" in sys.argv[1:]; assert pages or "preview" in sys.argv[1:], "say pages or preview"
    art = json.load(open("art3d/meta.json")); maps = json.load(open("art3d/maps.json")); names = [f[:-5] for f in sorted(os.listdir("art3d")) if f.endswith(".webp")]
    if pages: shutil.rmtree("out/pages", ignore_errors=True); os.makedirs("out/pages/art")
    def src(n):
        d = open(f"art3d/{n}.webp", "rb").read()
        if not pages or n.startswith("icon_") : return "data:image/webp;base64," + base64.b64encode(d).decode()
        f = f"{n}.{hashlib.sha1(d).hexdigest()[:8]}.webp"; open("out/pages/art/" + f, "wb").write(d); return "art/" + f
    imgs = {n: src(n) for n in names}
    ver = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d.%H%M")
    html = open("game.src.html").read()
    for a, b in [("/*__LEVELS__*/", open("levels.js").read()), ("__ART__", json.dumps(art, separators=(",", ":"))), ("__IMAGES__", json.dumps(imgs)), ("__MAPS__", json.dumps(maps)), ("__LAB__", json.dumps(LAB)), ("__VERSION__", ver)]:
        assert a in html, a; html = html.replace(a, b)
    if pages:  # same site as the pixel game, so keep saves and names apart
        html = html.replace("'wd-", "'wd3-").replace('content="Workshop Defense"', 'content="Workshop 3D"').replace("<title>Workshop Defense</title>", "<title>Workshop Defense 3D</title>")
        from PIL import Image
        m = Image.open("art3d/icon_elf2.webp").convert("RGBA"); k = 158 / max(m.size); m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
        ic = Image.new("RGB", (180, 180), (196, 42, 48)); ic.paste(m, ((180 - m.width) // 2, (180 - m.height) // 2), m); ic.save("out/pages/apple-touch-icon.png"); ic.resize((32, 32), Image.LANCZOS).save("out/pages/favicon-32.png")
    film = ""      # the intro movie (blender/film_*.py), only on the site
    if pages: d = open("film/intro.mp4", "rb").read(); film = f"art/intro.{hashlib.sha1(d).hexdigest()[:8]}.mp4"; open("out/pages/" + film, "wb").write(d)
    html = html.replace("__FILM__", film)
    html = html.replace("'__CLOUD__'", "'1'" if pages else "'0'")  # online saves only on the site, never in a Claude preview
    out = "out/pages/index.html" if pages else "out/preview3d.html"
    open(out, "w").write(html); print("wrote", out, len(html) // 1024, "KB, version", ver)
