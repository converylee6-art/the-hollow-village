#!/usr/bin/env python3
"""
Boats: three beached boats lying on their sides on the harbour bed (dory, skiff, crabber) and the lifeboat on its carriage.

  Boat_Dory     10 long clinker double-ender, thwarts, oars lying alongside, lying on its starboard side
  Boat_Skiff    14 long transom skiff with a small outboard, lying on its side
  Boat_Crabber  22 long crab boat: wheelhouse forward, hauler davit, deck rails, lying on its side
  Lifeboat      30 long lifeboat upright on a four-wheel launching carriage (doors-open station set dressing)
Frame: bow = +X, origin centred on the footprint, base on Z = 0. Lying boats face their open side towards -Y (south).
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from mathutils import Matrix

def make_ring(L, B, D, bow_rise=0.8, stern="point", p=2.0, rake=0.0):
    """returns ring(u) -> list of (x, y, z) for a station u in [-L/2, L/2]"""
    def half(u):
        t = (u + L / 2) / L                       # 0 stern .. 1 bow
        if stern == "point": ts = min(1.0, t * 5.0) ** 0.6 if t < 0.2 else 1.0
        else: ts = 0.78 + 0.22 * min(1.0, t * 6.0)       # transom stays wide
        tb = (1 - max(0.0, (t - 0.55) / 0.45) ** 1.8) ** 0.7
        return max(0.05, B / 2 * ts * tb)
    def keel(u):
        t = (u + L / 2) / L
        return 0.25 * D * (max(0.0, (t - 0.7) / 0.3) ** 2) + (0.15 * D * (max(0.0, 0.18 - t) / 0.18) ** 2 if stern == "point" else 0.0)
    def sheer(u):
        t = (u + L / 2) / L
        return D + bow_rise * max(0.0, (t - 0.6) / 0.4) ** 2 + 0.15 * D * (1 - t) ** 3
    def ring(u, n=14):
        b, zk, zs = half(u), keel(u), sheer(u)
        return [(u, b * (-1 + 2 * i / n), zk + (zs - zk) * abs(-1 + 2 * i / n) ** p) for i in range(n + 1)]
    ring.half, ring.keel, ring.sheer = half, keel, sheer
    return ring

def shell(name, ring, L, t, mat_out, mat_in, step=1.5):
    n_st = max(4, int(L / step))
    us = [-L / 2 + L * i / n_st for i in range(n_st + 1)]
    bm = bmesh.new()
    outer = []; inner = []
    for u in us:
        r = ring(u); b = ring.half(u)
        outer.append([bm.verts.new(p) for p in r])
        sc = max(0.02, (b - t) / b)
        inner.append([bm.verts.new((p[0], p[1] * sc, p[2] + t)) for p in r])
    m_out, m_in = [], []
    n = len(outer[0]) - 1
    for i in range(n_st):
        for j in range(n):
            m_out.append(bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j])))
            m_in.append(bm.faces.new((inner[i][j + 1], inner[i][j], inner[i + 1][j], inner[i + 1][j + 1])))
        for j in (0, n):                                               # gunwale strips
            m_in.append(bm.faces.new((outer[i][j], outer[i + 1][j], inner[i + 1][j], inner[i][j])))
    for i in (0, n_st):                                                # stem / transom
        for j in range(n):
            m_in.append(bm.faces.new((outer[i][j], inner[i][j], inner[i][j + 1], outer[i][j + 1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv_box(bm, 6.0)
    bm.faces.ensure_lookup_table(); bm.faces.index_update()
    inner_ids = set(f.index for f in m_in)
    obj = _obj_from_bm(name, bm, mat_out)
    obj.data.materials.append(mat_in)
    for poly in obj.data.polygons:
        if poly.index in inner_ids: poly.material_index = 1
    for poly in obj.data.polygons: poly.use_smooth = True
    return obj

def lie_on_side(parts, ring, L, angle, x_shift=0.0):
    """rotate upright boat about X by `angle` (open side towards -Y), centre the footprint in y, put the lowest point on z = 0"""
    R = Matrix.Rotation(math.radians(angle), 4, 'X')
    pts = []
    for o in parts:
        for v in o.data.vertices: pts.append(R @ v.co)
    ymin = min(p.y for p in pts); ymax = max(p.y for p in pts); zmin = min(p.z for p in pts)
    for o in parts:
        for v in o.data.vertices:
            w = R @ v.co
            v.co = Vector((w.x + x_shift, w.y - (ymin + ymax) / 2, w.z - zmin))
        o.data.update()
    return (ymax - ymin)

def dory():
    reset(); name = "Boat_Dory"
    L, B, D = 10.0, 3.7, 2.1
    ring = make_ring(L, B, D, bow_rise=0.6, stern="point", p=1.8)
    parts = [shell("Hull", ring, L, 0.16, M.boat_green, M.wood, 1.0)]
    for u in (-2.8, -0.3, 2.2):                                           # thwarts
        b = ring.half(u) * 0.9
        parts.append(box(f"Thwart{u}", (0.7, 2 * b, 0.14), (u, 0, 0.95), M.wood, bevel=0.03, uv_scale=2))
        for s in (-1, 1): parts.append(box(f"Knee{u}{s}", (0.3, 0.14, 0.7), (u, s * (b - 0.1), 0.45), M.wood_dark, bevel=0.02, uv_scale=2))
    parts.append(box("Keel", (L * 0.82, 0.25, 0.3), (0, 0, 0.0), M.wood_dark, bevel=0.04, uv_scale=3)); parts[-1].location.z -= 0.1
    parts.append(box("Stem", (0.3, 0.2, 2.9), (L / 2 - 0.2, 0, 0.15), M.wood_dark, bevel=0.03, tilt=(0, 18), uv_scale=2))
    parts.append(box("Sternpost", (0.3, 0.2, 2.4), (-L / 2 + 0.25, 0, 0.0), M.wood_dark, bevel=0.03, tilt=(0, -15), uv_scale=2))
    for s in (-1, 1):                                                      # gunwale rail + rowlock
        for i in range(8):
            ua, ub = -L / 2 + 1.0 + i * (L - 2.0) / 8, -L / 2 + 1.0 + (i + 1) * (L - 2.0) / 8
            parts.append(box(f"Rail{s}{i}", (ub - ua + 0.05, 0.2, 0.14), ((ua + ub) / 2, s * ring.half((ua + ub) / 2) * 0.99, ring.sheer((ua + ub) / 2) + 0.1), M.wood_dark, bevel=0.02, uv_scale=2))
        parts.append(cyl(f"Rowlock{s}", 0.07, 0.4, (-0.3, s * ring.half(-0.3) * 0.98, ring.sheer(-0.3)), M.iron, segs=6))
    parts.append(box("Tiller", (1.8, 0.12, 0.12), (-L / 2 + 1.0, 0, 1.6), M.wood_dark, bevel=0.02, uv_scale=2))
    parts.append(box("BailerBucket", (0.6, 0.6, 0.6), (3.6, 0.4, 0.3), M.iron, bevel=0.05, uv_scale=1))
    h = lie_on_side(parts, ring, L, 72.0)
    # oars lie on the mud alongside, resting on a rowlock-height rock-free spot: blades down on the ground
    oars = [segment("Oar0", (-3.8, -h / 2 - 0.8, 0.12), (3.2, -h / 2 - 0.9, 0.12), 0.07, M.wood, segs=5), box("OarBlade0", (1.7, 0.4, 0.06), (3.9, -h / 2 - 0.9, 0.0), M.wood, bevel=0.01, uv_scale=1)]
    parts += oars
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0, (lo.y + hi.y) / 2, (hi.z) / 2), (hi.x - lo.x, hi.y - lo.y, hi.z), 0)]), group="boats",
           notes="clinker dory lying on its side on the mud: thwarts, knees, keel, stem and sternpost, rowlocks, an oar on the ground; open side faces south (-Y)",
           collision_note="one box over the footprint")

def skiff():
    reset(); name = "Boat_Skiff"
    L, B, D = 14.0, 5.0, 2.6
    ring = make_ring(L, B, D, bow_rise=0.9, stern="transom", p=2.2)
    parts = [shell("Hull", ring, L, 0.2, M.boat_blue, M.wood, 1.2)]
    parts.append(box("Transom", (0.3, B * 0.78, D * 0.95), (-L / 2 + 0.1, 0, 0.35), M.boat_blue, bevel=0.03, uv_scale=3))
    for u in (-4.0, -0.5, 3.0):
        b = ring.half(u) * 0.92
        parts.append(box(f"Thwart{u}", (0.8, 2 * b, 0.16), (u, 0, 1.25), M.wood, bevel=0.03, uv_scale=2))
    parts.append(box("Floor", (L * 0.6, B * 0.5, 0.12), (-0.5, 0, 0.5), M.wood, bevel=0.02, uv_scale=3))
    parts.append(box("Keel", (L * 0.85, 0.3, 0.35), (-0.3, 0, -0.1), M.wood_dark, bevel=0.04, uv_scale=3))
    for s in (-1, 1):
        parts.append(box(f"Strake{s}", (L * 0.9, 0.1, 0.35), (-0.2, s * ring.half(-0.2) * 0.86, 1.1), M.boat_white, bevel=0.02, uv_scale=3))
    # outboard on the transom, tilted up out of the water, rusty
    parts.append(box("Outboard_Body", (1.0, 1.1, 1.8), (-L / 2 - 0.55, 0, 1.4), M.boat_black, bevel=0.1, uv_scale=2))
    parts.append(box("Outboard_Leg", (0.45, 0.45, 2.4), (-L / 2 - 0.55, 0, -0.6), M.boat_black, bevel=0.05, tilt=(0, -35), uv_scale=2))
    parts.append(cyl("Outboard_Prop", 0.5, 0.12, (-L / 2 - 1.4, 0, -0.8), M.iron, segs=3, rot=(0, 90, 0)))
    parts.append(box("Outboard_Clamp", (0.4, 1.4, 0.35), (-L / 2 + 0.1, 0, 2.35), M.iron, bevel=0.03, uv_scale=1))
    parts.append(box("Tank", (1.0, 0.7, 0.7), (-3.0, -1.0, 0.55), M.boat_red, bevel=0.08, uv_scale=2))
    parts.append(segment("PainterRope", (L / 2 - 0.2, 0, 1.6), (L / 2 + 2.6, 0.6, 0.15), 0.1, M.trim, segs=5, uv_strip_idx=T_ROPE))
    parts.append(box("Stem", (0.35, 0.25, 3.1), (L / 2 - 0.3, 0, 0.2), M.wood_dark, bevel=0.03, tilt=(0, 14), uv_scale=2))
    h = lie_on_side(parts, ring, L, 74.0)
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0, (lo.y + hi.y) / 2, hi.z / 2), (hi.x - lo.x, hi.y - lo.y, hi.z), 0)]), group="boats",
           notes="open skiff with transom and a tilted outboard, thwarts and floor, painter rope, lying on its side; open side faces south", collision_note="one box over the footprint")

def crabber():
    reset(); name = "Boat_Crabber"
    L, B, D = 22.0, 7.0, 4.0
    ring = make_ring(L, B, D, bow_rise=1.4, stern="transom", p=2.1)
    parts = [shell("Hull", ring, L, 0.25, M.boat_blue, M.wood, 1.5)]
    parts.append(box("Transom", (0.4, B * 0.8, D * 1.0), (-L / 2 + 0.15, 0, 0.5), M.boat_blue, bevel=0.04, uv_scale=3))
    parts.append(box("Keel", (L * 0.9, 0.4, 0.5), (-0.5, 0, -0.2), M.wood_dark, bevel=0.05, uv_scale=3))
    for s in (-1, 1):
        parts.append(box(f"Rubbing{s}", (L * 0.88, 0.16, 0.4), (-0.4, s * ring.half(-0.4) * 0.97, 2.7), M.wood_dark, bevel=0.03, uv_scale=3))
    # foredeck + wheelhouse
    parts.append(box("Foredeck", (7.0, 5.0, 0.25), (5.0, 0, 2.7), M.wood, bevel=0.03, uv_scale=3))
    parts.append(box("Wheelhouse", (3.8, 3.6, 3.4), (4.0, 0, 2.9), M.boat_white, bevel=0.1, uv_scale=3))
    parts.append(box("Wheelhouse_Roof", (4.6, 4.2, 0.3), (4.0, 0, 6.3), M.boat_red, bevel=0.08, uv_scale=3))
    for i, y in enumerate((-1.2, 1.2)):
        parts.append(box(f"Window_Front{i}", (0.1, 1.5, 1.3), (5.95, y, 4.4), M.glass, bevel=0.0))
    for s in (-1, 1):
        parts.append(box(f"Window_Side{s}", (2.2, 0.1, 1.3), (4.0, s * 1.85, 4.4), M.glass, bevel=0.0))
    parts.append(cyl("Mast_Stump", 0.22, 1.4, (3.3, 0, 6.6), M.wood_dark, segs=8))      # the mast snapped off when she went over
    parts.append(cyl("Exhaust", 0.35, 1.2, (2.6, 1.1, 6.6), M.boat_black, segs=10))
    # stern working deck: hauler davit with a block, bulwark rail, a coil of rope
    parts.append(segment("Davit", (-2.0, ring.half(-2.0) * 0.9, 2.6), (-2.0, ring.half(-2.0) * 0.6, 5.6), 0.22, M.iron, segs=8))
    parts.append(segment("Davit_Arm", (-2.0, ring.half(-2.0) * 0.6, 5.6), (-2.0, 0.0, 5.4), 0.18, M.iron, segs=8))
    parts.append(cyl("Hauler_Block", 0.5, 0.25, (-2.0, 0.0, 4.9), M.iron, segs=12, rot=(0, 90, 0)))
    parts.append(cyl("Hauler_Wheel", 0.9, 0.5, (-0.5, ring.half(-0.5) * 0.7, 3.4), M.iron, segs=12, rot=(0, 90, 0)))
    parts.append(cyl("Rope_Coil", 0.9, 0.6, (-5.5, -1.0, 0.9), M.trim, segs=14, uv_strip_idx=T_ROPE))
    for s in (-1, 1):                                                       # bulwark stanchions
        for i in range(7):
            u = -9.5 + i * 2.2
            parts.append(box(f"Stanch{s}{i}", (0.18, 0.18, 1.1), (u, s * ring.half(u) * 0.98, ring.sheer(u)), M.wood_dark, bevel=0.02, uv_scale=2))
    h = lie_on_side(parts, ring, L, 66.0)
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0, (lo.y + hi.y) / 2, hi.z / 2), (hi.x - lo.x, hi.y - lo.y, hi.z), 0)]), group="boats",
           notes="crab boat lying on its side: wheelhouse and mast forward, hauler davit and block, stanchions, rope coil; open side faces south", collision_note="one box over the footprint")

def lifeboat():
    reset(); name = "Lifeboat"
    L, B, D = 28.0, 9.0, 5.0
    ring = make_ring(L, B, D, bow_rise=1.2, stern="transom", p=2.0)
    z0 = 3.6                                                                # carriage keel height above the ground
    hull = shell("Hull", ring, L, 0.3, M.boat_blue, M.wood, 2.0)
    for v in hull.data.vertices: v.co.z += z0
    parts = [hull]
    for s in (-1, 1):
        parts.append(box(f"Strake{s}", (L * 0.92, 0.3, 0.6), (-0.2, s * ring.half(-0.2) * 0.97, z0 + 3.0), M.boat_orange, bevel=0.05, uv_scale=3))
    parts.append(box("Keel", (L * 0.9, 0.5, 0.6), (-0.4, 0, z0 - 0.3), M.wood_dark, bevel=0.05, uv_scale=3))
    parts.append(box("Deck", (L * 0.82, B * 0.82, 0.25), (-0.5, 0, z0 + 3.5), M.boat_orange, bevel=0.03, uv_scale=3))
    parts.append(box("Cabin", (7.0, 5.0, 3.6), (2.0, 0, z0 + 3.7), M.boat_orange, bevel=0.15, uv_scale=3))
    parts.append(box("Cabin_Roof", (7.4, 5.4, 0.3), (2.0, 0, z0 + 7.2), M.boat_blue, bevel=0.1, uv_scale=3))
    for i, y in enumerate((-1.6, 0, 1.6)): parts.append(box(f"Window_Front{i}", (0.1, 1.2, 1.2), (5.55, y, z0 + 5.4), M.glass, bevel=0.0))
    for s in (-1, 1): parts.append(box(f"Window_Side{s}", (4.5, 0.1, 1.2), (2.0, s * 2.55, z0 + 5.4), M.glass, bevel=0.0))
    parts.append(box("Radar_Arch", (0.5, 4.8, 0.4), (1.2, 0, z0 + 8.6), M.boat_orange, bevel=0.05, uv_scale=2))
    for s in (-1, 1): parts.append(box(f"Radar_Leg{s}", (0.4, 0.4, 1.4), (1.2, s * 2.2, z0 + 7.2), M.boat_orange, bevel=0.04, uv_scale=2))
    parts.append(cyl("Mast", 0.15, 4.0, (1.2, 0, z0 + 8.8), M.iron, segs=8))
    parts.append(box("Fender_Bow", (0.5, 2.6, 0.8), (L / 2 + 0.3, 0, z0 + 0.8), M.boat_black, bevel=0.1, uv_scale=2))
    for s in (-1, 1):
        parts.append(box(f"Rail{s}", (L * 0.7, 0.14, 0.14), (-0.5, s * (ring.half(-0.5) * 0.9), z0 + 4.6), M.iron, bevel=0.0))
        for i in range(8): parts.append(cyl(f"Stanch{s}{i}", 0.08, 1.0, (-9.0 + i * 2.4, s * ring.half(-9.0 + i * 2.4) * 0.9, z0 + 3.6), M.iron, segs=6))
    parts.append(box("Rudder", (0.4, 0.2, 2.4), (-L / 2 - 0.3, 0, z0 - 0.4), M.boat_black, bevel=0.03))
    # launching carriage: two steel girders on four wheel pairs, keel blocks and bow chock, rust
    for s in (-1, 1):
        parts.append(box(f"Girder{s}", (L * 0.8, 0.5, 1.0), (0, s * 2.6, 1.6), M.iron, bevel=0.04, uv_scale=2))
        for k, x in enumerate((-8.0, -2.7, 2.7, 8.0)):
            parts.append(cyl(f"Wheel{s}{k}", 1.3, 0.7, (x, s * 3.3 - s * 0.05, 1.3), M.iron, segs=16, rot=(90, 0, 0)))
            parts.append(cyl(f"WheelB{s}{k}", 1.3, 0.7, (x, s * 3.3 - 0.35, 1.3), M.iron, segs=16, rot=(-90, 0, 0)))
    for k, x in enumerate((-9.0, -3.0, 3.0, 9.0)):
        parts.append(box(f"Cross{k}", (0.6, 5.6, 0.6), (x, 0, 1.5), M.iron, bevel=0.04, uv_scale=2))
        parts.append(box(f"KeelBlock{k}", (1.4, 0.9, 1.4), (x, 0, 2.2), M.wood_dark, bevel=0.05, uv_scale=2))
    parts.append(segment("Winch_Cable", (L / 2 - 1.5, 0, 2.0), (L / 2 + 5.0, 0, 0.3), 0.12, M.iron, segs=6))
    parts = [p for p in parts if p]
    parts = [p for p in parts if p.data.vertices]
    lo, hi = bbox(parts)
    finish(name, parts, col_boxes(name, [((0, 0, (hi.z) / 2), (hi.x - lo.x - 4, hi.y - lo.y, hi.z * 0.85), 0)]), group="boats",
           notes="28-long lifeboat upright on a four-wheel launching carriage: orange cabin and strakes, radar arch, stanchions, rusted steel girders",
           collision_note="one box over the hull and carriage")

BUILDERS = {"Boat_Dory": dory, "Boat_Skiff": skiff, "Boat_Crabber": crabber, "Lifeboat": lifeboat}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
