#!/usr/bin/env python3
"""
Writes Village/VillageBuilder.luau: a header and the CONFIG table (every layout number, generated from the approved plan in
make_plan.py + layout_placements.py and the asset bounds in renders/bounds.json), followed by the generic engine
(hollow_builder_engine.luau).   Run:  python3 make_builder.py
"""
import json, math
from pathlib import Path
import make_plan as P
import layout_placements as LP

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "VillageBuilder.luau"

def lua(v, ind=0):
    pad = "\t" * ind
    if v is None: return "nil"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)):
        if isinstance(v, float):
            r = round(v, 3)
            return str(int(r)) if r == int(r) else repr(r)
        return str(v)
    if isinstance(v, str):
        if v.startswith("@"): return v[1:]
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(lua(x, ind) for x in v) + " }"
    if isinstance(v, dict):
        items = []
        for k, x in v.items():
            key = k if k.isidentifier() else f'["{k}"]'
            items.append(f"{key} = {lua(x, ind + 1)}")
        one = "{ " + ", ".join(items) + " }"
        if len(one) < 150: return one
        return "{\n" + ",\n".join(pad + "\t" + it for it in items) + ",\n" + pad + "}"
    raise TypeError(type(v))

def rows(name, lst, ind=1):
    pad = "\t" * ind
    body = ",\n".join(pad + "\t" + lua(x, ind + 1) for x in lst)
    return f"{pad}{name} = {{\n{body},\n{pad}}},\n"

def mat_fix(o):
    """terrain material names -> raw Luau enum expressions"""
    if isinstance(o, dict):
        return {k: (f"@Enum.Material.{v}" if k in ("Top", "Material", "BaseTop", "BaseSub", "LandSub", "SteepMaterial") and isinstance(v, str) else mat_fix(v)) for k, v in o.items()}
    if isinstance(o, list): return [mat_fix(x) for x in o]
    return o

def markers():
    out = []
    for m in P.m.markers:
        t, note = m["type"], m["note"]
        mid = note.split()[0] if t in ("Obelisk", "Altar", "Pallet", "Vault", "ExitGate") else f"{t[:2].upper()}{sum(1 for o in out if o['t'] == t) + 1}"
        a = {}
        for k, v in m["extra"].items():
            if k == "OutDir": a[k] = list(v)
            elif k in ("GapWidth", "Width", "Radius"): a[k] = v
        if t == "Altar": a.update(Radius=6, Headroom=16)
        if t == "SurvivorSpawn": a["Count"] = 4
        mode, y = "ground", None
        out.append(dict(t=t, id=mid, x=m["x"], z=m["z"], f=m["facing"], m=mode, y=y, n=note, a=a))
    return out

def main():
    pl, li, so, em = LP.build_all()
    import os
    bounds = json.loads(Path(os.environ.get("BOUNDS", ROOT / "renders" / "bounds.json")).read_text())
    used = sorted(set(p["asset"] for p in pl))
    missing = [a for a in used if a not in bounds]
    assert not missing, f"no bounds for {missing}"
    B = {a: dict(lo=bounds[a]["lo"], hi=bounds[a]["hi"], tris=bounds[a]["tris"]) for a in sorted(bounds)}
    P_rows = [dict(a=p["asset"], x=p["x"], z=p["z"], r=p["yaw"], m=p["mode"], y=p["y"], s=p["scale"], t=p["tag"]) for p in pl]
    L_rows = []
    for l in li:
        r = dict(n=l["name"], k=l["kind"], x=round(l["x"], 2), y=None if l["y"] is None else round(l["y"], 2), z=round(l["z"], 2),
                 c=list(l["color"]), b=l["brightness"], r=l["range"], sh=l["shadows"], fl=l["flicker"], h=l["h"])
        if l["angle"]: r["angle"] = l["angle"]
        if l["face"]: r["face"] = [round(v, 3) for v in l["face"]]
        if l["sweep"]: r["sw"] = l["sweep"]
        L_rows.append(r)
    S_rows = [dict(n=s["name"], x=s["x"], y=s["y"], z=s["z"]) for s in so]
    E_rows = [dict(n=e["name"], x=e["x"], y=e["y"], z=e["z"], size=list(e["size"]), r=e["r"], lt=e["lt"], sp=e["sp"], sz=e["sz"], tr=e["tr"], col=list(e["col"]),
                   acc=f"@Vector3.new({e['acc'][0]}, {e['acc'][1]}, {e['acc'][2]})", grow=e["grow"], spread=e["spread"]) for e in em]
    M_rows = markers()
    shadows = sum(1 for l in li if l["shadows"])
    assert 4 <= shadows <= 6, shadows
    T = mat_fix(P.TERRAIN)
    T["WaterCuts"] = []; T["Streaks"] = []
    T["Barriers"] = [dict(Name=b["Name"], X=b["X"], Z=b["Z"], W=b["W"], D=b["D"], H=b["H"]) for b in P.TERRAIN["Barriers"]]
    head = f'''--[[
	VillageBuilder.luau  -  Saltmarsh Harbour, The Hollow
	Run ONCE from the Roblox Studio command bar (or paste into a Script and run in Studio).

	Before running:
	  1. Import every FBX from Village/fbx/ into ServerStorage.VillageKit, each as a Model named after its file
	     (Asset Manager > Bulk Import, scale 1). The builder never touches the kit; it clones from it.
	  2. Make sure workspace.VillageMap does not exist (the builder aborts if it does).

	What it does (generated from Village/plan/make_plan.py + layout_placements.py via make_builder.py):
	  1 safety        aborts if the map exists, or if the map region already holds terrain (unless CONFIG.OverwriteTerrain = true)
	  2 terrain       Mud harbour bed with Ground / Rock patches, Slate and Cobblestone quays and lanes, Pavement main street,
	                  four terraces and graded bands of Grass up the hill (all under 12 degrees), a Water channel behind a kerb,
	                  sea cliffs, sea (terrain Water) beyond the sea wall, steep wooded-hill boundary, invisible barriers
	  3 placement     {len(P_rows)} models seated on the ground (raycast, 0.05 into the surface)
	  4 markers       {len(M_rows)} invisible anchored parts in VillageMap.Markers, tagged Marker_<Type>
	  5 lighting      every value in CONFIG.Lighting / Atmosphere / Sky / ColorCorrection
	  6 lights        {len(L_rows)} dim lights, {shadows} with shadows, flicker script, a slow sweep for the lighthouse beam
	  7 weather       sea fog (camera-following wisps + {len([e for e in E_rows if e['n'].startswith('Fog')])} low fog banks) and {len([e for e in E_rows if e['n'].startswith('Spray')])} spray emitters, under 300 particles
	  8 sound anchors empty Attachments named Snd_*
	  9 report        printed to the Output window

	Coordinates: X = east, Z = south (plan Z), Y up. Harbour bed Y = 0, quay Y = 8, top terrace Y = 24.5. 1 Blender unit = 1 stud.
	Generated - edit the plan scripts and re-run make_builder.py rather than editing the tables by hand (hand edits work too;
	every number is in CONFIG).
]]

'''
    cfg = []
    cfg.append("local CONFIG = {\n")
    cfg.append('\tMapName = "VillageMap",\n\tKitName = "VillageKit",\n')
    cfg.append(f"\tHalf = {P.HALF},                      -- playable half-size (380 x 380)\n")
    cfg.append("\tIceY = 0,                            -- unused in this map (engine option)\n")
    cfg.append("\tOverwriteTerrain = false,            -- true = build terrain even if the region already has some\n")
    cfg.append("\tSeatDepth = 0.05,                    -- models sit this far into the surface\n")
    cfg.append("\tSeatWarn = 0.3,                      -- report (and lift terrain) when a footprint is this uneven\n")
    cfg.append("\tFootingMaterial = Enum.Material.Slate,\n")
    cfg.append("\tSmallPropSize = 6,                   -- props smaller than this cast no shadow\n")
    cfg.append('\tFootprintTags = {},                  -- every module sits on flat terrace pads, so each is seated at its own pivot\n')
    cfg.append('\tRemoveParts = { "RigGround" },       -- render-only parts in the kit\n')
    cfg.append("\tBoundaryWallOffset = 2,\n\tBoundaryWallHeight = 160,\n")
    cfg.append("\tVisibleBudget = 6000,\n\tMaxShadowLights = 6,\n\tLightScale = 1.0,                    -- multiply every light (lean darker, never brighter for screenshots)\n")
    cfg.append("\tMarkerSizes = { Obelisk = Vector3.new(7, 6, 7), Altar = Vector3.new(12, 16, 12), Default = Vector3.new(4, 1, 4) },\n")
    cfg.append("\tClearBoxes = { Altar = Vector3.new(12, 16, 12), Obelisk = Vector3.new(7, 6, 7), ExitGate = Vector3.new(22, 20, 22) },\n")
    cfg.append('''	Lighting = {
		ClockTime = 0,
		Brightness = 0.6,
		ExposureCompensation = -0.3,
		Ambient = Color3.fromRGB(14, 16, 20),
		OutdoorAmbient = Color3.fromRGB(26, 30, 36),
		EnvironmentDiffuseScale = 0.3,
		EnvironmentSpecularScale = 0.5,                 -- wet stone catches a little light
		GlobalShadows = true,
		ShadowSoftness = 0.3,
	},
	Atmosphere = {
		Density = 0.45,
		Offset = 0,
		Color = Color3.fromRGB(64, 72, 80),
		Decay = Color3.fromRGB(38, 44, 52),
		Glare = 0,
		Haze = 2.4,
	},
	Sky = {                                   -- no moon, no stars; the Sky_Cloud dome mesh is the near-black cloud ceiling
		CelestialBodiesShown = false,
		StarCount = 0,
		SunAngularSize = 0,
		MoonAngularSize = 0,
	},
	ColorCorrection = {                       -- slight desaturation, cold blue-green tint, a little extra contrast
		Saturation = -0.2,
		Contrast = 0.15,
		Brightness = -0.03,
		TintColor = Color3.fromRGB(205, 224, 228),
	},
	Weather = {                               -- sea fog: big slow wisps near the camera + the low banks in Layout.Emitters
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = Color3.fromRGB(70, 78, 86),
		Transparency = 0.9,
		FlakeSize = 9,
		CameraVolume = Vector3.new(90, 2, 90),
		CameraHeight = 6,
		CameraRate = 6,
		CameraLifetime = 12,
		FallSpeed = 0.6,
		Wind = Vector3.new(1.4, 0.05, 0.5),
		GustRate = 1,
		GustLifetime = 10,
		GustSpeed = 1.5,
		MaxAlive = 300,
	},
''')
    cfg.append("\tBounds = {   -- visible-geometry bounds of each kit asset in Blender coordinates (lo/hi), plus triangles\n")
    for a, b in B.items():
        cfg.append(f"\t\t{a} = {lua(b)},\n")
    cfg.append("\t},\n")
    cfg.append("\tTerrain = " + lua(T, 1) + ",\n")
    cfg.append("\tLayout = {\n")
    cfg.append(rows("Placements", P_rows, 2))
    cfg.append(rows("Markers", M_rows, 2))
    cfg.append(rows("Lights", L_rows, 2))
    cfg.append(rows("Sounds", S_rows, 2))
    cfg.append(rows("Emitters", E_rows, 2))
    cfg.append("\t},\n}\n\n")
    engine = (HERE / "hollow_builder_engine.luau").read_text()
    OUT.write_text(head + "".join(cfg) + engine)
    print(f"wrote {OUT.name}: {len(P_rows)} placements, {len(M_rows)} markers, {len(L_rows)} lights ({shadows} shadowed), "
          f"{len(S_rows)} sounds, {len(E_rows)} emitters, {OUT.stat().st_size // 1024} KB")

if __name__ == "__main__":
    main()
