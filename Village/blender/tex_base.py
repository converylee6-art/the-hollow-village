#!/usr/bin/env python3
"""
Procedural, tileable PBR texture sets for Grayling Lake Ice Camp.
Writes 1024 px PNGs to IceCamp/textures/<set>_{color,normal,rough,metal}.png
(plus _alpha for decal / card sets). Normal maps are OpenGL convention (+Y up).

Run:  python3 make_textures.py
Only numpy + Pillow are needed.
"""
import numpy as np, sys
from PIL import Image
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "textures"
OUT.mkdir(exist_ok=True)
N = 1024
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- noise
def fbm(beta=2.0, seed=0, n=N):
    """tileable 1/f^beta noise in [0,1]"""
    r = np.random.default_rng(seed)
    w = r.standard_normal((n, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1
    F *= 1.0 / f**(beta/2)
    F[0, 0] = 0
    v = np.real(np.fft.ifft2(F))
    v = (v - v.min()) / (v.max() - v.min())
    return v

def stretched(beta, seed, sx=1.0, sy=1.0, n=N):
    """anisotropic tileable noise (sx, sy = frequency scale per axis)"""
    r = np.random.default_rng(seed)
    w = r.standard_normal((n, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(n)[:, None]*sy; fx = np.fft.fftfreq(n)[None, :]*sx
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1
    F *= 1.0 / f**(beta/2); F[0, 0] = 0
    v = np.real(np.fft.ifft2(F))
    return (v - v.min()) / (v.max() - v.min())

def voronoi_edges(npts=60, seed=1, n=N):
    """tileable distance-to-edge field (F2-F1) in [0,1], plus F1"""
    r = np.random.default_rng(seed)
    g = int(np.ceil(np.sqrt(npts)))            # jittered grid: no near-coincident pairs
    gy, gx = np.mgrid[0:g, 0:g]
    pts = np.stack([(gx.ravel() + 0.15 + 0.7*r.random(g*g))/g, (gy.ravel() + 0.15 + 0.7*r.random(g*g))/g], 1)
    xs1 = np.arange(n)[None, :] / n
    e = np.zeros((n, n)); f1 = np.zeros((n, n))
    for y0 in range(0, n, 64):
        ys1 = np.arange(y0, y0+64)[:, None] / n
        dx = np.abs(xs1[None, :, :] - pts[:, 0][:, None, None]); dx = np.minimum(dx, 1-dx)
        dy = np.abs(ys1[None, :, :] - pts[:, 1][:, None, None]); dy = np.minimum(dy, 1-dy)
        d = np.sqrt(dx*dx + dy*dy)                     # (npts, 64, n)
        part = np.partition(d, 1, axis=0)
        f1[y0:y0+64] = part[0]; e[y0:y0+64] = part[1] - part[0]
    return e / e.max(), f1 / f1.max()

def normal_from_height(h, strength=4.0):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength * N / 256
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength * N / 256
    nx, ny, nz = -gx, gy, np.ones_like(h)   # OpenGL: +Y up (image rows go down)
    l = np.sqrt(nx*nx + ny*ny + nz*nz)
    return np.stack([nx/l, ny/l, nz/l], -1) * 0.5 + 0.5

def save(name, color=None, height=None, rough=None, metal=None, alpha=None, nstrength=4.0, normal=None):
    def img(a):
        a = np.clip(a, 0, 1)
        if a.ndim == 2: a = np.stack([a]*3, -1)
        return Image.fromarray((a*255).astype(np.uint8))
    if color is not None:
        if alpha is not None:
            c = img(color).convert("RGBA"); c.putalpha(img(alpha).convert("L")); c.save(OUT/f"{name}_color.png")
        else:
            img(color).save(OUT/f"{name}_color.png")
    if normal is None and height is not None: normal = normal_from_height(height, nstrength)
    if normal is not None: img(normal).save(OUT/f"{name}_normal.png")
    if rough is not None: img(rough).save(OUT/f"{name}_rough.png")
    if metal is not None: img(metal).save(OUT/f"{name}_metal.png")
    print("wrote", name)

def rgb(h):  # hex -> float rgb
    return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])

def tint(base, var, amount):  # base rgb * (1 + (var-0.5)*amount)
    return np.clip(base[None, None, :] * (1 + (var[..., None] - 0.5) * amount), 0, 1)

ys, xs = np.mgrid[0:N, 0:N] / N

# ---------------------------------------------------------------- 1. wood planks (lodge siding, dock, floors)
def wood_planks():
    nplank = 8
    row = np.floor(ys * nplank)
    r = np.random.default_rng(3)
    offs = r.random(nplank)[row.astype(int)]
    grain = stretched(1.6, 11, sx=1.0, sy=14.0)          # long streaks along X
    fine = stretched(1.2, 12, sx=1.0, sy=40.0)
    gap = np.abs((ys * nplank) % 1 - 0.5) > 0.47        # groove between planks
    edge = np.clip((0.5 - np.abs((ys * nplank) % 1 - 0.5)) * 30, 0, 1)
    h = 0.55 + grain*0.25 + fine*0.1 - gap*0.5
    h = h*edge + (1-edge)*0.2
    base = rgb("6b4a2c")
    per = (offs - 0.5) * 0.35
    col = tint(base, grain*0.6 + fine*0.4, 0.9) * (1 + per)[..., None]
    col *= (1 - gap*0.6)[..., None]
    rough = np.clip(0.62 + (1-grain)*0.25 + gap*0.2, 0, 1)
    save("wood_planks", col, h, rough, np.zeros((N, N)), nstrength=6)

# ---------------------------------------------------------------- 2. plywood (huts)
def plywood():
    grain = stretched(1.5, 21, sx=1.0, sy=22.0)
    fine = stretched(1.0, 22, sx=1.0, sy=60.0)
    stain = fbm(2.6, 23)
    scuff = (fbm(1.4, 24) > 0.78).astype(float) * fbm(2.0, 25)
    base = rgb("b9955f")
    col = tint(base, grain*0.7 + fine*0.3, 0.45) * (1 - stain*0.25)[..., None] * (1 - scuff*0.3)[..., None]
    h = 0.5 + grain*0.08 + fine*0.04 - scuff*0.1
    rough = np.clip(0.55 + stain*0.3 + scuff*0.1, 0, 1)
    save("plywood", col, h, rough, np.zeros((N, N)), nstrength=2.5)

# ---------------------------------------------------------------- 3. corrugated metal
def corrugated():
    period = 48
    ridge = 0.5 + 0.5*np.sin(xs * N / period * 2*np.pi)
    rust = fbm(2.4, 31); streak = stretched(1.8, 32, sx=14, sy=1.0)
    rustm = np.clip((rust*0.6 + streak*0.4 - 0.52) * 4, 0, 1)
    base = rgb("7d8792"); rustc = rgb("5a3418")
    col = tint(base, fbm(3, 33), 0.25)
    col = col*(1-rustm[..., None]) + tint(rustc, streak, 0.5)*rustm[..., None]
    col *= (0.85 + 0.15*ridge)[..., None]
    h = ridge*0.9 + fbm(3.5, 34)*0.1
    rough = np.clip(0.35 + rustm*0.5 + fbm(3, 35)*0.15, 0, 1)
    metal = np.clip(1 - rustm*0.9, 0, 1)
    save("corrugated_metal", col, h, rough, metal, nstrength=5)

# ---------------------------------------------------------------- 4. vehicle paint (3 colours, shared normal/rough/metal)
def paint():
    wear = fbm(2.2, 41); scratches = stretched(1.0, 42, sx=1.0, sy=30.0)
    chips = (fbm(1.6, 43) > 0.80).astype(float)
    rustm = np.clip((wear - 0.66)*4, 0, 1) * 0.7 + chips*0.35
    rustm = np.clip(rustm, 0, 1)
    dirt = fbm(2.8, 44)
    h = 0.5 - chips*0.15 + scratches*0.03
    rough = np.clip(0.3 + rustm*0.55 + dirt*0.15 + scratches*0.1, 0, 1)
    metal = np.clip(0.85 - rustm*0.7, 0, 1)
    for name, hexc in (("paint_oxide", "7a2e22"), ("paint_green", "2f4a35"), ("paint_blue", "6d8aa0")):
        col = tint(rgb(hexc), dirt, 0.3) * (1 - dirt*0.2)[..., None]
        col = col*(1-rustm[..., None]) + tint(rgb("5a3418"), wear, 0.5)*rustm[..., None]
        save(name, col, h if name == "paint_oxide" else None, rough if name == "paint_oxide" else None,
             metal if name == "paint_oxide" else None, nstrength=3)

# ---------------------------------------------------------------- 5. snow
def snow():
    big = fbm(2.6, 51); small = fbm(1.6, 52); sparkle = (fbm(0.6, 53) > 0.93).astype(float)
    h = big*0.7 + small*0.3
    base = rgb("dfe6f0")
    col = tint(base, big, 0.08) * (1 - small*0.04)[..., None]
    rough = np.clip(0.75 - sparkle*0.5 + small*0.1, 0, 1)
    save("snow", col, h, rough, np.zeros((N, N)), nstrength=2)

# ---------------------------------------------------------------- 6. black ice + crack decals
def ice():
    e, d1 = voronoi_edges(48, 61)
    e2, _ = voronoi_edges(140, 62)
    crack = np.clip(1 - e*60, 0, 1)**2 * 0.9 + np.clip(1 - e2*90, 0, 1)**2 * 0.5
    crack = np.clip(crack, 0, 1)
    frost = fbm(2.0, 63); bubbles = (fbm(0.9, 64) > 0.9).astype(float)*0.5
    base = rgb("0d141c")
    col = tint(base, frost, 0.5) + crack[..., None]*rgb("7f93ab")[None, None, :]*0.35 + bubbles[..., None]*0.08
    h = 0.5 - crack*0.35 + frost*0.05
    rough = np.clip(0.12 + crack*0.45 + frost*0.15, 0, 1)
    save("ice_black", col, h, rough, np.zeros((N, N)), nstrength=4)
    # decals: crack network only, alpha
    alpha = np.clip(crack*1.3, 0, 1)
    save("decal_cracks", np.ones((N, N, 3))*rgb("c9d6e6")[None, None, :]*0.8, None, None, None, alpha=alpha)
    # dark red veins (altars)
    vein = np.clip(1 - e*45, 0, 1)**3
    save("decal_cracks_red", np.ones((N, N, 3))*rgb("5a0a10")[None, None, :], None, None, None, alpha=np.clip(vein*1.5, 0, 1))
    # purple shimmer (obelisks): soft glow in the ice
    glow = np.clip((fbm(2.5, 65) - 0.35)*1.6, 0, 1) * np.clip(1 - e2*50, 0, 1)**0.6
    save("decal_shimmer_purple", np.ones((N, N, 3))*rgb("5a2a9a")[None, None, :], None, None, None, alpha=np.clip(glow, 0, 1))

# ---------------------------------------------------------------- 7. rock
def rock():
    big = fbm(2.3, 71); mid = fbm(1.8, 72); e, _ = voronoi_edges(30, 73)
    strata = 0.5 + 0.5*np.sin(ys*18*2*np.pi + big*6)
    h = big*0.5 + mid*0.3 + np.clip(1-e*30, 0, 1)*-0.2 + strata*0.05
    base = rgb("5e6168")
    col = tint(base, big*0.6 + mid*0.4, 0.5) * (0.85 + 0.15*strata)[..., None]
    lichen = np.clip((fbm(1.5, 74) - 0.68)*4, 0, 1)
    col = col*(1-lichen[..., None]*0.5) + rgb("7a8a5a")[None, None, :]*lichen[..., None]*0.5
    rough = np.clip(0.8 + mid*0.15, 0, 1)
    save("rock", col, h, rough, np.zeros((N, N)), nstrength=6)

# ---------------------------------------------------------------- 8. canvas (tent)
def canvas():
    weave = (0.5 + 0.5*np.sin(xs*N/6*2*np.pi)) * (0.5 + 0.5*np.sin(ys*N/6*2*np.pi))
    fade = fbm(2.4, 81); dirt = fbm(1.8, 82)
    base = rgb("2f4a4a")
    col = tint(base, fade, 0.35) * (0.92 + 0.08*weave)[..., None] * (1 - dirt*0.15)[..., None]
    h = 0.5 + weave*0.08 + fade*0.05
    rough = np.clip(0.85 + weave*0.1, 0, 1)
    save("canvas", col, h, rough, np.zeros((N, N)), nstrength=2)

# ---------------------------------------------------------------- 9. prop trim sheet (8 strips of 128 px)
def trim():
    strip = np.floor(ys*8).astype(int)
    col = np.zeros((N, N, 3)); h = np.full((N, N), 0.5); rough = np.full((N, N), 0.6); metal = np.zeros((N, N))
    n1 = fbm(2.2, 91); n2 = fbm(1.4, 92); scr = stretched(1.0, 93, sx=1.0, sy=30.0)
    specs = [  # name, colour, rough, metal, height detail
        ("black rubber/plastic", "15161a", 0.8, 0.0, n1*0.05),
        ("galvanised steel", "8b949c", 0.45, 1.0, scr*0.04),
        ("safety orange", "e8571c", 0.55, 0.0, n1*0.03),
        ("brass/lamp", "9c7a3a", 0.35, 1.0, n2*0.03),
        ("rope", "a08a62", 0.9, 0.0, (0.5+0.5*np.sin(xs*N/10*2*np.pi + ys*40))*0.15),
        ("red paint", "8c1e1e", 0.5, 0.2, scr*0.05),
        ("rusty iron", "4a2e1c", 0.85, 0.6, n1*0.12),
        ("white reflective tape", "d8dde4", 0.3, 0.0, n2*0.02),
    ]
    for i, (name, hexc, r, m, hd) in enumerate(specs):
        mask = strip == i
        c = tint(rgb(hexc), n1*0.5 + n2*0.5, 0.35)
        col[mask] = c[mask]; rough[mask] = np.clip(r + (n2[mask]-0.5)*0.2, 0, 1); metal[mask] = m; h[mask] = 0.5 + hd[mask]
    # rust strip gets dark rust blotches, galvanised gets scratches
    save("trim_props", col, h, rough, metal, nstrength=3)
    (OUT/"trim_props_layout.txt").write_text("\n".join(f"strip {i} (v {1-(i+1)/8:.3f}..{1-i/8:.3f}): {s[0]}" for i, s in enumerate(specs)) + "\n")

# ---------------------------------------------------------------- 10. bark + spruce branch card + birch
def trees():
    ridges = stretched(1.4, 101, sx=20.0, sy=1.0)      # vertical furrows
    big = fbm(2.0, 102)
    h = ridges*0.7 + big*0.3
    col = tint(rgb("3b2a1e"), ridges*0.6 + big*0.4, 0.6)
    save("bark", col, h, np.clip(0.85 + big*0.1, 0, 1), np.zeros((N, N)), nstrength=6)
    # birch: pale with dark horizontal lenticels
    lent = (stretched(0.8, 103, sx=1.0, sy=25.0) > 0.78).astype(float) * (fbm(1.5, 104) > 0.4)
    peel = fbm(2.5, 105)
    col = tint(rgb("d9d4c7"), peel, 0.15) * (1 - lent*0.75)[..., None]
    save("birch", col, 0.5 + peel*0.05 - lent*0.1, np.clip(0.6 + peel*0.2, 0, 1), np.zeros((N, N)), nstrength=2)
    # spruce branch card: alpha silhouette of a drooping branch with needle clusters, snow on top
    cx, cy = 0.5, 0.5
    u = xs - 0.05; v = ys - 0.5
    spine = np.abs(v - 0.12*np.sin(u*3.0)) < 0.012
    needles = np.zeros((N, N))
    r = np.random.default_rng(106)
    for k in range(110):
        t = 0.03 + 0.92 * k/110
        px = 0.05 + t*0.9; py = 0.5 + 0.12*np.sin((px-0.05)*3.0)
        length = 0.16*(1-t)**0.5 + 0.04
        for side in (-1, 1):
            ang = side*(0.9 + 0.25*r.random()) + 0.3*(1-t)
            dx = np.cos(ang)*length; dy = np.sin(ang)*length
            # segment distance
            qx, qy = xs - px, ys - py
            tt = np.clip((qx*dx + qy*dy)/(dx*dx+dy*dy), 0, 1)
            d = np.sqrt((qx - dx*tt)**2 + (qy - dy*tt)**2)
            needles = np.maximum(needles, np.clip(1 - d/(0.03 + 0.03*(1-tt)), 0, 1))
    fuzz = fbm(1.2, 107)
    alpha = np.clip(np.maximum(spine*1.0, needles*(0.75 + fuzz*0.5)) - 0.3, 0, 1)
    alpha = np.clip(alpha*2.2, 0, 1)
    snowtop = np.clip((0.06 - (ys - (0.5 + 0.12*np.sin((xs-0.05)*3.0))))*12, 0, 1) * np.clip(fbm(1.2, 108)*1.6-0.3, 0, 1)
    green = tint(rgb("1f3a28"), fuzz, 0.5)
    col = green*(1 - snowtop[..., None]*0.9) + rgb("e3e9f1")[None, None, :]*snowtop[..., None]*0.9
    save("spruce_branch", col, None, np.full((N, N), 0.8), np.zeros((N, N)), alpha=alpha)

# ---------------------------------------------------------------- 11. roofing (asphalt shingle / tar paper for lodge + boathouse)
def roofing():
    course = 10
    row = (ys*course) % 1
    tab = ((xs*course*2 + np.floor(ys*course)*0.5) % 1)
    gapv = row > 0.92; gaph = (tab > 0.95) & (row > 0.5)
    grit = fbm(0.8, 111)
    h = 0.5 + grit*0.1 - gapv*0.3 - gaph*0.2 + (row < 0.5)*0.08
    col = tint(rgb("3a3c40"), grit, 0.35) * (1 - gapv*0.5)[..., None]
    moss = np.clip((fbm(1.8, 112) - 0.7)*4, 0, 1)
    col = col*(1-moss[..., None]*0.4) + rgb("5a6a3a")[None, None, :]*moss[..., None]*0.4
    save("roof_shingle", col, h, np.clip(0.85 + grit*0.1, 0, 1), np.zeros((N, N)), nstrength=4)

# ---------------------------------------------------------------- 12. storm sky card
def sky():
    cl = fbm(3.0, 121)*0.6 + fbm(2.0, 122)*0.4
    col = tint(rgb("0b0d12"), cl, 0.9)
    col = np.clip(col + (cl**3)[..., None]*rgb("1a1f2a")[None, None, :], 0, 1)
    save("sky_storm", col)

# ---------------------------------------------------------------- 13. boundary silhouettes + sign face (added for the shore/sky set)
def silhouettes():
    from PIL import ImageDraw, ImageFont
    # treeline: 2048 x 512 alpha strip, jagged spruce tips, tileable in X
    W, H = 2048, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(131)
    xs_ = 0
    while xs_ < W + 80:
        h = int(H * (0.35 + 0.5 * r.random())); w = int(40 + 50 * r.random())
        base = H
        pts = [(xs_ - w, base), (xs_, base - h)]
        for k in range(1, 5):  # stepped branches
            t = k / 5
            pts.insert(1, (xs_ - w * (1 - t) * 0.9, base - h * t * 0.95))
            pts.append((xs_ + w * (1 - t) * 0.9, base - h * t * 0.95))
        pts.append((xs_ + w, base))
        d.polygon(pts, fill=(8, 12, 16, 255))
        xs_ += int(w * 0.9 + 10 * r.random())
    # wrap: copy the overflow back onto the start
    left = im.crop((W, 0, W + 80, H)) if im.width > W else None
    a = np.array(im).astype(float) / 255
    a[..., 3] = np.clip(a[..., 3], 0, 1)
    Image.fromarray((a * 255).astype(np.uint8)).save(OUT / "treeline_color.png")
    print("wrote treeline")
    # mountains: 2048 x 512, soft ridges, dark blue, tileable
    n = 2048
    prof = np.zeros(n)
    rr = np.random.default_rng(132)
    for k, amp in ((3, 0.35), (7, 0.2), (17, 0.1), (41, 0.05), (97, 0.025)):
        ph = rr.random() * 2 * np.pi
        prof += amp * np.abs(np.sin(np.arange(n) / n * 2 * np.pi * k + ph))
    prof = (prof - prof.min()) / (prof.max() - prof.min())
    ys2 = np.arange(512)[:, None] / 512
    ridge = (1 - ys2) < (0.25 + 0.65 * prof[None, :])
    col = np.zeros((512, n, 4))
    col[..., 0] = 0.05; col[..., 1] = 0.065; col[..., 2] = 0.09
    # snowy upper slopes a touch lighter
    top = (1 - ys2) > (0.25 + 0.65 * prof[None, :]) - 0.08
    col[..., :3] += top[..., None] * 0.04
    col[..., 3] = ridge
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(OUT / "mountains_color.png")
    print("wrote mountains")
    # sign face 1024 x 512
    im = Image.new("RGB", (1024, 512), (214, 178, 70)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 511), outline=(30, 25, 20), width=18)
    try:
        f1 = ImageFont.load_default(size=110); f2 = ImageFont.load_default(size=92)
    except TypeError:
        f1 = f2 = ImageFont.load_default()
    d.text((512, 150), "GRAYLING LAKE", fill=(25, 20, 18), font=f1, anchor="mm")
    d.text((512, 340), "ICE ROAD CLOSED", fill=(150, 20, 20), font=f2, anchor="mm")
    arr = np.array(im).astype(float) / 255
    grime = fbm(2.0, 133)[:512, :1024]
    arr *= (0.8 + 0.2 * grime)[..., None]
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(OUT / "sign_color.png")
    print("wrote sign")

if __name__ == "__main__":
    if "--extra" in sys.argv: silhouettes(); raise SystemExit
    wood_planks(); plywood(); corrugated(); paint(); snow(); ice(); rock(); canvas(); trim(); trees(); roofing(); sky(); silhouettes()
    print("done ->", OUT)
