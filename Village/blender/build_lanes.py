#!/usr/bin/env python3
"""
Lane furniture: garden walls, gate, tall yard wall, outhouse, washing poles, bench + bin + tub, phone box + post box, lamp post.
  Wall_Garden10 / Wall_Garden10_Gate (3.5 high drystone, 10-long modules; the gate module is two gateposts with an open
  iron gate and a 7-wide opening) / Wall_Yard10 (8 high mortared wall)
  Lane_Outhouse (6 x 6, door boarded up), Lane_WashingPole (pair of poles 12 apart, empty line), Lane_BenchBin,
  Lane_PhonePost, Lane_LampPost (14.5)
Usage: python build_lanes.py [asset ...]
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *
from village_lib import _obj_from_bm, _link
from build_stone import leaf

def garden_wall():
    reset(); name = "Wall_Garden10"
    parts = [box("Foot", (10.0, 1.7, 0.7), (0, 0, -0.6), M.stone_wet, bevel=0.06, uv_scale=4)]
    parts.append(box("Body", (10.0, 1.3, 2.6), (0, 0, 0.1), M.stone, bevel=0.07, uv_scale=4))
    parts.append(box("Body_Wet", (10.0, 1.4, 1.0), (0, 0, 0.1), M.stone_wet, bevel=0.07, uv_scale=4))
    for i in range(10):                                       # rounded cope stones, each a little different
        parts.append(box(f"Cope{i}", (0.96, 1.5 + 0.06 * (i % 3), 0.5 + 0.05 * (i % 4)), (-4.5 + i, 0, 2.7), M.ashlar, bevel=0.14, uv_scale=2))
    for i, (x, z) in enumerate(((-3.0, 1.3), (1.5, 1.9), (3.6, 0.9))):   # through-stones
        parts.append(box(f"Through{i}", (0.7, 1.5, 0.35), (x, 0, z), M.ashlar_dark, bevel=0.06, uv_scale=2))
    finish(name, parts, col_boxes(name, [((0, 0, 1.45), (10, 1.5, 4.0), 0)]), group="lanes", notes="3.5-high drystone garden wall: wet foot, rounded cope stones, through-stones (a vaultable low wall)", collision_note="one box")

def garden_gate():
    reset(); name = "Wall_Garden10_Gate"
    parts = []
    for s in (-1, 1):
        parts.append(box(f"Post{s}", (1.5, 1.6, 5.4), (s * 4.25, 0, -0.6), M.stone, bevel=0.07, uv_scale=3))
        parts.append(box(f"PostWet{s}", (1.7, 1.8, 1.4), (s * 4.25, 0, -0.6), M.stone_wet, bevel=0.07, uv_scale=3))
        parts.append(box(f"Cap{s}", (1.9, 2.0, 0.5), (s * 4.25, 0, 4.8), M.ashlar, bevel=0.1, uv_scale=2))
        parts.append(box(f"Ball{s}", (0.9, 0.9, 0.8), (s * 4.25, 0, 5.3), M.ashlar, bevel=0.3, uv_scale=2))
    for i in range(2): parts.append(box(f"Hinge{i}", (0.7, 0.3, 0.2), (-3.1, -0.9, 1.0 + i * 2.6), M.iron, bevel=0.02, uv_scale=1))
    # the iron gate, hung on the west post and swung open 80 degrees outwards: bars, rails, finials
    g = []
    g.append(box("Gate_Top", (3.2, 0.14, 0.14), (1.6, 0, 3.7), M.iron, bevel=0.0)); g.append(box("Gate_Bot", (3.2, 0.14, 0.14), (1.6, 0, 0.6), M.iron, bevel=0.0))
    g.append(box("Gate_Mid", (3.2, 0.14, 0.14), (1.6, 0, 2.1), M.iron, bevel=0.0))
    for i in range(8):
        g.append(box(f"Gate_Bar{i}", (0.1, 0.1, 3.2), (0.1 + i * 0.44, 0, 0.55), M.iron, bevel=0.0)); g.append(box(f"Gate_Fin{i}", (0.18, 0.18, 0.25), (0.1 + i * 0.44, 0, 3.7), M.iron, bevel=0.03))
    go = join(g, "Gate_Leaf"); go.rotation_euler = (0, 0, math.radians(-78)); go.location = (-3.5, -0.9, 0); apply_transforms([go])
    parts.append(go)
    finish(name, parts, col_boxes(name, [((-4.25, 0, 2.1), (1.6, 1.7, 5.4), 0), ((4.25, 0, 2.1), (1.6, 1.7, 5.4), 0)]), group="lanes",
           notes="gateway module: two cap-stoned gateposts either side of a 7-wide opening, iron gate hung open (Door_Gate), hinge straps", collision_note="two post boxes; opening free")

def yard_wall():
    reset(); name = "Wall_Yard10"
    parts = [box("Foot", (10.0, 2.4, 1.2), (0, 0, -0.6), M.stone_wet, bevel=0.08, uv_scale=4)]
    parts.append(wall_body("Lower", 10.0, 0.6, 3.6, 1.8, 0, [], M.stone_wet, uv=5))
    parts.append(wall_body("Upper", 10.0, 3.6, 7.4, 1.6, 0, [], M.stone, uv=6))
    parts.append(box("Cope", (10.2, 2.2, 0.6), (0, 0, 7.4), M.ashlar, bevel=0.08, uv_scale=3))
    parts.append(box("CopeTop", (9.6, 1.2, 0.25), (0, 0, 8.0), M.ashlar_dark, bevel=0.05, uv_scale=3))
    for i, x in enumerate((-2.8, 2.8)):                         # iron wall-tie plates with rust runs, weep holes at the foot
        parts.append(box(f"Tie{i}", (0.6, 0.12, 0.6), (x, -0.88, 5.2), M.iron, bevel=0.02, uv_scale=1))
        parts.append(rust_streak(f"TieStreak{i}", x, 4.9, -0.9, 0.7, 3.5))
        parts.append(box(f"Weep{i}", (0.5, 0.1, 0.25), (x + 1.2, -0.92, 0.9), M.glass, bevel=0.0))
    finish(name, parts, col_boxes(name, [((0, 0, 3.7), (10, 2.0, 8.0), 0)]), group="lanes", notes="8-high mortared yard wall: wet plinth, cope slab, iron wall ties with rust runs, weep holes", collision_note="one box")

def lamp_post():
    reset(); name = "Lane_LampPost"
    parts = [cyl("Base", 0.75, 1.6, (0, 0, 0), M.iron, segs=10, r2=0.5), cyl("BaseBand", 0.62, 0.25, (0, 0, 1.6), M.iron, segs=10),
             cyl("Column", 0.34, 9.8, (0, 0, 1.8), M.iron, segs=10, r2=0.24), cyl("Collar", 0.45, 0.35, (0, 0, 8.0), M.iron, segs=10)]
    parts.append(cyl("Neck", 0.3, 1.0, (0, 0, 11.4), M.iron, segs=10))
    parts.append(box("Lantern_Base", (1.3, 1.3, 0.25), (0, 0, 12.4), M.iron, bevel=0.05, uv_scale=1))
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(box(f"Lantern_Post{sx}{sy}", (0.1, 0.1, 2.0), (sx * 0.6, sy * 0.6, 12.6), M.iron, bevel=0.0))
    parts.append(box("Lantern_Glass", (1.1, 1.1, 1.9), (0, 0, 12.65), M.glass, bevel=0.0))
    parts.append(prism("Lantern_Roof", [(-0.95, 0), (0.95, 0), (0.0, 0.9)], -0.95, 0.95, M.iron, bevel=0.0, uv_scale=1)); parts[-1].location = (0, 0, 14.5)
    parts.append(cyl("Finial", 0.1, 0.5, (0, 0, 15.4), M.iron, segs=6))
    parts.append(box("Ladder_Bar", (1.4, 0.1, 0.1), (0, 0, 10.4), M.iron, bevel=0.0))
    parts.append(rust_streak("LampStreak", 0.0, 8.0, -0.3, 0.4, 4.0))
    finish(name, parts, col_boxes(name, [((0, 0, 7.0), (1.4, 1.4, 14.0), 0)]), group="lanes", notes="cast-iron street lamp 15.9 to the finial, fluted base, ladder bar, lantern with a dead glass; the builder lights only one or two", collision_note="one box")

BUILDERS = {"Wall_Garden10": garden_wall, "Wall_Garden10_Gate": garden_gate, "Wall_Yard10": yard_wall, "Lane_LampPost": lamp_post}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
