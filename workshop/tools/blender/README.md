# Workshop Defense in 3D: models and plan

Will approved replacing the pixel art with these Blender models (Dec 21, 2026). The 3D game is live at /workshop3d/; the pixel game at /workshop/ stays as it was.
`cast.jpg` = the 11 approved characters. `level1-look.jpg` = the approved look for level 1 (older versions of the characters).

## Setup
`pip install --break-system-packages bpy pillow` (Blender 5.3 as a Python module, needs Python 3.13). CPU Cycles, no GPU needed.

## Files
- `lib.py`: materials (`mat`), shapes (`ball box tube cone`), `fur`, lights, ortho `camera`, `render`. Call `lib._m.clear()` before every `reset()`.
- `chars.py`: `elf yeti krampus imp`. `chars2.py` (imports chars): `mortar cocoa reindeer naughty bandit ghost truck`. Each is `f(pos, scale, rot)` and faces -Y (the viewer). `reindeer(..., happy=1)` = closed happy eyes.
- `cast.py <samples> [rows]` then `label.py`: group picture in `out/`.
- `scene.py <width> <samples> <out.png> [nochars]`: level 1. Any 4th argument leaves the characters out (that is the game background). About 2 min at 1688 px, 40 samples.
- `walk.py`: 8-frame yeti walk test. Written for the older, shorter yeti: its height cut-offs need redoing.

`scene.py` matches the game grid exactly: 844x390 stage, 48 px tiles, origin 38,2, camera 52 degrees, ground stretched by `K` so tiles stay square. Characters are leaned back (`rotation_euler.x = -.36`) so faces read from above. `PATH` must match the level's `paths` in `../game.src.html`.

- `scene.py 1688 1 x masks`: one silhouette per tree, lamp, rock, present and the workshop in `out/masks/` (about 9 min).
- `sprites3d.py <samples> <names|all> [test]`: every animation frame, rigged from the same models, plus the tower upgrade looks (about 25 min at 20 samples; `test` = a few poses).
- `pack3d.py`: packs frames, background and cut-outs into `../art3d/` (webp + `meta.json`, committed, about 2.5 MB).

## The 10-level game (built Dec 23, 2026)
- `maps3d.py <3-10> 1688 40 out/l<N>bg.png` = background; `maps3d.py <N> 1688 1 x masks` = cut-outs in `out/masks<N>/`. Every run writes `out/map<N>.json` (paths, wide, blocked tiles, rail, tunnel, belts), so the game's roads always match the picture. Levels 1-2 still come from `scene.py` (`LEVEL=2` for the lake) and their paths and blocked tiles are typed in `../levels.js`.
- **Tall pictures:** the shipped backgrounds are `out/l<N>tall.png`: `maps3d.py <N> 2110 40 out/l<N>tall.png tall` (levels 1-2: `LEVEL=<N> scene.py 2110 40 out/l<N>tall.png tall`). They show 642 stage pixels instead of 390, so tablets and computers see more world (`outskirts()` dresses it); the middle 390 is exactly the phone's view and must not change. Story pictures are 1688 x 1284 for the same reason.
- `stories3d.py <what> 40`: `p_<name>` talking portraits, `1`-`10`, `end`, `title` story pictures, `train` the train sprite. Trees in front of a face are removed automatically.
- `pack3d.py` packs everything into `../art3d/`; `pack3d.py scenes` skips the characters.
- `../levels.js` = levels, waves, balance and all story text. `../game.src.html` = the engine. `../build.py preview` = one file, `../build.py pages` = `out/pages/` with an `art/` folder (pictures load per level).
- Two-tile roads: waypoints sit on half tiles, the level has `wide: 2` and `reach: 0.5`. `tough` = extra baddie health per wave; tuned with a bot so a mixed crew wins and all-Mouthy fails from about level 4 on.
- Giant bosses (`bigmouth bigrobin bigburn mega bigsanta king` in `EN`) are scaled-up golden or armored sheets.
- `../index.html` on this branch is still the pixel game on purpose.
- Will chose to keep this look (Dec 22); `clay.py` / `scene_clay.py` are a claymation test only.
- Good elves: per level and heading `a0`-`a3` (idle sway, played back and forth), `p1`-`p4` (25-100% of the attack pose), `b` (blink). The game never snaps between them: `towerMix()` gives pose weights and `towerPic()` adds them up on a small canvas per tower. Arms must move continuously with `act` in chars3.py (no `if act<.5` poses).
- Baddies: toward viewer / right / away, 8 frames (yeti, Krampus 16), left = mirrored; frames advance with distance walked. `chars3.py` builds them (Badmouthy `naughty`, Burnie `coal`, Robin Presents `robin`, Not Santa `santa`, Elf Robot 5001 `copter`, `yeti3`, `krampus3`; `ph` = walk phase), `ranks3.py` dresses them. Sheets are `<name><rank>`: 0 plain (waves 1-5), 1 armored (6-10, the pot flies off at half health and the plain sheet takes over), 2 golden (11-15, more coins). The old baddie rigs in chars.py / chars2.py are no longer used in the game.
- Towers are the crew Will designed one by one (Dec 21, 2026), in `chars3.py`: **Mouthy** (`elf`, wide jaw, snowballs: hand, slingshot, launcher, gatling), **Elf Robot 5000** (`robot`, replaces the mortar; slams mint, peppermint stick, lollipop, candy cane), **Brrrnard** (`frost`, tall, replaces the cocoa fountain; slows, every 4th pulse freezes 1 s, bosses only slow) and **Bowregard** (`archer`, pointy, replaces the reindeer). No stands. They turn in 8 directions (`CREW` in `sprites3d.py`). `chars.py`/`chars2.py` towers are the old designs.
- Sheets hold trimmed frames: `f[name] = [x, y, w, h, left, top]` from the ground point.
- Scenery is redrawn from cut-outs in depth order (`occ` in the level), so characters pass behind lamps and trees. Shadows are the sprite's silhouette laid along the sun direction.
## Decided with Will
- Yeti tall, truck long, naughty elf with blunt teeth and no pointy skirt, reindeer cute and friendly. No toys as baddies.

## Ideas suggested, not yet approved
- Levels: Train Yard, Coal Mine, Krampus's Castle. Baddies: Ice Wolf, Snow Mole, Frost Witch, Gingerbread Brute. Towers: Ornament Cannon, Tesla Tree, Nutcracker Guard. Tap-to-use items: Snow Globe, Coal Bomb, Hot Cocoa, Santa's Sleigh.

## Screen size and players (Dec 23, 2026)
- The stage is 844 wide and `SH` (390-642) tall, picked from the window shape in `fit()`; `VY` is how far down the 390-tall play area sits. Game coordinates never change: `paint()` is drawn inside a `translate(0, VY)`.
- Players: `wd-p-<id>` per player, `wd-players`, `wd-me`; online copy in Firestore `apps/workshop3d/profiles/<id>` (Will's `townwill-4cf01` project, same sign-in as Grandpa's Shed), merged with `mergeP` (best stars, latest upgrades) inside a transaction. `gone: true` marks a removed player. Only the Pages build talks to it. Test with the Firebase modules routed to a stand-in, never the real project.

## Balance and new characters (Dec 23, 2026)
- Will: the start is good, but maxed elves walked over the late waves and he ended with 1,000+ coins. So: **masters** (`MASTER` in the game: a costly fifth step, pick one of two per elf, `t.m`), and **`tough`** in `levels.js`: a health number per wave. Star upgrades also make late waves tougher (`STARPUSH`), or they would undo it. "Only Mouthy" and "No Upgrades" use a softened version.
- Finding `tough`: serve `out/` on port 9011 after `build.py preview`, then `python3 balance/tune.py "[1,2,...]"` writes `/tmp/tough_<n>.json` (it plays each level and moves each wave's number until baddies get the set share of the road). `balance/bot.py "[(level,'focus','all',{})]"` plays with none/half/all star upgrades. `focus` = few elves, maxed early (strongest); `mix` = many elves.
- **Wattson, Ginger Fred, Cash Kringle, Sheldon** (Will approved looks and names, Dec 23; `chars4.py`: `bulbhead`, `barrel`, `gman`; sheets `watt0-3 fred0-3 cash0-2 shel0-2 gman` in `sprites3d.py`).
  - Wattson (`watt`, from level 5): `shock()` jumps from baddie to baddie, goes through Sheldon's shield, double damage to Cash. Ginger Fred (`fred`, from level 6): `bake()` puts gingerbread men (`S.men`) on the road; `snack()` stops whoever walks into one, then they're `full` for 5 s so nobody can be held forever; bosses stomp through.
  - Cash (`cash`): takes 4% of unspent coins a second (`e.loot`), gives it all back when beaten (`dropLoot`), keeps it if he escapes. Sheldon (`shel`): `shielded()` = him and everyone up to 74 px behind him on the same road; snowballs and arrows do 12% (60% in Only Mouthy, or it can't be won). Robot 5000's slam breaks the shield for good, eating lowers it, frost ignores it. Frames `sb eb nb` = without the shield.
  - `UPG` grew to 16, so move-codes are 15 characters; 14-character codes still read. Add upgrades only at the end of the list.

## Intro film (Dec 23, 2026)
- 45 seconds, 10 shots. Full 3D frames would take 6-8 hours (Will: way too much), so it's built in layers: `film_layers.py <shot> 6` renders each background once and every character pose once (about 25 min for all: 1 2 3 4 5a 5b 5c 6 7 8), `film_cut.py [shots]` moves the layers and films them (about a minute; `film_cut.py still <shot> <t,t>` for a look), `film_sound.py` makes the music and effects and writes `out/film/film.mp4`. `film3d.py` = sets and the storyboard frames.
- Captions and shots are Claude's draft; Will likes it ("so cheesy").
- In the game: `../film/intro.mp4` (8.7 MB copy of `film.mp4`: `-b:v 1350k -maxrate 2600k -bufsize 5200k`, `+faststart`), Pages build only. `playFilm()` plays it once per player before level 1 (`seen.f0`), always with a Skip button, and from "Watch the movie" on the title screen; if it can't load the game just goes on.
