#!/usr/bin/env python3
"""
Landmarks and boundary: Lighthouse (off-map, on the point), Lookout (coastguard lookout, exterior only), Sky_Cloud (cloud dome),
Sky_Ring (wooded hill ring N/E/W, far headland silhouette S, surf sheet on the sea).
Sky pieces are huge decor meshes (no collision); origin = map centre at Y 0. Usage: python build_landmarks.py [asset ...]
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from build_nature import lump
from build_stone import leaf

def lighthouse():
    reset(); name = "Lighthouse"
    parts = [lump("Islet", (0, 0, 2.5), (16.0, 14.0, 5.0), 4, 3, 0.25, flat_below=-1.5, uv=10),
             lump("IsletB", (-12, 6, 1.0), (6.0, 5.0, 3.0), 12, 2, 0.3, flat_below=-1.5, uv=10),
             lump("IsletC", (10, -8, 0.8), (5.0, 4.0, 2.5), 17, 2, 0.3, flat_below=-1.5, uv=10)]
    # tapered tower in five courses, painted bands weathered to grey/brown, small windows, arched door
    H = [(0.0, 8.0, 6.8, 6.2, M.stone_wet), (8.0, 16.0, 6.2, 5.7, M.plaster), (16.0, 26.0, 5.7, 5.2, M.stone), (26.0, 36.0, 5.2, 4.7, M.plaster), (36.0, 46.0, 4.7, 4.3, M.stone)]
    for k, (z0, z1, r0, r1, mat) in enumerate(H):
        parts.append(cyl(f"Tower{k}", r0, z1 - z0, (0, 0, z0 + 3.0), mat, segs=24, r2=r1, uv_scale=6))
        parts.append(cyl(f"Band{k}", r1 + 0.18, 0.5, (0, 0, z1 + 2.75), M.ashlar_dark, segs=24, uv_scale=3))
    for k, z in enumerate((13.0, 21.0, 31.0, 41.0)):
        a = k * 105
        r = 6.0 - (z - 8) * 0.03
        parts.append(box(f"Window_Slit{k}", (0.9, 0.5, 2.2), (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z + 3.0), M.glass, bevel=0.0, rot=a - 90))
    parts.append(box("Door_Frame", (3.0, 0.8, 5.5), (0, -6.9, 3.0), M.wood_dark, bevel=0.1, uv_scale=2))
    parts.append(box("Door_Leaf", (1.6, 0.25, 4.8), (0.0, -7.25, 3.2), M.wood, bevel=0.03, uv_scale=2, rot=-60))
    parts.append(box("Door_Steps", (4.4, 2.0, 0.6), (0, -8.3, 2.7), M.stone_wet, bevel=0.08, uv_scale=3))
    # gallery: slab, balusters, rail; lantern room with dark glazing and a dim lit core; dome, rod and vane
    parts.append(cyl("Gallery", 6.4, 0.7, (0, 0, 49.0), M.ashlar_dark, segs=24, uv_scale=3))
    parts.append(torus("Gallery_Rail", 6.2, 0.1, (0, 0, 52.2), M.iron, segs=32, rings=4, axis='z'))
    for i in range(24):
        a = i * 15
        parts.append(cyl(f"Baluster{i}", 0.08, 3.0, (6.2 * math.cos(math.radians(a)), 6.2 * math.sin(math.radians(a)), 49.7), M.iron, segs=4))
    parts.append(cyl("Lantern_Base", 4.0, 1.0, (0, 0, 49.7), M.stone, segs=20, r2=3.6))
    parts.append(cyl("Lantern_Glass", 3.3, 5.0, (0, 0, 50.7), M.glass, segs=20))
    parts.append(cyl("Lantern_Glow", 1.1, 3.4, (0, 0, 51.5), M.lamp_lit, segs=12))
    for i in range(10):
        a = i * 36
        parts.append(box(f"Mullion{i}", (0.18, 0.18, 5.2), (3.35 * math.cos(math.radians(a)), 3.35 * math.sin(math.radians(a)), 50.7), M.iron, bevel=0.0))
    parts.append(cyl("Lantern_Ring", 3.6, 0.5, (0, 0, 55.7), M.iron, segs=20))
    parts.append(cyl("Dome", 3.7, 2.6, (0, 0, 56.2), M.iron, segs=20, r2=0.35))
    parts.append(cyl("Rod", 0.08, 3.2, (0, 0, 58.7), M.iron, segs=6))
    parts.append(box("Vane", (1.2, 0.05, 0.6), (0, 0, 61.0), M.iron, bevel=0.0))
    parts.append(rust_streak("LHStreak", 0.0, 49.0, -6.5, 1.0, 6.0))
    finish(name, parts, col_boxes(name, [((0, 0, 3.0), (30, 26, 6.0), 0)]), group="landmarks",
           notes="62-high lighthouse on a rock islet: five tapering courses, slit windows, arched keeper's door, gallery with 24 balusters, lantern room with a dim core, iron dome (outside the playable square; the builder adds the sweeping beam)",
           collision_note="islet box only (outside the playable area)", cam_fov=34)

def lookout():
    reset(); name = "Lookout"
    parts = [box("Plinth", (11.0, 11.0, 2.4), (0, 0, -0.4), M.stone_wet, bevel=0.08, uv_scale=4)]
    parts.append(box("Lower", (10.0, 10.0, 13.5), (0, 0, 2.0), M.stone, bevel=0.07, uv_scale=6))
    parts.append(box("StringCourse", (10.8, 10.8, 0.6), (0, 0, 15.5), M.ashlar, bevel=0.06, uv_scale=3))
    for k, z in enumerate((6.0, 11.0)):
        for s in (-1, 1):
            parts.append(box(f"Slit{k}{s}", (0.9, 0.3, 2.4), (0, s * 5.05, z), M.glass, bevel=0.0)); parts.append(box(f"SlitFr{k}{s}", (1.4, 0.3, 3.0), (0, s * 4.98, z - 0.3), M.ashlar, bevel=0.04, uv_scale=2))
    # boarded door on the -Y face
    parts.append(frame("Door_Frame", -1.7, 1.7, 2.0, 8.4, -5.0, 0.8, 0.35, M.wood_dark))
    parts.append(box("Door_Boards", (3.0, 0.2, 6.2), (0, -5.1, 2.0), M.wood, bevel=0.03, uv_scale=2))
    for i, z in enumerate((3.2, 5.0, 6.8)): parts.append(box(f"Door_Board{i}", (4.2, 0.16, 0.7), (0, -5.3, z), M.wood_dark, bevel=0.02, tilt=(0, 8 - 8 * i), pivot='center', uv_scale=2))
    parts.append(box("Door_Step", (4.2, 1.6, 0.6), (0, -5.9, 1.6), M.stone_wet, bevel=0.06, uv_scale=3))
    # glazed watch room: sill wall, big dark windows all round, mullions, projecting roof
    parts.append(box("WatchSill", (9.6, 9.6, 1.6), (0, 0, 16.1), M.ashlar, bevel=0.06, uv_scale=3))
    parts.append(box("WatchGlass", (9.0, 9.0, 4.4), (0, 0, 17.7), M.glass, bevel=0.0))
    for i in range(5):
        x = -4.0 + i * 2.0
        for sy in (-1, 1): parts.append(box(f"MullionY{i}{sy}", (0.25, 0.25, 4.6), (x, sy * 4.55, 17.7), M.wood_dark, bevel=0.02, uv_scale=1))
        for sx in (-1, 1): parts.append(box(f"MullionX{i}{sx}", (0.25, 0.25, 4.6), (sx * 4.55, x, 17.7), M.wood_dark, bevel=0.02, uv_scale=1))
    parts.append(box("WatchRail", (10.0, 10.0, 0.4), (0, 0, 22.0), M.wood_dark, bevel=0.05, uv_scale=3))
    parts.append(prism("RoofHip", [(-6.4, 0), (6.4, 0), (1.2, 4.4), (-1.2, 4.4)], -6.4, 6.4, M.slate, bevel=0.0, uv_scale=6)); parts[-1].location = (0, 0, 22.4)
    parts.append(cyl("Flagpole", 0.14, 8.0, (0, 0, 26.6), M.iron, segs=6))
    parts.append(box("Flag", (2.6, 0.05, 1.5), (1.4, 0, 32.2), M.canvas, bevel=0.0, tilt=(0, -8), uv_scale=1.5))
    parts = [p for p in parts if p]
    finish(name, parts, col_boxes(name, [((0, 0, 8.0), (10.8, 10.8, 18.0), 0)]), group="landmarks",
           notes="coastguard lookout, exterior only: 17-high stone tower with slit windows, boarded door, glazed watch room under a hipped slate roof, flagpole with a tattered flag",
           collision_note="one box (not enterable: the door is boarded)")

def globe_rings(R, lat0, lat1, n_lat, n_lon, a0=0, a1=360):
    rings = []
    for i in range(n_lat + 1):
        lat = math.radians(lat0 + (lat1 - lat0) * i / n_lat)
        rings.append([(R * math.cos(lat) * math.cos(math.radians(a0 + (a1 - a0) * j / n_lon)), R * math.cos(lat) * math.sin(math.radians(a0 + (a1 - a0) * j / n_lon)), R * math.sin(lat)) for j in range(n_lon + 1)])
    return rings

def sky_cloud():
    reset(); name = "Sky_Cloud"
    rings = globe_rings(380.0, 0.0, 90.0, 10, 36)
    rings = [list(reversed(r)) for r in rings]
    o = loft(name + "_dome", [list(r[:-1]) for r in rings], M.sky_cloud, cap_start=False, cap_end=True, closed_rings=True, smooth=True, uv_scale=60.0)
    o.data.materials[0].use_backface_culling = False
    finish(name, [o], None, group="sky", ground=False, notes="inward-facing cloud dome, radius 380, near-black cloud texture with a faint emissive lift", collision_note="none (decor)", cam_fov=60, views=[("front", -35, 20)])

def ring_strip(name, R, z0, z1, a0, a1, mat, n=48, uv_len=2048.0):
    bm = bmesh.new()
    prev = None
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        lo = bm.verts.new((R * math.cos(a), R * math.sin(a), z0)); hi = bm.verts.new((R * math.cos(a), R * math.sin(a), z1))
        if prev:
            bm.faces.new((prev[0], lo, hi, prev[1]))
        prev = (lo, hi)
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            ang = math.degrees(math.atan2(l.vert.co.y, l.vert.co.x)) % 360
            l[uv].uv = (((ang - a0) % 360) / (a1 - a0), 0.0 if l.vert.co.z <= z0 + 1e-3 else 1.0)
    o = _obj_from_bm(name, bm, mat)
    return o

def sky_ring():
    reset(); name = "Sky_Ring"
    # math angle 0 = +X, 90 = +Y (north), 270 = -Y (south). Hill ring from -40 to 220 (everything but the southern sector)
    parts = [ring_strip("HillRing", 300.0, -30.0, 140.0, -40.0, 220.0, M.hill_ring, 72),
             ring_strip("HeadlandRing", 330.0, -10.0, 70.0, 224.0, 316.0, M.headland_ring, 36)]
    for p in parts: p.data.materials[0].use_backface_culling = False
    # surf sheet: a flat fan on the sea south of the sea wall (sea level is -3), foam streaks fading with distance
    bm = bmesh.new()
    n = 24
    for r0, r1, al in ((150.0, 210.0, 1.0), (210.0, 270.0, 0.9), (270.0, 330.0, 0.8)):
        prev = None
        for i in range(n + 1):
            a = math.radians(228 + 84 * i / n)
            v0 = bm.verts.new((r0 * math.cos(a), r0 * math.sin(a), -2.7)); v1 = bm.verts.new((r1 * math.cos(a), r1 * math.sin(a), -2.7))
            if prev: bm.faces.new((prev[0], prev[1], v1, v0))
            prev = (v0, v1)
    bm.normal_update(); uv_box(bm, 90.0)
    surf = _obj_from_bm("SurfSheet", bm, M.surf)
    surf.data.materials[0].use_backface_culling = False
    parts.append(surf)
    finish(name, parts, None, group="sky", ground=False, notes="boundary ring: wooded hill silhouette (N/E/W, r 300), far headland silhouette (S, r 330) and a surf-streak sheet on the sea; decor only",
           collision_note="none (decor)", cam_fov=70, views=[("front", -35, 15)])

BUILDERS = {"Lighthouse": lighthouse, "Lookout": lookout, "Sky_Cloud": sky_cloud, "Sky_Ring": sky_ring}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
