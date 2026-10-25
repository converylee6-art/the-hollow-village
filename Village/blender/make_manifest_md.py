#!/usr/bin/env python3
"""
Turns renders/manifest.json into renders/RENDERS.md (asset table with triangle counts, sizes, files,
collision notes, warnings) and contact sheets renders/sheet_<group>.png (front + clay per asset).
Run after the build scripts:  python make_manifest_md.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "renders"
man = json.loads((R / "manifest.json").read_text())
assets = {k: v for k, v in man.items() if not k.startswith("_")}

GROUPS = [("Stone kit", "Stone_"), ("Hall", ("Hall_", "Wood_")), ("Sheds", "Shed_"), ("Trawler", ("Trawler_", "Rope_")), ("Harbour", ("Quay_", "Harbour_")),
          ("Boats", ("Boat_", "Lifeboat")), ("Lanes", ("Wall_", "Lane_")), ("Nature", ("Rock_", "Tree_", "Decal_")), ("Landmarks", ("Lighthouse", "Lookout")), ("Sky", "Sky_")]

def group_of(name):
    for g, pre in GROUPS:
        if isinstance(pre, tuple):
            if name.startswith(pre): return g
        elif name.startswith(pre): return g
    return "Other"

lines = ["# Phase 2 asset manifest", "", f"{len(assets)} assets. Triangle counts are per exported FBX (sum of parts); the per-part maximum is listed when any part passes 5k.",
         "Sizes are X x Y x Z in studs (Blender Z-up; the FBX is exported Y-up for Roblox). Pivot = base centre for every asset.", ""]
total = 0
for g, _ in GROUPS + [("Other", None)]:
    rows = [(n, a) for n, a in sorted(assets.items()) if group_of(n) == g]
    if not rows: continue
    lines += [f"## {g}", "", "| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |", "|---|---|---|---|---|---|---|"]
    for n, a in rows:
        total += a["tris"]
        big = max(a["parts"].values()) if a["parts"] else 0
        parts = ", ".join(f"{k} ({v})" for k, v in a["parts"].items())
        tris = f"{a['tris']}" + (f" (max part {big})" if big > 5000 else "")
        warn = "; ".join(a.get("warnings", [])) or ""
        lines.append(f"| {n} | {tris} | {' x '.join(str(s) for s in a['size'])} | {parts} | {a['collision']} | {a['notes']} | {warn} |")
    lines.append("")
lines += [f"**Total triangles across all unique assets: {total}**", ""]
if "_lodge_assembly" in man:
    lines += ["## Lodge assembly table (module placements used for the preview; the Phase 3 builder reuses it)", "",
              "Local frame: building centre at (0,0), lake side = -Y, Z = 0 at the ground. Rotation is about Z in degrees (module's outside face is -Y at 0).", "",
              "| Module | X | Y | Z | Rot |", "|---|---|---|---|---|"]
    for e in man["_lodge_assembly"]:
        lines.append(f"| {e['module']} | {e['x']} | {e['y']} | {e['z']} | {e['rot']} |")
    lines.append("")
(R / "RENDERS.md").write_text("\n".join(lines))
print("wrote RENDERS.md", len(assets), "assets, total tris", total)

# contact sheets: front + clay for every asset in a group
try:
    font = ImageFont.load_default(size=16)
except TypeError:
    font = ImageFont.load_default()
T = (320, 240)
for g, _ in GROUPS:
    rows = [(n, a) for n, a in sorted(assets.items()) if group_of(n) == g]
    if not rows: continue
    cols = 3
    nrows = (len(rows) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * T[0] * 2, nrows * (T[1] + 24)), (20, 22, 28))
    d = ImageDraw.Draw(sheet)
    for i, (n, a) in enumerate(rows):
        x = (i % cols) * T[0] * 2; y = (i // cols) * (T[1] + 24)
        for k, suffix in enumerate(("front", "clay")):
            p = R / f"{n}_{suffix}.png"
            if p.exists():
                sheet.paste(Image.open(p).convert("RGB").resize(T), (x + k * T[0], y))
        d.text((x + 6, y + T[1] + 4), f"{n}  -  {a['tris']} tris, {' x '.join(str(s) for s in a['size'])}", fill=(230, 230, 230), font=font)
    out = R / f"sheet_{g.split()[0].lower()}.png"
    sheet.save(out)
    print("wrote", out.name)
