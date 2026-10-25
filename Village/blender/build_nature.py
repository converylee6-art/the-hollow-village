#!/usr/bin/env python3
"""
Natural set: Rock_L (sea-cliff / headland boulder cluster), Gorse_Grass, Weed_Patch (harbour-bed seaweed), Tree_Bent (wind-bent
coastal tree), Decal_PurpleLeak (faint violet light leaking from cracks by obelisks), Decal_RedVeins (dark red veins by altars).
Usage: python build_nature.py [asset ...]
"""
import sys, random
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from mathutils import noise

def lump(name, c, radii, seed, subdiv=3, rough=0.3, mat=None, flat_below=None, uv=8.0, smooth=55, snap=3):
    """a displaced icosphere: a boulder. flat_below: z under which the vertices are squashed (sits flat in the ground)"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), rnd.uniform(0, 50)))
    for v in bm.verts:
        p = v.co.copy()
        n = noise.fractal(p * 1.6 + off, 0.55, 2.0, 4) * rough + noise.noise(p * 4.5 + off) * rough * 0.35
        # angular facets: snap the displacement a little so it reads as fractured rock rather than a smooth egg
        n += (round(noise.noise(p * 2.2 + off) * snap) / snap) * rough * 0.5
        q = p * (1 + n)
        v.co = Vector((q.x * radii[0], q.y * radii[1], q.z * radii[2])) + Vector(c)
        if flat_below is not None and v.co.z < flat_below: v.co.z = flat_below + (v.co.z - flat_below) * 0.1
    bm.normal_update(); uv_box(bm, uv)
    auto_smooth(bm, smooth)
    return _obj_from_bm(name, bm, mat or M.rock)

def rock_l():
    reset(); name = "Rock_L"
    parts = [lump("Main", (0, 0, 2.6), (5.2, 4.4, 4.6), 3, 4, 0.28, flat_below=-1.2, smooth=40, snap=3),
             lump("Side", (-4.6, 1.6, 1.4), (3.0, 2.6, 2.4), 9, 3, 0.3, flat_below=-1.2, smooth=40, snap=3),
             lump("Shoulder", (3.8, -2.6, 1.0), (2.6, 2.2, 1.9), 15, 3, 0.3, flat_below=-1.2, smooth=40, snap=3),
             lump("Chip", (1.2, 4.6, 0.6), (1.6, 1.2, 1.1), 21, 2, 0.32, flat_below=-1.2, smooth=40, snap=3)]
    # a ledge of barnacle-white salt at the foot and a green weed skirt (flat quads hugging the stone)
    parts.append(cyl("SaltBand", 5.4, 0.35, (0, 0, 0.35), M.ashlar_dark, segs=14, r2=5.2))
    parts[-1].scale = (1.0, 0.85, 1.0)
    for i in range(6):
        a = i * 60
        parts.append(box(f"Weed{i}", (2.0, 0.04, 1.7), (4.6 * math.cos(math.radians(a)), 3.9 * math.sin(math.radians(a)), 0.0), M.weed, bevel=0.0, rot=a + 90, tilt=(0, 20), uv_scale=1.5))
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0, 0, 3.2), (9.0, 7.6, 7.0), 0), ((-4.6, 1.6, 1.8), (4.4, 4.0, 3.6), 0)]), group="nature",
           notes="sea-cliff boulder cluster 11 wide, 7.5 high: fractured main rock, side and shoulder boulders, salt band and weed skirt; scale 0.4-1.1 for smaller rocks",
           collision_note="two boxes")

def tree_bent():
    reset(); name = "Tree_Bent"
    parts = []
    rnd = random.Random(8)
    # trunk: lofted along a curve that bends to +X (downwind), 13 high
    H = 13.0
    def centre(t): return Vector((5.2 * t ** 2.0, 0.5 * math.sin(t * 3.0), H * t))
    rings = []
    for i in range(0, 15):
        t = i / 14; c = centre(t); r = 0.95 * (1 - t) ** 0.9 + 0.1
        rings.append([(c.x + r * math.cos(2 * math.pi * k / 9), c.y + r * math.sin(2 * math.pi * k / 9), c.z) for k in range(9)])
    parts.append(loft("Trunk", rings, M.bark, cap_start=True, cap_end=False, smooth=True, uv_scale=3))
    # root flare
    parts.append(lump("Roots", (0, 0, 0.4), (1.5, 1.4, 0.9), 70, 2, 0.35, mat=M.bark, flat_below=0.0, uv=3))
    # branches streaming downwind, each tipped with a foliage lump (dark, leeward)
    for k, t in enumerate((0.38, 0.52, 0.66, 0.8, 0.92)):
        c = centre(t); L = 3.6 - k * 0.35
        end = Vector((c.x + L * 0.9, c.y + rnd.uniform(-1.4, 1.4), c.z + L * 0.35))
        parts.append(segment(f"Branch{k}", c, end, 0.2 - 0.02 * k, M.bark, segs=5))
        for q, (dx, dy, dz) in enumerate(((0.6, 0.0, 0.2), (-0.9, 0.9, -0.1), (1.6, -0.7, -0.2))):
            parts.append(lump(f"Leaf{k}_{q}", (end.x + dx, end.y + dy, end.z + dz), (1.5 - 0.12 * k, 1.2, 0.9), 80 + k * 3 + q, 2, 0.5, mat=M.leaf, uv=3, smooth=30))
    top = centre(1.0)
    parts.append(lump("Crown", (top.x + 0.8, top.y, top.z - 0.4), (2.3, 1.8, 1.3), 95, 2, 0.35, mat=M.leaf, uv=3))
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0.4, 0, 3.0), (1.8, 1.8, 6.0), 0)]), group="nature", notes="wind-bent coastal tree: trunk leaning 5 studs downwind (+X) over 13 high, five streaming branches with dark foliage lumps",
           collision_note="trunk box only")

def decal(name, matkey, size, note):
    reset()
    mat = getattr(M, matkey)
    bm = bmesh.new()
    vs = [bm.verts.new((x * size / 2, y * size / 2, 0.03)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs); bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, v)
    o = _obj_from_bm("Decal", bm, mat)
    finish(name, [o], None, group="nature", notes=note + f"; single quad {size} x {size}, alpha texture; subtle by design", collision_note="none (decor)", views=[("front", -35, 50), ("top", -60, 80)])

BUILDERS = {"Rock_L": rock_l, "Tree_Bent": tree_bent,
            "Decal_PurpleLeak": lambda: decal("Decal_PurpleLeak", "leak_purple", 12.0, "deep-violet light leaking from cracks (obelisks)"),
            "Decal_RedVeins": lambda: decal("Decal_RedVeins", "veins_red", 14.0, "thin dark red veins through the ground (altars)")}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
