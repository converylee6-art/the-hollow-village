#!/usr/bin/env python3
"""
Reads every per-asset .blend in scenes/<group>/ and writes renders/bounds.json:
{asset: {"lo": [x,y,z], "hi": [x,y,z], "tris": n}} in Blender coordinates (studs, Z up), measured over the
asset's visible meshes (the <Asset>_COL proxy and render-rig objects are excluded).
The Luau builder uses these bounds to place each model exactly, whatever pivot the Studio importer assigns.
Run with the bpy venv:  python asset_bounds.py
"""
import bpy, json
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
out = {}
for blend in sorted((ROOT / "blender" / "scenes").glob("*/*.blend")):
    name = blend.stem
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    root = bpy.data.objects.get(name)
    objs = [o for o in (root.children if root else bpy.data.objects)
            if o.type == 'MESH' and not o.name.endswith("_COL") and not o.name.startswith("Rig")]
    if not objs:
        print("no meshes in", blend); continue
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3); tris = 0
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    out[name] = dict(lo=[round(v, 3) for v in lo], hi=[round(v, 3) for v in hi], tris=tris)
(ROOT / "renders" / "bounds.json").write_text(json.dumps(out, indent=1))
print("wrote bounds for", len(out), "assets")
