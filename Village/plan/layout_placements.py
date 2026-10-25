#!/usr/bin/env python3
"""
Saltmarsh Harbour - Phase 3 placement list, derived from the approved plan (make_plan.py).

Everything here is deterministic (module patterns, runs, belts) and placed for a reason; nothing is random. Coordinates are
Roblox studs: X = plan X, Z = plan Z (south = +Z), Y up. Yaw is in degrees about +Y and equals the Blender yaw of the asset
(Blender (x, y, z) -> Roblox (x, z, -y); the OUTSIDE face of a wall module is Blender -Y = Roblox +Z at yaw 0, +X at 90,
-Z at 180, -X at 270).

Placement modes:
  ground     seat on the terrain at the placement point (raycast, base 0.05 into the surface)
  groundoff  terrain height at the point + y (roofs and gables sit 22 above their building's floor)
  abs        absolute base Y (quay walls, steps and the slipway are seated on the harbour bed at Y 0)
"""
import math
import make_plan as P
import hollow_terrain as HT

P.finalize()
placements, lights, sounds, emitters = [], [], [], []

def put(asset, x, z, yaw=0.0, mode="ground", y=None, scale=1.0, tag="Decor"):
    placements.append(dict(asset=asset, x=round(x, 3), z=round(z, 3), yaw=round(yaw % 360, 2), mode=mode,
                           y=None if y is None else round(y, 3), scale=scale, tag=tag))

def light(kind, x, y, z, color, brightness, rng, shadows=False, flicker=None, angle=None, face=None, name="Light", h=2.0, sweep=None):
    lights.append(dict(kind=kind, x=x, y=y, z=z, color=color, brightness=brightness, range=rng, shadows=shadows, flicker=flicker,
                       angle=angle, face=face, name=name, h=h, sweep=sweep))

def gh(x, z): return HT.sample(P.TERRAIN, x, z, P.HALF)[0]

# ---------------------------------------------------------------- module buildings (cottages, hall, pub, sheds, station)
STONE_MOD = {"P": "Stone_Wall10_Plain", "D": "Stone_Wall10_Door", "W": "Stone_Wall10_Window", "V": "Stone_Wall10_Vault", "B": "Stone_Wall10_Bay"}
SHED_MOD = {"P": "Shed_Wall10_Plain", "D": "Shed_Wall10_Door"}

def build_house(H):
    x0, z0, w, d = H["x0"], H["z0"], H["w"], H["d"]
    x1, z1 = x0 + w, z0 + d
    stone = H["kit"] in ("stone", "hall")
    mods = STONE_MOD if stone else SHED_MOD
    T = 1.6 if stone else 1.0
    he = 22.0 if stone else 16.0
    tag = "Building"
    for i, c in enumerate(H["N"]): put(mods[c], x0 + 5 + 10 * i, z0 + T / 2, 180, tag=tag)
    for i, c in enumerate(H["S"]): put(mods[c], x0 + 5 + 10 * i, z1 - T / 2, 0, tag=tag)
    for i, c in enumerate(H["W"]): put(mods[c], x0 + T / 2, z0 + 5 + 10 * i, 270, tag=tag)
    for i, c in enumerate(H["E"]): put(mods[c], x1 - T / 2, z0 + 5 + 10 * i, 90, tag=tag)
    # corner posts (stone corner scaled for the 16-high sheds)
    cs = 1.0 if stone else 16.0 / 22.0
    ci = 0.85 * cs
    for (cx, cz) in ((x0 + ci, z0 + ci), (x1 - ci, z0 + ci), (x0 + ci, z1 - ci), (x1 - ci, z1 - ci)):
        put("Stone_Corner", cx, cz, 0, scale=cs, tag=tag)
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    if H["ridge"] == "x":
        n = round(w / 10)
        for i in range(n):
            x = x0 + 5 + 10 * i
            if H["roof"] == "hall":
                a = "Hall_RoofEnd40" if i in (0, n - 1) else "Hall_Roof40"
                put(a, x, zc, 180 if i == 0 else 0, "groundoff", he, tag=tag)
            else:
                put({"slate": "Stone_Roof20_Slate", "pantile": "Stone_Roof20_Pantile", "shed": "Shed_Roof20"}[H["roof"]], x, zc, 0, "groundoff", he, tag=tag)
        if H["roof"] != "hall":
            g = "Stone_Gable20" if stone else "Shed_Gable20"
            put(g, x0 + T / 2, zc, 270, "groundoff", he, tag=tag)
            put(g, x1 - T / 2, zc, 90, "groundoff", he, tag=tag)
    else:
        n = round(d / 10)
        for i in range(n):
            z = z0 + 5 + 10 * i
            put({"slate": "Stone_Roof20_Slate", "pantile": "Stone_Roof20_Pantile", "shed": "Shed_Roof20"}[H["roof"]], xc, z, 90, "groundoff", he, tag=tag)
        g = "Stone_Gable20" if stone else "Shed_Gable20"
        put(g, xc, z0 + T / 2, 180, "groundoff", he, tag=tag)
        put(g, xc, z1 - T / 2, 0, "groundoff", he, tag=tag)
    for side in H["chim"]:
        if side == "E": put("Stone_Chimney", x1, zc, 90, tag=tag)
        elif side == "W": put("Stone_Chimney", x0, zc, 270, tag=tag)
        elif side == "N": put("Stone_Chimney", xc, z0, 180, tag=tag)
        elif side == "S": put("Stone_Chimney", xc, z1, 0, tag=tag)
    if H["porch"]:
        side, idx = H["porch"]
        if side == "S": put("Stone_Porch", x0 + 5 + 10 * idx, z1, 0, tag=tag)
        elif side == "N": put("Stone_Porch", x0 + 5 + 10 * idx, z0, 180, tag=tag)
    if H["name"] == "Hall":
        put("Hall_ClockGable", x0 + 25, z1 - T / 2, 0, "groundoff", he, tag=tag)

def build_houses():
    for H in P.HOUSES: build_house(H)
    # interior partitions (timber, 14 high)
    for pt in P.PARTS:
        (ax, az), (bx, bz) = pt["a"], pt["b"]
        for i in range(pt["n"]):
            if i in pt["doors"]: continue
            if az == bz: put("Wood_Partition10", ax + 5 + 10 * i, az, 0, tag="Building")
            else: put("Wood_Partition10", ax, az + 5 + 10 * i, 90, tag="Building")

def build_runs():
    for r in P.RUNS:
        for i, c in enumerate(r["pattern"]):
            if c == ".": continue
            x = r["x"] + 5 + 10 * i if r["axis"] == "x" else r["x"]
            z = r["z"] if r["axis"] == "x" else r["z"] + 5 + 10 * i
            yaw = 0 if r["axis"] == "x" else 90
            if c == "G": put("Wall_Garden10_Gate", x, z, yaw, tag="Fence")
            elif r["kind"] == "garden": put("Wall_Garden10", x, z, yaw, tag="Fence")
            else: put("Wall_Yard10", x, z, yaw, tag="Fence")

def build_quay():
    for q in P.QUAY:
        if "a" in q and isinstance(q["a"], str):
            put(q["a"], q["x"], q["z"], q["r"], "abs", q["y"], q.get("s", 1.0), "Harbour")

# ---------------------------------------------------------------- everything the plan placed directly
def build_plan_placements():
    for p in P.PLACE:
        put(p["a"], p["x"], p["z"], p["r"], p["m"], p["y"], p["s"], p["t"])

# ---------------------------------------------------------------- lore decals, lights, sounds, fog
RED_VEINS = ("A1", "A5", "A9", "A14")

def build_lore():
    for m in P.m.markers:
        mid = m["note"].split()[0]
        if m["type"] == "Obelisk":
            put("Decal_PurpleLeak", m["x"], m["z"], (m["x"] * 7) % 360, "ground", None, 1.0, "Decal")
            light("Point", m["x"], None, m["z"], (110, 55, 200), 0.35, 10, name="ObeliskLeak", h=0.5)
        if m["type"] == "Altar" and mid in RED_VEINS:
            put("Decal_RedVeins", m["x"], m["z"], 25, "ground", None, 1.0, "Decal")

def house_of(name): return next(h for h in P.HOUSES if h["name"] == name)

def window_light(hname, side, idx, brightness=0.5, rng=16, shadows=False, h=7.5, flicker=None, name="CottageWindow"):
    H = house_of(hname)
    x0, z0, w, d = H["x0"], H["z0"], H["w"], H["d"]
    x1, z1 = x0 + w, z0 + d
    if side == "S": x, z = x0 + 5 + 10 * idx, z1 - 3.5
    elif side == "N": x, z = x0 + 5 + 10 * idx, z0 + 3.5
    elif side == "W": x, z = x0 + 3.5, z0 + 5 + 10 * idx
    else: x, z = x1 - 3.5, z0 + 5 + 10 * idx
    light("Point", x, None, z, (255, 168, 96), brightness, rng, shadows=shadows, flicker=flicker, name=name, h=h)

def build_lights():
    # five cottage windows (not all), two with shadows
    window_light("C_T0_W1", "S", 0, shadows=True)
    window_light("C_T1_W1", "S", 1)
    window_light("C_T1_E2", "S", 2, shadows=True)
    window_light("C_T2_E1", "S", 0)
    window_light("C_T0_E1", "S", 0, flicker="slow")
    # the Anchor: sign lamp (outside the street door, on the sign bracket) and one lamp in the bar
    light("Point", -1.2 - 2.1, None, -49.0, (255, 176, 100), 0.7, 15, shadows=True, flicker="slow", name="PubSignLamp", h=8.8)
    light("Point", 8.0, None, -50.0, (255, 160, 90), 0.45, 15, name="PubBarLamp", h=10.0)
    # guttering harbour lamp on the quay at the foot of the street, a dying lamp at the top of the street
    light("Point", -3.2, None, 72.0, (255, 182, 112), 0.8, 24, shadows=True, flicker="dying", name="HarbourLamp", h=12.6)
    light("Point", -3.2, None, -168.0, (255, 175, 105), 0.45, 18, flicker="dying", name="TopLamp", h=12.6)
    # the dying lighthouse: weak narrow beam sweeping slowly over the sea, never over the village
    light("Spot", 178.0, None, 214.0, (255, 236, 200), 1.3, 280, shadows=False, angle=16, face=(-0.7, -0.05, 0.7), name="LighthouseBeam", h=52.0,
          sweep=dict(center=222, arc=38, period=46, tilt=0.06))

def build_sounds():
    S = lambda n, x, z, y=None: sounds.append(dict(name=n, x=x, y=y, z=z))
    for x in (-70, 0, 60): S("Snd_Waves", x, 142, 4)
    S("Snd_Waves", 120, 163, 6); S("Snd_Waves", -140, 150, 6)
    for x, z in ((-100, -170), (0, -186), (110, -150), (-170, 20), (170, 20)): S("Snd_Wind", x, z, 40)
    S("Snd_Wind", 150, 150, 22)
    S("Snd_Gulls_Distant", -170, 146, 26); S("Snd_Gulls_Distant", 150, 186, 30); S("Snd_Gulls_Distant", 0, 150, 30)
    S("Snd_Rigging", -6, 104, 20); S("Snd_Rigging", 13, 90, 14)
    S("Snd_PubSign", -3.3, -49, None)
    S("Snd_Lighthouse", 178, 214, 52)

def build_fog():
    def F(name, x, z, w, d, y=2.0, r=1.2, lt=14, sp=1.6, sz=20, tr=0.9, col=(70, 78, 86), acc=(1.2, 0.1, 0.5), grow=1.6, spread=40):
        emitters.append(dict(name=name, x=x, y=y, z=z, size=(w, 1, d), r=r, lt=lt, sp=sp, sz=sz, tr=tr, col=col, acc=acc, grow=grow, spread=spread))
    F("Fog_Bed1", -50, 100, 60, 30); F("Fog_Bed2", 20, 112, 50, 24); F("Fog_Bed3", 50, 96, 30, 20)
    F("Fog_Quay1", -50, 76, 50, 8); F("Fog_Quay2", 50, 76, 40, 8); F("Fog_Lane", -9, -30, 12, 40, y=1.5, r=0.8, sz=16)
    F("Fog_Shed", -112, 134, 40, 10); F("Fog_Headland", 140, 140, 40, 40)
    # fine spray at the harbour mouth, far from the play area (over the sea wall)
    for nm, x in (("Spray_Mouth1", -40), ("Spray_Mouth2", 10), ("Spray_Mouth3", 56)):
        emitters.append(dict(name=nm, x=x, y=6.0, z=141.0, size=(14, 1, 4), r=3.0, lt=2.4, sp=9, sz=3.0, tr=0.55, col=(190, 200, 210), acc=(0.6, -2.5, 1.2), grow=2.2, spread=35))

# ---------------------------------------------------------------- hill, sky, boundary
def build_boundary():
    # wooded hill: two deliberate rows beyond the playable edge, staggered, seated on the boundary banks
    for row, (z, step, off) in enumerate(((-199.0, 26.0, 0.0), (-213.0, 34.0, 12.0))):
        x = -228.0 + off
        k = 0
        while x < 228:
            put("Tree_Bent", x, z, (k * 137) % 360, tag="Tree"); x += step; k += 1
    for side, sx in (("W", -1), ("E", 1)):
        for row, (xx, step, off) in enumerate(((199.0, 36.0, 0.0), (213.0, 44.0, 14.0))):
            z = -190.0 + off
            k = 0
            while z < 60:
                put("Tree_Bent", sx * xx, z, (k * 91 + row * 40) % 360, tag="Tree"); z += step; k += 1
    # cliff-top rocks outside the west edge and along the south coast
    for i, (x, z) in enumerate(((-196, 40), (-198, 110), (-200, -40), (-120, 154), (-60, 156), (150, 192), (200, 120), (198, 20))):
        put("Rock_L", x, z, (i * 53) % 360, "ground", None, 1.0 + 0.2 * (i % 3), "Prop")
    put("Sky_Cloud", 0, 0, 0, "abs", -12.0, tag="Sky")
    put("Sky_Ring", 0, 0, 0, "abs", 0.0, tag="Sky")

def build_all():
    placements.clear(); lights.clear(); sounds.clear(); emitters.clear()
    build_houses(); build_runs(); build_quay(); build_plan_placements(); build_lore(); build_lights(); build_sounds(); build_fog(); build_boundary()
    return placements, lights, sounds, emitters

if __name__ == "__main__":
    pl, li, so, em = build_all()
    from collections import Counter
    c = Counter(p["asset"] for p in pl)
    print(len(pl), "placements,", len(c), "unique assets;", len(li), "lights;", len(so), "sounds;", len(em), "emitters")
    for k, v in sorted(c.items()): print(f"  {k}: {v}")
