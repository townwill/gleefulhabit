// Rust Runners <-> pixelfx (MIT, github.com/patch-gg/pixelfx). Effects are drawn into a screen-sized pixel
// frame each tick and laid over the game canvas.
import { createFrame, clearFrame, createFx, composite } from "./core/index.js";
import * as spark from "./fx/impacts/hit-spark.js";
import * as poof from "./fx/spawn/poof.js";
import * as splash from "./fx/water/splash.js";
import * as ripples from "./fx/water/ripples.js";
import * as burst from "./fx/pickups/collect-burst.js";
import * as bolt from "./fx/lightning/lightning-strike.js";
import * as boom from "./fx/explosions/small-explosion.js";
import * as confetti from "./fx/ui/confetti.js";

const MODS = { spark, poof, splash, ripples, burst, bolt, boom, confetti };
const live = [];
let frame = null, img = null, cv = null, cx = null, W = 0, H = 0;

function spawn(name, x, y, o = {}) {
  const m = MODS[name];
  if (!m || live.length > 48) return null;
  const fx = createFx(m, { seed: (Math.random() * 1e6) | 0, ...o, x: 0, y: 0 });
  fx.wx = x; fx.wy = y;
  live.push(fx);
  return fx;
}
function draw(ctx, camX, camY, vw, vh, dt) {
  if (!live.length) return;
  if (!frame || W !== vw || H !== vh) {
    W = vw; H = vh; frame = createFrame(W, H); img = new ImageData(W, H);
    cv = document.createElement("canvas"); cv.width = W; cv.height = H; cx = cv.getContext("2d");
  }
  clearFrame(frame);
  for (let i = live.length - 1; i >= 0; i--) {
    const f = live[i];
    if (dt > 0) f.update(Math.min(dt, 0.05));
    if (f.done()) { live.splice(i, 1); continue; }
    const x = Math.round(f.wx - camX), y = Math.round(f.wy - camY);
    if (x < -180 || x > W + 180 || y < -40 || y > H + 300) continue;
    f.options.x = x; f.options.y = y;
    f.draw(frame);
  }
  composite(frame, img.data, null);
  cx.putImageData(img, 0, 0);
  ctx.drawImage(cv, 0, 0);
}
window.PFX = { spawn, draw, count: () => live.length, clear: () => { live.length = 0; } };
