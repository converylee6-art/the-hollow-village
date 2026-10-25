#!/usr/bin/env python3
"""
Fish market hall, pub and tarred-timber shed kit.

  Hall_Roof40 / Hall_RoofEnd40   slate roof section 10 long x 40 span (rise 12) with visible king-post trusses;
                                 RoofEnd40 carries the stone gable wall at its +X end (yaw 180 for the other end)
  Hall_ClockGable                wall-head gable with the clock, sits on the south (quay) eave
  Hall_Stall                     8 x 8 back-to-back empty market stalls under one boarded canopy
  Wood_Partition10               10-long timber partition (14 high) with end posts; doorways are gaps
  Pub_Bar, Pub_SettleTable, Pub_Barrel, Pub_Sign
  Shed_Wall10_Plain / _Door, Shed_Roof20, Shed_Gable20     tarred timber sheds / net lofts (16 to the eave)
Usage: python build_hall.py [asset ...]
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from build_stone import leaf

def truss(name, x, span, rise, mat, ov=0.0):
    """king-post truss at x: tie beam, king post, two principal rafters, two struts, iron strap"""
    half = span / 2 - 1.0
    parts = [box(f"{name}_tie", (0.7, span - 2.0, 0.9), (x, 0, -1.0), mat, bevel=0.04, uv_scale=3)]
    a = math.degrees(math.atan2(rise, span / 2))
    for s in (-1, 1):
        L = math.hypot(span / 2, rise)
        parts.append(box(f"{name}_rafter{s}", (0.6, L, 0.8), (x, s * span / 4, rise / 2 - 0.5), mat, bevel=0.04, tilt=(-s * a, 0), pivot='center', uv_scale=3))
        # strut from the king post foot to the middle of the rafter
        sx, sz = s * span / 4 * 0.9, rise * 0.45
        dl = math.hypot(sx, sz - 0.0)
        parts.append(segment(f"{name}_strut{s}", (x, 0, -0.5), (x, sx, sz - 0.3), 0.22, mat, segs=6))
    parts.append(box(f"{name}_king", (0.55, 0.55, rise - 0.5), (x, 0, -0.6), mat, bevel=0.03, uv_scale=3))
    parts.append(box(f"{name}_strap", (0.8, 1.4, 0.2), (x, 0, -1.1), M.iron, bevel=0.02, uv_scale=2))
    return parts

def hall_roof(end=False):
    name = "Hall_RoofEnd40" if end else "Hall_Roof40"
    reset()
    span, rise, ov, th = 40.0, 12.0, 1.6, 0.6
    half = span / 2
    a = math.degrees(math.atan2(rise, half)); ca = math.cos(math.radians(a))
    parts = []
    run = (half + ov) / ca
    for s in (-1, 1):
        yc = s * (half + ov) / 2
        zc = rise * (1 - abs(yc) / half) + th / 2 / ca
        parts.append(box(f"Sheet{s}", (10.0, run, th), (0, yc, zc), M.slate, bevel=0.03, tilt=(-s * a, 0), pivot='center', uv_scale=8))
        ye = s * (half + ov)
        parts.append(box(f"Fascia{s}", (10.0, 0.25, 1.0), (0, ye - s * 0.05, -rise * ov / half - 0.8), M.wood_dark, bevel=0.02, uv_scale=2))
        parts.append(cyl(f"Gutter{s}", 0.36, 10.0, (-5, ye + s * 0.25, -rise * ov / half - 0.6), M.iron, segs=8, rot=(0, 90, 0)))
        parts.append(box(f"Plate{s}", (10, 1.1, 0.7), (0, s * (half - 0.7), -0.7), M.wood_dark, bevel=0.03, uv_scale=3))
        for k in range(1, 4):                                  # purlins along the slope under the sheet
            yp = s * half * k / 4
            parts.append(box(f"Purlin{s}{k}", (10, 0.5, 0.55), (0, yp, rise * (1 - k / 4) - 0.3), M.wood_dark, bevel=0.03, uv_scale=3))
    parts.append(box("RidgeCap", (10.04, 1.1, 0.55), (0, 0, rise + th / ca * 0.82), M.slate, bevel=0.06, uv_scale=3))
    parts.append(box("RidgePole", (10, 0.5, 0.5), (0, 0, rise - 0.6), M.wood_dark, bevel=0.03, uv_scale=3))
    for x in (-2.5, 2.5):
        parts += truss(f"Truss{x}", x, span, rise, M.wood_dark)
    if end:
        gw = prism("GableWall", [(-half, 0), (half, 0), (0, rise)], 3.4, 5.0, M.stone, bevel=0.0, uv_scale=6)
        # prism extrudes along Y: rotate so the profile lies in Y/Z and the thickness runs along X
        gw.rotation_euler = (0, 0, math.radians(-90)); apply_transforms([gw]); gw.location = (0, 0, 0)
        parts.append(gw)
        parts.append(box("GableVent", (0.2, 3.2, 3.6), (5.05, 0, 3.0), M.glass, bevel=0.0))
    cb = [((0, 0, -0.2), (10, span, 0.4), 0)]
    finish(name, parts, col_boxes(name, cb), group="hall", notes=("gable-end " if end else "") + "slate roof section 10 x 40, rise 12, two king-post trusses, purlins, gutters",
           collision_note="thin decor box (roof is above 22 studs)")

def clock_gable():
    reset(); name = "Hall_ClockGable"
    parts = []
    # stone pediment gable in the wall plane (10 wide, rising 11 above the eave), set on the cornice
    gw = prism("Pediment", [(-5.2, -0.4), (5.2, -0.4), (5.2, 6.0), (0, 11.0), (-5.2, 6.0)], -0.8, 0.8, M.stone, bevel=0.0, uv_scale=5)
    parts.append(gw)
    for s in (-1, 1):
        a = math.degrees(math.atan2(5.0, 5.2)); L = math.hypot(5.2, 5.0)
        parts.append(box(f"Coping{s}", (L + 0.4, 1.2, 0.5), (s * 2.6, 0, 8.5 + 0.15), M.ashlar, bevel=0.04, tilt=(0, s * a), pivot='center', uv_scale=3))
    parts.append(box("PedBase", (10.8, 2.2, 0.7), (0, -0.2, -0.4), M.ashlar, bevel=0.05, uv_scale=3))
    # the clock: dial on a stone roundel, rim, two black hands, no numerals worth reading
    parts.append(cyl("ClockRoundel", 3.1, 0.6, (0, -0.85, 6.0), M.ashlar, segs=24, rot=(90, 0, 0)))
    dial = cyl("ClockDial", 2.6, 0.12, (0, -1.0, 6.0), M.clock_face, segs=32, rot=(90, 0, 0)); parts.append(dial)
    parts.append(cyl("ClockRim", 2.8, 0.2, (0, -0.95, 6.0), M.brass, segs=32, rot=(90, 0, 0)))
    parts.append(box("Hand_Hour", (0.28, 0.08, 1.6), (0.0, -1.1, 6.0), M.iron, bevel=0.0, rot=0.0, tilt=(0, 25)))
    parts.append(box("Hand_Minute", (0.2, 0.08, 2.3), (0.0, -1.12, 6.0), M.iron, bevel=0.0, tilt=(0, -80)))
    # bell-cote on the apex
    parts.append(box("BellCote", (1.6, 1.0, 2.2), (0, 0, 11.0), M.ashlar, bevel=0.05, uv_scale=3))
    parts.append(prism("BellCoteHat", [(-1.1, 0), (1.1, 0), (0, 1.2)], -0.7, 0.7, M.slate, bevel=0.0, uv_scale=2))
    parts[-1].location = (0, 0, 13.2)
    # the gable runs back into the roof as a slate-covered ridge of its own
    run = 15.0
    hood = []
    for s in (-1, 1):
        # side slopes of the dormer roof: slate sheets from the ridge down to the main roof, running back (+Y) 15 studs
        hood.append(box(f"Hood{s}", (5.9, run, 0.5), (s * 2.5, run / 2 + 0.8, 8.7 - 0.0), M.slate, bevel=0.03, tilt=(0, s * 43), pivot='center', uv_scale=6))
    parts += hood
    parts.append(box("HoodRidge", (0.9, run, 0.5), (0, run / 2 + 0.8, 11.1), M.slate, bevel=0.05, uv_scale=3))
    parts.append(box("HoodRidge2", (1.0, 0.1, 0.1), (0, 0.9, 5.0), M.iron))
    finish(name, parts, col_boxes(name, [((0, 0, 3.0), (10.4, 1.6, 6.0), 0)]), group="hall", notes="wall-head clock gable with stone pediment, brass-rimmed dial, bell-cote and slate hood running back into the roof; sits on the quay-side cornice",
           collision_note="decor box (above 22 studs)")

def stall():
    reset(); name = "Hall_Stall"
    parts = []
    for s in (-1, 1):
        # counter: stone slab top on a timber front, drip rail, slate shelf behind
        parts.append(box(f"Counter{s}", (8.0, 2.0, 3.0), (0, s * 2.7, 0), M.wood_dark, bevel=0.05, uv_scale=3))
        parts.append(box(f"Slab{s}", (8.3, 2.4, 0.35), (0, s * 2.7, 3.0), M.ashlar_dark, bevel=0.05, uv_scale=3))
        parts.append(box(f"Lip{s}", (8.3, 0.25, 0.45), (0, s * 3.8, 3.35), M.ashlar_dark, bevel=0.03, uv_scale=3))
        parts.append(box(f"Shelf{s}", (7.6, 1.0, 0.25), (0, s * 1.6, 4.6), M.wood, bevel=0.02, uv_scale=3))
        parts.append(box(f"NameBoard{s}", (4.6, 0.2, 1.1), (0, s * 3.8, 6.4), M.wood_dark, bevel=0.03, uv_scale=3))     # blank where the fish would be named
        for i, x in enumerate((-2.9, 2.9)):
            parts.append(box(f"Crate{s}{i}", (2.0, 1.6, 1.2), (x, s * 2.7, 0.0), M.wood, bevel=0.05, uv_scale=2))     # empty crates under the counter
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box(f"Post{sx}{sy}", (0.5, 0.5, 8.0), (sx * 3.75, sy * 3.75, 0), M.wood, bevel=0.04, uv_scale=3))
    parts.append(box("Spine", (8.2, 0.4, 0.5), (0, 0, 7.6), M.wood_dark, bevel=0.03, uv_scale=3))
    a = 16.0
    for s in (-1, 1):
        parts.append(box(f"Canopy{s}", (8.4, 4.5, 0.25), (0, s * 2.0, 7.35), M.wood, bevel=0.02, tilt=(-s * a, 0), pivot='center', uv_scale=3))
    parts.append(box("Hook_Rail", (6.0, 0.15, 0.15), (0, 0, 6.3), M.iron, bevel=0.0))
    for i in range(5):
        parts.append(cyl(f"Hook{i}", 0.05, 0.6, (-2.4 + i * 1.2, 0, 5.7), M.iron, segs=4))
    parts.append(box("Scale_Beam", (1.6, 0.1, 0.1), (2.4, 2.9, 5.3), M.brass, bevel=0.0))
    parts.append(box("Scale_Pole", (0.12, 0.12, 1.6), (2.4, 2.9, 3.35), M.iron, bevel=0.0))
    for k in range(2):
        parts.append(cyl(f"Pan{k}", 0.5, 0.08, (1.7 + k * 1.4, 2.9, 4.1), M.brass, segs=10))
    finish(name, parts, col_boxes(name, [((0, 0, 4.0), (8.2, 8.0, 8.0), 0)]), group="hall", notes="two empty market stalls back to back under one boarded canopy, slate-topped counters, blank name boards, hook rail",
           collision_note="one 8 x 8 x 8 box")

def partition():
    reset(); name = "Wood_Partition10"
    parts = [box("Boards", (9.2, 0.6, 14.0), (0, 0, 0), M.wood, bevel=0.02, uv_scale=4)]
    parts.append(box("Dado", (9.2, 0.75, 0.5), (0, 0, 3.4), M.wood_dark, bevel=0.03, uv_scale=3))
    parts.append(box("Rail", (9.2, 0.8, 0.6), (0, 0, 13.4), M.wood_dark, bevel=0.03, uv_scale=3))
    parts.append(box("Skirting", (9.2, 0.8, 0.8), (0, 0, 0), M.wood_dark, bevel=0.03, uv_scale=3))
    for s in (-1, 1):
        parts.append(box(f"Post{s}", (0.8, 0.9, 14.0), (s * 4.6, 0, 0), M.wood_dark, bevel=0.03, uv_scale=3))
    # a glazed hatch for the auction office look: dark glass strip between rails
    parts.append(box("Hatch_Frame", (3.6, 0.8, 2.4), (-1.2, 0, 7.0), M.wood_dark, bevel=0.03, uv_scale=2))
    parts.append(box("Hatch_Glass", (3.0, 0.3, 1.8), (-1.2, 0, 7.3), M.glass, bevel=0.0))
    finish(name, parts, col_boxes(name, [((0, 0, 7.0), (10, 0.8, 14), 0)]), group="hall", notes="timber stud partition 14 high with posts at both ends; doorways are left as gaps",
           collision_note="one box")

# ---------------------------------------------------------------- sheds
SH = 16.0
def shed_wall(kind):
    name = f"Shed_Wall10_{kind}"
    reset(); t = 1.0
    parts = [wall_body("Plinth", 10, -1.2, 1.4, t + 0.2, -0.1, [(-3.5, 3.5, 0, 12)] if kind == "Door" else [], M.stone_wet, uv=5)]
    ops = [(-3.5, 3.5, 0, 11.0)] if kind == "Door" else []
    parts.append(wall_body("Boards", 10, 1.4, SH, t, 0, [(a, b, z0, z1) for a, b, z0, z1 in ops if z1 > 1.4], M.tar, uv=5))
    for z in (4.6, 9.2, 13.6):                                      # horizontal girts, outside
        if kind == "Door" and z < 11.5:
            parts.append(box(f"Girt{z}L", (3.0, 0.3, 0.45), (-3.5 - 1.5, -0.6, z), M.wood_dark, bevel=0.03, uv_scale=3))
            parts.append(box(f"Girt{z}R", (3.0, 0.3, 0.45), (3.5 + 1.5, -0.6, z), M.wood_dark, bevel=0.03, uv_scale=3))
        else:
            parts.append(box(f"Girt{z}", (10, 0.3, 0.45), (0, -0.6, z), M.wood_dark, bevel=0.03, uv_scale=3))
    # clerestory windows under the eave
    for k, x in enumerate((-3.0, 3.0)):
        if kind == "Door": break
        parts.append(frame(f"Window_{k}_Frame", x - 1.3, x + 1.3, 10.2, 12.2, -0.4, 1.3, 0.2, M.wood_dark))
        fr, gl = glazed(f"Window_{k}", x - 1.1, x + 1.1, 10.2, 12.2, -0.05, M.wood_dark, M.glass, cols=2, rows=2, bar=0.1)
        parts += [fr, gl]
    parts.append(box("WallPlate", (10, t + 0.3, 0.5), (0, -0.1, SH - 0.5), M.wood_dark, bevel=0.03, uv_scale=3))
    for i, x in enumerate((-4.6, 4.6)):                              # iron hold-down straps with rust streaks
        parts.append(box(f"Strap{i}", (0.3, 0.1, 5.0), (x, -0.55, 6.0), M.iron, bevel=0.01))
        parts.append(rust_streak(f"StrapStreak{i}", x, 6.0, -0.58, 0.45, 3.0))
    if kind == "Door":
        parts.append(frame("Door_Frame", -3.6, 3.6, 0, 11.0, -0.35, 1.5, 0.4, M.wood_dark))
        parts.append(box("Door_Head", (9.6, 1.3, 1.2), (0, -0.2, 11.0), M.wood_dark, bevel=0.04, uv_scale=3))
        parts.append(leaf("Door_L", 3.4, 10.8, 1, -3.5, -0.4, -80, 0, M.tar))
        parts.append(leaf("Door_R", 3.4, 10.8, -1, 3.5, -0.4, 80, 0, M.tar))
        parts.append(box("Door_Sill", (7.6, 1.8, 0.3), (0, -0.4, -0.1), M.stone_wet, bevel=0.04, uv_scale=3))
    if kind == "Door": boxes = [((-4.25, 0, SH / 2), (1.5, t, SH), 0), ((4.25, 0, SH / 2), (1.5, t, SH), 0), ((0, 0, (11 + SH) / 2), (7.0, t, SH - 11), 0)]
    else: boxes = [((0, 0, SH / 2), (10, t, SH), 0)]
    finish(name, parts, col_boxes(name, boxes), group="shed", notes=f"tarred vertical-board shed wall, 16 high, wet stone plinth, girts, {'7 x 11 boat door (doors modelled open)' if kind == 'Door' else 'clerestory windows'}",
           collision_note="solid box; door variant keeps the 7-wide opening free")

def shed_roof():
    reset(); name = "Shed_Roof20"
    rise, half, ov, th = 5.5, 10.0, 1.3, 0.4
    a = math.degrees(math.atan2(rise, half)); ca = math.cos(math.radians(a))
    parts = []; run = (half + ov) / ca
    for s in (-1, 1):
        yc = s * (half + ov) / 2; zc = rise * (1 - abs(yc) / half) + th / 2 / ca
        parts.append(box(f"Sheet{s}", (10.0, run, th), (0, yc, zc), M.tarfelt, bevel=0.02, tilt=(-s * a, 0), pivot='center', uv_scale=4))
        for k in range(5):                                           # standing seams every 2 studs
            xs_ = -4.0 + 2.0 * k
            parts.append(box(f"Seam{s}{k}", (0.25, run - 0.4, 0.22), (xs_, yc, zc + 0.25), M.wood_dark, bevel=0.0, tilt=(-s * a, 0), pivot='center', uv_scale=2))
        ye = s * (half + ov)
        parts.append(box(f"Fascia{s}", (10, 0.2, 0.7), (0, ye, -rise * ov / half - 0.5), M.wood_dark, bevel=0.02, uv_scale=2))
        parts.append(cyl(f"Gutter{s}", 0.28, 10.0, (-5, ye + s * 0.2, -rise * ov / half - 0.4), M.iron, segs=8, rot=(0, 90, 0)))
        parts.append(box(f"Plate{s}", (10, 0.9, 0.5), (0, s * 9.5, -0.5), M.wood_dark, bevel=0.03, uv_scale=3))
        for i, x in enumerate((-3.75, -1.25, 1.25, 3.75)):
            parts.append(box(f"Rafter{s}{i}", (0.3, half / ca, 0.4), (x, s * half / 2, rise * 0.5 - 0.3 / ca), M.wood_dark, bevel=0.02, tilt=(-s * a, 0), pivot='center', uv_scale=3))
    parts.append(box("RidgeCap", (10.04, 0.9, 0.4), (0, 0, rise + th / ca * 0.9), M.wood_dark, bevel=0.05, uv_scale=3))
    for i, x in enumerate((-4.7, 0.0, 4.7)): parts.append(box(f"Tie{i}", (0.4, 19.0, 0.5), (x, 0, -0.5), M.wood_dark, bevel=0.03, uv_scale=3))
    finish(name, parts, col_boxes(name, [((0, 0, 0), (10, 20, 0.2), 0)]), group="shed", notes="tarred-felt roof section 10 x 20, rise 5.5, standing seams, gutters, rafters", collision_note="thin decor box")

def shed_gable():
    reset(); name = "Shed_Gable20"
    t = 1.0
    parts = [prism("Gable", [(-10, 0), (10, 0), (0, 5.5)], -t / 2, t / 2, M.tar, bevel=0.0, uv_scale=5)]
    # loft hatch with a half-open double door and the hoist beam (net lofts and sheds alike)
    parts.append(frame("Door_Loft_Frame", -1.7, 1.7, 0.7, 3.9, -0.4, 1.3, 0.2, M.wood_dark))
    parts.append(box("Loft_Dark", (3.2, 0.2, 3.0), (0, 0.3, 0.8), M.glass, bevel=0.0))
    parts.append(leaf("Door_Loft_L", 1.6, 3.0, 1, -1.6, -0.45, -60, 0.8, M.tar))
    parts.append(leaf("Door_Loft_R", 1.6, 3.0, -1, 1.6, -0.45, 60, 0.8, M.tar))
    parts.append(box("Hoist_Beam", (0.35, 3.2, 0.35), (0, -1.6, 4.8), M.wood_dark, bevel=0.03, uv_scale=2))
    parts.append(cyl("Hoist_Wheel", 0.32, 0.12, (0, -2.9, 4.4), M.iron, segs=12, rot=(0, 90, 0)))
    parts.append(cyl("Hoist_Chain", 0.04, 1.6, (0, -2.9, 2.8), M.iron, segs=4))
    parts.append(box("Hoist_Hook", (0.12, 0.3, 0.2), (0, -2.9, 2.7), M.iron, bevel=0.0))
    a = math.degrees(math.atan2(5.5, 10.0)); L = math.hypot(10, 5.5)
    for s in (-1, 1):
        parts.append(box(f"Barge{s}", (L + 0.4, 0.25, 0.7), (s * 5.0, -0.55, 2.75 + 0.35), M.wood_dark, bevel=0.02, tilt=(0, s * a), pivot='center', uv_scale=3))
    parts.append(box("GableSill", (20, t + 0.2, 0.4), (0, -0.1, -0.2), M.wood_dark, bevel=0.03, uv_scale=3))
    parts.append(rust_streak("HoistStreak", 0.0, 4.4, -0.55, 0.3, 1.6))
    finish(name, parts, col_boxes(name, [((0, 0, 1.0), (20, t, 2.0), 0), ((0, 0, 3.5), (9, t, 3.0), 0)]), group="shed", notes="tarred-board gable with loft hatch (doors half open), hoist beam, wheel and chain, barge boards",
           collision_note="decor boxes")

BUILDERS = {"Hall_Roof40": lambda: hall_roof(False), "Hall_RoofEnd40": lambda: hall_roof(True), "Hall_ClockGable": clock_gable, "Hall_Stall": stall,
            "Wood_Partition10": partition,
            "Shed_Wall10_Plain": lambda: shed_wall("Plain"), "Shed_Wall10_Door": lambda: shed_wall("Door"), "Shed_Roof20": shed_roof, "Shed_Gable20": shed_gable}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
