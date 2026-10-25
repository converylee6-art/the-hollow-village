#!/usr/bin/env python3
"""
Harbour set: quay wall module, pier with ladder, steps, slipway/ramp, bollard.

  Quay_Wall10      10 long ashlar wall, 8.5 high (+ 6 skirt below the bed), harbour face = -Y, coping, mooring ring, fenders
  Quay_Pier        3.6 x 3.6 pier post with coping and an iron ladder down its -Y face (wall ends, gaps and corners)
  Harbour_Steps    shallow stone flight 40 long x 12 wide rising 8 (11.3 deg), handrails both sides; high end = +X
  Harbour_Slipway  stone slipway 40 long x 16 wide rising 8, timber skids, kerbs; high end = +X (also the lifeboat ramp)
  Bollard          cast-iron bollard
Collision for steps/slipway is a thin sloped slab matching the terrain ramp. Usage: python build_harbour.py [asset ...]
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link

def sloped_col(name, L, W, rise, thick=0.8):
    """thin sloped slab: surface from z=0 at x=-L/2 to z=rise at x=+L/2, `thick` deep (the walking surface)"""
    bm = bmesh.new()
    x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2
    v = [bm.verts.new(p) for p in ((x0, y0, 0), (x1, y0, rise), (x1, y1, rise), (x0, y1, 0),
                                   (x0, y0, -thick), (x1, y0, rise - thick), (x1, y1, rise - thick), (x0, y1, -thick))]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj_from_bm(f"{name}_COL", bm, None)
    o.display_type = 'WIRE'; o.hide_render = True
    return o

def quay_wall():
    reset(); name = "Quay_Wall10"
    parts = []
    # wet lower wall (stone_wet) from the skirt up to the weed line, ashlar above; harbour face is -Y
    parts.append(box("Wall_Low", (10.0, 2.0, 9.2), (0, 0, -6.0), M.stone_wet, bevel=0.04, uv_scale=6))
    parts.append(box("Wall_Foot", (10.0, 2.7, 1.4), (0, -0.35, -0.2), M.stone_wet, bevel=0.08, uv_scale=5))
    parts.append(box("Wall_Mid", (10.0, 1.9, 3.8), (0, 0, 3.2), M.ashlar, bevel=0.04, uv_scale=6))
    parts.append(box("SaltLine", (10.0, 2.04, 0.35), (0, 0, 3.15), M.ashlar_dark, bevel=0.02, uv_scale=3))
    parts.append(box("Wall_Top", (10.0, 1.8, 1.0), (0, 0, 7.0), M.ashlar, bevel=0.04, uv_scale=6))
    for i in range(4):                                     # coping stones, 2.5 long, joints visible
        parts.append(box(f"Coping{i}", (2.46, 2.8, 0.55), (-3.75 + i * 2.5, 0, 8.0), M.ashlar, bevel=0.05, uv_scale=3))
    # mooring ring on a plate at mid-height, iron fenders (timber posts with bolts), rust streaks
    parts.append(box("Ring_Plate", (1.2, 0.2, 1.2), (0, -1.05, 5.4), M.iron, bevel=0.04, uv_scale=1))
    parts.append(torus("Ring", 0.6, 0.14, (0, -1.4, 5.4), M.iron, segs=16, rings=6, axis='x'))
    parts.append(rust_streak("RingStreak", 0.0, 4.9, -1.07, 0.9, 4.5))
    for s in (-1, 1):
        parts.append(box(f"Fender{s}", (0.55, 0.5, 8.0), (s * 3.6, -1.2, 0.2), M.wood_dark, bevel=0.05, uv_scale=3))
        for k, z in enumerate((1.5, 4.0, 6.5)):
            parts.append(cyl(f"Bolt{s}{k}", 0.1, 0.2, (s * 3.6, -1.52, z), M.iron, segs=6, rot=(90, 0, 0)))
        parts.append(rust_streak(f"FenderStreak{s}", s * 3.6, 6.4, -1.46, 0.5, 5.0))
    finish(name, parts, col_boxes(name, [((0, 0, 1.25), (10, 2.0, 15.0), 0)]), group="harbour", notes="ashlar harbour wall module 8.5 above the bed (+6 skirt), battered foot, coping, ring and fenders; also the sea wall facing the channel",
           collision_note="one box (collision from z -6.25 to 8.75)")

def pier():
    reset(); name = "Quay_Pier"
    parts = [box("Pier_Low", (3.6, 3.6, 9.2), (0, 0, -6.0), M.stone_wet, bevel=0.06, uv_scale=5)]
    parts.append(box("Pier_Body", (3.4, 3.4, 5.0), (0, 0, 3.2), M.ashlar, bevel=0.05, uv_scale=5))
    parts.append(box("Pier_Cap", (4.2, 4.2, 0.6), (0, 0, 8.2), M.ashlar, bevel=0.06, uv_scale=3))
    parts.append(box("Pier_CapTop", (3.6, 3.6, 0.3), (0, 0, 8.8), M.ashlar_dark, bevel=0.05, uv_scale=3))
    # ladder in a recess on the -Y face: two stringers, 14 rungs, standoff brackets, rust below each bracket
    parts.append(box("Ladder_Recess", (1.6, 0.3, 8.6), (0, -1.75, 0.2), M.stone_wet, bevel=0.0, uv_scale=3))
    for s in (-1, 1):
        parts.append(box(f"Ladder_Rail{s}", (0.14, 0.14, 9.6), (s * 0.6, -2.0, -0.5), M.iron, bevel=0.01, uv_scale=1))
    for k in range(15):
        parts.append(cyl(f"Ladder_Rung{k}", 0.07, 1.2, (0, -2.0, -0.2 + k * 0.62), M.iron, segs=6, rot=(0, 90, 0)))
    for k, z in enumerate((0.8, 4.2, 7.6)):
        parts.append(box(f"Ladder_Bracket{k}", (1.5, 0.35, 0.14), (0, -1.85, z), M.iron, bevel=0.01, uv_scale=1))
        parts.append(rust_streak(f"Ladder_Streak{k}", 0.0, z, -1.9, 1.0, 1.6))
    parts.append(box("Ladder_Top", (1.6, 0.14, 0.14), (0, -2.1, 9.0), M.iron, bevel=0.01, uv_scale=1))
    finish(name, parts, col_boxes(name, [((0, 0, 1.4), (3.8, 3.8, 14.6), 0)]), group="harbour", notes="pier post with coping and a recessed iron ladder (rungs from the bed to the coping); caps wall ends, gaps and corners",
           collision_note="one box")

def flight(name, W, steps, rise_t, tread, handrail=True, slip=False):
    reset()
    L = steps * tread; rise = steps * rise_t
    parts = []
    # solid stepped body with each tread a stone block: lowest tread begins at the low end (-L/2)
    for k in range(steps):
        zt = rise_t * (k + 1) + 0.1
        x0 = -L / 2 + k * tread
        parts.append(box(f"Tread{k}", (tread + 0.04, W - 1.8, zt), (x0 + tread / 2, 0, 0.0), M.ashlar, bevel=0.05, uv_scale=3))
        parts.append(box(f"Nose{k}", (0.35, W - 1.7, 0.18), (x0 + tread - 0.2, 0, zt - 0.17), M.ashlar_dark, bevel=0.03, uv_scale=2))
    for s in (-1, 1):                                       # side walls (cheek walls) following the slope
        cheek = box(f"Cheek{s}", (L + 0.3, 0.9, 1.3), (0, s * (W / 2 - 0.45), 0.0), M.ashlar, bevel=0.05, uv_scale=3)
        # shear the cheek to follow the slope: z += rise * (x + L/2) / L
        for v in cheek.data.vertices: v.co.z += rise * (v.co.x + L / 2) / L + 0.0
        # make it a solid wedge down to the ground
        parts.append(cheek)
        parts.append(box(f"CheekBase{s}", (L, 1.0, 0.6), (0, s * (W / 2 - 0.5), 0.0), M.stone_wet, bevel=0.04, uv_scale=3))
    if handrail:
        for s in (-1, 1):
            xs_ = [-L / 2 + 2 + i * (L - 4) / 8 for i in range(9)]
            for i, x in enumerate(xs_):
                zb = rise * (x + L / 2) / L + 0.1
                parts.append(cyl(f"Post{s}{i}", 0.12, 3.2, (x, s * (W / 2 - 0.6), zb), M.iron, segs=6))
            p0 = (xs_[0], s * (W / 2 - 0.6), rise * (xs_[0] + L / 2) / L + 3.1); p1 = (xs_[-1], s * (W / 2 - 0.6), rise * (xs_[-1] + L / 2) / L + 3.1)
            parts.append(segment(f"Rail{s}", p0, p1, 0.1, M.iron, segs=6))
            parts.append(segment(f"RailMid{s}", (p0[0], p0[1], p0[2] - 1.3), (p1[0], p1[1], p1[2] - 1.3), 0.07, M.iron, segs=6))
    return parts, L, rise

def steps():
    L, W, n = 40.0, 12.0, 16
    parts, L, rise = flight("Harbour_Steps", W, n, 0.5, 2.5)
    finish("Harbour_Steps", parts, sloped_col("Harbour_Steps", L, W, rise), group="harbour", notes="16 shallow stone steps (rise 0.5, tread 2.5 = 11.3 degrees), cheek walls, double iron handrails, weed at the foot; high end +X",
           collision_note="thin sloped slab on the 11.3-degree plane (walk surface), rails are decor")

def slipway():
    reset(); name = "Harbour_Slipway"
    L, W, rise = 40.0, 16.0, 8.0
    parts = []
    a = math.degrees(math.atan2(rise, L)); sl = math.hypot(L, rise)
    parts.append(box("Deck", (sl, W - 2.0, 0.5), (0, 0, rise / 2 + 0.05), M.ashlar_dark, bevel=0.04, tilt=(0, -a), pivot='center', uv_scale=4))
    # transverse grooves / stone sets every 2 studs, timber skids, kerbs, a rusted iron track
    for k in range(1, 19):
        x = -L / 2 + k * 2.1
        z = rise * (x + L / 2) / L + 0.35
        parts.append(box(f"Groove{k}", (0.12, W - 2.4, 0.05), (x, 0, z), M.stone_wet, bevel=0.0, tilt=(0, -a), pivot='center', uv_scale=2))
    for s in (-1, 1):
        parts.append(box(f"Skid{s}", (sl, 0.8, 0.45), (0, s * 2.6, rise / 2 + 0.55), M.wood_dark, bevel=0.04, tilt=(0, -a), pivot='center', uv_scale=3))
        parts.append(box(f"Kerb{s}", (sl, 1.0, 1.0), (0, s * (W / 2 - 0.5), rise / 2 + 0.3), M.ashlar, bevel=0.05, tilt=(0, -a), pivot='center', uv_scale=3))
    for k in range(10):
        x = -L / 2 + 2 + k * 4.0
        z = rise * (x + L / 2) / L
        parts.append(box(f"Sleeper{k}", (0.5, 6.4, 0.4), (x, 0, z + 0.5), M.wood_dark, bevel=0.04, tilt=(0, -a), pivot='center', uv_scale=2))
    for s in (-1, 1):
        parts.append(box(f"Rail{s}", (sl, 0.18, 0.18), (0, s * 2.1, rise / 2 + 0.95), M.iron, bevel=0.0, tilt=(0, -a), pivot='center', uv_scale=1))
    # wedge-shaped body under the deck
    prof = [(-L / 2, -0.4), (L / 2, -0.4), (L / 2, rise - 0.3), (-L / 2, 0.0)]
    body = prism("Body", prof, -W / 2 + 0.2, W / 2 - 0.2, M.stone_wet, bevel=0.0, uv_scale=5)
    parts.append(body)
    finish(name, parts, sloped_col(name, L, W, rise), group="harbour", notes="stone slipway 40 x 16 rising 8, timber skids with an iron track, kerbs and sleepers; high end +X. Also used for the lifeboat ramp (concrete underneath in the terrain)",
           collision_note="thin sloped slab on the walking plane")

BUILDERS = {"Quay_Wall10": quay_wall, "Quay_Pier": pier, "Harbour_Steps": steps, "Harbour_Slipway": slipway,}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
