#!/usr/bin/env python3
"""
Stone building kit: wall modules (10 wide, two storeys, 22 to the eave), corner post, gable infill, roofs, chimney, porch.

  Stone_Wall10_Plain / _Door / _Window / _Vault / _Bay     wall modules, centre-line pivot, outside face = -Y
  Stone_Corner       corner quoin post
  Stone_Gable20      gable infill triangle (20 span, 7 rise), outside face = -Y
  Stone_Roof20_Slate / _Pantile   10 long x 20 span roof section, origin at the eave plane (Z = 0 = wall top), ridge along X
  Stone_Chimney      external chimney breast on a gable wall (origin at the wall's outer face, outside = -Y)
  Stone_Porch        stone posts + slate lean-to over a door, origin at the door centre on the outer face

Door openings are 7 wide x 10 tall, doors are modelled open (Door_*), windows are Window_*, the vault window is
6 wide with its sill at 3 (Window_Vault). Usage: python build_stone.py [asset ...]
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from village_lib import *

ZP, ZS, ZU, ZC = 3.5, 13.0, 13.6, 21.3      # plinth top, string course, upper start, cornice start
UP = (-1.8, 1.8, 15.5, 19.5)                # upper window opening

def leaf(name, wd, h, s, hx, y, rot, z0=0.0, mat=None, panes=False):
    """plank door/shutter leaf hinged at x = hx extending towards s*X, swung `rot` degrees (about Z)"""
    mat = mat or M.wood
    parts = [box(f"{name}_p", (wd, 0.22, h), (s * wd / 2, 0, 0), mat, bevel=0.03, uv_scale=3)]
    for i, z in enumerate((0.9, h / 2 - 0.2, h - 1.3)):
        parts.append(box(f"{name}_b{i}", (wd - 0.3, 0.1, 0.4), (s * wd / 2, -0.16, z), M.wood_dark, bevel=0.02, uv_scale=2))
        parts.append(box(f"{name}_h{i}", (min(1.6, wd * 0.5), 0.07, 0.22), (s * min(1.6, wd * 0.5) / 2, -0.24, z + 0.1), M.iron, bevel=0.01, uv_scale=2))
    parts.append(cyl(f"{name}_ring", 0.16, 0.06, (s * (wd - 0.5), -0.27, h * 0.45), M.iron, segs=8, rot=(90, 0, 0)))
    o = join(parts, name)
    o.rotation_euler = (0, 0, math.radians(rot))
    o.location = (hx, y, z0)
    apply_transforms([o])
    return o

def door_opening(parts, w=7.0, h=10.0, y=0.0):
    a0, a1 = -w / 2, w / 2
    parts.append(frame("Door_Frame", a0 - 0.1, a1 + 0.1, 0, h, -0.5, 1.9, 0.45, M.wood))
    parts.append(lintel("Door_Lintel", a0, a1, h, -0.35, 1.9, M.ashlar, 1.0))
    parts.append(box("Door_Threshold", (w + 0.6, 2.4, 0.3), (0, -0.4, -0.05), M.ashlar_dark, bevel=0.04, uv_scale=3))
    parts.append(leaf("Door_L", w / 2 - 0.1, h - 0.2, 1, a0 + 0.1, -0.5, -78))
    parts.append(leaf("Door_R", w / 2 - 0.1, h - 0.2, -1, a1 - 0.1, -0.5, 78))

def upper_window(parts, tag="U"):
    a0, a1, z0, z1 = UP
    parts.append(frame(f"Window_{tag}_Frame", a0, a1, z0, z1, -0.45, 1.9, 0.28, M.wood_paint))
    fr, gl = glazed(f"Window_{tag}", a0 + 0.2, a1 - 0.2, z0, z1, -0.1, M.wood_paint, M.glass, cols=2, rows=3)
    parts += [fr, gl]
    parts.append(sill_stone(f"Window_{tag}_Sill", a0, a1, z0, -0.8, 0.6, M.ashlar))
    parts.append(lintel(f"Window_{tag}_Lintel", a0, a1, z1 + 0.25, -0.5, 1.8, M.ashlar, 0.7))
    parts.append(rust_streak(f"Streak_{tag}", a1 + 0.05, z0, -0.84, 0.4, 3.0))

def ground_window(parts):
    a0, a1, z0, z1 = -2.0, 2.0, 4.5, 9.5
    parts.append(frame("Window_Frame", a0, a1, z0, z1, -0.45, 1.9, 0.3, M.wood_paint))
    fr, gl = glazed("Window", a0 + 0.2, a1 - 0.2, z0, z1, -0.1, M.wood_paint, M.glass, cols=2, rows=3)
    parts += [fr, gl]
    parts.append(sill_stone("Window_Sill", a0, a1, z0, -0.8, 0.8, M.ashlar))
    parts.append(lintel("Window_Lintel", a0, a1, z1 + 0.3, -0.5, 1.8, M.ashlar, 0.8))
    parts.append(leaf("Window_Shutter_L", 2.0, z1 - z0, 1, a0 - 0.05, -0.85, -100, z0, M.wood_paint))
    parts.append(leaf("Window_Shutter_R", 2.0, z1 - z0 - 0.4, -1, a1 + 0.05, -0.85, 35, z0 + 0.2, M.wood_paint))

def vault_window(parts):
    a0, a1, z0, z1 = -3.0, 3.0, 3.0, 9.0
    parts.append(frame("Window_Vault_Frame", a0, a1, z0, z1, -0.5, 1.9, 0.35, M.wood))
    parts.append(sill_stone("Window_Vault_Sill", a0, a1, z0, -0.8, 1.0, M.ashlar))
    parts.append(lintel("Window_Vault_Lintel", a0, a1, z1 + 0.3, -0.5, 1.8, M.ashlar, 1.0))
    parts.append(leaf("Window_Vault_Shutter_L", 2.9, z1 - z0, 1, a0 - 0.1, -0.9, -92, z0, M.wood_paint))
    parts.append(leaf("Window_Vault_Shutter_R", 2.9, z1 - z0, -1, a1 + 0.1, -0.9, 92, z0, M.wood_paint))
    parts.append(box("Window_Vault_Cill_Inside", (6.6, 1.1, 0.3), (0, 0.9, z0 - 0.3), M.ashlar_dark, bevel=0.03, uv_scale=3))

def pipe(parts, x):
    parts.append(cyl("Downpipe", 0.26, ZC + 0.6, (x, -1.25, 0.3), M.iron, segs=8))
    for i, z in enumerate((2.5, 8.5, 14.5, 20.0)):
        parts.append(box(f"PipeClip{i}", (0.6, 0.5, 0.18), (x, -1.0, z), M.iron, bevel=0.02))
        parts.append(rust_streak(f"PipeStreak{i}", x, z, -0.84, 0.35, 1.8))
    parts.append(box("Hopper", (0.9, 0.7, 0.8), (x, -1.2, ZC - 0.9), M.iron, bevel=0.04))

def build_wall(kind):
    name = f"Stone_Wall10_{kind}"
    reset()
    ground = {"Plain": [], "Door": [(-3.5, 3.5, 0, 10.0)], "Window": [(-2.0, 2.0, 4.5, 9.5)], "Vault": [(-3.0, 3.0, 3.0, 9.0)], "Bay": [(-4.0, 4.0, 0, 12.0)]}[kind]
    upper = [UP]
    parts = []
    # plinth: wet dark stone with a proud weathered course (salt line); skirt below the seat line
    parts.append(wall_body("Plinth", 10, -1.5, ZP, T + 0.3, -0.15, [o for o in ground if o[2] < ZP], M.stone_wet, uv=5))
    parts.append(wall_body("Stone", 10, ZP, ZS, T, 0, [(a0, a1, ob, ot) for a0, a1, ob, ot in ground if ot > ZP], M.stone, uv=6))
    parts.append(box("StringCourse", (10, T + 0.4, 0.6), (0, -0.2, ZS), M.ashlar, bevel=0.05, uv_scale=3))
    parts.append(wall_body("Render", 10, ZU, ZC, T, 0, upper, M.plaster, uv=6))
    parts.append(box("Cornice", (10, T + 1.0, 0.7), (0, -0.5, ZC), M.ashlar, bevel=0.06, uv_scale=3))
    parts.append(gutter("Gutter", -4.95, 4.95, ZC - 0.1, -1.55, 0.3))
    upper_window(parts)
    if kind == "Door":
        door_opening(parts)
        parts.append(box("Door_Step", (8.0, 1.4, 0.35), (0, -1.5, -0.1), M.ashlar_dark, bevel=0.05, uv_scale=3))
    elif kind == "Window":
        ground_window(parts)
    elif kind == "Vault":
        vault_window(parts)
    elif kind == "Bay":
        parts.append(frame("Door_Bay_Frame", -4.0, 4.0, 0, 12.0, -0.5, 1.9, 0.5, M.wood_dark))
        parts.append(box("Door_Bay_Beam", (9.4, 1.9, 1.0), (0, -0.3, 12.0), M.wood_dark, bevel=0.05, uv_scale=3))
        parts.append(leaf("Door_Bay_L", 3.9, 11.6, 1, -4.0, -0.6, -88))
        parts.append(leaf("Door_Bay_R", 3.9, 11.6, -1, 4.0, -0.6, 88))
        parts.append(box("Door_Bay_Rail", (8.4, 0.3, 0.3), (0, -1.2, 12.9), M.iron, bevel=0.03))
    if kind == "Plain": pipe(parts, 4.45)
    if kind == "Door": pipe(parts, -4.55)
    # collision: solid wall; doors/bay leave the opening free
    cb = {"Door": [(-4.25, 1.5), (4.25, 1.5)], "Bay": [(-4.5, 1.0), (4.5, 1.0)]}.get(kind)
    if cb:
        ow = 7.0 if kind == "Door" else 8.0; oh = 10.0 if kind == "Door" else 12.0
        side = (10 - ow) / 2
        boxes = [((-(ow / 2 + side / 2), 0, 11), (side, T, 22), 0), (((ow / 2 + side / 2), 0, 11), (side, T, 22), 0),
                 ((0, 0, (oh + 22) / 2), (ow, T, 22 - oh), 0)]
    else:
        boxes = [((0, 0, 11), (10, T, 22), 0)]
    finish(name, parts, col_boxes(name, boxes), group="stone", notes=f"two-storey stone/render wall module, {kind.lower()}",
           collision_note="solid wall box; door/bay variants keep the opening free")

def build_corner():
    reset(); name = "Stone_Corner"
    parts = [box("PostBase", (2.2, 2.2, 3.5 + 1.5), (0, 0, -1.5), M.stone_wet, bevel=0.05, uv_scale=4)]
    z = ZP
    k = 0
    while z < ZC:
        h = 1.3 if k % 2 == 0 else 0.9
        wd = 2.15 if k % 2 == 0 else 1.95
        parts.append(box(f"Quoin{k}", (wd, 2.0 + (0.25 if k % 2 else 0), min(h, ZC - z)), (0, 0, z), M.ashlar, bevel=0.05, uv_scale=3))
        z += h; k += 1
    parts.append(box("CorniceCorner", (2.7, 2.7, 0.7), (0, 0, ZC), M.ashlar, bevel=0.06, uv_scale=3))
    parts.append(box("Cap", (2.3, 2.3, 0.3), (0, 0, ZC + 0.7), M.ashlar_dark, bevel=0.05, uv_scale=3))
    finish(name, parts, col_boxes(name, [((0, 0, 11.35), (2.2, 2.2, 22.7), 0)]), group="stone", notes="quoined corner post covering the wall-end overlap; base = wet plinth",
           collision_note="one box")

def build_gable():
    reset(); name = "Stone_Gable20"
    pr = prism("Gable", [(-10, 0), (10, 0), (0, 7.0)], -T / 2, T / 2, M.stone, bevel=0.0, uv_scale=6)
    parts = [pr]
    # attic window: dark glazed panel with frame, offset in front of the face
    parts.append(frame("Window_Attic_Frame", -1.4, 1.4, 1.3, 4.3, -0.45, 1.5, 0.25, M.wood_paint))
    fr, gl = glazed("Window_Attic", -1.25, 1.25, 1.3, 4.3, -0.1, M.wood_paint, M.glass, cols=2, rows=3)
    parts += [fr, gl]
    parts.append(lintel("Window_Attic_Lintel", -1.4, 1.4, 4.55, -0.4, 1.5, M.ashlar, 0.6))
    # verge copings along both slopes
    a = math.degrees(math.atan2(7.0, 10.0)); L = math.hypot(10, 7)
    for s in (-1, 1):
        parts.append(box(f"Coping{s}", (L, 1.0, 0.45), (s * 5.0, 0, 3.5 + 0.1), M.ashlar, bevel=0.04, tilt=(0, s * a), pivot='center', uv_scale=3))
    parts.append(box("GableBase", (20, T + 0.2, 0.4), (0, -0.1, -0.2), M.ashlar, bevel=0.03, uv_scale=3))
    finish(name, parts, col_boxes(name, [((0, 0, 1.75), (20, T, 3.5), 0), ((0, 0, 5.2), (8, T, 3.4), 0)]), group="stone", notes="gable infill triangle with attic window and verge copings",
           collision_note="two boxes")

def roof20(kind):
    name = f"Stone_Roof20_{kind}"
    reset()
    mat = M.slate if kind == "Slate" else M.pantile
    rise, half, ov, th = 7.0, 10.0, 1.5, 0.55
    a = math.degrees(math.atan2(rise, half)); ca = math.cos(math.radians(a))
    parts = []
    run = (half + ov) / ca
    for s in (-1, 1):
        yc = s * (half + ov) / 2
        zc = rise * (1 - abs(yc) / half) + th / 2 / ca
        parts.append(box(f"Sheet{s}", (10.0, run, th), (0, yc, zc), mat, bevel=0.03, tilt=(-s * a, 0), pivot='center', uv_scale=8 if kind == "Slate" else 6))
        # doubled eave course + fascia + gutter on the outside edge
        ye = s * (half + ov)
        parts.append(box(f"Fascia{s}", (10.0, 0.22, 0.9), (0, ye - s * 0.05, -rise * ov / half - 0.75), M.wood_dark, bevel=0.02, uv_scale=2))
        parts.append(cyl(f"Gutter{s}", 0.3, 10.0, (-5, ye + s * 0.2, -rise * ov / half - 0.55), M.iron, segs=8, rot=(0, 90, 0)))
    parts.append(box("RidgeCap", (10.04, 1.0, 0.5), (0, 0, rise + th / ca * 0.82), mat, bevel=0.06, uv_scale=3))
    # structure visible from inside: wall plates, tie beams, common rafters
    for s in (-1, 1):
        parts.append(box(f"Plate{s}", (10, 0.9, 0.5), (0, s * 9.55, -0.5), M.wood_dark, bevel=0.03, uv_scale=3))
        for i, x in enumerate((-3.75, -1.25, 1.25, 3.75)):
            parts.append(box(f"Rafter{s}{i}", (0.34, (half) / ca, 0.5), (x, s * half / 2, rise * 0.5 - 0.35 / ca), M.wood_dark, bevel=0.02, tilt=(-s * a, 0), pivot='center', uv_scale=3))
    for i, x in enumerate((-4.7, 0.0, 4.7)):
        parts.append(box(f"TieBeam{i}", (0.5, 19.2, 0.6), (x, 0, -0.55), M.wood_dark, bevel=0.03, uv_scale=3))
    parts.append(box("KingPost0", (0.4, 0.4, rise - 0.6), (0.0, 0, 0.1), M.wood_dark, bevel=0.02, uv_scale=3))
    finish(name, parts, col_boxes(name, [((0, 0, 0.0), (10, 20, 0.2), 0)]), group="stone", notes=f"{kind.lower()} gable roof section 10 x 20, rise 7, 1.5 overhang, gutters, rafters",
           collision_note="decor only (no collision needed above 22 studs); thin box proxy")

def build_chimney():
    reset(); name = "Stone_Chimney"
    parts = [box("Footing", (3.9, 3.0, 1.6), (0, -1.1, -1.5), M.stone_wet, bevel=0.06, uv_scale=4)]
    parts.append(box("Breast", (3.4, 2.6, 8.0), (0, -0.9, 0.1), M.stone_wet, bevel=0.05, uv_scale=4))
    parts.append(box("BreastTaper", (3.1, 2.3, 6.0), (0, -0.75, 8.0), M.stone, bevel=0.05, uv_scale=4))
    parts.append(box("Shaft", (2.8, 2.1, 15.8), (0, -0.65, 14.0), M.stone, bevel=0.05, uv_scale=4))
    parts.append(box("Weathering", (3.2, 2.5, 0.5), (0, -0.85, 13.9), M.ashlar, bevel=0.05, uv_scale=3))
    parts.append(box("Stack", (2.5, 2.0, 2.4), (0, -0.65, 29.6), M.stone, bevel=0.05, uv_scale=4))
    parts.append(box("CorbelLow", (3.1, 2.7, 0.5), (0, -0.65, 31.9), M.ashlar, bevel=0.05, uv_scale=3))
    parts.append(box("CorbelCap", (3.5, 3.0, 0.6), (0, -0.65, 32.4), M.ashlar_dark, bevel=0.05, uv_scale=3))
    for i, x in enumerate((-0.6, 0.6)):
        parts.append(cyl(f"Pot{i}", 0.5, 2.2, (x, -0.65, 33.0), M.pantile, segs=10))
        parts.append(cyl(f"PotLip{i}", 0.68, 0.3, (x, -0.65, 35.0), M.pantile, segs=10))
    finish(name, parts, col_boxes(name, [((0, -0.9, 3.5), (3.9, 3.0, 8.0), 0)]), group="stone", notes="external chimney breast, 33.9 to the cap, two clay pots; sits against a gable's outer face",
           collision_note="box on the footing only")

def build_porch():
    reset(); name = "Stone_Porch"
    parts = [box("Step", (9.0, 3.2, 0.5), (0, -1.9, -0.15), M.ashlar_dark, bevel=0.05, uv_scale=3)]
    for s in (-1, 1):
        parts.append(box(f"Post{s}", (1.1, 1.1, 10.4), (s * 4.5, -3.0, 0.2), M.stone, bevel=0.05, uv_scale=3))
        parts.append(box(f"PostBase{s}", (1.5, 1.5, 1.0), (s * 4.5, -3.0, 0.2), M.stone_wet, bevel=0.05, uv_scale=3))
        parts.append(box(f"Capital{s}", (1.4, 1.4, 0.4), (s * 4.5, -3.0, 10.5), M.ashlar, bevel=0.04, uv_scale=3))
    parts.append(box("Beam", (10.4, 0.9, 0.8), (0, -3.0, 10.9), M.wood_dark, bevel=0.04, uv_scale=3))
    parts.append(box("Bracket", (10.4, 0.5, 0.5), (0, -0.7, 11.2), M.wood_dark, bevel=0.03, uv_scale=3))
    run = math.hypot(3.6, 1.3)
    parts.append(box("Canopy", (10.8, run, 0.4), (0, -1.9, 12.15), M.slate, bevel=0.03, tilt=(math.degrees(math.atan2(1.0, 3.6)), 0), pivot='center', uv_scale=4))
    parts.append(box("CanopyEdge", (10.8, 0.3, 0.7), (0, -3.7, 11.3), M.wood_dark, bevel=0.02, uv_scale=2))
    parts.append(cyl("CanopyGutter", 0.25, 10.8, (-5.4, -3.85, 11.55), M.iron, segs=8, rot=(0, 90, 0)))
    parts.append(box("Lantern_Bracket", (0.15, 1.2, 0.15), (0, -1.0, 9.6), M.iron, bevel=0.01))
    parts.append(box("Lantern", (0.5, 0.5, 0.7), (0, -1.5, 8.9), M.glass_lit, bevel=0.05, uv_scale=2))
    finish(name, parts, col_boxes(name, [((-4.5, -3.0, 5.2), (1.2, 1.2, 10.4), 0), ((4.5, -3.0, 5.2), (1.2, 1.2, 10.4), 0)]), group="stone", notes="stone post porch with slate lean-to, step and an unlit lantern; origin at the door centre on the outer face",
           collision_note="two post boxes; the step is walkable (0.35 high)")

BUILDERS = {**{f"Stone_Wall10_{k}": (lambda k=k: build_wall(k)) for k in ("Plain", "Door", "Window", "Vault", "Bay")},
            "Stone_Corner": build_corner, "Stone_Gable20": build_gable,
            "Stone_Roof20_Slate": lambda: roof20("Slate"), "Stone_Roof20_Pantile": lambda: roof20("Pantile"),
            "Stone_Chimney": build_chimney, "Stone_Porch": build_porch}

if __name__ == "__main__":
    for n in only(sys.argv, list(BUILDERS)):
        BUILDERS[n]()
