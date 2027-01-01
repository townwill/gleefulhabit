"""2x map painter: 844x390 backgrounds with lighting from the top-left."""
import numpy as np, cv2, random, json
from PIL import Image
from scipy import ndimage as ndi
import hd

W, H, T, OX, OY = 844, 390, 48, 38, 2
yy, xx = np.mgrid[0:H, 0:W]
LIGHT = np.array([-0.62, -0.78])
HUD = [(0,0),(1,0),(2,0),(3,0),(4,0),(12,0),(13,0),(14,0),(15,0),(0,7),(1,7),(2,7),(3,7),(4,7),(5,7),(13,7),(14,7),(15,7)]
C = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
BAY4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47)
DITH = BAY4[yy % 4, xx % 4]

def cells_of(wps):
    cells = []
    for a, b in zip(wps, wps[1:]):
        (x1, y1), (x2, y2) = a, b
        dx = (x2 > x1) - (x2 < x1); dy = (y2 > y1) - (y2 < y1); x, y = x1, y1
        while (x, y) != (x2, y2): cells.append((x, y)); x += dx; y += dy
    cells.append(wps[-1]); return cells

def blur_noise(rng, sigma, amp):
    return ndi.gaussian_filter(rng.standard_normal((H, W)), sigma) * amp

def lit(height, k):
    gy, gx = np.gradient(height)
    return -(gx * LIGHT[0] + gy * LIGHT[1]) * k

def ramp(v, cols, steps=None):
    """v in [0,1] -> colour from a list, dithered."""
    n = len(cols); idx = np.clip(np.round(v * (n - 1) + DITH * 0.9), 0, n - 1).astype(int)
    return np.stack([C(c) for c in cols])[idx]

class World:
    def __init__(self, seed, snow, tint=None):
        self.rng = np.random.default_rng(seed); random.seed(seed)
        self.snow = snow
        hgt = blur_noise(self.rng, 16, 260) + blur_noise(self.rng, 5, 14)
        self.hgt = hgt
        v = np.clip(0.62 + lit(hgt, 1.0), 0, 1)
        self.img = ramp(v, snow)
        n = self.rng.random((H, W))
        self.img[n > 0.995] = C('#ffffff')
        # sparkles and twigs poking through the snow
        for _ in range(70):
            x, y = int(self.rng.integers(2, W - 3)), int(self.rng.integers(2, H - 3))
            self.img[y, x - 1:x + 2] = C('#ffffff'); self.img[y - 1:y + 2, x] = C('#ffffff')
        for _ in range(26):
            x, y = int(self.rng.integers(4, W - 6)), int(self.rng.integers(4, H - 6))
            for k in range(4): self.img[y - k, x + (k % 2)] = C('#6b5a4a')
            self.img[y - 2, x + 2] = C('#6b5a4a'); self.img[y + 1, x - 1:x + 3] = C('#9fb0cc')
        # animal tracks
        for _ in range(3):
            x, y = float(self.rng.integers(40, W - 80)), float(self.rng.integers(30, H - 30)); a = self.rng.uniform(0, 6.28)
            for k in range(10):
                a += self.rng.uniform(-.3, .3); x += np.cos(a) * 7; y += np.sin(a) * 7
                for o in (-2, 2):
                    px, py = int(x - np.sin(a) * o), int(y + np.cos(a) * o)
                    if 1 <= px < W - 2 and 1 <= py < H - 2: self.img[py:py + 2, px:px + 2] = C('#b3c3de')
        self.blocked = set(HUD); self.objects = []; self.shadow = np.zeros((H, W), np.float32)
        self.pm = np.zeros((H, W), bool)
    def tile(self, tx, ty): return OX + tx * T, OY + ty * T
    def block(self, *ts):
        for t in ts:
            if 0 <= t[0] < 16 and 0 <= t[1] < 8: self.blocked.add(tuple(t))

    # ---------- lake ----------
    def lake(self, x0t, y0t, x1t, y1t):
        x0, y0 = self.tile(x0t, y0t); x1, y1 = self.tile(x1t + 1, y1t + 1)
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2 + 2, (x1 - x0) / 2 - 2, (y1 - y0) / 2 - 4
        e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        water = e <= 1
        bank = (e <= 1.18) & ~water
        im = self.img
        # ice: gradient + streaks
        v = np.clip(0.35 + (xx - x0) / (x1 - x0) * 0.25 + (yy - y0) / (y1 - y0) * 0.25 + DITH * 0.05, 0, 1)
        ice = ramp(v, ['#7fb5dc', '#8fc3e6', '#a3d2ef', '#b6def5', '#c7e8f9'])
        streak = (((xx + yy * 1.6) % 46) < 3) & water
        ice[streak] = ice[streak] * 0.6 + C('#ffffff') * 0.4
        # inner shadow on the top-left (bank casts onto ice)
        ish = water & (((xx + 7 - cx) / rx) ** 2 + ((yy + 9 - cy) / ry) ** 2 > 1)
        ice[ish] = ice[ish] * 0.78 + C('#3d5f8f') * 0.22
        im[water] = ice[water]
        # cracks
        for _ in range(7):
            px, py = cx + self.rng.uniform(-rx * .6, rx * .6), cy + self.rng.uniform(-ry * .5, ry * .5)
            a = self.rng.uniform(0, 6.28)
            for s in range(self.rng.integers(18, 40)):
                a += self.rng.uniform(-.5, .5); px += np.cos(a); py += np.sin(a)
                ix, iy = int(px), int(py)
                if 0 <= iy < H and 0 <= ix < W and water[iy, ix]: im[iy, ix] = C('#5f93bf');
                if 0 <= iy - 1 < H and 0 <= ix < W and water[iy - 1, ix]: im[iy - 1, ix] = C('#e6f6ff')
        # snow patches on ice
        for _ in range(9):
            px, py = cx + self.rng.uniform(-rx * .7, rx * .7), cy + self.rng.uniform(-ry * .6, ry * .6)
            m = (((xx - px) / self.rng.uniform(5, 14)) ** 2 + ((yy - py) / self.rng.uniform(2, 5)) ** 2 <= 1) & water
            im[m] = C('#eaf3fc'); im[m & ~np.roll(m, 1, 0)] = C('#ffffff')
        # raised bank
        bv = np.clip(0.6 + ((xx - cx) * LIGHT[0] / rx + (yy - cy) * LIGHT[1] / ry) * -0.5, 0, 1)
        im[bank] = ramp(bv, ['#b7c8e3', '#d3e0f2', '#eef4fc', '#ffffff'])[bank]
        rim = bank & ~np.roll(bank, 1, 0)
        for ty in range(y0t, y1t + 1):
            for tx in range(x0t, x1t + 1):
                px, py = self.tile(tx, ty)
                if (((px + 24 - cx) / rx) ** 2 + ((py + 24 - cy) / ry) ** 2) <= 1.05: self.block((tx, ty))
        self.water = water

    # ---------- paths ----------
    def paths(self, path_list, style, ice=()):
        pm = np.zeros((H, W), np.uint8)
        for wps in path_list:
            cells = cells_of(wps)
            for c in cells: self.block(c)
            for p, q in zip(cells, cells[1:]):
                xa, ya = self.tile(*p); xb, yb = self.tile(*q)
                x0, x1 = min(xa, xb), max(xa, xb) + T; y0, y1 = min(ya, yb), max(ya, yb) + T
                if p[1] == q[1]: cv2.rectangle(pm, (max(0, x0 + 6) if min(p[0], q[0]) >= 0 else 0, y0 + 6), (x1 - 7, y1 - 7), 1, -1)
                else: cv2.rectangle(pm, (x0 + 6, y0), (x1 - 7, y1 - 1), 1, -1)
            # entrance from the left edge
            ex, ey = self.tile(*wps[0]); cv2.rectangle(pm, (0, ey + 6), (ex + 24, ey + T - 7), 1, -1)
            lx, ly = self.tile(*wps[-1]); cv2.rectangle(pm, (lx, ly + 6), (lx + T + 14, ly + T - 7), 1, -1)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        pm = cv2.morphologyEx(pm, cv2.MORPH_CLOSE, k).astype(bool)
        self.pm = pm
        im = self.img
        mortar, stones, dust = style['mortar'], style['stones'], style.get('dust', '#e9eef7')
        im[pm] = C(mortar)
        # cobbles
        occ = ~pm.copy()
        tries = 0
        while tries < 24000:
            tries += 1
            w = int(self.rng.integers(7, 14)); h = int(self.rng.integers(5, 9))
            x = int(self.rng.integers(1, W - w - 1)); y = int(self.rng.integers(1, H - h - 1))
            if occ[y - 1:y + h + 1, x - 1:x + w + 1].any(): continue
            occ[y:y + h, x:x + w] = True
            base = C(random.choice(stones)) * self.rng.uniform(0.94, 1.06)
            blk = np.ones((h, w), bool); blk[0, 0] = blk[0, -1] = blk[-1, 0] = blk[-1, -1] = False
            cell = np.zeros((h, w, 3), np.float32); cell[:] = base
            cell[0, :] = np.minimum(base * 1.22 + 12, 255); cell[:, 0] = np.minimum(base * 1.12 + 6, 255)
            cell[-1, :] = base * 0.72; cell[:, -1] = base * 0.8
            if w > 8 and h > 5:
                cell[1, 1:3] = np.minimum(base * 1.35, 255)
                sx, sy = int(self.rng.integers(2, w - 2)), int(self.rng.integers(2, h - 2)); cell[sy, sx] = base * 0.85
            sub = im[y:y + h, x:x + w]; sub[blk] = cell[blk]
        # snow dust on stones near the edges
        dist = ndi.distance_transform_edt(pm)
        dn = self.rng.random((H, W))
        dusty = pm & (dn < np.clip(0.55 - dist / 14, 0, 0.55))
        im[dusty] = im[dusty] * 0.3 + C(dust) * 0.7
        # ice crossing
        if ice:
            icem = np.zeros((H, W), bool)
            for (tx, ty) in ice:
                x0, y0 = self.tile(tx, ty); icem[y0:y0 + T, x0:x0 + T] = True
            icem &= pm
            v = np.clip(0.5 + (xx % 48) / 120 + DITH * 0.1, 0, 1)
            im[icem] = ramp(v, ['#a9d6f2', '#bfe3f8', '#d4eefc', '#e8f7ff'])[icem]
            st = icem & (((xx * 2 + yy) % 23) < 2); im[st] = C('#ffffff')
            sk = icem & ((yy % 9) == 0) & (self.rng.random((H, W)) < 0.35); im[sk] = C('#8fc0e2')
        # recessed: shadow from the bank on the top/left inner edge
        sh = pm & ~np.roll(np.roll(pm, 5, 0), 4, 1)
        im[sh] = im[sh] * 0.62 + C('#2c3550') * 0.38
        sh2 = pm & ~np.roll(np.roll(pm, 9, 0), 7, 1) & ~sh
        im[sh2] = im[sh2] * 0.85 + C('#2c3550') * 0.15
        # snow bank lip around the path
        d_out = ndi.distance_transform_edt(~pm)
        bank = (d_out > 0) & (d_out <= 6)
        gy, gx = np.gradient(d_out)
        face = -(gx * LIGHT[0] + gy * LIGHT[1])  # >0 faces light
        v = np.clip(0.55 - face * 0.55 + (6 - d_out) / 18 + DITH * 0.12, 0, 1)
        im[bank] = ramp(v, ['#aebfdc', '#c9d7ec', '#e4ecf8', '#f7faff', '#ffffff'])[bank]
        lip = (d_out > 0) & (d_out <= 1.5) & (face > 0)
        im[lip] = C('#9fb2d2')
        # lumpy lip
        for _ in range(500):
            ys, xs = np.nonzero(bank & (d_out < 2.5))
            break
        idx = self.rng.choice(len(ys), size=min(900, len(ys)), replace=False)
        for i in idx:
            y, x = ys[i], xs[i]
            if self.rng.random() < 0.5 and 0 < y < H - 1 and pm[y + 1, x]: im[y + 1, x] = C('#eef3fb')

    # ---------- objects ----------
    def put(self, spr, x, y, cast=True, sort=None):
        """spr: RGBA PIL image; x,y = top-left in px."""
        self.objects.append((sort if sort is not None else y + spr.height, spr, int(x), int(y), cast))
    def cast_shadow(self, spr, x, y):
        a = (np.asarray(spr)[..., 3] > 0).astype(np.float32)
        h, w = a.shape; base = h - 2
        M = np.float32([[1, -0.75, 0.75 * base], [0, -0.32, 1.32 * base]])
        sh = cv2.warpAffine(a, M, (w + h, h + 4), flags=cv2.INTER_NEAREST)
        ys, xs = np.nonzero(sh)
        tx, ty = xs + x, ys + y
        ok = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
        self.shadow[ty[ok], tx[ok]] = 1
    def at(self, spr, tx, ty, dx=0, dy=0, block=True, cast=True):
        x = OX + tx * T + (T - spr.width) // 2 + dx; y = OY + ty * T + T - spr.height - 3 + dy
        self.put(spr, x, y, cast)
        if block: self.block((tx, ty))
    def render(self, tint=None, glows=(), vignette=0.18):
        im = self.img
        for (_, spr, x, y, cast) in self.objects:
            if cast: self.cast_shadow(spr, x, y)
        sm = ndi.binary_opening(self.shadow > 0, iterations=1)
        im[sm] = im[sm] * 0.76 + C('#3a4a78') * 0.12
        out = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        for (_, spr, x, y, cast) in sorted(self.objects, key=lambda o: o[0]):
            out.alpha_composite(spr, (x, y)) if x >= 0 and y >= 0 else out.paste(spr, (x, y), spr)
        a = np.asarray(out).astype(np.float32)
        if tint: a[..., :3] = a[..., :3] * (1 - tint[1]) + C(tint[0]) * tint[1]
        for (gx, gy, r, col, s) in glows:
            d = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2); f = np.clip(1 - d / r, 0, 1) ** 1.6 * s
            f = np.clip(f + DITH * 0.04 * (f > 0), 0, 1)
            a[..., :3] = a[..., :3] * (1 - f[..., None]) + C(col) * f[..., None]
        v = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        a[..., :3] *= (1 - np.clip(v - 0.55, 0, 1) * vignette)[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").convert("RGB")

# ---------- procedural props ----------
def outline(a_rgb, alpha, col='#1a1622'):
    m = alpha > 0; edge = ndi.binary_dilation(m) & ~m
    a_rgb[edge] = C(col); alpha[edge] = 255
    return a_rgb, alpha

def pine(seed, scale=1.0):
    rng = np.random.default_rng(seed)
    w, h = int(46 * scale), int(64 * scale)
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.uint8)
    cx = w / 2; tiers = 4
    greens = ['#123d24', '#1b5a32', '#24733d', '#2f8a43', '#45a552']
    for t in range(tiers):
        top = int((4 + t * 11) * scale); bot = int((22 + t * 12) * scale); half = (9 + t * 5.5) * scale
        for y in range(top, min(bot, h - int(8 * scale))):
            p = (y - top) / max(1, bot - top); hw = 2 + half * p
            for x in range(int(cx - hw), int(cx + hw) + 1):
                if not (0 <= x < w): continue
                u = (x - cx) / max(hw, 1)
                v = 0.62 - u * 0.4 - p * 0.25 + rng.uniform(-.05, .05)
                if (x + y * 3) % 7 == 0 and p > .3: v -= .2
                k = int(np.clip(round(v * 4 + BAY4[y % 4, x % 4] * .8), 0, 4))
                rgb[y, x] = C(greens[k]); al[y, x] = 255
            # tier underside shadow
        for x in range(w):
            y = min(bot, h - int(8 * scale)) - 1
            if al[y, x]: rgb[y, x] *= 0.7
        # snow along the upper-left edge of each tier
        for y in range(top, top + int(7 * scale)):
            p = (y - top) / max(1, bot - top); hw = 2 + half * p
            for x in range(int(cx - hw), int(cx + hw * 0.35) + 1):
                if 0 <= x < w and rng.random() < 0.72 - (y - top) * 0.09:
                    rgb[y, x] = C('#ffffff') if x < cx - hw * 0.3 or rng.random() < .5 else C('#d8e4f4'); al[y, x] = 255
    # trunk
    tw = int(6 * scale); th = int(8 * scale); tx0 = int(cx - tw / 2); ty0 = h - th
    rgb[ty0:h, tx0:tx0 + tw] = C('#6b4426'); rgb[ty0:h, tx0:tx0 + 2] = C('#8a5a36'); rgb[ty0:h, tx0 + tw - 2:tx0 + tw] = C('#4a2c18'); al[ty0:h, tx0:tx0 + tw] = 255
    # star on some
    rgb, al = outline(rgb, al, '#0d2416')
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), al]), "RGBA")

def cane(size=1):
    h = int(26 * size); w = int(16 * size); r = 5 * size; th = 3.2 * size
    rgb = np.zeros((h + 2, w + 2, 3), np.float32); al = np.zeros((h + 2, w + 2), np.uint8)
    cx, cy = 1 + r + th, 1 + r + th
    Y, X = np.mgrid[0:h + 2, 0:w + 2]
    hook = (np.abs(np.hypot(X - cx, Y - cy) - r) <= th) & (Y <= cy)
    stem = (np.abs(X - (cx + r)) <= th) & (Y >= cy) & (Y <= h)
    m = hook | stem
    stripe = ((X + Y) // max(1, int(3 * size))) % 2 == 0
    rgb[m & stripe] = C('#d8333a'); rgb[m & ~stripe] = C('#ffffff')
    # shading: left lit, right dark
    lx = np.where(stem, (X - (cx + r)) / th, (np.hypot(X - cx, Y - cy) - r) / th)
    rgb[m & (lx > 0.35)] *= 0.72
    rgb[m & (lx < -0.45)] = np.minimum(rgb[m & (lx < -0.45)] * 1.1 + 20, 255)
    al[m] = 255
    rgb, al = outline(rgb, al)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), al]), "RGBA")

def lantern():
    w, h = 14, 40
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.uint8)
    rgb[12:h, 6:8] = C('#2a2430'); al[12:h, 6:8] = 255
    rgb[h - 3:h, 3:11] = C('#2a2430'); al[h - 3:h, 3:11] = 255
    rgb[2:13, 2:12] = C('#2a2430'); al[2:13, 2:12] = 255
    rgb[4:11, 4:10] = C('#ffd34d'); rgb[4:7, 4:10] = C('#fff1b8')
    rgb[0:3, 4:10] = C('#ffffff'); al[0:3, 4:10] = 255
    return Image.fromarray(np.dstack([rgb.astype(np.uint8), al]), "RGBA")

def building(theme):
    """3/4 view building, about 104 x 118 px. Door on the front-left."""
    w, h = 108, 122
    im = Image.new("RGBA", (w, h)); a = np.zeros((h, w, 4), np.uint8)
    def poly(pts, col, shade=None):
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); m = m.astype(bool)
        a[m, :3] = C(col).astype(np.uint8) if shade is None else shade[m]; a[m, 3] = 255; return m
    fx0, fx1, fy0, fy1 = 4, 76, 58, 118   # front wall
    sx1, skew = 100, 14                     # side wall to the right, rising
    wall, wall2, wall3 = theme['wall']
    front = poly([(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], wall)
    side = poly([(fx1, fy0), (sx1, fy0 - skew), (sx1, fy1 - skew), (fx1, fy1)], wall3)
    # wall texture
    Y, X = np.mgrid[0:h, 0:w]
    if theme['tex'] == 'brick':
        mort = front & (((Y - fy0) % 7 == 0) | (((X + ((Y - fy0) // 7 % 2) * 6) % 12 == 0)))
        a[mort, :3] = C(wall2).astype(np.uint8)
        hi = front & ((Y - fy0) % 7 == 1); a[hi, :3] = np.minimum(C(wall) * 1.12, 255).astype(np.uint8)
        sm = side & (((Y - fy0 + (X - fx1) * skew / (sx1 - fx1)).astype(int) % 7) == 0); a[sm, :3] = (C(wall3) * 0.8).astype(np.uint8)
    elif theme['tex'] == 'planks':
        pl = front & ((X - fx0) % 9 == 0); a[pl, :3] = C(wall2).astype(np.uint8)
        hi = front & ((X - fx0) % 9 == 1); a[hi, :3] = np.minimum(C(wall) * 1.15, 255).astype(np.uint8)
        xb = front & ((np.abs((X - fx0) - (Y - fy0 - 20)) < 2) | (np.abs((X - fx0) + (Y - fy0 - 20) - 72) < 2)) & (Y > fy0 + 20)
        sp = side & ((X - fx1) % 8 == 0); a[sp, :3] = (C(wall3) * 0.8).astype(np.uint8)
    else:  # candy stripes trim
        st = front & ((Y - fy0) % 12 < 3); a[st, :3] = C(wall2).astype(np.uint8)
        ss = side & (((Y - fy0 + (X - fx1) * skew / (sx1 - fx1)).astype(int) % 12) < 3); a[ss, :3] = (C(wall2) * 0.8).astype(np.uint8)
    # AO at wall bottom
    ao = (front | side) & (Y > fy1 - 4 - np.where(X > fx1, (X - fx1) * skew / (sx1 - fx1), 0))
    a[ao, :3] = (a[ao, :3] * 0.8).astype(np.uint8)
    # roof: front gable face is the snow-loaded slope seen from the front
    r1, r2, r3 = theme['roof']
    ry = fy0 - 4
    front_roof = poly([(fx0 - 6, ry + 6), (fx1 + 4, ry + 6), (fx1 - 8, ry - 30), (fx0 + 8, ry - 30)], r1)
    side_roof = poly([(fx1 + 4, ry + 6), (sx1 + 6, ry - 8), (sx1 - 6, ry - 40), (fx1 - 8, ry - 30)], r3)
    shingle = front_roof & (((Y - ry) % 6) == 0); a[shingle, :3] = C(r2).astype(np.uint8)
    sh2 = front_roof & (((X + ((Y - ry) // 6 % 2) * 4) % 8) == 0) & ~shingle; a[sh2, :3] = C(r2).astype(np.uint8)
    # thick snow on roof
    snow = poly([(fx0 - 8, ry - 2), (fx1 + 6, ry - 2), (fx1 - 6, ry - 32), (fx0 + 10, ry - 32)], '#f4f8ff')
    snow2 = poly([(fx1 + 6, ry - 2), (sx1 + 8, ry - 16), (sx1 - 4, ry - 42), (fx1 - 6, ry - 32)], '#c9d6ec')
    # snow lip & icicles
    lipm = np.zeros((h, w), bool); lipm[ry - 2:ry + 3, fx0 - 8:fx1 + 7] = True
    a[lipm, :3] = C('#ffffff').astype(np.uint8); a[lipm, 3] = 255
    rng = np.random.default_rng(3)
    for x in range(fx0 - 4, fx1 + 4, 5):
        L = int(rng.integers(3, 9)); a[ry + 3:ry + 3 + L, x, :3] = C('#cfeaff').astype(np.uint8); a[ry + 3:ry + 3 + L, x, 3] = 255
        a[ry + 3:ry + 3 + L // 2, x + 1, :3] = C('#ffffff').astype(np.uint8); a[ry + 3:ry + 3 + L // 2, x + 1, 3] = 255
    sb = snow & ((Y - (ry - 32)) < 3); a[sb, :3] = C('#ffffff').astype(np.uint8)
    sd = snow & (((X * 3 + Y * 5) % 17) == 0); a[sd, :3] = C('#dbe6f5').astype(np.uint8)
    # chimney
    cx0, cy0 = fx1 - 18, ry - 52
    poly([(cx0, cy0), (cx0 + 12, cy0), (cx0 + 12, ry - 22), (cx0, ry - 22)], theme['chimney'])
    poly([(cx0 + 12, cy0 - 3), (cx0 + 17, cy0 - 6), (cx0 + 17, ry - 26), (cx0 + 12, ry - 22)], '#5a1a22')
    if theme.get('stripes'):
        for k in range(0, 30, 6): a[cy0 + k:cy0 + k + 3, cx0:cx0 + 12, :3] = C('#ffffff').astype(np.uint8)
    poly([(cx0 - 2, cy0 - 4), (cx0 + 14, cy0 - 4), (cx0 + 19, cy0 - 7), (cx0 + 2, cy0 - 7)], '#ffffff')
    poly([(cx0 - 2, cy0 - 4), (cx0 + 14, cy0 - 4), (cx0 + 14, cy0), (cx0 - 2, cy0)], '#e6eef9')
    # windows (glowing) + sills
    for wx in (fx0 + 40, fx0 + 56):
        poly([(wx - 1, fy0 + 12), (wx + 13, fy0 + 12), (wx + 13, fy0 + 30), (wx - 1, fy0 + 30)], '#2a1a14')
        poly([(wx + 1, fy0 + 14), (wx + 11, fy0 + 14), (wx + 11, fy0 + 28), (wx + 1, fy0 + 28)], '#ffc94a')
        poly([(wx + 1, fy0 + 14), (wx + 11, fy0 + 14), (wx + 11, fy0 + 18), (wx + 1, fy0 + 18)], '#fff1b8')
        a[fy0 + 14:fy0 + 28, wx + 6, :3] = C('#9e6a20').astype(np.uint8); a[fy0 + 21, wx + 1:wx + 11, :3] = C('#9e6a20').astype(np.uint8)
        poly([(wx - 3, fy0 + 30), (wx + 15, fy0 + 30), (wx + 15, fy0 + 33), (wx - 3, fy0 + 33)], '#ffffff')
    # side window
    poly([(fx1 + 8, fy0 + 10), (fx1 + 17, fy0 + 6), (fx1 + 17, fy0 + 22), (fx1 + 8, fy0 + 26)], '#e0a030')
    # door (front-left)
    dx0 = fx0 + 8
    poly([(dx0, fy0 + 22), (dx0 + 22, fy0 + 22), (dx0 + 22, fy1), (dx0, fy1)], '#2a1a14')
    poly([(dx0 + 2, fy0 + 24), (dx0 + 20, fy0 + 24), (dx0 + 20, fy1), (dx0 + 2, fy1)], theme['door'])
    for k in (dx0 + 7, dx0 + 14): a[fy0 + 25:fy1, k, :3] = (C(theme['door']) * 0.75).astype(np.uint8)
    a[fy0 + 24:fy1, dx0 + 2:dx0 + 4, :3] = np.minimum(C(theme['door']) * 1.2, 255).astype(np.uint8)
    # wreath
    wc = (np.hypot(X - (dx0 + 11), Y - (fy0 + 33)) <= 5) & (np.hypot(X - (dx0 + 11), Y - (fy0 + 33)) >= 2.5)
    a[wc, :3] = C('#2f8a43').astype(np.uint8); a[wc & ((X + Y) % 3 == 0), :3] = C('#d8333a').astype(np.uint8)
    a[fy0 + 37:fy0 + 40, dx0 + 9:dx0 + 14, :3] = C('#d8333a').astype(np.uint8)
    # sign
    poly([(fx0 + 36, fy0 + 36), (fx0 + 70, fy0 + 36), (fx0 + 70, fy0 + 46), (fx0 + 36, fy0 + 46)], '#2a1a14')
    poly([(fx0 + 37, fy0 + 37), (fx0 + 69, fy0 + 37), (fx0 + 69, fy0 + 45), (fx0 + 37, fy0 + 45)], theme['sign'])
    for k in range(5): a[fy0 + 40:fy0 + 42, fx0 + 40 + k * 6:fx0 + 43 + k * 6, :3] = C('#9e1f2b').astype(np.uint8)
    # outline the silhouette
    al = a[..., 3]; m = al > 0; edge = ndi.binary_dilation(m) & ~m
    a[edge, :3] = C('#1a1622').astype(np.uint8); a[edge, 3] = 255
    return Image.fromarray(a, "RGBA")

def hd_swap(name, swap):
    G = hd.grid(name)
    for k, v in swap.items(): G = np.where(hd.grid(name) == k, v, G)
    return hd.shade(hd.epx(G), 1.0, hd.GLOW.get(name, ()))

PRESENTS = [None, {'b': 'g', 'B': 'd'}, {'b': 'm', 'B': 'r', 'r': 'y'}, {'b': 'y', 'B': 'Y'}]
BROWN = {'mortar': '#5a4232', 'stones': ['#b39274', '#a3825f', '#c4a585', '#9c7b5c', '#b89a7a']}
CANDY = {'mortar': '#6e2f47', 'stones': ['#f2c9d6', '#e8a9bd', '#f7dde5', '#d98aa3', '#fbe9ee'], 'dust': '#fff4f8'}
SNOW = ['#bfcde4', '#d2deef', '#e2eaf6', '#edf2fa', '#f7f9fd']
DUSK = ['#a9b3d6', '#bcc4e2', '#ccd3ea', '#dae0f1', '#e7ebf6']

def goal_at(wd, b, tx, ty_bottom):
    x = OX + tx * T - 6; y = OY + (ty_bottom + 1) * T - b.height + 4
    wd.put(b, x, y, True, sort=y + b.height)
    for t in [(tx, ty_bottom - 1), (tx + 1, ty_bottom - 1), (tx, ty_bottom), (tx + 1, ty_bottom)]: wd.block(t)
    return x, y

def presents(wd):
    for i, tx in enumerate((13, 14, 15)):
        wd.at(hd_swap('present', PRESENTS[i] or {}), tx, 7, dy=-8, block=False)

def tree_v(i): return pine(100 + i, 1.0 + (i % 3) * 0.06)

def level1():
    wd = World(5, SNOW)
    wd.lake(1, 4, 3, 6)
    wd.paths([[(-1, 1), (5, 1), (5, 5), (9, 5), (9, 2), (12, 2), (12, 6), (14, 6)]], BROWN)
    for i, t in enumerate([(7,0),(8,0),(14,0),(15,0),(0,3),(15,2),(10,7),(11,7),(0,7),(1,7),(3,0),(1,0),(16,5),(-1,5),(16,1),(-1,2),(-1,7),(16,7)]):
        wd.at(tree_v(i), *t, dy=4)
    for t in [(9, 0), (10, 0), (11, 0), (12, 0), (13, 1)]: wd.at(cane(1), *t)
    g = hd.hd('ginger')
    wd.at(g, 7, 1); wd.at(g, 3, 7)
    bx, by = goal_at(wd, building({'wall': ('#b8503c', '#7e2f24', '#8a3a2c'), 'tex': 'brick', 'roof': ('#2f8a43', '#1c5a30', '#1c5a30'), 'chimney': '#9e1f2b', 'door': '#7a4a2a', 'sign': '#e0c48a'}), 14, 6)
    presents(wd)
    glows = [(bx + 50, by + 76, 60, '#ffd34d', 0.22), (bx + 66, by + 76, 50, '#ffd34d', 0.18)]
    return wd, wd.render(glows=glows), {'paths': None}

def level2():
    wd = World(21, SNOW)
    wd.lake(5, 2, 11, 5)
    ice = [(8, 2), (8, 3), (8, 4), (8, 5)]
    wd.paths([[(-1, 1), (3, 1), (3, 6), (8, 6), (8, 1), (13, 1), (13, 5), (14, 5)]], BROWN, ice=ice)
    for i, t in enumerate([(7,0),(8,0),(9,0),(10,0),(11,0),(0,3),(0,4),(1,6),(15,2),(15,3),(10,7),(11,7),(6,7),(16,5),(-1,4),(16,1),(-1,7),(16,7),(14,1)]):
        wd.at(tree_v(i + 3), *t, dy=4)
    g = hd.hd('ginger'); wd.at(g, 1, 3); wd.at(g, 4, 4)
    for t in [(9, 7), (12, 7)]: wd.at(cane(1), *t)
    # rope posts at the ice crossing
    post = Image.new("RGBA", (6, 20)); p = np.zeros((20, 6, 4), np.uint8); p[4:, 2:4] = [90, 56, 32, 255]; p[2:5, 1:5] = [255, 255, 255, 255]; post = Image.fromarray(p, "RGBA")
    for ty in (2, 5):
        for dx in (-14, 14): wd.at(post, 8, ty, dx=dx, dy=-6 if ty == 2 else -2, block=False, cast=True)
    bx, by = goal_at(wd, building({'wall': ('#a8432f', '#6e2a1e', '#7d3223'), 'tex': 'planks', 'roof': ('#d8333a', '#9e1f2b', '#8e1b26'), 'chimney': '#5a5f70', 'door': '#f6e7c8', 'sign': '#f6e7c8'}), 14, 5)
    presents(wd)
    glows = [(bx + 50, by + 76, 60, '#ffd34d', 0.22)]
    return wd, wd.render(glows=glows), {'ice': ice}

def level3():
    wd = World(33, DUSK)
    PA = [(-1, 1), (8, 1), (8, 4), (11, 4), (11, 2), (13, 2), (13, 5), (14, 5)]
    PB = [(-1, 6), (5, 6), (5, 4), (8, 4)]
    wd.paths([PA, PB], CANDY)
    trees = [(0,0),(2,0),(4,0),(6,0),(10,0),(12,0),(14,0),(15,0),(10,1),(11,1),(15,1),(0,3),(1,3),(1,4),(2,5),(3,3),(6,3),(7,6),(9,6),(10,6),(12,6),(15,3),(16,5),(-1,3),(16,2),(-1,0),(6,7),(8,7),(11,7),(14,3)]
    for i, t in enumerate(trees): wd.at(tree_v(i + 7), *t, dy=4)
    for t in [(9, 2), (12, 3)]: wd.at(cane(1), *t)
    for t in [(5, 2), (10, 5), (2, 4), (7, 5)]: wd.at(cane(1.9), *t, dy=2)
    lg = []
    for (tx, ty) in [(2, 2), (6, 2), (4, 5), (9, 5), (12, 1), (12, 4)]:
        wd.at(lantern(), tx, ty); x, y = OX + tx * T + 24, OY + ty * T + 14; lg.append((x, y, 34, '#ffd34d', 0.42))
    bx, by = goal_at(wd, building({'wall': ('#f6e7c8', '#f28ab2', '#d9c4a0'), 'tex': 'candy', 'roof': ('#f28ab2', '#c0507a', '#a8406a'), 'chimney': '#d8333a', 'stripes': True, 'door': '#7a4a2a', 'sign': '#ffd34d'}), 14, 5)
    presents(wd)
    lg += [(bx + 50, by + 76, 70, '#ffd34d', 0.35), (bx + 66, by + 76, 60, '#ffd34d', 0.3)]
    return wd, wd.render(tint=('#2a2f6b', 0.2), glows=lg), {}

if __name__ == "__main__":
    import os; os.makedirs("out", exist_ok=True)
    out = {}
    for name, fn in [('workshop', level1), ('lake', level2), ('forest', level3)]:
        wd, img, extra = fn()
        img.save(f"out/{name}.webp", lossless=True, method=6)
        out[name] = {'blocked': sorted(wd.blocked), **{k: v for k, v in extra.items() if v}}
        free = [(x, y) for x in range(16) for y in range(8) if (x, y) not in wd.blocked]
        print(name, 'buildable', len(free))
    json.dump(out, open("out/maps.json", "w"))
