#!/usr/bin/env python3
"""
Saltmarsh Harbour - Phase 1 layout plan (The Hollow).

Single source of truth for the layout: terrain spec (TERRAIN), buildings (module patterns), walls, yards,
props, markers, loops. Writes layout_plan.svg (+ PNG via render_png.js), markers.csv, PLAN.md and AUDIT.md.
layout_placements.py (Phase 3) reads the same data (HOUSES, PARTS, RUNS, PLACE, LIGHTS ...).

Coordinates: Roblox studs, X = east, Z = south (down on the drawing). North (-Z) is the wooded hill, south
(+Z) is the sea. The village climbs from the quay (Y 8) up four terraces to the top of the main street (Y 24.5).
Facing: compass degrees, 0 = north (-Z), 90 = east.
"""
import math
from pathlib import Path
from hollow_plan import Map, Rect, Line, Circle, Poly, fwd, dist, rot_pts
import hollow_terrain as HT

OUT = Path(__file__).resolve().parent
HALF = 190
EXT = 232                  # terrain pads run to +-EXT so the boundary banks rise from the village level

# ----------------------------------------------------------------------------- heights
Y_FLOOR, Y_SEA = -8.0, -3.0          # sea floor, sea surface
Y_BED = 0.0                          # exposed harbour bed (mud)
T0, T1, T2, T3 = 8.0, 13.5, 19.0, 24.5
# z ranges of the terraces (flat) and bands (graded, 5.5 studs over 30 = 10.4 degrees)
Z_T0 = (20, 82); Z_B1 = (-10, 20); Z_T1 = (-60, -10); Z_B2 = (-90, -60); Z_T2 = (-140, -90); Z_B3 = (-170, -140); Z_T3 = (-EXT, -170)
WALL_T = 1.6

m = Map("VillageMap", "SALTMARSH HARBOUR", HALF)

# ============================================================================= terrain spec (shared with the builder)
TERRAIN = {
    "Extent": 260, "MinY": -16, "MaxY": 90,
    "BaseY": Y_FLOOR, "BaseTop": "Sand", "BaseSub": "Rock", "LandSub": "Ground",
    "SteepSlope": 0.75, "SteepMaterial": "Rock",
    "Land": [],
    "Pads": [
        # --- the village terraces (flat) and bands (graded). Grade = [height at the north edge, height at the south edge]
        dict(Name="T3_Top", Rect=[-EXT, Z_T3[0], EXT, Z_T3[1]], Height=T3, Bank=0.01, Top="Grass"),
        dict(Name="B3", Rect=[-EXT, Z_B3[0], EXT, Z_B3[1]], Grade=[T3, T2], Bank=0.01, Top="Grass"),
        dict(Name="T2", Rect=[-EXT, Z_T2[0], EXT, Z_T2[1]], Height=T2, Bank=0.01, Top="Grass"),
        dict(Name="B2", Rect=[-EXT, Z_B2[0], EXT, Z_B2[1]], Grade=[T2, T1], Bank=0.01, Top="Grass"),
        dict(Name="T1", Rect=[-EXT, Z_T1[0], EXT, Z_T1[1]], Height=T1, Bank=0.01, Top="Grass"),
        dict(Name="B1", Rect=[-EXT, Z_B1[0], EXT, Z_B1[1]], Grade=[T1, T0], Bank=0.01, Top="Grass"),
        dict(Name="T0_Quay", Rect=[-EXT, Z_T0[0], EXT, Z_T0[1]], Height=T0, Bank=0.01, Top="Slate"),
        # --- west shelf (boat sheds) and east land (lifeboat station, headland)
        dict(Name="WestShelf", Rect=[-EXT, 82, -92, 150], Height=T0, Bank=0.01, Top="Cobblestone"),
        dict(Name="EastShelf", Rect=[68, 82, EXT, 160], Grade=[T0, 11.0], Bank=0.01, Top="Grass"),
        dict(Name="Headland", Rect=[140, 160, EXT, EXT], Grade=[11.0, 16.0], Bank=0.01, Top="Grass"),
        # --- the drained harbour: mud bed, sea wall on its south edge
        dict(Name="HarbourBed", Rect=[-92, 82, 68, 124], Height=Y_BED, Bank=0.01, Top="Mud"),
        # --- the deepest channel along the sea wall: a trench below walking level holding a thin sheet of Water, walled off
        dict(Name="Channel", Rect=[-92, 124, 68, 132], Height=-3.5, Bank=0.01, Top="Mud"),
        dict(Name="SeaWall", Rect=[-92, 132, 68, 138], Height=8.4, Bank=0.01, Top="Slate"),
    ],
    "Ramps": [
        # slipway (perpendicular to the north wall, 40 long = 11.3 degrees), harbour steps A (lateral flight along the north
        # wall) and B (along the west wall), lifeboat ramp through the east wall. Each rises 8 over 40.
        dict(Name="Slipway", Width=8, Blend=1, Top="Slate", Points=[[-62, 80, T0], [-62, 82, T0], [-62, 122, Y_BED], [-62, 124, Y_BED]]),
        dict(Name="StepsA", Width=6, Blend=1, Top="Slate", Points=[[68, 89, T0], [62, 89, T0], [22, 89, Y_BED], [18, 89, Y_BED]]),
        dict(Name="StepsB", Width=6, Blend=1, Top="Slate", Points=[[-85, 80, T0], [-85, 84, T0], [-85, 124, Y_BED], [-85, 126, Y_BED]]),
        dict(Name="LifeboatRamp", Width=9, Blend=1, Top="Concrete", Points=[[94, 112, T0], [88, 112, T0], [48, 112, Y_BED], [44, 112, Y_BED]]),
    ],
    "MaterialPolys": [],
    "Boundary": [dict(Side="N", Height=64, Ramp=42, Inset=0, Top="Grass"), dict(Side="E", Height=46, Ramp=42, Inset=0, Top="Rock"),
                 dict(Side="W", Height=52, Ramp=42, Inset=0, Top="Rock")],
    # terrain Water: wherever the ground is below Surface inside the polygon
    "Water": [dict(Name="Sea", Poly=[[-EXT - 20, 138], [EXT + 20, 138], [EXT + 20, EXT + 20], [-EXT - 20, EXT + 20]], Surface=Y_SEA),
              dict(Name="ChannelSheet", Poly=[[-92, 124], [68, 124], [68, 132], [-92, 132]], Surface=-2.2)],
    # invisible walls that keep players off the cliff edges / out of the sea (centre x, z, size x, z, height)
    "Barriers": [],
}

def tier_y(z):
    return HT.sample(TERRAIN, 0, z, HALF)[0]

# materials of the walkable surfaces (cobbles, pavement, slate quays...). Added to TERRAIN["MaterialPolys"].
def mpoly(name, x0, z0, x1, z1, mat):
    TERRAIN["MaterialPolys"].append(dict(Name=name, Poly=[[x0, z0], [x1, z0], [x1, z1], [x0, z1]], Material=mat))

def add_pad(name, x0, z0, x1, z1, h, bank=6, top=None):
    p = dict(Name=name, Rect=[x0, z0, x1, z1], Height=h, Bank=bank)
    if top: p["Top"] = top
    TERRAIN["Pads"].append(p)

m.height_fn = lambda x, z: HT.sample(TERRAIN, x, z, HALF)[0]

# ============================================================================= records for Phase 3
HOUSES = []      # module-built buildings
PARTS = []       # interior partitions
RUNS = []        # garden / yard wall runs
PLACE = []       # direct placements: dict(a, x, z, r, mode, y, tag)
LIGHTS = []      # window / lamp lights
QUAY = []        # quay wall runs
DOOR_W = 7.0
BAY_W = 8.0

def put(asset, x, z, r=0.0, mode="ground", y=None, tag="Decor", s=1.0):
    PLACE.append(dict(a=asset, x=round(x, 2), z=round(z, 2), r=r, m=mode, y=y, t=tag, s=s))

# ============================================================================= plan helpers
def wall_seg(name, a, b, gaps=(), width=WALL_T, height=22.0, kind="wall", see=True, **kw):
    """a straight wall a->b with door/vault-free gaps [(centre_along, width)] measured from a"""
    L = dist(a, b); ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    cuts = sorted((c - w / 2, c + w / 2) for c, w in gaps)
    cur = 0.0; k = 0
    for c0, c1 in cuts + [(L, L)]:
        if c0 - cur > 0.2:
            p0 = (a[0] + ux * cur, a[1] + uz * cur); p1 = (a[0] + ux * c0, a[1] + uz * c0)
            m.add(Line(f"{name}_{k}", kind, [p0, p1], width, height=height, see=see, **kw)); k += 1
        cur = c1

def building(name, x0, z0, x1, z1, ceiling, label=None, **kw):
    f = Rect(name, "building", (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, solid=False, see=False, ceiling=ceiling, label=label, **kw)
    m.add(f); return f

def room(name, x0, z0, x1, z1, label):
    m.add(Rect(name, "room", (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, solid=False, see=False, label=label))

def house(name, x0, z0, w, d, N, S, W, E, kit="stone", roof="slate", chim="", porch=None, ceil=22.0, label=None, h=22.0, tag="House", light=()):
    """Module-built building. N/S patterns run west->east, W/E patterns north->south, one char per 10-stud module:
    P plain, D door (7 wide), W window, V vault window (6 wide, sill 3), B bay door (8 wide).
    Walls sit on the footprint boundary (outer face on it). Roof ridge runs along the longer side."""
    x1, z1 = x0 + w, z0 + d
    building(name, x0, z0, x1, z1, ceil, label=label)
    i = WALL_T / 2
    sides = {"N": ((x0, z0 + i), (x1, z0 + i), N), "S": ((x0, z1 - i), (x1, z1 - i), S),
             "W": ((x0 + i, z0), (x0 + i, z1), W), "E": ((x1 - i, z0), (x1 - i, z1), E)}
    for side, (a, b, pat) in sides.items():
        assert len(pat) * 10 == round(dist(a, b)), (name, side, pat, dist(a, b))
        gaps = [(k * 10 + 5, BAY_W if c == "B" else DOOR_W) for k, c in enumerate(pat) if c in "DB"]
        wall_seg(f"{name}_{side}", a, b, gaps, height=h)
    ridge = "x" if w >= d else "z"
    HOUSES.append(dict(name=name, x0=x0, z0=z0, w=w, d=d, N=N, S=S, W=W, E=E, kit=kit, roof=roof, chim=chim, porch=porch,
                       ridge=ridge, h=h, tag=tag, light=list(light)))
    return HOUSES[-1]

def part(name, a, b, doors=(), h=12.0):
    """interior timber partition a->b (axis aligned, multiple of 10); `doors` = module indexes left as open doorways (7 wide)"""
    L = dist(a, b); assert abs(L / 10 - round(L / 10)) < 1e-6, (name, L)
    n = round(L / 10)
    wall_seg(name, a, b, [(k * 10 + 5, DOOR_W) for k in doors], width=0.8, height=h)
    PARTS.append(dict(name=name, a=a, b=b, n=n, doors=list(doors), h=h))

def furn(name, cx, cz, w, d, h=3.0, rot=0.0, asset=None, y=None, see=None, r_yaw=None, mode="ground", tag="Furniture", s=1.0, solid=True):
    f = Rect(name, "prop", cx, cz, w, d, rot, height=h, see=(h >= 5) if see is None else see, color="#8a7a60", asset=asset, solid=solid)
    m.add(f)
    if asset: put(asset, cx, cz, rot if r_yaw is None else r_yaw, mode, y, tag, s)
    return f

def tree(name, x, z, canopy=5.0, h=22.0, trunk=0.8, asset="Tree_Bent", yaw=0.0):
    m.add(Circle(name, "tree", x, z, trunk, height=h, canopy=canopy))
    if asset: put(asset, x, z, yaw, "ground", None, "Tree")

def rock(name, x, z, r=4.0, h=7.0, asset="Rock_L", s=1.0, yaw=0.0):
    m.add(Circle(name, "prop", x, z, r, height=h, color="#6a6a70"))
    put(asset, x, z, yaw, "ground", None, "Prop", s)

def gorse(name, x, z, r=2.6, yaw=0.0):
    m.add(Circle(name, "hedge", x, z, r, height=4.0, see=False))
    put("Gorse_Grass", x, z, yaw, "ground", None, "Prop")

# --- wall runs (garden = 3.5 high, yard = 8 high). A run goes along x or z from (x, z); n modules of 10.
#     codes per module: '-' wall, 'G' gate (7 wide opening, gate posts), '.' open (no wall)
def run(name, x, z, axis, pattern, kind="garden"):
    h = 3.5 if kind == "garden" else 8.0
    wd = 1.2 if kind == "garden" else 1.6
    RUNS.append(dict(name=name, x=x, z=z, axis=axis, pattern=pattern, kind=kind))
    for i, c in enumerate(pattern):
        if c == ".": continue
        a = (x + i * 10, z) if axis == "x" else (x, z + i * 10)
        b = (x + (i + 1) * 10, z) if axis == "x" else (x, z + (i + 1) * 10)
        wall_seg(f"{name}_{i}", a, b, [(5, DOOR_W)] if c == "G" else [], width=wd, height=h, kind="wall", see=(kind != "garden"))
    return RUNS[-1]

def yard(name, x0, z0, x1, z1, N="", S="", W="", E="", kind="garden"):
    """four wall runs round a rectangle. Pattern strings per side ('' = no wall). Corner modules overlap by design."""
    if N: run(f"{name}_N", x0, z0, "x", N, kind)
    if S: run(f"{name}_S", x0, z1, "x", S, kind)
    if W: run(f"{name}_W", x0, z0, "z", W, kind)
    if E: run(f"{name}_E", x1, z0, "z", E, kind)

# ============================================================================= zones (drawing only)
m.zones = [
    ("sea", [(-190, 138), (190, 138), (190, 190), (-190, 190)], "#0c1824", "sea"),
    ("t3", [(-190, -190), (190, -190), (190, -170), (-190, -170)], "#27332a", "t3"),
    ("b3", [(-190, -170), (190, -170), (190, -140), (-190, -140)], "#2f3b2e", "b3"),
    ("t2", [(-190, -140), (190, -140), (190, -90), (-190, -90)], "#2b362c", "t2"),
    ("b2", [(-190, -90), (190, -90), (190, -60), (-190, -60)], "#334031", "b2"),
    ("t1", [(-190, -60), (190, -60), (190, -10), (-190, -10)], "#2e3a2f", "t1"),
    ("b1", [(-190, -10), (190, -10), (190, 20), (-190, 20)], "#374434", "b1"),
    ("t0", [(-190, 20), (190, 20), (190, 82), (-190, 82)], "#3a3d3a", "t0"),
    ("west", [(-190, 82), (-92, 82), (-92, 150), (-190, 150)], "#383a37", "west quay"),
    ("east", [(68, 82), (190, 82), (190, 160), (68, 160)], "#2f382d", "east"),
    ("headland", [(140, 160), (190, 160), (190, 190), (140, 190)], "#2f382d", "headland"),
    ("bed", [(-92, 82), (68, 82), (68, 124), (-92, 124)], "#463d31", "bed"),
    ("channel", [(-92, 124), (68, 124), (68, 132), (-92, 132)], "#10202c", "channel"),
    ("seawall", [(-92, 132), (68, 132), (68, 138), (-92, 138)], "#58595a", "sea wall"),
    ("street", [(-16, -190), (-2, -190), (-2, 82), (-16, 82)], "#4b4a47", "main street"),
]

# ============================================================================= 1. HARBOUR: quay walls, bed, trawler, boats
QW = 2.0
def qrun(name, axis, fixed, start, n, gaps, yaw, scale=1.0, base=0.0, height=8.5):
    """quay wall made of n modules of 10 along `axis` starting at `start`; module indexes in `gaps` are left open.
    Records the placements and draws one solid wall line per contiguous piece."""
    mods = []
    cur = None
    for k in range(n):
        if k in gaps:
            if cur is not None: mods.append(cur); cur = None
            continue
        if cur is None: cur = [k, k]
        else: cur[1] = k
    if cur is not None: mods.append(cur)
    for a, b in mods:
        p0 = start + a * 10; p1 = start + (b + 1) * 10
        A = (p0, fixed) if axis == "x" else (fixed, p0); B = (p1, fixed) if axis == "x" else (fixed, p1)
        wall_seg(f"{name}_{a}", A, B, [], width=QW, height=height, kind="wall", see=False, color="#6a6a68")
    for k in range(n):
        if k in gaps: continue
        c = start + k * 10 + 5
        x, z = (c, fixed) if axis == "x" else (fixed, c)
        QUAY.append(dict(a="Quay_Wall10", x=x, z=z, r=yaw, y=base, s=scale))

# harbour: north wall (face +Z), west wall (face +X), east wall (face -X), sea wall (face -Z, north)
qrun("QuayN", "x", 82, -92, 16, {2, 3, 14, 15}, 0)          # gaps: slipway [-72,-52], steps A top [48,68]
qrun("QuayW", "z", -92, 82, 5, {0, 1}, 90)                 # gap: steps B top [82,102]
qrun("QuayE", "z", 68, 82, 5, {2, 3}, 270)                 # gap: lifeboat ramp [102,122]
qrun("SeaWallM", "x", 131.5, -92, 16, set(), 180, base=0.0, height=9.0)
m.add(Rect("SeaWallBody", "wall", -12, 135, 160, 6, 0, height=9.0, see=False, color="#58595a"))
# channel kerb: low wall + invisible barrier, keeps people out of the trench (Water sheet 1.8 deep, 3.5 below the bed)
run("ChannelKerb", -92, 124, "x", "-" * 16, "garden")
TERRAIN["Barriers"].append(dict(Name="ChannelBarrier", X=-12, Z=124.0, W=160, D=1.5, H=40))
m.add(Rect("SlipwayZone", "floor", -62, 102, 16, 40, 0, solid=False, see=False, color="#5a5a58", label="slipway"))
m.add(Rect("StepsAZone", "floor", 42, 89, 46, 12, 0, solid=False, see=False, color="#5a5a58", label="steps A"))
m.add(Rect("StepsBZone", "floor", -85, 103, 12, 42, 0, solid=False, see=False, color="#5a5a58", label="steps B"))
m.add(Rect("RampZone", "floor", 68, 112, 46, 18, 0, solid=False, see=False, color="#5a5a58", label="boat ramp"))
put("Harbour_Slipway", -62, 102, 0, "abs", 0.0, "Harbour")
put("Harbour_Steps", 42, 89, 90, "abs", 0.0, "Harbour")
put("Harbour_Steps", -85, 104, 0, "abs", 0.0, "Harbour")
put("Harbour_Slipway", 68, 112, 270, "abs", 0.0, "Harbour")

# ---- the stranded trawler (60 long, heeled to the south, bow east). Three modules; the breach and the split are the
#      two narrow passages through the hull. Plan solids = the hull sections either side of each passage.
TRX = -6.0
TR_Z0, TR_Z1 = 100.0, 118.0
for nm, xa, xb in (("Trawler_Stern", -34, -10), ("Trawler_MidW", -10, -3.5), ("Trawler_MidE", 3.5, 10), ("Trawler_BowA", 10, 21), ("Trawler_BowB", 27, 32)):
    m.add(Rect(nm, "vehicle", (xa + xb) / 2 + TRX, (TR_Z0 + TR_Z1) / 2, xb - xa, TR_Z1 - TR_Z0, 0, height=17.0, color="#5a4838"))
m.add(Rect("Trawler_Keelson", "prop", 24 + TRX, 109, 6, 2.4, 0, height=3.0, see=False, color="#6a5030"))   # timber lying across the split: vault sill
for i, x in enumerate((-26, -16, 16, 28)):                                                               # timber shores on the low (south) side
    m.add(Line(f"Shore{i}", "prop", [(x + TRX, 119), (x + TRX, 123)], 1.2, height=9, see=False, color="#6a5030"))
m.labels += [(-1 + TRX, 109, "STRANDED TRAWLER", 12)]
put("Trawler_Stern", -22 + TRX, 109, 0, "ground", None, "Vehicle")
put("Trawler_Mid", 0 + TRX, 109, 0, "ground", None, "Vehicle")
put("Trawler_Bow", 22 + TRX, 109, 0, "ground", None, "Vehicle")

# ---- beached boats on the harbour bed (lying on their sides; solid footprints)
furn("Boat_Crabber", -35, 93.75, 22, 7.5, h=7, asset="Boat_Crabber", r_yaw=0, tag="Vehicle")     # P9: boat vs the north quay wall
furn("Boat_Skiff", 8, 95.0, 14, 5.2, h=5, asset="Boat_Skiff", r_yaw=0, tag="Vehicle")
furn("Boat_Dory", -74.5, 104.0, 4.2, 10, h=4.5, asset="Boat_Dory", r_yaw=90, tag="Vehicle")
furn("Boat_Skiff2", 40, 116.0, 14, 5.2, h=5, asset="Boat_Skiff", r_yaw=180, tag="Vehicle")

# ============================================================================= 2. FISH MARKET HALL (70 x 40) on the quay
house("Hall", 10, 26, 70, 40, N="PPPPDPP", S="WVDWPBP", W="WVDP", E="PWPP", kit="hall", roof="hall", ceil=22.0, label="FISH MARKET HALL", h=22.0, tag="Hall")
room("R_Sale", 10, 26, 50, 66, "sale floor")
room("R_Bay", 50, 46, 80, 66, "loading bay")
room("R_Office", 50, 26, 60, 46, "auction office")
room("R_Ice", 60, 26, 70, 46, "ice room")
room("R_Cold", 70, 26, 80, 46, "cold store")
part("Hall_Office_S", (50, 46), (60, 46), doors=[0], h=14)
part("Hall_Ice_S", (60, 46), (70, 46), doors=[0], h=14)
part("Hall_Cold_S", (70, 46), (80, 46), doors=[0], h=14)
part("Hall_Office_W", (50, 26), (50, 46), h=14)
part("Hall_Ice_W", (60, 26), (60, 46), h=14)
part("Hall_Cold_W", (70, 26), (70, 46), h=14)
# stall islands: two back-to-back stalls each (8 x 8); the 7-stud aisle between A and B is the hall pallet
for nm, x, z in (("StallA", 20, 44), ("StallB", 35, 44), ("StallC", 20, 56), ("StallD", 35, 56)):
    furn(nm, x + 4, z + 4, 8, 8, h=8, asset="Hall_Stall", rot=0.0, tag="Furniture")
furn("Hall_BayCrates", 74, 60, 8, 6, h=4, asset="Gear_PotsBoxes", tag="Furniture")
furn("Hall_BayCrates2", 58, 62, 6, 6, h=4, asset="Gear_PotsBoxes", rot=0.0, r_yaw=90, tag="Furniture")
m.labels += [(45, 20, "FISH MARKET HALL (clock over the quay door)", 11)]

# ============================================================================= 3. THE LANES: cottages (6 designs), pub, chandlery, lofts
def ct1(name, x0, z0, S="WDW", N="PPP", W="PW", E="PP", **kw):  return house(name, x0, z0, 30, 20, N, S, W, E, chim=kw.pop("chim", "E"), **kw)
def ct2(name, x0, z0, S="WWD", **kw): return house(name, x0, z0, 30, 20, "PWP", S, "PP", "WP", roof="pantile", chim="W", porch=("S", S.index("D")) if "D" in S else None, **kw)
def ct3(name, x0, z0, S="DW", **kw):  return house(name, x0, z0, 20, 20, "PP", S, "PP", "PW", chim="E", **kw)
def ct4(name, x0, z0, S="WDDW", **kw): return house(name, x0, z0, 40, 20, "PPPP", S, "PW", "WP", roof="pantile", chim="WE", **kw)
def ct5(name, x0, z0, S="DW", **kw):  return house(name, x0, z0, 20, 30, "PP", S, "PWP", "PPW", roof="pantile", chim="N", **kw)
def ct6(name, x0, z0, S="VDW", **kw): return house(name, x0, z0, 30, 20, "PPP", S, "WP", "PP", chim="W", **kw)

# ---- T0 (Y 8): row B z 20..40 facing the lane z 40..52, row A z 52..72 facing the quay lane z 72..82
ct1("C_T0_W1", -46, 20); ct2("C_T0_W2", -86, 20, S="WWD"); ct3("C_T0_W3", -120, 20); ct6("C_T0_W4", -166, 20, S="VDW")
ct1("C_T0_E1", 90, 20, chim="W"); ct5("C_T0_E2", 130, 20, S="DW"); ct3("C_T0_E3", 100, 52, S="WD")
house("Chandlery", -46, 52, 20, 20, N="WD", S="DW", W="PP", E="PW", kit="stone", roof="pantile", chim="E", ceil=22.0, label="CHANDLERY")
part("Chandlery_Div", (-46, 62), (-26, 62), doors=[0], h=14)
house("NetLoft1", -86, 52, 20, 20, N="PP", S="DP", W="PP", E="PP", kit="shed", roof="shed", ceil=18.0, label="NET LOFT", h=18.0, tag="Shed")
house("NetLoft2", -120, 52, 20, 20, N="PP", S="PD", W="PP", E="PP", kit="shed", roof="shed", ceil=18.0, label="NET LOFT", h=18.0, tag="Shed")

# ---- T1 (Y 13.5): row N z -60..-40 facing the lane z -40..-28; yards z -28..-10
ct1("C_T1_W1", -46, -60, S="DWW"); ct6("C_T1_W2", -86, -60, S="VDW"); ct3("C_T1_W3", -120, -60, S="WD"); ct1("C_T1_W4", -166, -60, chim="W")
house("Pub", -2, -60, 30, 20, N="PPP", S="WVW", W="DW", E="PD", kit="stone", roof="slate", chim="N", ceil=22.0, label="THE ANCHOR", tag="Pub")
part("Pub_Snug", (18, -60), (18, -40), doors=[1], h=14)
ct1("C_T1_E2", 58, -60, S="WDW", chim="E"); ct4("C_T1_E3", 100, -60); ct3("C_T1_E4", 152, -60, S="DW")

# ---- T2 (Y 19): row N z -140..-120 facing the lane z -120..-108; yards z -108..-90
ct2("C_T2_W1", -46, -140, S="DWW"); ct1("C_T2_W2", -86, -140, S="WDW", chim="W"); ct3("C_T2_W3", -120, -140, S="DW"); ct6("C_T2_W4", -166, -140, S="WDV")
ct1("C_T2_E1", -2, -140, S="WDW"); ct4("C_T2_E2", 48, -140, S="WDDW"); ct2("C_T2_E3", 100, -140, S="WWD"); ct1("C_T2_E4", 140, -140, S="DWW", chim="E")

# ---- boat sheds (walk-through, doors at both ends) and lofts on the west quay
house("BoatShed1", -122, 88, 20, 40, N="DD", S="DD", W="PPPP", E="PPPP", kit="shed", roof="shed", ceil=16.0, label="BOAT SHED", h=16.0, tag="Shed")
house("BoatShed2", -152, 88, 20, 40, N="DD", S="DD", W="PPPP", E="PPPP", kit="shed", roof="shed", ceil=16.0, label="BOAT SHED", h=16.0, tag="Shed")
house("NetLoft3", -182, 88, 20, 20, N="PP", S="PD", W="PP", E="PP", kit="shed", roof="shed", ceil=18.0, label="NET LOFT", h=18.0, tag="Shed")
house("Store", -182, 118, 20, 20, N="DP", S="PP", W="PP", E="PP", kit="shed", roof="shed", ceil=16.0, label="STORE", h=16.0, tag="Shed")

# ---- lifeboat station (40 x 20) on the east quay; the doors face the harbour and the boat ramp
add_pad("StationPad", 82, 96, 134, 128, T0, bank=6, top="Concrete")
house("Lifeboat", 88, 102, 40, 20, N="PPPP", S="PPPP", W="BB", E="PP", kit="stone", roof="slate", chim="", ceil=22.0, label="LIFEBOAT STATION", h=22.0, tag="Station")
furn("Lifeboat_Boat", 108, 112, 30, 7, h=9, asset="Lifeboat", rot=0.0, r_yaw=0.0, tag="Vehicle")
# coastguard lookout (exterior only) on the headland; the lighthouse stands on the point, outside the playable square
m.add(Rect("Lookout", "building", 165, 178, 10, 10, 0, solid=True, see=True, height=26, ceiling=0, label="LOOKOUT"))
add_pad("LookoutPad", 156, 169, 174, 187, HT.sample(TERRAIN, 165, 178, HALF)[0], bank=5, top="Rock")
put("Lookout", 165, 178, 0, "ground", None, "Building")
put("Lighthouse", 178, 214, 0, "ground", None, "Building")
m.labels += [(178, 196, "LIGHTHOUSE (off-map, S)", 10)]

# ============================================================================= 4. YARDS, WALLS, LANE FURNITURE
# garden wall = 3.5 high (vaultable), yard wall = 8 high. G = 7-wide gateway (pallet spots), . = open (alleys, band paths)
run("T1W_lane", -136, -28, "x", "-G---G--.-G-")
run("T1W_south", -136, -10, "x", "--.-----.---", "yard")
run("T1W_end", -136, -28, "z", "-", "yard")
run("T1W_stub", -96, -28, "z", "-", "yard")
run("T1E_lane", 48, -28, "x", "-G--.-G--.-G-")
run("T1E_south", 48, -10, "x", "----.----.---", "yard")
run("PubYard_N", 28, -60, "x", "--", "yard")
run("PubYard_E", 48, -60, "z", "-G", "yard")
run("PubYard_S", 28, -40, "x", "--", "yard")
run("T2W_lane", -136, -108, "x", "-G---G--.-G-")
run("T2W_south", -136, -90, "x", "--.-----.---", "yard")
run("T2W_end", -136, -108, "z", "-", "yard")
run("T2E_lane", -2, -108, "x", "G---.--G-.-G-.-G-")
run("T2E_south", -2, -90, "x", "----.----.---.---", "yard")
run("T2E_stub", 48, -108, "z", "-", "yard")
run("ApronLow", 40, 74, "x", "--")
run("GateFlankW", -56, -180, "x", "---", "yard")
run("GateFlankE", 4, -180, "x", "---", "yard")
run("HeadlandWall", 112, 150, "x", "---")

def prop_rect(name, cx, cz, w, d, h, asset, yaw=0.0, tag="Prop", solid=True, s=1.0):
    return furn(name, cx, cz, w, d, h=h, asset=asset, rot=0.0, r_yaw=yaw, tag=tag, solid=solid, s=s)

# outhouses against the south yard walls, tubs/benches/bins on the street kerbs, lamp posts along the main street
for i, (x, z, yaw) in enumerate([(-130, -15, 0), (-66, -15, 0), (82, -15, 0), (-130, -95, 0), (-62, -95, 0), (82, -95, 0), (110, -95, 0)]):
    prop_rect(f"Outhouse{i}", x, z, 6, 6, 9, "Lane_Outhouse", yaw, "Prop")
for i, z in enumerate((72, 32, -8, -48, -88, -128, -168)):
    for j, x in enumerate((-14.8, -3.2)):
        put("Lane_LampPost", x, z, 0 if j else 180, "ground", None, "Prop")
        m.add(Circle(f"Lamp{i}{j}", "prop", x, z, 0.6, height=16, see=False))
prop_rect("PhonePost", -14.4, -36, 3.6, 3.6, 9, "Lane_PhonePost", 90, "Prop")
prop_rect("Bench1", -3.6, -22, 1.8, 5, 3, "Lane_BenchBin", 270, "Prop")
prop_rect("Bench2", -14.4, 40, 1.8, 5, 3, "Lane_BenchBin", 90, "Prop")
prop_rect("Bench3", -3.6, -100, 1.8, 5, 3, "Lane_BenchBin", 270, "Prop")
prop_rect("Bench4", 30, 77.5, 5, 1.8, 3, "Lane_BenchBin", 180, "Prop")
# washing lines (empty): a pair of poles, 12 apart, in selected yards (decor, thin)
for i, (x, z, yaw) in enumerate([(-86, -16, 0), (-24, -16, 0), (104, -16, 0), (-100, -96, 0), (20, -96, 0), (66, -96, 0)]):
    put("Lane_WashingPole", x, z, yaw, "ground", None, "Prop")
# quay: crane, winch, net racks, pots and boxes, buoys, bollards
prop_rect("Crane", 76, 77, 6, 6, 26, "Harbour_Crane", 180, "Prop")
prop_rect("Winch", -77, 77, 4, 4, 5, "Slip_Winch", 180, "Prop")
prop_rect("NetRack1", -100, 77, 8, 2, 5, "Net_Rack", 0, "Prop")
prop_rect("NetRack2", -36, 77, 8, 2, 5, "Net_Rack", 0, "Prop")
for i, (x, z, yaw) in enumerate([(-80, 71, 0), (-125, 74, 90), (-42, 74, 0), (-104, 100, 90), (-117, 130, 0), (-146, 130, 0)]):
    prop_rect(f"Pots{i}", x, z, 4, 3, 4, "Gear_PotsBoxes", yaw, "Prop")
for i, (x, z, yaw) in enumerate([(-24, 79, 0), (50, 79, 0), (-92.5, 79, 90), (96, 79, 0)]):
    put("Gear_BuoyRope", x, z, yaw, "ground", None, "Prop")
for x in range(-88, 66, 20):                           # bollards along the quay edge, skipping the openings
    if -76 < x < -50 or 44 < x < 70: continue
    put("Bollard", x, 80.2, 0, "ground", None, "Prop")
for z in range(86, 122, 20):
    put("Bollard", -90.2, z, 0, "ground", None, "Prop")
# mooring blocks with chains lying on the mud; ropes from the trawler to the quay-wall rings
put("Mooring_Chain", -14, 87.5, 0, "ground", None, "Prop"); put("Mooring_Chain", 30, 104, 90, "ground", None, "Prop")
put("Rope_Mooring", -27, 83.0, 0, "abs", 0.0, "Prop"); put("Rope_Mooring", 13, 83.0, 0, "abs", 0.0, "Prop")
put("Mooring_Chain", -76, 108, 90, "ground", None, "Prop"); put("Mooring_Chain", -4, 121.5, 0, "ground", None, "Prop")
# weed along the foot of the quay walls and round the boats (deliberate rows)
for x in range(-92, 66, 16):
    if -76 < x < -50 or 14 < x < 70: continue
    put("Weed_Patch", x + 8, 84.0, 0, "ground", None, "Decal")
for i, (x, z) in enumerate([(-46, 100), (-30, 120), (8, 120), (28, 96), (56, 98), (-70, 120), (46, 118)]):
    put("Weed_Patch", x, z, (i * 53) % 360, "ground", None, "Decal")
for i, (x, z, s) in enumerate([(-50, 90, 0.5), (-10, 98, 0.45), (22, 122, 0.55), (-66, 104, 0.5), (58, 90, 0.4)]):
    rock(f"BedRock{i}", x, z, r=2.0 * s * 2, h=3.5 * s * 2, asset="Rock_L", s=s, yaw=i * 70)

# ---- rocks, gorse, trees: filler loops on the headland and the cliff tops, tree belts on the hill edge
rock("HRock_A", 146, 128, 4.0, 7, s=0.7, yaw=20); rock("HRock_B", 146, 143, 4.0, 7, s=0.7, yaw=80)       # P12: 7-stud gap
rock("HRock_C", 174, 126, 4.5, 8, s=0.8, yaw=140); rock("HRock_D", 126, 150.0, 3.2, 6, s=0.6, yaw=200)
gorse("Gorse1", 122, 146); gorse("Gorse2", 132, 156); gorse("Gorse3", 152, 118); gorse("Gorse4", 166, 150); gorse("Gorse5", 172, 160)
gorse("Gorse6", -136, 147); gorse("Gorse7", -112, 146); gorse("Gorse8", -170, 150)
for i, (x, z, s) in enumerate([(-186, 20, 1.0), (-184, 60, 1.1), (-188, 100, 1.0), (-176, 146, 0.9), (-84, 148, 0.9), (60, 150, 0.8), (186, 40, 1.1), (184, 80, 1.0), (186, -40, 1.0), (-186, -60, 1.0), (-186, -130, 1.1), (186, -130, 1.0)]):
    rock(f"CliffRock{i}", x, z, 4.5 * s, 8 * s, s=s, yaw=i * 47)

def belt(name, pts, sp, canopy=4.0, skip=()):
    k = 0
    for a, b in zip(pts, pts[1:]):
        L = dist(a, b); n = max(1, int(L // sp))
        for q in range(n + 1):
            t = q / n
            x = a[0] + (b[0] - a[0]) * t; z = a[1] + (b[1] - a[1]) * t
            if any(x0 <= x <= x1 and z0 <= z <= z1 for x0, z0, x1, z1 in skip): continue
            tree(f"{name}{k}", round(x, 1), round(z, 1), canopy=canopy, yaw=(k * 137) % 360); k += 1
belt("TreeN", [(-184, -188), (186, -188)], 14, skip=[(-30, -200, 12, -150)])
belt("TreeW", [(-188, -176), (-188, 44)], 16)
belt("TreeE", [(188, -176), (188, 60)], 16)

# ============================================================================= markers
# Obelisks (7)
m.mk("Obelisk", 22, 34, 90, "O1 market hall sale floor, north-west bay (ceiling 22)")
m.mk("Obelisk", -47, 109, 90, "O2 harbour bed, west of the stranded trawler")
m.mk("Obelisk", -76, -99, 90, "O3 upper lanes: walled yard on the T2 terrace")
m.mk("Obelisk", 36, -54, 270, "O4 the Anchor's back yard of barrels")
m.mk("Obelisk", -118, 139, 0, "O5 boat-shed yard, between the sheds and the cliff")
m.mk("Obelisk", 108, 140, 270, "O6 lifeboat station, south apron")
m.mk("Obelisk", 158, -19, 180, "O7 east lanes: walled yard on the T1 terrace")
# Altars (16) - facing = the side the killer approaches from
for i, (x, z, f, n) in enumerate([
    (36, 34, 180, "market hall sale floor (ceiling 22)"),
    (92, 74, 270, "quay apron east of the market hall"),
    (-146, 66, 90, "west quay plaza behind the net lofts"),
    (-116, -19, 180, "T1 west yard"),
    (-31, -19, 0, "T1 yard beside the main street"),
    (68, -19, 180, "T1 east yard"),
    (-148, 138, 90, "west quay yard south of the boat sheds"),
    (-116, -99, 180, "T2 west yard"),
    (-31, -99, 180, "T2 yard beside the main street"),
    (18, -99, 180, "T2 east yard"),
    (68, -99, 180, "T2 east yard 2"),
    (-70, -176, 180, "top terrace, west of the gate"),
    (46, -176, 180, "top terrace, east of the gate"),
    (156, -99, 180, "T2 far east yard"),
    (140, 104, 270, "east shore, below the headland path"),
    (156, 152, 0, "headland, south of the rocks"),
], 1):
    m.mk("Altar", x, z, f, f"A{i} {n}", Radius=6, Headroom=16)
# Pallets (13): facing = the way it falls; GapWidth checked by 2D raycast
for x, z, f, g, n in [
    (31.5, 48, 0, 7, "P1 market hall: aisle between the stall islands (the one pallet inside)"),
    (27.2, -45, 90, 7, "P2 the Anchor: back door onto the barrel yard"),
    (-6, 105, 0, 7, "P3 stranded trawler: the hull breach"),
    (-117, 88.8, 180, 7, "P4 boat shed 1: north door"),
    (-137, 127.2, 0, 7, "P5 boat shed 2: south door"),
    (-41, 71.2, 0, 7, "P6 chandlery: shop door onto the quay lane"),
    (-81, -28, 0, 7, "P7 T1 west yard gateway"),
    (63, -28, 0, 7, "P8 T1 east yard gateway"),
    (-35, 86.5, 90, 7, "P9 beached crabber against the quay wall"),
    (88.8, 107, 270, 8, "P10 lifeboat station: north bay door"),
    (-81, 71.2, 0, 7, "P11 net loft 1: loft door"),
    (146, 135.5, 90, 7, "P12 headland: rock to rock"),
    (-71, -120.8, 0, 7, "P13 T2 cottage door on the upper lane"),
]:
    m.mk("Pallet", x, z, f, n, GapWidth=g)
# Vaults (9): facing = across
for x, z, f, w, n in [
    (10.8, 41, 270, 6, "V1 market hall west window, the 'god window'"),
    (25, 65.2, 180, 6, "V2 market hall quay window"),
    (13, -40.8, 180, 6, "V3 the Anchor, bar window onto the lane"),
    (18 + TRX, 109, 0, 6, "V4 trawler hull split over the keelson"),
    (50, 74, 0, 6, "V5 low quay wall on the market apron"),
    (-81, -40.8, 180, 6, "V6 cottage window, T1 west row"),
    (-161, 39.2, 180, 6, "V7 cottage window, T0 west row"),
    (-141, -120.8, 180, 6, "V8 cottage window, T2 west row"),
    (-71, -28, 0, 6, "V9 low yard wall, T1 west lane"),
]:
    m.mk("Vault", x, z, f, n, Width=w)
m.mk("ExitGate", -9, -180, 0, "G1 top of the main street, where the road leaves the village", OutDir=fwd(0), Pad="22x22", ignore=["GateFlankW_0", "GateFlankE_0"])
m.mk("ExitGate", 170, 98, 90, "G2 headland path, east edge", OutDir=fwd(90), Pad="22x22")
for x, z, n in [(-9, 76, "storm-drain grate at the foot of the main street"), (43, -46, "cellar trapdoor in the Anchor's yard"),
                (-6, 119.5, "sluice cover below the trawler breach"), (30, -114, "storm-drain grate on the upper lane"),
                (-97, 100, "drain grate on the west quay lane")]:
    m.mk("HatchSpawn", x, z, 0, n, Pad="6x6")
for x, z, f, n in [(75, 27.5, 0, "market hall cold store, north wall"), (55, 27.5, 0, "market hall auction office, north wall"),
                   (6, -58.5, 0, "the Anchor bar room, north wall"), (100, 103.5, 0, "lifeboat station, north wall"),
                   (-41, 53.5, 0, "chandlery stock room, north wall"), (68.5, 30, 90, "market hall ice room, east wall")]:
    m.mk("Locker", x, z, f, n)
for x, z, n in [(62, 64, "market hall loading bay"), (23, -57, "the Anchor snug"), (-112, 125, "boat shed 1"),
                (122, 106, "lifeboat station, beside the boat"), (-26, 98, "beside the beached crabber")]:
    m.mk("Chest", x, z, 0, n)
m.mk("KillerSpawn", 8, -19, 180, "village green in front of the Anchor (T1 terrace)")
for x, z, n in [(-170, -178, "NW, top terrace by the hill"), (170, -178, "NE, top terrace by the hill"),
                (-176, 70, "SW, west quay plaza"), (176, 168, "SE, headland")]:
    m.mk("SurvivorSpawn", x, z, 0, n)

# ============================================================================= loops, dead zones, sightlines, labels
m.loops = [
    ("L1 Fish Market Hall", "strong", [(6, 22), (84, 22), (84, 84), (6, 84)], "God window V1 on the west wall + west door + stall aisle (P1) + north door + quay doors. Four exits and a second window V2: breakable, not an infinite."),
    ("L2 Stranded Trawler", "strong", [(-44, 94), (36, 94), (36, 124), (-44, 124)], "Breach tunnel with P3, hull split with keelson vault V4, the south shores. Strong but breakable: the pallet drops, the vault blocks."),
    ("L3 The Anchor (shack tile)", "strong", [(-4, -62), (50, -62), (50, -26), (-4, -26)], "Bar window V3 + back door pallet P2 + yard gate; barrel yard holds obelisk O4."),
    ("L4 Boat Sheds", "strong", [(-156, 84), (-98, 84), (-98, 132), (-156, 132)], "Two long sheds with doors at both ends (P4, P5): walk-through loops, lane between them."),
    ("L5 Lifeboat Station", "strong", [(84, 98), (132, 98), (132, 126), (84, 126)], "Boat doors open to the ramp (P10), the boat cradle inside, station chimney-less gable. Obelisk O6 on the south apron."),
    ("L6 Upper west yards", "strong", [(-140, -112), (-56, -112), (-56, -88), (-140, -88)], "T2 walled yards: lane gates, tall south wall, end stub; obelisk O3, altar A8; cottage vault V8 and door pallet P13 on the lane."),
    ("L7 T1 west yards", "medium", [(-140, -32), (-52, -32), (-52, -8), (-140, -8)], "Gateways P7 and low wall V9; altar A4; stub wall and tall south wall."),
    ("L8 T1 east yards", "medium", [(44, -32), (180, -32), (180, -8), (44, -8)], "Gateway P8, gate runs and alleys, altar A6, obelisk O7."),
    ("L9 T2 east yards", "medium", [(-4, -112), (170, -112), (170, -88), (-4, -88)], "Gate runs with open alley modules; altars A10, A11 and A14."),
    ("L10 Chandlery + lofts", "medium", [(-126, 48), (-24, 48), (-24, 76), (-126, 76)], "Chandlery door P6, net loft doors P11, nets and pots on the quay lane."),
    ("L11 Slipway + crabber", "medium", [(-96, 82), (-20, 82), (-20, 100), (-96, 100)], "Beached crabber against the quay wall (P9), slipway, bollards and the winch."),
    ("L12 Market apron", "medium", [(30, 66), (100, 66), (100, 84), (30, 84)], "Low quay wall V5, crane and the loading bay door."),
    ("L13 Headland rocks", "medium", [(110, 120), (180, 120), (180, 162), (110, 162)], "Rock-to-rock pallet P12, low stone wall and gorse. Altars A15, A16."),
    ("L14 T0 cottage rows", "weak", [(-130, 18), (-20, 18), (-20, 44), (-130, 44)], "Cottage doors and vault V7; short alleys."),
    ("L15 Top terrace / gate", "weak", [(-90, -190), (60, -190), (60, -166), (-90, -166)], "Open top of the main street, G1 gate flank walls, altars A12 and A13."),
    ("L16 Lookout path", "weak", [(150, 160), (186, 160), (186, 190), (150, 190)], "Path to the coastguard lookout; gorse only."),
]
m.dead = [
    ("D1 harbour bed (intended dead zone)", [(-92, 98), (-64, 98), (-64, 124), (-92, 124)], "Open mud between the walls."),
    ("D2 north wood edge", [(100, -190), (186, -190), (186, -146), (100, -146)], "Trees and rocks above the east cottages."),
]
m.sightlines = [((-9, 78), (-9, -176), "main street (3D: band crests + fog cut it)"),
                ((-90, 78), (60, 78), "quay lane"),
                ((-186, -20), (186, -20), "T1 lanes"),
                ((-80, 100), (60, 100), "harbour bed"),
                ((60, 70), (170, 150), "hall to headland")]
m.routes = {"G1 -> G2 (gate to gate)": ((-9, -184), (170, 98)),
            "NW corner -> SE headland": ((-182, -182), (150, 176)),
            "SW quay -> NE woods": ((-182, 100), (182, -182)),
            "W -> E along the T1 lane": ((-186, -34), (186, -34)),
            "N -> S: main street to the quay": ((-9, -186), (-9, 78))}
m.labels += [(-9, -184, "G1", 10), (50, 4, "BAND B1", 10), (-60, 92, "HARBOUR BED (mud, dead zone)", 12), (-9, 130, "channel (Water, walled)", 10),
             (-9, 148, "SEA", 14), (-130, 160, "SEA CLIFFS", 11), (-130, 60, "WEST QUAY / NET LOFTS", 12), (120, 86, "EAST QUAY / HEADLAND", 12),
             (-9, -150, "MAIN STREET (up the hill)", 10), (-100, -75, "T2 YARDS", 11), (100, -75, "T2 YARDS", 11), (-100, 5, "T1 YARDS", 11), (100, 5, "T1 YARDS", 11),
             (-110, 100, "BOAT SHEDS", 10), (108, 112, "LIFEBOAT STATION", 10), (0, 188, "SEA  (impassable surf + fog)", 12),
             (-170, -186, "WOODED HILL (boundary)", 11), (170, -186, "WOODED HILL (boundary)", 11)]
m.rules = {"counts": {"Obelisk": (7, 7), "Altar": (14, 16), "Pallet": (12, 14), "Vault": (8, 10), "ExitGate": (2, 2),
                      "HatchSpawn": (4, 99), "Locker": (5, 7), "Chest": (4, 6), "KillerSpawn": (1, 1), "SurvivorSpawn": (4, 4)},
           "obelisk_min": 70, "altar_radius": 6, "altar_headroom": 16}
m.notes = [("LIGHT (all dim)", ["4-6 warm cottage windows only", "The Anchor: sign lamp + one lamp in the bar", "Guttering lamp on the quay at the foot of the street",
                                 "Lighthouse: weak narrow beam sweeping out to sea (never floods the village)", "Obelisks: faint violet leaks in nearby cracks",
                                 "Dark red veins near altars A1, A5, A9, A14 only"]),
           ("SOUND ANCHORS", ["Snd_Waves (sea wall, harbour mouth)", "Snd_Wind (hill, headland)", "Snd_Gulls_Distant (cliffs)", "Snd_Rigging (trawler, crane)",
                              "Snd_PubSign (the Anchor)", "Snd_Lighthouse (the point)"]),
           ("TILE BALANCE", ["Strong 6 / Medium 7 / Weak 3 / Dead 2 + bed", "Strong tiles are never adjacent (see PLAN.md)"])]

LEGEND_EXTRA = [
    ('<rect x="0" y="-7" width="14" height="14" fill="#7a5a40" stroke="#e8d9c0"/>', "Building footprint (ground floor only is playable)"),
    ('<rect x="0" y="-7" width="14" height="14" fill="none" stroke="#e8d9c0" stroke-width="0.8"/>', "Room (label inside)"),
    ('<line x1="0" y1="0" x2="14" y2="0" stroke="#9a6a52" stroke-width="3"/>', "Wall (gaps are doors / gateways)"),
    ('<line x1="0" y1="0" x2="14" y2="0" stroke="#5a5a58" stroke-width="5"/>', "Quay / sea wall (8.5 high)"),
    ('<rect x="0" y="-5" width="14" height="10" fill="#5c6672"/>', "Boat / trawler hull (solid)"),
    ('<circle cx="7" cy="0" r="6" fill="#355a3e" opacity="0.4"/><circle cx="7" cy="0" r="1.5" fill="#5a4630"/>', "Tree (canopy shaded)"),
    ('<rect x="0" y="-5" width="14" height="10" fill="#8a7a60"/>', "Prop / furniture (solid)"),
    ('<rect x="0" y="-5" width="14" height="10" fill="#5a5a58" opacity="0.6"/>', "Slipway / steps / ramp (walkable)"),
]

# ============================================================================= outputs
def flat_ok(x, z, r=6.0):
    hs = [m.height_fn(x + r * math.cos(a), z + r * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]] + [m.height_fn(x, z)]
    return max(hs) - min(hs)

def auto_altar_pads():
    """altars on graded ground get their own flat pad (lift, never carve) - the plan then checks the real floor"""
    for mk in m.by_type("Altar"):
        if flat_ok(mk["x"], mk["z"]) > 0.3:
            h = m.height_fn(mk["x"], mk["z"])
            add_pad(f"AltarPad_{mk['note'].split()[0]}", mk["x"] - 8, mk["z"] - 8, mk["x"] + 8, mk["z"] + 8, round(h, 2), bank=7, top="Grass")

def auto_pads():
    """gate pads, obelisk pads and hatch pads: flat where the ground is graded"""
    for mk in m.markers:
        if mk["type"] == "ExitGate":
            h = round(m.height_fn(mk["x"], mk["z"]), 2)
            add_pad(f"GatePad_{mk['note'].split()[0]}", mk["x"] - 11, mk["z"] - 11, mk["x"] + 11, mk["z"] + 11, h, bank=7, top="Cobblestone")
        if mk["type"] in ("Obelisk", "HatchSpawn") and flat_ok(mk["x"], mk["z"], 5.0) > 0.3:
            h = round(m.height_fn(mk["x"], mk["z"]), 2)
            add_pad(f"{mk['type']}Pad_{mk['x']:.0f}_{mk['z']:.0f}", mk["x"] - 7, mk["z"] - 7, mk["x"] + 7, mk["z"] + 7, h, bank=5, top=None)

# material polygons for walkable surfaces
def build_materials():
    mpoly("MainStreet", -16, -190, -2, 82, "Pavement")
    mpoly("QuayApron", -92, 66, 100, 82, "Slate")
    mpoly("QuayLane", -190, 72, -92, 82, "Slate")
    mpoly("HallApron", 10, 66, 80, 72, "Slate")
    for z0, z1 in ((-40, -28), (-120, -108), (40, 52)):
        mpoly(f"Lane{z0}", -190, z0, 190, z1, "Cobblestone")
    mpoly("WestQuayLane", -102, 82, -92, 136, "Cobblestone")
    mpoly("ShedLane", -132, 88, -122, 128, "Cobblestone")
    mpoly("PubYardFloor", 28, -60, 48, -40, "Cobblestone")
    mpoly("HallFloor", 10, 26, 80, 66, "Concrete")
    mpoly("Alley1", -56, -170, -46, 82, "Cobblestone")
    mpoly("Alley2", 88, -170, 100, 20, "Cobblestone")
    mpoly("Alley3", 138, -170, 152, 20, "Cobblestone")
    mpoly("BedRocky1", -92, 82, -64, 124, "Ground")
    mpoly("BedGround", 18, 100, 46, 124, "Ground")
    mpoly("BedRocky2", -30, 116, 6, 124, "Rock")
    mpoly("EastQuay", 68, 82, 100, 160, "Cobblestone")
    # headland path (8 wide) along its centreline, in strips
    pts = [(118, 100), (140, 120), (150, 142), (158, 162), (165, 178)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = dist((x0, z0), (x1, z1)); nx, nz = -(z1 - z0) / L * 4, (x1 - x0) / L * 4
        TERRAIN["MaterialPolys"].append(dict(Name="HeadlandPath", Poly=[[x0 + nx, z0 + nz], [x1 + nx, z1 + nz], [x1 - nx, z1 - nz], [x0 - nx, z0 - nz]], Material="Ground"))
    mpoly("Gorse", 118, 140, 140, 162, "LeafyGrass")
    mpoly("GateCobbles", -22, -192, 4, -168, "Cobblestone")
    mpoly("SeaWallTop", -92, 132, 68, 138, "Slate")

def write_docs(out, fails, counts):
    rows = "\n".join(f"| {n} | {s} | {d} |" for n, s, poly, d in m.loops)
    dead = "\n".join(f"| {n} | dead | {d} |" for n, poly, d in m.dead)
    info = "\n".join("- " + l[5:] for l in out if l.startswith("INFO"))
    okl = "\n".join("- " + l for l in out if not l.startswith("INFO"))
    strong = sum(1 for l in m.loops if l[1] == "strong"); med = sum(1 for l in m.loops if l[1] == "medium"); weak = sum(1 for l in m.loops if l[1] == "weak")
    nt = len(m.loops) + len(m.dead)
    plan = f"""# Saltmarsh Harbour - Phase 1 layout plan

Files: `layout_plan.svg` / `layout_plan.png` (10-stud grid), `markers.csv`, `AUDIT.md`, and `make_plan.py`
(the single source of truth; every number on the drawing and in the builder comes from it).

Conventions: Roblox studs, 1 Blender unit = 1 stud. X east, Z south (down on the drawing); **north is the wooded hill, south is the sea**.
Facing: compass degrees (0 = north, 90 = east). Playable area 380 x 380.

## Ground

The ground is Roblox Terrain from the spec in `make_plan.py` (`TERRAIN`), checked by `hollow_terrain.py`:

| Level | Height (Y) | z range | Notes |
|---|---|---|---|
| Sea floor / sea surface | -8 / -3 | z > 138 | terrain Water, unreachable (sea wall + cliffs + invisible barriers) |
| Harbour bed (mud) | 0 | 82..124 | exposed mud, rock and ground patches; dead zone |
| Channel | -3.5 (Water to -2.2) | 124..132 | thin sheet of Water, below walking level, walled by a kerb and an invisible barrier |
| Sea wall | 8.4 | 132..138 | impassable |
| T0 quay terrace | 8 | 20..82 | market hall, chandlery, lofts, lower cottages |
| Band B1 | 8 -> 13.5 | -10..20 | 10.4 degrees; the main street, alleys |
| T1 terrace | 13.5 | -60..-10 | the Anchor, cottages, yards |
| Band B2 | 13.5 -> 19 | -90..-60 | 10.4 degrees |
| T2 terrace | 19 | -140..-90 | cottages, yards |
| Band B3 | 19 -> 24.5 | -170..-140 | 10.4 degrees |
| T3 top terrace | 24.5 | -190..-170 | gate G1; the wooded hill (boundary) rises behind it |
| West shelf | 8 | z 82..150, x < -92 | boat sheds, lofts, cliffs |
| East shelf / headland | 8 -> 16 | x > 68 | lifeboat station, rocks, path to the lookout; lighthouse on the point (off-map) |

Quay walls are 8 studs high so nobody can jump up them (jump height 7.2). The harbour connects back to the quay at four
places: the stone slipway, harbour steps A (lateral flight along the north wall), steps B (along the west wall) and
the lifeboat ramp. All four are 8 studs over 40, 11.3 degrees.

## Zones

**A. Fish Market Hall** (x 10..80, z 26..66, ceiling 22, on the quay). Open sale floor with four stall islands,
auction office, ice room and cold store along the north-east, loading bay on the quay with a roller door. Exits:
west door, north door, quay door and bay door (three sides). God window V1 (west wall), second window V2 (quay side),
one pallet inside (P1 between the stall islands). Altar A1 and obelisk O1 stand on the sale floor (tall room).

**B. The Stranded Trawler** (x -40..26, z 100..118, bow east). A 60-stud trawler heeled to the south on the drained
bed, propped on timber shores on its low side; the wheelhouse and deck are 10+ studs up and tilted, with no way up.
Two passages cross the hull: the breach tunnel (7 wide, pallet P3) amidships and the hull split with a keelson
(vault V4) near the bow. Ropes and chains run from the port rail to rings in the north quay wall.

**C. The Harbour Bed.** Mud, weed, rocks and mooring chains between the walls, five beached boats (three designs),
the slipway, two flights of steps and the lifeboat ramp down from the quay. Obelisk O2 west of the trawler, hatch
candidate under the breach, the crabber against the north wall (P9). The channel along the sea wall holds the only Water.

**D. The Lanes.** Three terraces of stone cottages (six designs: slate and pantile roofs, porches, chimneys), twelve
or so per side, with 12-wide cottage lanes, 10-12 wide alleys down the bands, walled yards with gateways (P7, P8, P13),
low garden walls (V9, V5) and tall yard walls. The main street (14 wide, pavement) climbs the hill from the quay to
the gate. **The Anchor** (x -2..28, z -60..-40) is the shack tile: bar window V3 onto the lane, back door pallet P2 into
a barrel yard that holds obelisk O4.

**E. Boat Sheds and Net Lofts.** Two 40-long tarred sheds with doors at both ends (P4, P5) on the far (west) quay,
three net lofts and a store, the winch at the head of the slipway, nets, pots and bollards on the quay.

**F. Lifeboat Station and Headland.** A stone station with open bay doors (P10) on the east quay, its ramp running down
into the harbour; the headland path climbs to the coastguard lookout; the lighthouse stands on the point south of the
map. Rocks and gorse (P12) make filler loops. Exit gate G2 at the east edge of the path.

**G. Hatch area.** Five candidate pads: the drain at the foot of the main street, the cellar trapdoor in the Anchor's
yard, the sluice cover under the trawler breach, a drain on the upper lane, a drain on the west quay.

## Loops and tiles

| Loop | Strength | Notes |
|---|---|---|
{rows}
{dead}

Tile balance: {strong} strong, {med} medium, {weak} weak, 2 dead zones + the harbour bed = {nt} areas
({100 * strong // nt}% strong).

## Checks (computed by make_plan.py)

{okl}

## Traversal and sightlines

{info}

## Marker table

{m.marker_table()}
"""
    OUT.joinpath("PLAN.md").write_text(plan)
    audit = f"""# Phase 1 audit (against BRIEF.md section 3)

Generated by `make_plan.py` from the same data as the plan.

## Machine checks
{okl}

## Traversal (A* over the obstacle map, 2-stud grid) and sightlines
{info}

## Brief items checked by hand
- Zones A-G present and labelled; every marker drawn with the legend; pallet-fall and vault arrows drawn; 16 loops and
  dead zones outlined and named; sightline notes drawn; marker table in PLAN.md and markers.csv.
- Market hall: four exits on three sides, a god-window loop (V1 + P1 inside), not a safe infinite (second window,
  north door and the quay doors let the killer cut the loop).
- Trawler: the breach (P3) and hull split (V4) are the two loops; the deck is out of reach (hull edge 10+ studs).
- Altars are on flat ground (checked); the only indoor altar is A1 in the 22-high hall. Obelisk O1 is also inside it.
- The harbour bed is the intended dead zone (D1) and is connected back to the quay at four places.
- Only the ground floor is playable (upper floors are modules seen from outside; no stairs are placed).
- Slopes: all bands are 10.4 degrees; the slipway, steps and boat ramp are 11.3 degrees; every marker is on flat ground.

## Gaps
- **Traversal 35-45 s**: see the measured routes above. A 380 x 380 map cannot reach a 644-stud path on its longest
  diagonal at 18.4 studs/s without artificial walls; the routes through the village are measured with real obstacles.
"""
    OUT.joinpath("AUDIT.md").write_text(audit)

if __name__ == "__main__":
    build_materials()
    auto_altar_pads(); auto_pads()
    out, fails, counts = m.checks()
    for l in out: print(l)
    m.svg(OUT / "layout_plan.svg", LEGEND_EXTRA)
    m.write_csv(OUT / "markers.csv")
    write_docs(out, fails, counts)
    print(f"{len(fails)} FAIL(s)")
