#!/usr/bin/env python3
"""
Draws what the builder produced in the Luau test run: the terrain surface (shaded by height, coloured by
material) with every placed model's footprint and every marker on top.  A visual check of Phase 3.
Usage: python3 preview.py <dump.txt> <markers.csv> <out.png> [title]
"""
import sys, math, csv
from PIL import Image, ImageDraw, ImageFont

MAT = {"Glacier": (150, 170, 190), "Ice": (40, 55, 80), "Snow": (225, 230, 238), "Rock": (100, 100, 108),
       "Water": (10, 20, 35), "Grass": (70, 95, 55), "Mud": (80, 62, 45), "Ground": (95, 80, 60), "Slate": (70, 75, 82),
       "Cobblestone": (110, 105, 100), "Concrete": (140, 140, 140), "Asphalt": (55, 55, 60), "Sand": (180, 165, 120),
       "LeafyGrass": (60, 85, 45), "WoodPlanks": (120, 90, 60), "Pavement": (120, 120, 125), "Brick": (130, 70, 55),
       "Limestone": (170, 165, 150), "Salt": (200, 200, 200), "Pebble": (130, 125, 115), "Sandstone": (170, 140, 100)}
TAG = {"Building": (150, 90, 40), "Vehicle": (90, 110, 140), "Tree": (40, 90, 50), "Berm": (240, 240, 250), "Ridge": (130, 170, 220),
       "Fence": (200, 170, 110), "Prop": (230, 140, 60), "Decal": None, "Sky": None, "Lead": (240, 120, 40), "Furniture": None, "Decor": (200, 200, 200)}
MK = {"Obelisk": (150, 70, 230), "Altar": (220, 40, 50), "Pallet": (240, 140, 40), "Vault": (70, 200, 110), "ExitGate": (240, 215, 80),
      "HatchSpawn": (50, 210, 225), "Locker": (170, 120, 60), "Chest": (215, 180, 110), "KillerSpawn": (255, 60, 60), "SurvivorSpawn": (80, 140, 250)}

def main(dump, markers, out, title="builder preview"):
    terr = {}; placed = []
    for line in open(dump):
        p = line.split()
        if p[0] == "TERR": terr[(float(p[1]), float(p[2]))] = (float(p[3]), p[4])
        elif p[0] == "PLACED" and len(p) == 9:
            try: placed.append((p[1], *map(float, p[2:8]), p[8]))
            except ValueError: pass
    xs = sorted(set(k[0] for k in terr)); zs = sorted(set(k[1] for k in terr))
    res = xs[1] - xs[0]; S = 3.0
    W = int((xs[-1] - xs[0] + res) * S); H = int((zs[-1] - zs[0] + res) * S)
    x0, z0 = xs[0] - res / 2, zs[0] - res / 2
    X = lambda x: (x - x0) * S; Y = lambda z: (z - z0) * S
    img = Image.new("RGB", (W, H + 40), (15, 18, 24)); d = ImageDraw.Draw(img)
    hmin = min(v[0] for v in terr.values()); hmax = max(v[0] for v in terr.values())
    for (x, z), (h, m) in terr.items():
        # hillshade from the north-west
        hl = terr.get((x - res, z), (h,))[0]; hu = terr.get((x, z - res), (h,))[0]
        shade = 1.0 + 0.06 * ((hl - h) + (hu - h))
        shade = max(0.55, min(1.3, shade)) * (0.75 + 0.25 * (h - hmin) / max(1e-6, hmax - hmin))
        c = tuple(int(min(255, v * shade)) for v in MAT.get(m, (255, 0, 255)))
        d.rectangle([X(x - res / 2), Y(z - res / 2), X(x + res / 2), Y(z + res / 2)], fill=c)
    for a, mnx, mnz, mxx, mxz, mny, mxy, tag in placed:
        col = TAG.get(tag, (200, 200, 200))
        if col is None or (mxx - mnx) > 300: continue
        d.rectangle([X(mnx), Y(mnz), X(mxx), Y(mxz)], outline=col, width=1)
    for r in csv.DictReader(open(markers)):
        x, z = float(r["x"]), float(r["z"]); c = MK.get(r["type"], (255, 255, 255))
        rad = {"Altar": 6, "Obelisk": 3.5, "ExitGate": 11}.get(r["type"], 2)
        d.ellipse([X(x - rad), Y(z - rad), X(x + rad), Y(z + rad)], outline=c, width=2)
    d.text((10, H + 12), f"{title}: terrain surface from WriteVoxels + footprints of {len(placed)} placed models + markers", fill=(230, 230, 230))
    img.save(out)
    print("wrote", out, img.size)

if __name__ == "__main__":
    main(*sys.argv[1:])
