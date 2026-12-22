# Workshop Defense in 3D: models and plan

Will approved replacing the pixel art with these Blender models (Dec 21, 2026). Nothing here is used by the live game yet.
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

## Level 1 to do
1. Render the background without characters (2x), save as webp. Update blocked tiles for the new tree, pond, rock, lamp and workshop spots.
2. Animate: walk loops for the baddies (toward viewer, away, side; mirror the side), ghost float, truck wheels; idle and attack frames for towers. Reindeer uses open eyes, with `happy=1` for blinks and kills.
3. Visible differences for the 3 upgrades of each tower.
4. Swap sprites in `game.src.html` / `build.py` (transparent webp sheets, 2x-3x). Keep the page one self-contained file and watch its size.
5. Test in a browser at 844x390, then show Will a playable level 1 before doing levels 2 and 3.

Watch for: the truck is about three tiles long and may swing wide on corners; the pale ghost may be hard to see on snow (add glow); store menu can use larger renders.

## Decided with Will
- Yeti tall, truck long, naughty elf with blunt teeth and no pointy skirt, reindeer cute and friendly. No toys as baddies.

## Ideas suggested, not yet approved
- Levels: Train Yard, Coal Mine, Krampus's Castle. Baddies: Ice Wolf, Snow Mole, Frost Witch, Gingerbread Brute. Towers: Ornament Cannon, Tesla Tree, Nutcracker Guard. Tap-to-use items: Snow Globe, Coal Bomb, Hot Cocoa, Santa's Sleigh.
