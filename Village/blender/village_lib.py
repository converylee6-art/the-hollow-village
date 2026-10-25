"""
village_lib.py - shared geometry helpers for the Saltmarsh Harbour build scripts.

Frame for wall-like modules (matches the Phase 3 placement convention): local X runs along the wall, the wall is
centred on Y = 0 (thickness `T`), the OUTSIDE face is -Y, Z is up with the base at Z = 0 (a skirt may go below).
At yaw 0 the outside faces +Z (south) in Roblox; yaw 90 east, 180 north, 270 west.
"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hollow_lib import *
from hollow_lib import _obj_from_bm, _link
import village_mats
from village_mats import *
from mathutils import Vector
import hollow_lib as _hl

def box(*a, **k):
    """hollow_lib.box with single-segment bevels (half the triangles; the scene total matters on phones)"""
    k.setdefault('segments', 1)
    return _hl.box(*a, **k)

T = 1.6            # wall thickness
H_GROUND = 13.0    # ground storey (clear ~12 + floor)
H_EAVE = 22.0      # eave height of the two-storey stone modules

def wall_body(name, length, z0, z1, thick, y, openings, mat, uv=6.0, bevel=0.03):
    """wall block from z0 to z1 along X (centred) with rectangular openings (a0, a1, zb, zt) cut through it. One joined mesh."""
    objs = []
    def seg(a0, a1, zb, zt, tag):
        if a1 - a0 < 0.04 or zt - zb < 0.04: return
        objs.append(box(f"{name}_{tag}", (a1 - a0, thick, zt - zb), ((a0 + a1) / 2, y, zb), mat, bevel=bevel, uv_scale=uv))
    cur = -length / 2
    for i, (a0, a1, ob, ot) in enumerate(sorted(openings)):
        seg(cur, a0, z0, z1, f"p{i}")
        seg(a0, a1, z0, max(z0, ob), f"s{i}")
        seg(a0, a1, min(z1, ot), z1, f"h{i}")
        cur = a1
    seg(cur, length / 2, z0, z1, "pe")
    return join(objs, name)

def frame(name, a0, a1, z0, z1, y, depth, bar, mat, sill=None, uv_strip_idx=None):
    """four timber boards round an opening (x-axis wall). `sill` = (mat, projection)"""
    objs = []
    def b(size, loc, tag): objs.append(box(f"{name}_{tag}", size, loc, mat, bevel=0.02, uv_scale=2, uv_strip_idx=uv_strip_idx))
    b((bar, depth, z1 - z0 + bar), (a0 + bar / 2, y, z0 - bar / 2 if z0 > 0.2 else z0), "l")
    b((bar, depth, z1 - z0 + bar), (a1 - bar / 2, y, z0 - bar / 2 if z0 > 0.2 else z0), "r")
    b((a1 - a0, depth, bar), ((a0 + a1) / 2, y, z1), "t")
    if z0 > 0.2: b((a1 - a0 - 2 * bar, depth, bar), ((a0 + a1) / 2, y, z0 - bar / 2 - 0.1), "b")
    return join(objs, name)

def sill_stone(name, a0, a1, z, y_out, proj, mat, thick=0.5):
    """stone sill under an opening: projects `proj` beyond the face at y_out (negative = outside)"""
    return box(name, (a1 - a0 + 0.8, proj + 0.6, thick), ((a0 + a1) / 2, y_out - proj / 2 + 0.3, z - thick), mat, bevel=0.04, uv_scale=3)

def lintel(name, a0, a1, z, y, depth, mat, h=1.0):
    return box(name, (a1 - a0 + 1.2, depth, h), ((a0 + a1) / 2, y, z), mat, bevel=0.05, uv_scale=3)

def glazed(name, a0, a1, z0, z1, y, mat_frame, mat_glass, cols=2, rows=3, bar=0.14, broken=()):
    """window: frame bars + dark glass pane(s) set at depth y. Returns (frame, glass)."""
    w, h = a1 - a0, z1 - z0
    bars = []
    for i in range(1, cols):
        bars.append(box(f"{name}_m{i}", (bar, 0.16, h), (a0 + w * i / cols, y, z0), mat_frame, bevel=0.01, uv_scale=2))
    for j in range(1, rows):
        bars.append(box(f"{name}_t{j}", (w, 0.16, bar), ((a0 + a1) / 2, y, z0 + h * j / rows), mat_frame, bevel=0.01, uv_scale=2))
    glass = box(f"{name}_glass", (w, 0.08, h), ((a0 + a1) / 2, y + 0.04, z0), mat_glass, bevel=0.0, uv_scale=2)
    return join(bars, f"{name}_bars"), glass

def rust_streak(name, x, z_top, y, w=0.5, h=1.6, strip=T_RUST):
    """thin dark streak on a wall face below an iron fitting (outside face is -Y)"""
    return box(name, (w, 0.03, h), (x, y - 0.02, z_top - h), M.trim, bevel=0.0, uv_strip_idx=strip, uv_scale=2)

def gutter(name, x0, x1, z, y, r=0.32, mat=None):
    """half-round iron gutter along X at height z, outside face y"""
    mat = mat or M.iron
    g = cyl(name, r, x1 - x0, (x0, y - 0.1, z), mat, segs=8, rot=(0, 90, 0))
    return g

def slate_sheet(name, length, run, thick, loc, tilt_deg, mat, uv=6.0, rot=0.0):
    return box(name, (length, run, thick), loc, mat, bevel=0.02, tilt=(tilt_deg, 0), pivot='center', uv_scale=uv, rot=rot)

def merge_parts(parts):
    """join the parts of an asset into few meshes (fewer Roblox instances): one mesh per (class, material set), where class is
    Door / Window / Body from the part's name prefix, so Door_* and Window_* stay findable in the imported model."""
    groups = {}
    order = []
    for p in parts:
        if p is None or p.type != 'MESH' or not p.data.vertices: continue
        mats = tuple(m.name for m in p.data.materials if m)
        cls = "Door" if p.name.startswith("Door") else "Window" if p.name.startswith("Window") else "Body"
        key = (cls, mats)
        if key not in groups: groups[key] = []; order.append(key)
        groups[key].append(p)
    out = []
    for key in order:
        cls, mats = key; objs = groups[key]
        label = f"{cls}_{'_'.join(mats) if mats else 'none'}"
        if len(objs) > 1: j = join(objs, label)
        else: j = objs[0]; j.name = label; j.data.name = label
        out.append(j)
    return out

def finish(name, parts, col=None, group="misc", notes="", collision_note="", ground=True, merge=True, **kw):
    """finish_asset with the village defaults (mud ground for renders); merges parts by material to keep instance counts low"""
    kw.setdefault("ground_mat", M.mud)
    if merge: parts = merge_parts(parts)
    return finish_asset(name, parts, col, notes=notes, collision_note=collision_note, ground=ground, save_blend=group, **kw)

def only(argv, names):
    """which assets to build: command-line names, or all"""
    want = [a for a in argv[1:] if not a.startswith("-")]
    return [n for n in names if not want or n in want]
