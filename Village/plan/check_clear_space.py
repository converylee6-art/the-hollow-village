#!/usr/bin/env python3
"""
Phase 3 check: no placed model's collision proxy (the _COL pieces in renders/col_bounds.json) enters a marker's clear space:
altar circle r 6 x 16 high, obelisk circle r 4.5 x 10 high, pallet gap (the open lane between its two walls), exit-gate pad 22 x 22 x 20, hatch pad 6 x 6 x 6.
Uses the real placement list (layout_placements.py) with yaw, scale, seating mode and the terrain sampler.   Run: python3 check_clear_space.py
"""
import json, math, sys
from pathlib import Path
import make_plan as P
import layout_placements as LP
import hollow_terrain as HT

ROOT = Path(__file__).resolve().parent.parent
COL = json.loads((ROOT / "renders" / "col_bounds.json").read_text())
pl = LP.build_all()[0]
sample = lambda x, z: HT.sample(P.TERRAIN, x, z, P.HALF)[0]

def to_world(lx, ly, yaw):
    """local Blender (x, y) -> plan offset (dx, dz): the model is turned yaw degrees about Blender Z (counter-clockwise), plan z = -Blender y"""
    r = math.radians(yaw); c, s = math.cos(r), math.sin(r)
    return lx * c - ly * s, -(lx * s + ly * c)

def pieces():
    for p in pl:
        boxes = COL.get(p["asset"])
        if not boxes: continue
        base = p["y"] if p["mode"] == "abs" else sample(p["x"], p["z"]) + (p["y"] or 0.0) - (0.05 if p["mode"] == "ground" else 0.0)
        k = p["scale"]
        for (x0, y0, x1, y1, z0, z1) in boxes:
            corners = []
            for lx, ly in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                dx, dz = to_world(lx * k, ly * k, p["yaw"]); corners.append((p["x"] + dx, p["z"] + dz))
            yield p["asset"], p["tag"], corners, base + z0 * k, base + z1 * k

def circle_rect(cx, cz, r, corners):
    n = len(corners)
    sg = [((corners[(i + 1) % n][0] - corners[i][0]) * (cz - corners[i][1]) - (corners[(i + 1) % n][1] - corners[i][1]) * (cx - corners[i][0])) for i in range(n)]
    if all(v >= 0 for v in sg) or all(v <= 0 for v in sg): return True
    def sd(p, a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz + 1e-9)))
        return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dz))
    return min(sd((cx, cz), corners[i], corners[(i + 1) % n]) for i in range(n)) < r

def quad_quad(A, B):
    for Q in (A, B):
        for i in range(4):
            a, b = Q[i], Q[(i + 1) % 4]
            nx, nz = -(b[1] - a[1]), b[0] - a[0]
            pa = [nx * p[0] + nz * p[1] for p in A]; pb = [nx * p[0] + nz * p[1] for p in B]
            if max(pa) < min(pb) - 1e-6 or max(pb) < min(pa) - 1e-6: return False
    return True

def square(cx, cz, w, d):
    return [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2), (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)]

bad = []; checked = 0
PS = list(pieces())
for mk in P.m.markers:
    t = mk["type"]; x, z = mk["x"], mk["z"]; floor = sample(x, z)
    if t == "Altar": kind, H = ("circle", 6.0), 16.0
    elif t == "Obelisk": kind, H = ("circle", 4.5), 10.0
    elif t == "ExitGate": kind, H = ("quad", square(x, z, 22, 22)), 20.0
    elif t == "HatchSpawn": kind, H = ("quad", square(x, z, 6, 6)), 6.0
    elif t == "Pallet":
        gw = mk["extra"]["GapWidth"]; H = 4.0
        fx, _, fz = P.fwd(mk["facing"]); lat = (-fz, fx)       # the lane runs across the fall direction
        half = (gw - 1.2) / 2
        a = (x + lat[0] * half, z + lat[1] * half); b = (x - lat[0] * half, z - lat[1] * half); c = (fx * 1.5, fz * 1.5)
        kind = ("quad", [(a[0] + c[0], a[1] + c[1]), (a[0] - c[0], a[1] - c[1]), (b[0] - c[0], b[1] - c[1]), (b[0] + c[0], b[1] + c[1])])
    else: continue
    checked += 1
    for asset, tag, corners, ylo, yhi in PS:
        if yhi < floor + 0.45 or ylo > floor + H: continue            # flush floors and things above the clear height are fine
        hit = circle_rect(x, z, kind[1], corners) if kind[0] == "circle" else quad_quad(kind[1], corners)
        if hit: bad.append(f"{t} {mk['note'].split()[0]} ({x:.0f}, {z:.0f}) enters {asset} [{tag}] (y {ylo:.1f}..{yhi:.1f})")
print(f"{checked} markers with a clear space checked against {len(PS)} collision pieces: {len(bad)} conflict(s)")
for b in bad[:60]: print("  ", b)
sys.exit(1 if bad else 0)
