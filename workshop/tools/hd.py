"""2x sprite pipeline: EPX upscale on palette letters, then height-map lighting from the top-left."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from sprites import PAL, SP

def grid(name):
    rows = SP[name]; w = max(len(r) for r in rows)
    return np.array([list(r.ljust(w, '.')) for r in rows])

def epx(G):
    h, w = G.shape; P = np.pad(G, 1, constant_values='.')
    out = np.empty((h * 2, w * 2), dtype=G.dtype)
    for y in range(h):
        for x in range(w):
            p = P[y+1, x+1]; A = P[y, x+1]; B = P[y+1, x+2]; C = P[y+1, x]; D = P[y+2, x+1]
            o1 = o2 = o3 = o4 = p
            if C == A and C != D and A != B: o1 = A
            if A == B and A != C and B != D: o2 = B
            if D == C and D != B and C != A: o3 = C
            if B == D and B != A and D != C: o4 = D
            out[2*y, 2*x], out[2*y, 2*x+1], out[2*y+1, 2*x], out[2*y+1, 2*x+1] = o1, o2, o3, o4
    return out

BAYER = np.array([[0, 2], [3, 1]]) / 4.0 - 0.375
LX, LY = -0.62, -0.78  # light from top-left

def shade(G, strength=1.0, glow=()):
    h, w = G.shape
    mask = G != '.'; outl = G == 'k'; inner = mask & ~outl
    rgb = np.zeros((h, w, 3), np.float32)
    for ch in np.unique(G):
        if ch == '.': continue
        rgb[G == ch] = PAL[ch]
    # height: overall body + per-colour bumps
    body = ndi.distance_transform_edt(ndi.binary_fill_holes(mask))
    body = np.minimum(body, 9) / 9.0
    reg = np.zeros((h, w), np.float32)
    for ch in np.unique(G[inner]):
        m = (G == ch) & inner
        lab, n = ndi.label(m)
        d = ndi.distance_transform_edt(m)
        reg = np.maximum(reg, np.minimum(d, 3.5) / 3.5 * m)
    H = ndi.gaussian_filter(0.7 * np.sqrt(body) + 0.45 * reg, 0.9)
    gy, gx = np.gradient(H)
    lam = -(gx * LX + gy * LY) * 3.2 * strength
    soft = np.isin(G, list('pPWw'))
    lam = np.where(soft, lam * 0.6, lam)
    f = np.clip(1.0 + lam, 0.6, 1.4)
    # ordered dither + quantize to 5 steps
    yy, xx = np.mgrid[0:h, 0:w]
    q = np.round((f - 1.0) / 0.08 + BAYER[yy % 2, xx % 2] * 0.45) * 0.08 + 1.0
    q = np.clip(q, 0.64, 1.36)
    out = rgb.copy()
    lit = q > 1; dark = q < 1
    # hue-shifted light: highlights warm, shadows cool
    warm = np.array([255, 244, 214], np.float32); cool = np.array([40, 44, 92], np.float32)
    t = (q - 1)[..., None]
    out = np.where(lit[..., None], rgb + (warm - rgb) * np.clip(t * 1.35, 0, 1), out)
    out = np.where(dark[..., None], rgb * (1 + t * 0.9) + (cool - rgb * (1 + t * 0.9)) * np.clip(-t * 0.55, 0, 1), out)
    for ch in glow:  # emissive colours stay bright
        m = G == ch; out[m] = rgb[m]
    # ambient occlusion: darken inner pixels next to the outline on the bottom/right
    ao = inner & (np.roll(outl, -1, 0) | np.roll(outl, -1, 1))
    out[ao] *= 0.88
    rim = inner & (np.roll(outl, 1, 0) | np.roll(outl, 1, 1)) & ~ao
    out[rim] = out[rim] + (np.array([255, 255, 255]) - out[rim]) * 0.18
    # selective outline: top/left outline picks up neighbour colour
    nb = np.zeros_like(out); cnt = np.zeros((h, w), np.float32)
    for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
        sh = np.roll(np.roll(inner, dy, 0), dx, 1); c = np.roll(np.roll(rgb, dy, 0), dx, 1)
        nb += c * sh[..., None]; cnt += sh
    sel = outl & (cnt > 0)
    avg = nb[sel] / cnt[sel][:, None]
    out[outl] = np.array([26, 22, 34])
    toplit = sel & (np.roll(inner, -1, 0) | np.roll(inner, -1, 1))
    m2 = toplit[sel]
    o = out[sel]; o[m2] = avg[m2] * 0.42; out[sel] = o
    a = (mask * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.clip(out, 0, 255).astype(np.uint8), a]), "RGBA")

GLOW = {'ghost2': ('W', 'y', 'n'), 'workshop': ('n', 'y'), 'imp': ('f', 'F'), 'star': ('y', 'n'), 'bat': ('f', 'F')}
def hd(name, strength=1.0):
    return shade(epx(grid(name)), strength, GLOW.get(name, ()))

if __name__ == "__main__":
    # contact sheet of every sprite at 2x zoom, for checking art changes
    import os
    names = list(SP)
    ims = [hd(n) for n in names]
    sheet = Image.new("RGBA", (sum(i.width for i in ims) + 8 * len(ims), 80), (226, 234, 246, 255)); x = 4
    for im in ims: sheet.alpha_composite(im, (x, 80 - im.height)); x += im.width + 8
    os.makedirs("out", exist_ok=True); sheet.resize((sheet.width * 2, 160), Image.NEAREST).save("out/sprites.png"); print("wrote out/sprites.png")
