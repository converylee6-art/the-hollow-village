#!/usr/bin/env python3
"""
In-map concept shots at night. Assembles the Phase 3 placement list (plan/layout_placements.py) from the per-asset .blend files
(Village/blender/scenes/<group>/<Asset>.blend), builds a stand-in terrain from the same terrain spec the Luau builder uses,
adds the plan's lights, a thin sea fog and the lighthouse beam, and renders six camera shots to renders/concept_<n>_<name>.png.
Usage: python build_concept.py [shot numbers...]       (QUICK=1 for small fast previews)
"""
import sys, math, random, json, time, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plan"))
from village_lib import *
from village_lib import _obj_from_bm, _link
from hollow_lib import _world, _light, _camera
import layout_placements as LP
import make_plan as plan
import hollow_terrain as HT
from mathutils import Vector, noise

SCN = SCENES
_lib = {}

def load_asset(name):
    if name in _lib: return _lib[name]
    cands = list(SCN.glob(f"*/{name}.blend"))
    if not cands:
        print("MISSING blend for", name); _lib[name] = []; return []
    with bpy.data.libraries.load(str(cands[0]), link=False) as (src, dst):
        dst.objects = [o for o in src.objects if not o.endswith("_COL") and not o.startswith("Rig")]
    objs = []
    for o in dst.objects:
        if o is None or o.type != 'MESH': continue
        if o.name.startswith("Rig") or o.name.endswith("_COL"): continue
        o.parent = None
        o.hide_render = True; o.hide_viewport = True
        objs.append(o)
    _lib[name] = objs
    return objs

_count = {}
def place(name, x, y, z=0.0, rot=0.0, scale=1.0):
    tpl = load_asset(name)
    if not tpl: return None
    root = bpy.data.objects.new(f"{name}_{_count.get(name, 0)}", None); _link(root)
    _count[name] = _count.get(name, 0) + 1
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (scale,) * 3
    for o in tpl:
        inst = bpy.data.objects.new(o.name, o.data); _link(inst)
        inst.parent = root
        inst.matrix_parent_inverse = Matrix.Identity(4)
        inst.location = o.location; inst.rotation_euler = o.rotation_euler; inst.scale = o.scale
    return root

TERR = plan.TERRAIN
HALF = plan.HALF
def hz(x, z): return HT.sample(TERR, x, z, HALF)[0]

# ---------------------------------------------------------------- terrain stand-in (plan Z -> Blender -Y)
TMAT = {"Mud": "mud", "Grass": "grass", "LeafyGrass": "grass", "Ground": "ground", "Rock": "rock", "Slate": "slate", "Cobblestone": "cobble",
        "Pavement": "slate", "Concrete": "cobble", "Sand": "sand"}
_tm = {}
def tmat(k):
    if k in _tm: return _tm[k]
    spec = dict(mud=M.mud, grass=make_material("t_grass", color=(0.025, 0.04, 0.02, 1), rough=0.95), ground=make_material("t_ground", color=(0.05, 0.04, 0.03, 1), rough=0.95),
                rock=M.rock, slate=M.ashlar_dark, cobble=M.stone_wet, sand=make_material("t_sand", color=(0.06, 0.055, 0.045, 1), rough=0.9))[k]
    _tm[k] = spec
    return spec

def build_terrain():
    res = 4; ext = TERR["Extent"]
    n = int(2 * ext / res)
    bm = bmesh.new()
    grid = []
    H = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            x, z = -ext + i * res, -ext + j * res
            h, top, land = HT.sample(TERR, x, z, HALF)
            H[i][j] = (h, top)
            row.append(bm.verts.new((x, -z, h)))
        grid.append(row)
    keys = ["mud", "grass", "ground", "rock", "slate", "cobble", "sand"]
    for i in range(n):
        for j in range(n):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            h, top = H[i][j]
            slope = max(abs(H[i + 1][j][0] - h), abs(H[i][j + 1][0] - h)) / res
            k = TMAT.get(top, "ground")
            if slope > 0.75 and h > -2: k = "rock"
            f.material_index = keys.index(k)
    bm.normal_update()
    uv_box(bm, 12.0)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new("Terrain"); bm.to_mesh(me); bm.free()
    for k in keys: me.materials.append(tmat(k))
    o = bpy.data.objects.new("Terrain", me); _link(o)
    # sea: a dark glossy plane at sea level over the whole south
    sea = box("Sea", (2 * ext, 2 * ext, 0.2), (0, 0, -3.3), make_material("t_sea", color=(0.004, 0.008, 0.012, 1), rough=0.12), bevel=0, uv_scale=40)
    sea.name = "Sea"
    # the channel behind the kerb holds a thin sheet of water (-2.2)
    box("ChannelWater", (160, 8, 0.1), (-12, -128, -2.3), make_material("t_sea", color=(0.004, 0.008, 0.012, 1), rough=0.12), bevel=0, uv_scale=20)
    return o

def assemble():
    reset()
    sc = bpy.context.scene
    build_terrain()
    placements, lights, sounds, emitters = LP.build_all()
    for p in placements:
        a = p["asset"]
        if a in ("Sky_Cloud",): continue
        x, z = p["x"], p["z"]
        gy = hz(x, z)
        if p["mode"] == "abs": zz = p["y"]
        elif p["mode"] == "groundoff": zz = gy + p["y"]
        else: zz = gy - 0.05
        place(a, x, -z, zz, p["yaw"], p["scale"])
    # lights: the plan's lights, scaled to Cycles watts
    bl = []
    for l in lights:
        x, z = l["x"], l["z"]
        y = l["y"] if l["y"] is not None else hz(x, z) + l["h"]
        col = tuple(c / 255 for c in l["color"])
        if l["kind"] == "Spot":
            f = l["face"]
            tgt = (x + f[0] * 200, -z - f[2] * 200 * -1, y + f[1] * 200)
            s = _light(l["name"], 'SPOT', (x, -z, y), 90000, col, target=(x + f[0] * 200, -(z + f[2] * 200), y - 8), shadow_soft=1.0)
            s.data.spot_size = math.radians(24); s.data.spot_blend = 0.5
            bl.append(s)
        else:
            watts = 650 * l["brightness"] * (l["range"] / 16) ** 1.2
            bl.append(_light(l["name"], 'POINT', (x, -z, y), watts, col, shadow_soft=0.8))
    # world: near-black cloud sky + a thin sea fog
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.028, 0.04, 1); bg.inputs[1].default_value = 1.0
    vol = nt.nodes.new("ShaderNodeVolumeScatter"); vol.inputs["Density"].default_value = 0.0035; vol.inputs["Anisotropy"].default_value = 0.5
    vol.inputs["Color"].default_value = (0.42, 0.5, 0.56, 1)
    nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    amb = _light("cloud_ambient", 'AREA', (0, 0, 260), 700000, (0.45, 0.52, 0.62), size=520, target=(0, 0, 0)); amb.data.shadow_soft_size = 200
    sc.cycles.samples = int(os.environ.get("CSAMPLES", 32)); sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    if os.environ.get('QUICK') == '1':
        sc.cycles.samples = 8; sc.render.resolution_x, sc.render.resolution_y = 640, 360
    sc.view_settings.look = 'AgX - Base Contrast'; sc.view_settings.exposure = 1.2
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name in ("Terrain", "Sea", "ChannelWater"): o.hide_render = False
    # instances were created from hidden templates: unhide the instances
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.parent is not None: o.hide_render = False
    bpy.context.view_layer.update()

# plan (x, z, height above ground) -> Blender
def B(x, z, h=0.0): return (x, -z, hz(x, z) + h)

SHOTS = [
    ("quay_and_market_hall", B(-8, 101, 10), B(48, 46, 14), 70),
    ("trawler_breach", B(-62, 93, 9), B(-6, 108, 10), 60),
    ("main_street_climb", B(-9, 77, 6), B(-9, -40, 10), 50),
    ("the_anchor_yard", B(62, -30, 6), B(30, -50, 8), 60),
    ("boat_sheds_and_net_lofts", B(-88, 72, 12), B(-125, 100, 8), 62),
    ("lifeboat_station_and_beam", B(56, 90, 10), B(120, 125, 16), 62),
    ("birdseye", (0, 330, 330), (0, -20, 0), 62),
]

def render_shots(ids=None):
    sc = bpy.context.scene
    for i, (nm, loc, tgt, fov) in enumerate(SHOTS, 1):
        if ids and i not in ids: continue
        cam = _camera(f"cam{i}", loc, tgt, fov); sc.camera = cam
        if nm == "birdseye":
            for o in bpy.data.objects:
                if o.name.startswith("LighthouseBeam"): o.hide_render = True      # the beam lamp is a point source seen end-on from above
            for n in sc.world.node_tree.nodes:
                if n.type == 'VOLUME_SCATTER': n.inputs["Density"].default_value = 0.0006
            sc.render.resolution_x, sc.render.resolution_y = 1280, 1100
            sc.view_settings.exposure = 1.8
        sc.render.filepath = str(RENDERS / f"concept_{i}_{nm}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[concept {i} {nm}] {time.time() - t:.0f}s")
        bpy.data.objects.remove(cam)

if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] if sys.argv[1:] else None
    assemble()
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / "concept_map.blend"), relative_remap=True)
    render_shots(ids)
