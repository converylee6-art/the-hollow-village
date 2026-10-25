#!/usr/bin/env python3
"""Writes renders/col_bounds.json: for every asset, the axis-aligned boxes (x0, y0, x1, y1, z0, z1; Blender frame) of each connected piece of its
<Asset>_COL collision proxy. plan/check_clear_space.py uses them to prove that no placed model enters a marker's clear space. Run with the bpy venv."""
import bpy, bmesh, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
out = {}
for blend in sorted((ROOT / "blender" / "scenes").glob("*/*.blend")):
    name = blend.stem
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    o = bpy.data.objects.get(f"{name}_COL")
    if o is None: continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    seen = set(); boxes = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; comp = []
        seen.add(v.index)
        while stack:
            a = stack.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); stack.append(b)
        xs = [c.co.x for c in comp]; ys = [c.co.y for c in comp]; zs = [c.co.z for c in comp]
        boxes.append([round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3), round(min(zs), 3), round(max(zs), 3)])
    bm.free()
    out[name] = boxes
(ROOT / "renders" / "col_bounds.json").write_text(json.dumps(out, indent=0))
print("col bounds for", len(out), "assets")
