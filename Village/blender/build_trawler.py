#!/usr/bin/env python3
"""
The stranded trawler: three modules, built upright in one trawler frame (u along the keel, 0 = the breach tunnel
centre), heeled 22 degrees to the south (starboard down) and lifted so the lowest bilge touches the mud.

  Trawler_Stern  u -34..-10  gantry, deck winch, net coil, otter board, shores
  Trawler_Mid    u -10..10   the breach: two hull cheeks 3.5 thick either side of a 7-wide passage with the deck bridging it
  Trawler_Bow    u 10..32    wheelhouse, funnel, mast, hull split (6 wide) over a keelson sill 3 high, shores, blank name board
  Rope_Mooring   18-long rope with a chain tail: from a ring in the quay wall to the trawler's port rail
  Mooring_Chain  stone block with ring and a chain lying out along the mud

Blender frame of each module: origin at the module's plan centre on the mud; +X = bow; Blender -Y = plan south (+Z).
The footprint is 18 wide (y +-9); the up (port) side is +Y, shores stand on the low (south, -Y) side.
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from mathutils import Matrix

PHI = math.radians(22.0)
RX = Matrix.Rotation(PHI, 4, 'X')
SHIFT_Y = 4.05

def bhalf(u):
    if u < -26: return 5.0 + (u + 34) / 8 * 3.2
    if u <= 6: return 8.2
    t = min(1.0, (u - 6) / 26.0)
    return max(0.7, 8.2 * (1 - t ** 2.2) ** 0.8)

def zkeel(u):
    if u < -22: return 1.2 * (-22 - u) / 12
    if u <= 14: return 0.0
    return 4.0 * ((u - 14) / 18.0) ** 2

def zsheer(u):
    return 13.0 + 2.5 * max(0.0, (u - 12) / 20.0) ** 1.5

def ring(u, n=16, p=2.3):
    b, zk, zs = bhalf(u), zkeel(u), zsheer(u)
    pts = []
    for i in range(n + 1):
        s = -1 + 2 * i / n
        pts.append((u, b * s, zk + (zs - zk) * abs(s) ** p))
    return pts

def lowest_z():
    m = 1e9
    for k in range(-34, 33):
        for (_, y, z) in ring(k):
            m = min(m, y * math.sin(PHI) + z * math.cos(PHI))
    return m
LIFT = -lowest_z()

def xf(p):
    """upright trawler frame -> heeled, lifted module-independent frame"""
    v = RX @ Vector(p)
    return Vector((v.x, v.y + SHIFT_Y, v.z + LIFT))

def heel(objs, x0):
    for o in objs:
        me = o.data
        for v in me.vertices:
            w = xf(v.co)
            v.co = Vector((w.x - x0, w.y, w.z))
        me.update()
    return objs

def hull_slice(name, u0, u1, step=2.0, mats=(None, None), zsplit=6.0, caps=(True, True)):
    n = max(2, int(round((u1 - u0) / step)))
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    rings = [ring(u) for u in us]
    o = loft(name, rings, mats[0], cap_start=caps[0], cap_end=caps[1], smooth=True, uv_scale=6)
    if mats[1] is not None:
        me = o.data; me.materials.append(mats[1])
        for p in me.polygons:
            zc = sum(me.vertices[i].co.z for i in p.vertices) / len(p.vertices)
            if zc > zsplit and abs(p.normal.x) < 0.9: p.material_index = 1
    return o

def deck(name, u0, u1, z=12.7):
    n = max(2, int(round((u1 - u0) / 2.0)))
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    bm = bmesh.new()
    left = [bm.verts.new((u, -bhalf(u), zsheer(u) - 0.3)) for u in us]
    right = [bm.verts.new((u, bhalf(u), zsheer(u) - 0.3)) for u in us]
    # cambered: mid verts a little higher
    mid = [bm.verts.new((u, 0.0, zsheer(u) - 0.3 + 0.35)) for u in us]
    for i in range(n):
        bm.faces.new((left[i], mid[i], mid[i + 1], left[i + 1]))
        bm.faces.new((mid[i], right[i], right[i + 1], mid[i + 1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv_box(bm, 6.0); auto_smooth(bm, 40)
    return _obj_from_bm(name, bm, M.wood)

def bulwark(name, u0, u1, h=2.8):
    """plank bulwark on both sides: boxes following the sheer, 2 studs per piece"""
    parts = []
    n = max(1, int(round((u1 - u0) / 2.0)))
    for s in (-1, 1):
        for i in range(n):
            ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            ya, yb = s * bhalf(ua), s * bhalf(ub); za, zb = zsheer(ua), zsheer(ub)
            L = math.hypot(ub - ua, yb - ya)
            ang = math.degrees(math.atan2(yb - ya, ub - ua))
            zt = (za + zb) / 2 - 0.3
            parts.append(box(f"{name}{s}_{i}", (L + 0.05, 0.4, h), ((ua + ub) / 2, (ya + yb) / 2, zt), M.boat_red if s > 0 else M.boat_red, bevel=0.03, rot=ang, uv_scale=3))
        parts.append(box(f"{name}Cap{s}", (u1 - u0, 0.6, 0.3), ((u0 + u1) / 2, s * (bhalf((u0 + u1) / 2) + 0.05), (zsheer(u0) + zsheer(u1)) / 2 + h - 0.45), M.wood_dark, bevel=0.04, uv_scale=3))
    return parts

def frames_on_cap(name, u, thick=0.45):
    """timber frame ribs round a hull cut face at station u (what you see inside the breach)"""
    pts = ring(u)
    parts = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        a2 = (a[0], a[1] * 0.93, a[2] + 0.35); b2 = (b[0], b[1] * 0.93, b[2] + 0.35)
        parts.append(segment(f"{name}_rib{i}", a2, b2, thick, M.wood_dark, segs=5))
    # cross beams: floor timber, a breast hook, two rakers
    z0 = zkeel(u) + 1.3
    yy = bhalf(u) * (((z0 - zkeel(u)) / max(0.1, zsheer(u) - zkeel(u))) ** (1 / 2.3)) * 0.93
    parts.append(segment(f"{name}_floor", (u, -yy, z0), (u, yy, z0), thick * 0.9, M.wood_dark, segs=5))
    parts.append(segment(f"{name}_raker0", (u, -yy, z0), (u, 0.5, zsheer(u) - 0.8), thick * 0.7, M.wood_dark, segs=5))
    parts.append(segment(f"{name}_raker1", (u, yy, z0), (u, -0.5, zsheer(u) - 0.8), thick * 0.7, M.wood_dark, segs=5))
    return parts

def deck_beams(name, u0, u1, step=1.8):
    parts = []; u = u0 + 0.3
    while u < u1 - 0.2:
        b = bhalf(u) * 0.97; z = zsheer(u) - 0.9
        parts.append(box(f"{name}{u:.1f}", (0.45, 2 * b, 0.6), (u, 0, z), M.wood_dark, bevel=0.03, uv_scale=3))
        u += step
    return parts

def shore(name, u, side_y_contact, contact_z):
    """timber shore from the mud up to the heeled hull side; built directly in the final frame (not rotated)"""
    top = (u, side_y_contact - 0.2, contact_z - 0.6)
    foot = (u, side_y_contact - 4.4, 0.35)
    parts = [segment(f"{name}_pole", foot, top, 0.42, M.wood, segs=6)]
    parts.append(box(f"{name}_sleeper", (1.2, 3.0, 0.5), (u, foot[1] - 0.3, 0.0), M.wood_dark, bevel=0.04, uv_scale=3))
    parts.append(box(f"{name}_cleat", (0.9, 1.6, 0.35), (u, top[1] + 0.3, contact_z - 0.9), M.wood_dark, bevel=0.03, tilt=(40, 0), uv_scale=3))
    parts.append(segment(f"{name}_wedgeL", (u - 0.7, foot[1] - 1.0, 0.5), (u - 0.7, foot[1] + 1.0, 2.2), 0.14, M.wood_dark, segs=4))
    parts.append(segment(f"{name}_brace", (u + 0.2, foot[1] - 0.2, 0.9), (u + 0.2, top[1] - 0.2, contact_z - 2.4), 0.2, M.wood_dark, segs=5))
    return parts

def hull_contact(u, s=-0.8):
    b, zk, zs = bhalf(u), zkeel(u), zsheer(u)
    p = (u, b * s, zk + (zs - zk) * abs(s) ** 2.3)
    w = xf(p)
    return w.y, w.z

def wheelhouse(u0=12.0, u1=18.0):
    """superstructure on the deck: built upright, heeled with the hull"""
    zd = zsheer((u0 + u1) / 2) - 0.2
    b = 4.2
    parts = []
    parts.append(box("Wheelhouse_Walls", (u1 - u0, 2 * b, 7.0), ((u0 + u1) / 2, 0, zd), M.boat_white, bevel=0.06, uv_scale=3))
    parts.append(box("Wheelhouse_Base", (u1 - u0 + 0.6, 2 * b + 0.6, 0.6), ((u0 + u1) / 2, 0, zd), M.boat_black, bevel=0.05, uv_scale=3))
    parts.append(box("Wheelhouse_Roof", (u1 - u0 + 1.2, 2 * b + 1.2, 0.5), ((u0 + u1) / 2, 0, zd + 7.0), M.boat_black, bevel=0.06, uv_scale=3))
    for i, y in enumerate((-2.9, -1.0, 1.0, 2.9)):                            # front windows (dark, one cracked-out)
        parts.append(box(f"Window_Front{i}", (0.15, 1.5, 2.2), (u1 + 0.05, y, zd + 3.4), M.glass, bevel=0.0))
        parts.append(box(f"Window_FrameF{i}", (0.2, 1.7, 2.4), (u1 - 0.02, y, zd + 3.3), M.wood_dark, bevel=0.03, uv_scale=2))
    for s in (-1, 1):
        for i, u in enumerate((u0 + 1.6, u0 + 4.4)):
            parts.append(box(f"Window_Side{s}{i}", (1.5, 0.15, 2.0), (u, s * (b + 0.05), zd + 3.4), M.glass, bevel=0.0))
            parts.append(box(f"Window_FrameS{s}{i}", (1.7, 0.2, 2.2), (u, s * (b - 0.02), zd + 3.3), M.wood_dark, bevel=0.03, uv_scale=2))
    parts.append(box("Wheelhouse_Door", (1.9, 0.18, 4.6), (u0 + 3.0, b + 0.06, zd + 0.7), M.wood_paint, bevel=0.03, uv_scale=2))
    parts.append(box("Wing_Bracket", (0.4, 2 * b + 3.0, 0.4), ((u0 + u1) / 2, 0, zd + 6.9), M.wood_dark, bevel=0.03, uv_scale=3))
    # funnel (rust-streaked), mast, boom stub, lamp
    parts.append(cyl("Funnel", 1.25, 7.5, (u0 - 1.2, 0, zd + 7.4), M.boat_black, segs=14))
    parts.append(cyl("FunnelBand", 1.32, 0.9, (u0 - 1.2, 0, zd + 11.6), M.boat_red, segs=14))
    parts.append(cyl("FunnelCap", 1.15, 0.3, (u0 - 1.2, 0, zd + 14.9), M.iron, segs=14))
    parts.append(cyl("Mast", 0.34, 13.0, ((u0 + u1) / 2, 0, zd + 7.4), M.wood_dark, segs=8))
    parts.append(box("Mast_Cross", (0.3, 5.0, 0.3), ((u0 + u1) / 2, 0, zd + 16.0), M.wood_dark, bevel=0.02, uv_scale=2))
    parts.append(cyl("Mast_Lamp", 0.28, 0.5, ((u0 + u1) / 2, 0, zd + 20.6), M.iron, segs=8))
    parts.append(segment("Stay0", ((u0 + u1) / 2, 0, zd + 19.0), (u1 + 6.0, 0, zd + 0.4), 0.06, M.trim, segs=4, uv_strip_idx=T_ROPE))
    parts.append(segment("Stay1", ((u0 + u1) / 2, 0, zd + 19.0), (u0 - 5.0, 0, zd + 0.4), 0.06, M.trim, segs=4, uv_strip_idx=T_ROPE))
    for s in (-1, 1):
        parts.append(segment(f"Shroud{s}", ((u0 + u1) / 2, 0, zd + 18.0), ((u0 + u1) / 2 + 0.5, s * bhalf(u0) * 0.95, zd + 0.4), 0.06, M.trim, segs=4, uv_strip_idx=T_ROPE))
    return parts

def stern_gear(u=-24.0):
    zd = zsheer(u) - 0.2
    parts = []
    parts.append(box("Winch_Base", (4.5, 5.0, 1.2), (u, 0, zd), M.boat_black, bevel=0.06, uv_scale=3))
    for k, y in enumerate((-1.4, 1.4)):
        parts.append(cyl(f"Winch_Drum{k}", 0.9, 1.8, (u, y - 0.9, zd + 1.9), M.iron, segs=14, rot=(-90, 0, 0)))
    parts.append(box("Winch_Housing", (2.0, 4.6, 1.8), (u + 1.8, 0, zd + 1.2), M.boat_red, bevel=0.06, uv_scale=3))
    # gantry A-frame at the stern
    for s in (-1, 1):
        parts.append(segment(f"Gantry_Leg{s}", (-31.0, s * 6.4, zd), (-31.0, s * 1.6, zd + 9.0), 0.4, M.iron, segs=6))
    parts.append(box("Gantry_Top", (0.7, 4.4, 0.7), (-31.0, 0, zd + 9.2), M.iron, bevel=0.04, uv_scale=2))
    parts.append(cyl("Gantry_Block", 0.5, 0.3, (-31.0, 0, zd + 8.2), M.iron, segs=10, rot=(0, 90, 0)))
    parts.append(segment("Gantry_Cable", (-31.0, 0, zd + 8.3), (-31.0, 0.2, zd + 2.0), 0.08, M.trim, segs=4, uv_strip_idx=T_ROPE))
    # coiled net and an otter board against the rail
    for k in range(3):
        parts.append(cyl(f"NetCoil{k}", 1.75 - k * 0.12, 0.8, (-27.0, 2.5, zd + 0.1 + k * 0.78), M.trim, segs=18, uv_strip_idx=T_ROPE))
    parts.append(box("NetHeap", (3.4, 3.0, 0.3), (-27.0, 2.5, zd + 2.4), M.net, bevel=0.0, uv_scale=1.0))
    parts.append(box("OtterBoard", (0.3, 2.8, 3.4), (-18.0, -bhalf(-18) + 0.7, zd), M.wood_dark, bevel=0.04, tilt=(-14, 0), uv_scale=2))
    parts.append(box("OtterBoard_Shoe", (0.5, 2.9, 0.35), (-18.0, -bhalf(-18) + 0.7, zd), M.iron, bevel=0.03, tilt=(-14, 0), uv_scale=2))
    parts.append(box("Hatch_Coaming", (4.0, 3.4, 0.9), (-14.0, 0, zd), M.wood_dark, bevel=0.05, uv_scale=3))
    parts.append(box("Hatch_Cover", (3.2, 2.6, 0.2), (-13.4, 0.8, zd + 1.0), M.wood, bevel=0.03, tilt=(0, 8), uv_scale=3))
    return parts

def name_board(u=19.0):
    """blank painted name board on the port bow (the name should be here)"""
    s = 0.74
    b, zk, zs = bhalf(u), zkeel(u), zsheer(u)
    p = (u, b * s, zk + (zs - zk) * s ** 2.3)
    pn = (u + 2.0, bhalf(u + 2.0) * s, zkeel(u + 2.0) + (zsheer(u + 2.0) - zkeel(u + 2.0)) * s ** 2.3)
    pm = (u - 2.0, bhalf(u - 2.0) * s, zkeel(u - 2.0) + (zsheer(u - 2.0) - zkeel(u - 2.0)) * s ** 2.3)
    # sits on the hull: a flat dark board, slightly proud, with a pale painted-over rectangle (no letters)
    parts = [box("NameBoard", (4.8, 0.3, 1.3), (p[0], p[1] + 0.05, p[2]), M.boat_black, bevel=0.03, uv_scale=2)]
    parts.append(box("NameBoard_Blank", (4.3, 0.12, 0.9), (p[0], p[1] + 0.2, p[2]), M.boat_white, bevel=0.01, uv_scale=2))
    return parts

def bitt(u, name="Bitt"):
    """iron mooring bitt on the port bulwark cap where a quay rope is made fast"""
    b, zs = bhalf(u) - 0.4, zsheer(u) + 2.45
    return [cyl(f"{name}_post", 0.38, 1.1, (u, b, zs), M.iron, segs=8), cyl(f"{name}_head", 0.55, 0.25, (u, b, zs + 1.1), M.iron, segs=8),
            box(f"{name}_base", (1.4, 1.0, 0.25), (u, b, zs - 0.1), M.iron, bevel=0.03, uv_scale=1)]

def keelson(u0, u1):
    z0 = zkeel((u0 + u1) / 2)
    return [box("Keelson", (u1 - u0 + 0.6, 2.4, 3.0), ((u0 + u1) / 2, 0, z0), M.wood_dark, bevel=0.08, uv_scale=3),
            box("Keelson_Bolts", (u1 - u0, 0.3, 0.3), ((u0 + u1) / 2, 0, z0 + 3.0), M.iron, bevel=0.03, uv_scale=2)]

# ------------------------------------------------------------------ module builders
def mats():
    return (M.boat_black, M.boat_red)

def stern():
    reset(); name = "Trawler_Stern"
    u0, u1 = -34.0, -10.0
    parts = [hull_slice("Hull", u0, u1, 2.0, mats(), 5.5, (True, True)), deck("Deck", u0, u1)]
    parts += bulwark("Bw", u0, u1) + deck_beams("DB", u0, u1)
    parts += frames_on_cap("CapE", u1)
    parts += stern_gear() + bitt(-11.0)
    parts.append(box("Transom_Board", (0.3, 8.0, 1.6), (u0 - 0.1, 0, 8.0), M.boat_black, bevel=0.03, uv_scale=2))
    parts.append(box("Transom_BlankName", (0.12, 6.0, 0.9), (u0 - 0.25, 0, 8.0), M.boat_white, bevel=0.01, uv_scale=2))
    parts.append(cyl("Rudder_Post", 0.3, 5.0, (u0 - 0.6, 0, 1.0), M.iron, segs=6))
    heel(parts, -22.0)
    sh = []
    for i, u in enumerate((-26.0, -16.0)):
        yc, zc = hull_contact(u)
        sh += shore(f"Shore{i}", u + 22.0, yc, zc)
    finish(name, parts + sh, trawler_col(u0, u1), group="trawler", notes="stern section of the heeled trawler: gantry, winch, net coil, otter board, hatch, blank transom name board, two timber shores on the low side",
           collision_note="vertical-walled box over the footprint (nobody can climb the heeled hull); shores and rigging are decor")

def mid():
    reset(); name = "Trawler_Mid"
    parts = []
    for k, (a, b) in enumerate(((-10.0, -3.5), (3.5, 10.0))):
        parts.append(hull_slice(f"Cheek{k}", a, b, 1.6, mats(), 5.5, (True, True)))
        parts += frames_on_cap(f"Cap{k}", b if k == 0 else a)
    parts.append(deck("Deck", -10.0, 10.0)); parts += bulwark("Bw", -10.0, 10.0) + bitt(9.0)
    parts += deck_beams("DB", -3.5, 3.5, 1.2)
    # the torn-out hold: a few broken planks hanging from the deck edge, a hatch coaming and a derrick stump
    for i, y in enumerate((-4.5, -1.5, 2.0, 5.0)):
        parts.append(box(f"HangPlank{i}", (0.45, 0.25, 2.8), (-3.2 + (i % 2) * 6.4, y, zsheer(0) - 3.4 - (i % 3) * 0.4), M.wood_dark, bevel=0.02, tilt=(10 * (i - 1.5), 8), uv_scale=2))
    parts.append(box("Coaming", (5.0, 4.0, 0.9), (0, 0, zsheer(0) - 0.2), M.wood_dark, bevel=0.05, uv_scale=3))
    parts.append(cyl("Derrick_Stump", 0.45, 5.0, (0.0, 2.0, zsheer(0)), M.wood_dark, segs=8, rot=(0, 0, 0)))
    parts.append(segment("Derrick_Boom", (0.0, 2.0, zsheer(0) + 4.5), (-1.6, 7.2, zsheer(0) + 7.0), 0.3, M.wood_dark, segs=6))
    parts.append(segment("Derrick_Guy", (-1.6, 7.2, zsheer(0) + 7.0), (-3.0, 7.0, zsheer(0) + 0.4), 0.06, M.trim, segs=4, uv_strip_idx=T_ROPE))
    heel(parts, 0.0)
    finish(name, parts, trawler_col(-10.0, 10.0, gap=(-3.5, 3.5)), group="trawler",
           notes="midship section: the breach. Two hull cheeks with exposed frames and floor timbers either side of a 7-wide walk-through passage; the deck bridges it 10 (low side) to 16 (high side) studs up",
           collision_note="two cheek boxes + a deck slab above the passage; passage 7 wide, 10+ high")

def bow():
    reset(); name = "Trawler_Bow"
    parts = [hull_slice("HullA", 10.0, 21.0, 2.0, mats(), 5.5, (True, True)), hull_slice("HullB", 27.0, 32.0, 1.25, mats(), 5.5, (True, True)),
             deck("Deck", 10.0, 32.0)]
    parts += bulwark("Bw", 10.0, 32.0) + deck_beams("DB", 21.0, 27.0, 1.2)
    parts += frames_on_cap("CapA", 21.0) + frames_on_cap("CapB", 27.0)
    parts += keelson(21.0, 27.0)
    parts += wheelhouse(12.0, 18.0) + name_board(19.5)
    parts.append(cyl("Bowsprit", 0.35, 6.0, (31.5, 0, zsheer(31.5) - 0.2), M.wood_dark, segs=8, rot=(0, 80, 0)))
    parts.append(cyl("Anchor_Winch", 0.8, 2.2, (26.0, 0, zsheer(26.0)), M.iron, segs=12, rot=(90, 0, 0)))
    heel(parts, 21.0)
    sh = []
    for i, u in enumerate((16.0, 28.0)):
        yc, zc = hull_contact(u)
        sh += shore(f"Shore{i}", u - 21.0, yc, zc)
    finish(name, parts + sh, trawler_col(10.0, 32.0, gap=(21.0, 27.0), bow=True), group="trawler",
           notes="bow section: wheelhouse, funnel and mast, blank name board, anchor winch; the hull is split 6 wide (V4) with the keelson timber 3 high lying across the passage; two shores",
           collision_note="hull boxes either side of the split, keelson box 3 high, deck slab above; split passage 6 wide")

def trawler_col(u0, u1, gap=None, bow=False):
    """collision: vertical-walled boxes over the footprint (heeled hull cannot be climbed), passages free, deck bridge above 10"""
    xm = (u0 + u1) / 2 if not bow else 21.0
    X = lambda u: u - (xm if not bow else 21.0)
    boxes = []
    def bx(a, b, z0=0.0, z1=16.0, y0=-9.0, y1=9.0):
        boxes.append((((X(a) + X(b)) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (b - a, y1 - y0, z1 - z0), 0))
    if gap is None:
        bx(u0, u1)
    else:
        bx(u0, gap[0]); bx(gap[1], u1)
        bx(gap[0], gap[1], 10.0, 16.0)
        if bow: bx(gap[0], gap[1], 0.0, 3.0, -1.2, 1.2)   # keelson sill
    return col_boxes("Trawler_" + ("Stern" if u1 < -10 + 0.1 else "Mid" if not bow else "Bow"), boxes)

# ------------------------------------------------------------------ ropes and chains
def rope_mooring():
    reset(); name = "Rope_Mooring"
    parts = []
    end = xf((9.0, bhalf(9.0) - 0.4, zsheer(9.0) + 3.45))       # the bitt head on the heeled port bulwark (same beam at both rope stations)
    L, h0, h1 = 26.0 - end.y, 5.4, end.z
    pts = []
    for i in range(0, 25):
        t = i / 24
        y = -L * t; z = h0 + (h1 - h0) * t - 3.2 * math.sin(math.pi * t)       # sag between the ring and the rail
        pts.append((0.0, y - 0.4 * (1 - t), z))
    for i in range(len(pts) - 1):
        parts.append(segment(f"Rope{i}", pts[i], pts[i + 1], 0.22, M.trim, segs=5, uv_strip_idx=T_ROPE))
    for k in range(8):                                          # chain tail from the ring down the wall face
        z = h0 - 0.7 - k * 0.55
        parts.append(box(f"Link{k}", (0.12 if k % 2 else 0.5, 0.5 if k % 2 else 0.12, 0.45), (0.0, -0.4 - 0.03 * k, z), M.iron, bevel=0.03, uv_scale=1))
    parts.append(box("Hull_Eye", (0.7, 0.7, 0.5), (0.0, -L, h1 - 0.3), M.iron, bevel=0.05, uv_scale=1))
    finish(name, parts, None, group="trawler", ground=True, notes=f"{L:.1f}-long hemp mooring rope with a sag, from the iron ring in the quay wall face (origin, ring at 5.4) to the bitt on the trawler's port rail ({h1:.1f} up); chain tail down the wall; runs towards -Y (south)",
           collision_note="no collision (decor)")

BUILDERS = {"Trawler_Stern": stern, "Trawler_Mid": mid, "Trawler_Bow": bow, "Rope_Mooring": rope_mooring,}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
