#!/usr/bin/env python3
"""
Procedural, tileable PBR texture sets for Saltmarsh Harbour (1024 px, colour/normal/rough/metal, alpha for cards).
Writes Village/textures/<set>_{color,normal,rough,metal}.png and 512 px copies in textures/roblox512/.
Run:  python3 make_textures.py [set ...]      (no args = all)
"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tex_base as T
from tex_base import fbm, stretched, tint, rgb, save, N, xs, ys, normal_from_height

Z = np.zeros((N, N))

def cells(npts, seed):
    """tileable voronoi: returns edge distance (0 at mortar, ->1 inside), random value per cell"""
    r = np.random.default_rng(seed)
    g = int(np.ceil(np.sqrt(npts)))
    gy, gx = np.mgrid[0:g, 0:g]
    pts = np.stack([(gx.ravel() + 0.15 + 0.7 * r.random(g * g)) / g, (gy.ravel() + 0.15 + 0.7 * r.random(g * g)) / g], 1)
    vals = r.random(len(pts))
    edge = np.zeros((N, N)); val = np.zeros((N, N))
    xs1 = np.arange(N)[None, :] / N
    for y0 in range(0, N, 64):
        ys1 = np.arange(y0, y0 + 64)[:, None] / N
        dx = np.abs(xs1[None] - pts[:, 0][:, None, None]); dx = np.minimum(dx, 1 - dx)
        dy = np.abs(ys1[None] - pts[:, 1][:, None, None]); dy = np.minimum(dy, 1 - dy)
        d = np.sqrt(dx * dx + dy * dy)
        idx = np.argsort(d, axis=0)[:2]
        d1 = np.take_along_axis(d, idx[:1], 0)[0]; d2 = np.take_along_axis(d, idx[1:2], 0)[0]
        edge[y0:y0 + 64] = (d2 - d1) * g; val[y0:y0 + 64] = vals[idx[0]]
    return np.clip(edge, 0, 1), val

def stone(name, base, npts, seed, wet=0.0, lichen=0.35, salt=0.0):
    e, v = cells(npts, seed)
    mortar = np.clip(1 - e * 7, 0, 1)
    bump = fbm(2.2, seed + 1); fine = fbm(1.3, seed + 2)
    streak = stretched(1.6, seed + 3, sx=18.0, sy=1.0)
    col = tint(rgb(base), v * 0.6 + bump * 0.4, 0.75) * (1 - mortar[..., None] * 0.55)
    lich = np.clip((fbm(1.6, seed + 4) - 0.62) * 5, 0, 1) * lichen
    col = col * (1 - lich[..., None] * 0.5) + rgb("8a9560")[None, None] * lich[..., None] * 0.5
    dark = np.clip((streak - 0.55) * 3, 0, 1) * 0.35 + wet
    col = col * (1 - np.clip(dark, 0, 0.8)[..., None] * 0.55)
    if salt:
        sp = np.clip((fbm(0.9, seed + 5) - 0.7) * 5, 0, 1) * salt
        col = col * (1 - sp[..., None] * 0.6) + rgb("c8cdc6")[None, None] * sp[..., None] * 0.6
    h = 0.55 + e * 0.35 + bump * 0.12 + fine * 0.05 - mortar * 0.35
    rough = np.clip(0.82 + fine * 0.15 - wet * 0.5, 0, 1)
    save(name, col, h, rough, Z, nstrength=6)

def ashlar(name, base, seed, rows=6):
    r = np.random.default_rng(seed)
    row = np.floor(ys * rows).astype(int)
    widths = r.integers(3, 6, size=rows * 8)
    col_id = np.zeros((N, N), int); u = np.zeros((N, N)); vv = (ys * rows) % 1
    for i in range(rows):
        cuts = np.cumsum(r.integers(2, 5, size=12)); cuts = cuts / cuts[-1]
        xi = (xs[i * 0 + 0] if False else xs[0])
        mask = row == i
        idx = np.searchsorted(cuts, (xs + r.random() * 0) % 1)
        col_id = np.where(mask, idx + i * 20, col_id)
        starts = np.concatenate([[0], cuts])[idx]
        u = np.where(mask, ((xs - starts) % 1) * 12, u)
    jointv = (vv < 0.05) | (vv > 0.97)
    hv = np.random.default_rng(seed + 9).random(400)[col_id % 400]
    # vertical joints: where the block id changes along x
    shift = np.roll(col_id, 1, axis=1) != col_id
    shift = np.roll(shift, 0, axis=1)
    jointh = shift | np.roll(shift, 1, axis=1) | np.roll(shift, -1, axis=1)
    joint = (jointv | jointh).astype(float)
    bump = fbm(2.0, seed + 1); fine = fbm(1.2, seed + 2)
    col = tint(rgb(base), hv * 0.5 + bump * 0.5, 0.55) * (1 - joint[..., None] * 0.5)
    lich = np.clip((fbm(1.6, seed + 4) - 0.64) * 5, 0, 1) * 0.3
    col = col * (1 - lich[..., None] * 0.4) + rgb("7f8a5a")[None, None] * lich[..., None] * 0.4
    h = 0.6 + bump * 0.1 + fine * 0.05 - joint * 0.3
    save(name, col, h, np.clip(0.85 + fine * 0.1, 0, 1), Z, nstrength=5)

def plaster(name, base, seed):
    n1 = fbm(2.6, seed); n2 = fbm(1.4, seed + 1); st = stretched(1.8, seed + 2, sx=16.0, sy=1.0)
    grime = np.clip((st - 0.5) * 2.5, 0, 1) * 0.45 + np.clip((n1 - 0.55) * 2, 0, 1) * 0.25
    damp = np.clip((ys - 0.65) * 3, 0, 1) * 0.0
    col = tint(rgb(base), n1, 0.18) * (1 - grime[..., None] * 0.45)
    patch = np.clip((fbm(2.0, seed + 3) - 0.7) * 6, 0, 1)               # render fallen away: stone under
    col = col * (1 - patch[..., None]) + rgb("6a655c")[None, None] * patch[..., None]
    crack = np.clip(1 - cells(40, seed + 4)[0] * 22, 0, 1) * 0.25
    col *= (1 - crack[..., None] * 0.6)
    h = 0.5 + n2 * 0.08 - patch * 0.18 - crack * 0.1
    save(name, col, h, np.clip(0.8 + n1 * 0.15, 0, 1), Z, nstrength=3)

def slate(name, seed):
    rows = 14
    row = (ys * rows) % 1; rid = np.floor(ys * rows).astype(int)
    r = np.random.default_rng(seed)
    off = r.random(rows)[rid]
    cw = 10
    u = (xs * cw + off * 3) % 1; cid = np.floor(xs * cw + off * 3).astype(int)
    v = r.random(cw * 3 + rows)[(cid + rid * 3) % (cw * 3 + rows)]
    gap = (u < 0.05) | (row > 0.88)
    lip = np.clip((row - 0.7) * 4, 0, 1)
    n = fbm(2.0, seed + 1); moss = np.clip((fbm(1.7, seed + 2) - 0.64) * 5, 0, 1)
    col = tint(rgb("3d4650"), v * 0.5 + n * 0.5, 0.5) * (1 - gap[..., None] * 0.6) * (1 - lip[..., None] * 0.2)
    col = col * (1 - moss[..., None] * 0.5) + rgb("4a5a35")[None, None] * moss[..., None] * 0.5
    h = 0.5 + lip * 0.15 - gap * 0.3 + n * 0.05
    save(name, col, h, np.clip(0.55 + n * 0.2 + moss * 0.2, 0, 1), Z, nstrength=4)

def pantile(name, seed):
    n = fbm(2.0, seed); st = stretched(1.6, seed + 1, sx=1.0, sy=10.0)
    wave = 0.5 + 0.5 * np.sin(xs * N / 64 * 2 * np.pi)
    rows = 9; row = (ys * rows) % 1
    lap = np.clip((row - 0.78) * 5, 0, 1)
    v = np.random.default_rng(seed).random(40)[(np.floor(xs * 16).astype(int) + np.floor(ys * rows).astype(int) * 3) % 40]
    moss = np.clip((fbm(1.7, seed + 2) - 0.6) * 5, 0, 1)
    col = tint(rgb("6e5848"), v * 0.5 + n * 0.5, 0.5) * (0.78 + 0.22 * wave)[..., None] * (1 - lap[..., None] * 0.3)
    col = col * (1 - moss[..., None] * 0.55) + rgb("4a5a35")[None, None] * moss[..., None] * 0.55
    h = wave * 0.6 + lap * 0.15 + n * 0.05
    save(name, col, h, np.clip(0.75 + n * 0.15, 0, 1), Z, nstrength=6)

def planks(name, base, seed, vertical=True, nplank=8, tar=0.0, salt=0.2):
    a = xs if vertical else ys
    k = a * nplank; pid = np.floor(k).astype(int); f = k % 1
    r = np.random.default_rng(seed); per = (r.random(nplank + 1)[pid] - 0.5) * 0.4
    grain = stretched(1.5, seed + 1, sx=1.0, sy=14.0) if not vertical else stretched(1.5, seed + 1, sx=14.0, sy=1.0)
    fine = fbm(1.3, seed + 2)
    gap = np.abs(f - 0.5) > 0.465
    nail = ((f > 0.45) & (f < 0.55) & ((((ys if vertical else xs) * 6) % 1) < 0.02)).astype(float)
    col = tint(rgb(base), grain * 0.7 + fine * 0.3, 0.7) * (1 + per)[..., None] * (1 - gap[..., None] * 0.6)
    sp = np.clip((fbm(0.9, seed + 5) - 0.66) * 5, 0, 1) * salt
    col = col * (1 - sp[..., None] * 0.5) + rgb("b8bdb4")[None, None] * sp[..., None] * 0.5
    col = col * (1 - tar) + tint(rgb("14110f"), grain, 0.3) * tar
    col *= (1 - nail[..., None] * 0.4)
    h = 0.55 + grain * 0.12 - gap * 0.4
    save(name, col, h, np.clip(0.7 + fine * 0.2 - tar * 0.25, 0, 1), Z, nstrength=5)

def iron(name, seed):
    n = fbm(2.0, seed); st = stretched(1.8, seed + 1, sx=16.0, sy=1.0)
    rust = np.clip((n * 0.6 + st * 0.4 - 0.45) * 3, 0, 1)
    col = tint(rgb("2a2a2c"), n, 0.3) * (1 - rust[..., None]) + tint(rgb("6a3418"), st, 0.6) * rust[..., None]
    save(name, col, 0.5 + rust * 0.1 + n * 0.05, np.clip(0.45 + rust * 0.45, 0, 1), np.clip(0.9 - rust * 0.8, 0, 1), nstrength=3)

def rock(name, seed):
    big = fbm(2.2, seed); mid = fbm(1.7, seed + 1); e, v = cells(26, seed + 2)
    strata = 0.5 + 0.5 * np.sin(ys * 14 * 2 * np.pi + big * 7)
    h = big * 0.5 + mid * 0.3 + e * 0.2 + strata * 0.06
    col = tint(rgb("5a5d60"), big * 0.6 + mid * 0.4, 0.55) * (0.82 + 0.18 * strata)[..., None]
    barn = np.clip((fbm(0.8, seed + 3) - 0.72) * 6, 0, 1) * np.clip(1 - ys * 1.0, 0, 1) * 0
    lich = np.clip((fbm(1.5, seed + 4) - 0.66) * 4, 0, 1)
    col = col * (1 - lich[..., None] * 0.4) + rgb("8a9560")[None, None] * lich[..., None] * 0.4
    wet = np.clip((fbm(2.4, seed + 5) - 0.5) * 2, 0, 1) * 0.35
    col *= (1 - wet[..., None] * 0.5)
    save(name, col, h, np.clip(0.8 + mid * 0.15 - wet * 0.4, 0, 1), Z, nstrength=7)

def trim():
    strip = np.floor(ys * 8).astype(int)
    col = np.zeros((N, N, 3)); h = np.full((N, N), 0.5); rough = np.full((N, N), 0.6); metal = np.zeros((N, N))
    n1 = fbm(2.2, 91); n2 = fbm(1.4, 92); scr = stretched(1.0, 93, sx=1.0, sy=30.0)
    rope = 0.5 + 0.5 * np.sin(xs * N / 12 * 2 * np.pi + ys * 50)
    specs = [("rope (tarred hemp)", "8a7650", 0.9, 0.0, rope * 0.18), ("rusty iron", "4a2e1c", 0.85, 0.6, n1 * 0.12),
             ("black tar / rubber", "141414", 0.8, 0.0, n1 * 0.04), ("brass / lamp", "8a6a30", 0.38, 1.0, n2 * 0.03),
             ("galvanised", "7e868c", 0.45, 1.0, scr * 0.04), ("red lead paint", "7a2a22", 0.55, 0.2, scr * 0.05),
             ("harbour blue paint", "34546a", 0.55, 0.2, scr * 0.05), ("limewash white", "b8b5aa", 0.8, 0.0, n2 * 0.03)]
    for i, (nm, hx, r_, m_, hd) in enumerate(specs):
        mask = strip == i
        c = tint(rgb(hx), n1 * 0.5 + n2 * 0.5, 0.35)
        col[mask] = c[mask]; rough[mask] = np.clip(r_ + (n2[mask] - 0.5) * 0.2, 0, 1); metal[mask] = m_; h[mask] = 0.5 + hd[mask]
    save("trim_props", col, h, rough, metal, nstrength=3)
    (T.OUT / "trim_props_layout.txt").write_text("\n".join(f"strip {i} (v {1-(i+1)/8:.3f}..{1-i/8:.3f}): {s[0]}" for i, s in enumerate(specs)) + "\n")

def bark():
    ridges = stretched(1.4, 101, sx=20.0, sy=1.0); big = fbm(2.0, 102)
    col = tint(rgb("2f2620"), ridges * 0.6 + big * 0.4, 0.6)
    save("bark", col, ridges * 0.7 + big * 0.3, np.clip(0.85 + big * 0.1, 0, 1), Z, nstrength=6)

def boat_paint():
    wear = fbm(2.2, 141); chips = (fbm(1.5, 142) > 0.74).astype(float); wood = stretched(1.5, 143, sx=1.0, sy=14.0)
    lap = (np.sin(ys * 8 * 2 * np.pi) * 0.5 + 0.5)
    paint = tint(rgb("c0c0c0"), wear, 0.35) * (0.85 + 0.15 * lap)[..., None]
    wood_c = tint(rgb("4a3a2a"), wood, 0.6)
    col = paint * (1 - chips[..., None]) + wood_c * chips[..., None]
    salt = np.clip((fbm(0.9, 144) - 0.7) * 5, 0, 1)
    col = col * (1 - salt[..., None] * 0.4) + rgb("c8cdc6")[None, None] * salt[..., None] * 0.4
    save("boat_paint", col, 0.5 + lap * 0.1 - chips * 0.1, np.clip(0.55 + chips * 0.3 + wear * 0.15, 0, 1), Z, nstrength=3)

def card(name, alpha, color):
    save(name, color, None, np.full((N, N), 0.85), Z, alpha=alpha)

def weed():
    r = np.random.default_rng(151); a = np.zeros((N, N)); yy, xx = ys, xs
    for k in range(34):
        x0, y0 = r.random(), r.random(); ang = r.random() * 6.28; L = 0.18 + r.random() * 0.22
        for t in np.linspace(0, 1, 28):
            cx = x0 + np.cos(ang + t * 1.4) * L * t; cy = y0 + np.sin(ang + t * 1.4) * L * t
            d = np.hypot(xx - cx, yy - cy); a = np.maximum(a, np.clip(1 - d / 0.012, 0, 1))
    n = fbm(1.6, 152)
    col = tint(rgb("3a3f1e"), n, 0.8)
    card("weed_card", np.clip(a * 1.4, 0, 1), col)

def grass():
    r = np.random.default_rng(161); a = np.zeros((N, N))
    for k in range(120):
        x0 = r.random(); h = 0.25 + r.random() * 0.45; lean = (r.random() - 0.5) * 0.25
        for t in np.linspace(0, 1, 30):
            cx = x0 + lean * t * t; cy = 1 - t * h
            d = np.hypot(xs - cx, ys - cy); a = np.maximum(a, np.clip(1 - d / (0.010 * (1 - t * 0.8)), 0, 1))
    n = fbm(1.4, 162)
    col = tint(rgb("4a5530"), n, 0.7)
    card("grass_card", np.clip(a * 1.5, 0, 1), col)

def gorse():
    r = np.random.default_rng(171); a = np.zeros((N, N)); fl = np.zeros((N, N))
    for k in range(260):
        x0, y0 = 0.5 + (r.random() - 0.5) * 0.9, 0.9 - r.random() * 0.8; ang = -1.57 + (r.random() - 0.5) * 2.2; L = 0.05 + r.random() * 0.07
        for t in np.linspace(0, 1, 8):
            cx, cy = x0 + np.cos(ang) * L * t, y0 + np.sin(ang) * L * t
            d = np.hypot(xs - cx, ys - cy); a = np.maximum(a, np.clip(1 - d / 0.006, 0, 1))
        if r.random() < 0.18:
            d = np.hypot(xs - (x0 + np.cos(ang) * L), ys - (y0 + np.sin(ang) * L)); fl = np.maximum(fl, np.clip(1 - d / 0.012, 0, 1))
    n = fbm(1.4, 172)
    col = tint(rgb("23301a"), n, 0.6) * (1 - fl[..., None]) + rgb("8a7a28")[None, None] * fl[..., None] * 0.8
    card("gorse_card", np.clip(a * 1.6, 0, 1), col)

def net():
    d = 64
    a = ((np.abs(((xs + ys) * N / d) % 1 - 0.5) > 0.44) | (np.abs(((xs - ys) * N / d) % 1 - 0.5) > 0.44)).astype(float)
    n = fbm(1.6, 181)
    card("net_card", a, tint(rgb("6a6048"), n, 0.5))

def sky():
    cl = fbm(3.0, 121) * 0.6 + fbm(2.0, 122) * 0.4
    col = tint(rgb("0a0c10"), cl, 0.9)
    col = np.clip(col + (cl ** 3)[..., None] * rgb("161b24")[None, None], 0, 1)
    save("sky_cloud", col)

def rings():
    W, H = 2048, 512
    r = np.random.default_rng(191)
    # wooded hill: ridge profile with pointed tree tops, dark
    prof = np.zeros(W)
    for k, amp in ((3, 0.3), (7, 0.18), (17, 0.1), (41, 0.05)):
        prof += amp * np.abs(np.sin(np.arange(W) / W * 2 * np.pi * k + r.random() * 6))
    prof = 0.3 + 0.5 * (prof - prof.min()) / (prof.max() - prof.min())
    teeth = 0.04 * np.abs(((np.arange(W) / 11) % 1) - 0.5) * 2 + 0.02 * r.random(W)
    top = prof + teeth
    y = (1 - np.arange(H)[:, None] / H)
    a = (y < top[None, :]).astype(float)
    col = np.zeros((H, W, 4)); col[..., :3] = (0.025, 0.035, 0.04); col[..., 3] = a
    Image.fromarray((col * 255).astype(np.uint8)).save(T.OUT / "hill_ring_color.png"); print("wrote hill_ring")
    # far headland silhouette: low and long
    prof = 0.18 + 0.12 * np.abs(np.sin(np.arange(W) / W * 2 * np.pi * 2 + 1)) + 0.04 * np.abs(np.sin(np.arange(W) / W * 2 * np.pi * 9))
    a = (y < prof[None, :]).astype(float)
    col = np.zeros((H, W, 4)); col[..., :3] = (0.03, 0.04, 0.05); col[..., 3] = a
    Image.fromarray((col * 255).astype(np.uint8)).save(T.OUT / "headland_ring_color.png"); print("wrote headland_ring")
    # surf: pale foam streaks, alpha, tileable in X
    f = fbm(2.0, 192, n=1024); fx = stretched(1.4, 193, sx=1.0, sy=6.0)
    foam = np.clip((fx - 0.55) * 3, 0, 1) * np.clip((f - 0.35) * 2, 0, 1)
    img = np.zeros((1024, 1024, 4)); img[..., :3] = (0.55, 0.6, 0.62); img[..., 3] = np.clip(foam, 0, 1) * 0.8
    Image.fromarray((img * 255).astype(np.uint8)).save(T.OUT / "surf_color.png"); print("wrote surf")

def decals():
    e, _ = cells(30, 201)
    vein = np.clip(1 - e * 16, 0, 1) ** 3
    save("decal_veins_red", np.ones((N, N, 3)) * rgb("4a0a10")[None, None], None, None, None, alpha=np.clip(vein * 1.4, 0, 1))
    e2, _ = cells(70, 202)
    glow = np.clip((fbm(2.5, 203) - 0.38) * 1.6, 0, 1) * np.clip(1 - e2 * 18, 0, 1) ** 0.6
    save("decal_leak_purple", np.ones((N, N, 3)) * rgb("4a2288")[None, None], None, None, None, alpha=np.clip(glow, 0, 1))

def faces():
    try: f1 = ImageFont.load_default(size=150); f2 = ImageFont.load_default(size=60)
    except TypeError: f1 = f2 = ImageFont.load_default()
    # pub sign: dark painted board with an anchor and the name
    im = Image.new("RGB", (1024, 512), (30, 38, 44)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 511), outline=(120, 100, 60), width=16)
    d.text((512, 120), "THE ANCHOR", fill=(150, 130, 80), font=f1, anchor="mm")
    cx, cy = 512, 340
    d.line((cx, cy - 90, cx, cy + 90), fill=(150, 130, 80), width=16); d.line((cx - 60, cy - 40, cx + 60, cy - 40), fill=(150, 130, 80), width=14)
    d.ellipse((cx - 22, cy - 120, cx + 22, cy - 76), outline=(150, 130, 80), width=10)
    d.arc((cx - 90, cy - 30, cx + 90, cy + 110), 20, 160, fill=(150, 130, 80), width=16)
    arr = np.array(im).astype(float) / 255 * (0.75 + 0.25 * fbm(2.0, 211)[:512, :1024, None])
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(T.OUT / "sign_anchor_color.png"); print("wrote sign_anchor")
    # clock face: cream dial, black numerals-ish ticks, gold-less
    im = Image.new("RGB", (512, 512), (24, 26, 28)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 506, 506), fill=(150, 146, 128), outline=(40, 38, 34), width=12)
    import math
    for h in range(12):
        a = h / 12 * 2 * math.pi
        d.line((256 + math.sin(a) * 200, 256 - math.cos(a) * 200, 256 + math.sin(a) * 235, 256 - math.cos(a) * 235), fill=(30, 28, 24), width=12)
    d.line((256, 256, 256 + 90, 256 - 130), fill=(30, 28, 24), width=14); d.line((256, 256, 256 - 150, 256 + 20), fill=(30, 28, 24), width=10)
    arr = np.array(im).astype(float) / 255 * (0.7 + 0.3 * fbm(2.0, 212)[:512, :512, None])
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(T.OUT / "clock_face_color.png"); print("wrote clock_face")
    # fish crate: planks with a stencilled fish
    im = Image.new("RGB", (512, 256), (92, 74, 54)); d = ImageDraw.Draw(im)
    for y in range(0, 256, 64): d.line((0, y, 512, y), fill=(40, 30, 22), width=5)
    body = [(150, 128), (210, 96), (300, 96), (360, 128), (300, 160), (210, 160)]
    d.polygon(body, fill=(188, 184, 170)); d.polygon([(360, 128), (410, 92), (410, 164)], fill=(188, 184, 170)); d.ellipse((178, 114, 192, 128), fill=(40, 30, 22))
    arr = np.array(im).astype(float) / 255 * (0.7 + 0.3 * fbm(2.0, 213)[:256, :512, None])
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(T.OUT / "crate_fish_color.png"); print("wrote crate_fish")

def tarp():
    weave = (0.5 + 0.5 * np.sin(xs * N / 6 * 2 * np.pi)) * (0.5 + 0.5 * np.sin(ys * N / 6 * 2 * np.pi)); fade = fbm(2.4, 221)
    save("canvas", tint(rgb("4a4a3a"), fade, 0.4) * (0.9 + 0.1 * weave)[..., None], 0.5 + weave * 0.08, np.clip(0.88 + weave * 0.08, 0, 1), Z, nstrength=2)

SETS = {
    "stone_rubble": lambda: stone("stone_rubble", "6a645a", 64, 301, wet=0.0, lichen=0.4),
    "stone_wet": lambda: stone("stone_wet", "4a4a46", 64, 311, wet=0.35, lichen=0.1, salt=0.6),
    "stone_ashlar": lambda: ashlar("stone_ashlar", "6e6a62", 321),
    "plaster": lambda: plaster("plaster", "8a8678", 331),
    "slate_roof": lambda: slate("slate_roof", 341),
    "pantile_roof": lambda: pantile("pantile_roof", 351),
    "wood_tar": lambda: planks("wood_tar", "3a2c20", 361, vertical=True, nplank=10, tar=0.7, salt=0.3),
    "wood_grey": lambda: planks("wood_grey", "6a6258", 371, vertical=False, nplank=8, tar=0.0, salt=0.5),
    "iron_rust": lambda: iron("iron_rust", 381),
    "rock_sea": lambda: rock("rock_sea", 391),
    "trim_props": trim, "bark": bark, "boat_paint": boat_paint, "weed_card": weed, "grass_card": grass, "gorse_card": gorse,
    "net_card": net, "sky_cloud": sky, "rings": rings, "decals": decals, "faces": faces, "canvas": tarp,
}

def make_roblox512():
    out = T.OUT / "roblox512"; out.mkdir(exist_ok=True)
    for p in sorted(T.OUT.glob("*_*.png")):
        im = Image.open(p)
        if im.size[0] >= 1024 and im.size[1] >= 512: im.resize((512, 512 if im.size[0] == im.size[1] else im.size[1] // 2 if im.size[0] > 1024 else 512)).save(out / p.name)
    print("512 px copies ->", out)

if __name__ == "__main__":
    want = sys.argv[1:] or list(SETS)
    for k in want: SETS[k]()
    if not sys.argv[1:]: make_roblox512()
