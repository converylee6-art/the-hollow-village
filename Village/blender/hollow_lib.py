"""
icecamp_lib.py - shared modelling, material, snow, render and export helpers for
Grayling Lake Ice Camp (The Hollow). Runs under the `bpy` Python module (Blender 5.2).

Units: 1 Blender unit = 1 Roblox stud. Z is up inside Blender; the FBX exporter converts
to Y-up for Roblox. Every asset is built with its base on Z = 0 and its footprint centred
on X = 0, Y = 0, so the pivot is the base centre.

Public API (what the asset scripts use):
    reset()                                  fresh empty scene
    box(name, size, loc, mat, bevel=..)      bevelled box, loc is the BOTTOM centre
    cyl(name, r, h, loc, mat, ..)            cylinder, loc is the BOTTOM centre
    tube(name, r_out, r_in, h, loc, mat)     hollow pipe
    prism(name, profile_xz, y0, y1, mat)     closed 2D profile (x,z) extruded along Y
    poly_slab(name, pts_xy, z0, h, mat)      planar polygon extruded up
    plank_run(..)                            row of bevelled planks (walls, decks)
    snow_cap(name, x0,y0,x1,y1, surface, ..) lumpy wind-blown snow on any surface
    snow_drift(name, loc, rx, ry, h, ..)     drift against walls / on hoods
    join(objs, name)                         join into one mesh
    M.<name>                                 material presets (see MATS)
    col_boxes(asset, boxes)                  <Asset>_COL proxy mesh
    finish_asset(name, parts, col, ..)       root empty, tri counts, FBX, renders, manifest
"""
import bpy, bmesh, math, json, os, time
from mathutils import Vector, Matrix, noise
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # IceCamp/
TEX = ROOT / "textures"
FBX = ROOT / "fbx"
RENDERS = ROOT / "renders"
SCENES = ROOT / "blender" / "scenes"
for d in (FBX, RENDERS, SCENES): d.mkdir(parents=True, exist_ok=True)
MANIFEST = RENDERS / "manifest.json"

RENDER_SIZE = (800, 600)
SAMPLES = int(os.environ.get('SAMPLES', 32))
CLAY_SAMPLES = int(os.environ.get('CLAY_SAMPLES', 24))

# =============================================================================
# scene
# =============================================================================
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 2          # several builders share 4 cores
    sc.render.resolution_x, sc.render.resolution_y = RENDER_SIZE
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    _mat_cache.clear()
    return sc

def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj

def _obj_from_bm(name, bm, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    _link(obj)
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return obj

# =============================================================================
# UV helpers (box projection in stud units, so textures tile at world scale)
# =============================================================================
def uv_box(bm, scale=4.0, faces=None, offset=(0, 0)):
    """box-project UVs: 1 texture tile = `scale` studs"""
    uv = bm.loops.layers.uv.verify()
    for f in (faces or bm.faces):
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 0:   u, v = co.y * (1 if n.x > 0 else -1), co.z
            elif ax == 1: u, v = co.x * (-1 if n.y > 0 else 1), co.z
            else:         u, v = co.x, co.y * (1 if n.z > 0 else -1)
            l[uv].uv = (u / scale + offset[0], v / scale + offset[1])

def uv_strip(bm, faces, strip, scale=2.0):
    """map faces into one horizontal strip (0..7) of the 8-strip trim sheet"""
    uv = bm.loops.layers.uv.verify()
    v0 = 1 - (strip + 1) / 8 + 0.01; v1 = 1 - strip / 8 - 0.01
    for f in faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            u = (co.y if ax == 0 else co.x) / scale
            w = (co.z if ax != 2 else co.y) / scale
            l[uv].uv = (u, v0 + (w % 1.0) * (v1 - v0))

def auto_smooth(bm, angle=35.0):
    """smooth faces, mark edges sharp above the angle (works with Blender 4.1+ shading)"""
    a = math.radians(angle)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0) < a
        else:
            e.smooth = False

# =============================================================================
# primitives (all placed by BOTTOM centre)
# =============================================================================
def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.06, segments=2, rot=0.0, uv_scale=4.0,
        uv_strip_idx=None, tilt=(0, 0), pivot='bottom'):
    """pivot='bottom': loc is the bottom centre (rotations happen about it). pivot='center': loc is the box centre."""
    w, d, h = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    zoff = 0.5 if pivot == 'bottom' else 0.0
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, (v.co.z + zoff) * h))
    if bevel > 0:
        b = min(bevel, min(w, d, h) * 0.3)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=segments, profile=0.7, affect='EDGES')
    rm = Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Rotation(math.radians(tilt[0]), 4, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 4, 'Y')
    for v in bm.verts:
        v.co = rm @ v.co + Vector(loc)
    bm.normal_update()
    if uv_strip_idx is not None: uv_strip(bm, bm.faces, uv_strip_idx, uv_scale)
    else: uv_box(bm, uv_scale)
    auto_smooth(bm, 40)
    return _obj_from_bm(name, bm, mat)

def cyl(name, r, h, loc=(0, 0, 0), mat=None, segs=16, rot=(0, 0, 0), r2=None, uv_scale=4.0, uv_strip_idx=None, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    rm = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    for v in bm.verts:
        v.co = rm @ (v.co + Vector((0, 0, h / 2))) + Vector(loc)
    bm.normal_update()
    if uv_strip_idx is not None: uv_strip(bm, bm.faces, uv_strip_idx, uv_scale)
    else: uv_box(bm, uv_scale)
    auto_smooth(bm, 50)
    return _obj_from_bm(name, bm, mat)

def tube(name, r_out, r_in, h, loc=(0, 0, 0), mat=None, segs=16, rot=(0, 0, 0), uv_strip_idx=None):
    bm = bmesh.new()
    ring_o = [bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), 0)) for a in [2 * math.pi * i / segs for i in range(segs)]]
    ring_i = [bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), 0)) for a in [2 * math.pi * i / segs for i in range(segs)]]
    top_o = [bm.verts.new((v.co.x, v.co.y, h)) for v in ring_o]
    top_i = [bm.verts.new((v.co.x, v.co.y, h)) for v in ring_i]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring_o[i], ring_o[j], top_o[j], top_o[i]))
        bm.faces.new((ring_i[j], ring_i[i], top_i[i], top_i[j]))
        bm.faces.new((ring_o[j], ring_o[i], ring_i[i], ring_i[j]))
        bm.faces.new((top_o[i], top_o[j], top_i[j], top_i[i]))
    rm = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    for v in bm.verts: v.co = rm @ v.co + Vector(loc)
    bm.normal_update()
    if uv_strip_idx is not None: uv_strip(bm, bm.faces, uv_strip_idx)
    else: uv_box(bm, 2.0)
    auto_smooth(bm, 50)
    return _obj_from_bm(name, bm, mat)

def prism(name, profile, y0, y1, mat=None, loc=(0, 0, 0), rot=0.0, uv_scale=4.0, bevel=0.0, uv_strip_idx=None):
    """closed (x,z) profile extruded from y0 to y1"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in profile]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    verts = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=verts, vec=(0, y1 - y0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.7, affect='EDGES')
    rm = Matrix.Rotation(math.radians(rot), 4, 'Z')
    for v in bm.verts: v.co = rm @ v.co + Vector(loc)
    bm.normal_update()
    if uv_strip_idx is not None: uv_strip(bm, bm.faces, uv_strip_idx, uv_scale)
    else: uv_box(bm, uv_scale)
    auto_smooth(bm, 40)
    return _obj_from_bm(name, bm, mat)

def poly_slab(name, pts, z0, h, mat=None, uv_scale=4.0, bevel=0.0):
    """planar polygon (x,y) extruded from z0 up by h"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.z > 0: bmesh.ops.reverse_faces(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    verts = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=verts, vec=(0, 0, h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.7, affect='EDGES')
    bm.normal_update()
    uv_box(bm, uv_scale)
    auto_smooth(bm, 40)
    return _obj_from_bm(name, bm, mat)

def plank_run(name, start, direction, length, count, plank_w, plank_t, mat, gap=0.08, bevel=0.03, up=(0, 0, 1), uv_scale=4.0, jitter=0.0, seed=1):
    """`count` planks side by side. start = bottom-centre of the first plank's near end, direction = plank long axis,
    up = stacking axis. Vertical stacking (up=Z) gives siding boards; horizontal stacking gives decking. One joined object."""
    import random
    d = Vector(direction).normalized(); u = Vector(up).normalized()
    rot = math.degrees(math.atan2(d.y, d.x))
    rnd = random.Random(seed)
    objs = []
    for i in range(count):
        c = Vector(start) + u * (i * (plank_w + gap)) + d * (length / 2)
        jl = length * (1 - jitter * rnd.random())
        size = (jl, plank_t, plank_w) if abs(u.z) > 0.5 else (jl, plank_w, plank_t)
        objs.append(box(f"{name}_{i}", size, (c.x, c.y, c.z), mat, bevel=bevel, rot=rot, uv_scale=uv_scale))
    return join(objs, name)

def join(objs, name):
    objs = [o for o in objs if o is not None]
    if not objs:
        print("join: nothing to join for", name); return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name; o.data.name = name
    return o

def mirror_x(obj, name):
    me = obj.data.copy(); o = bpy.data.objects.new(name, me); _link(o)
    for v in me.vertices: v.co.x = -v.co.x
    me.flip_normals()
    return o

def instance(obj, name, loc=(0, 0, 0), rot=0.0, scale=1.0):
    o = bpy.data.objects.new(name, obj.data); _link(o)
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rot)); o.scale = (scale,) * 3
    return o

def apply_transforms(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# =============================================================================
# snow
# =============================================================================
def _fbm(p, octaves=4):
    return noise.fractal(p, 0.55, 2.0, octaves)   # (-1..1) approx

def snow_cap(name, x0, y0, x1, y1, surface=None, thickness=0.6, res=18, droop=0.5, wind=(1.0, 0.3), seed=0.0,
             edge_fade=0.6, mask=None, mat=None, scale=1.0, fade_x=True, fade_y=True, period_x=None):
    """Lumpy wind-swept snow build-up over the rectangle x0..x1, y0..y1.
    surface(x, y) -> z of the thing the snow sits on (default flat z=0).
    droop: how far the snow curls down over the edges. mask(x, y) -> 0..1 thins the snow where it returns 0.
    Produces a closed shell (solidified) so it reads as real volume from every side."""
    mat = mat or M.snow
    surface = surface or (lambda x, y: 0.0)
    bm = bmesh.new()
    nx = max(2, int(res * (x1 - x0) / max(x1 - x0, y1 - y0)))
    ny = max(2, int(res * (y1 - y0) / max(x1 - x0, y1 - y0)))
    grid = [[None] * (ny + 1) for _ in range(nx + 1)]
    w = Vector((wind[0], wind[1])).normalized()
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx, j / ny
            x, y = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
            # anisotropic lumps: stretched along the wind
            if period_x:   # noise periodic along X so adjacent modules tile seamlessly
                a = 2 * math.pi * x / period_x
                n1 = _fbm(Vector((math.cos(a) * 1.2 + seed, math.sin(a) * 1.2, y * 0.3 * scale)), 3)
                n2 = _fbm(Vector((math.cos(a) * 3.0, math.sin(a) * 3.0 + seed, y * 1.3 * scale)), 2)
            else:
                px = x * w.x + y * w.y; py = -x * w.y + y * w.x
                n1 = _fbm(Vector((px * 0.25 * scale + seed, py * 0.9 * scale, seed * 3.1)), 3)
                n2 = _fbm(Vector((x * 1.3 * scale, y * 1.3 * scale, seed + 7)), 2)
            cands = ([u, 1 - u] if fade_x else []) + ([v, 1 - v] if fade_y else [])
            ex = (min(cands) * 2) if cands else 1.0       # 0 at edge, 1 at centre (only on the fading axes)
            fade = min(1.0, ex / edge_fade) if edge_fade > 0 else 1.0
            m = mask(x, y) if mask else 1.0
            t = thickness * (0.7 + 0.4 * n1 + 0.15 * n2) * (0.35 + 0.65 * fade) * m
            z = surface(x, y) + max(t, 0.05) - droop * (1 - fade) ** 2
            grid[i][j] = bm.verts.new((x, y, z))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-max(thickness * 0.9, 0.3))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv_box(bm, 10.0)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = True
    return _obj_from_bm(name, bm, mat, smooth=True)

def snow_drift(name, loc, rx, ry, h, seed=0.0, res=14, mat=None, skew=(0.0, 0.0), surface=None):
    """A soft drift mound (half ellipsoid with noise), bottom at loc.z, used against walls, on hoods, at skids."""
    mat = mat or M.snow
    bm = bmesh.new()
    rings = res // 2; segs = res
    centre = bm.verts.new((loc[0] + skew[0] * 0.3, loc[1] + skew[1] * 0.3, loc[2] + h * (1 + 0.25 * _fbm(Vector((seed, seed, 0)), 2))))
    prev = None
    for r in range(1, rings + 1):
        t = r / rings
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            nz = _fbm(Vector((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, t * 2)), 3)
            rr = (1 + 0.12 * nz)
            x = loc[0] + math.cos(a) * rx * t * rr + skew[0] * (1 - t) * 0.3
            y = loc[1] + math.sin(a) * ry * t * rr + skew[1] * (1 - t) * 0.3
            z = loc[2] + h * math.sqrt(max(0.0, 1 - t * t)) * (1 + 0.15 * nz) * (0.75 + 0.25 * (1 - t))
            if surface: z = max(z, surface(x, y))
            if r == rings: z = (surface(x, y) if surface else loc[2]) - 0.05
            ring.append(bm.verts.new((x, y, z)))
        if prev is None:
            for s in range(segs): bm.faces.new((centre, ring[s], ring[(s + 1) % segs]))
        else:
            for s in range(segs): bm.faces.new((prev[s], ring[s], ring[(s + 1) % segs], prev[(s + 1) % segs]))
        prev = ring
    bm.faces.new(list(reversed(prev)))   # underside
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv_box(bm, 10.0)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = True
    return _obj_from_bm(name, bm, mat, smooth=True)

# =============================================================================
# materials
# =============================================================================
_mat_cache = {}

def _img(name):
    p = TEX / name
    if not p.exists(): return None
    key = str(p)
    for im in bpy.data.images:
        if im.filepath == key: return im
    im = bpy.data.images.load(key); im.filepath = key
    return im

def make_material(name, texset=None, color=(0.8, 0.8, 0.8, 1), rough=0.6, metal=0.0, tint=(1, 1, 1, 1),
                  emission=None, alpha=False, transmission=0.0, normal_strength=1.0, backface=False, ior=1.45):
    key = (name, texset, color, rough, metal, tint, emission, alpha, transmission)
    if key in _mat_cache: return _mat_cache[key]
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["IOR"].default_value = ior
    if transmission: bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission:
        bsdf.inputs["Emission Color"].default_value = emission[0]
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    if texset:
        tc = nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
        def tex(suffix, colorspace='sRGB', loc=(-600, 0)):
            im = _img(f"{texset}_{suffix}.png")
            if im is None: return None
            n = nodes.new("ShaderNodeTexImage"); n.image = im; n.location = loc
            n.image.colorspace_settings.name = colorspace
            links.new(tc.outputs["UV"], n.inputs["Vector"])
            return n
        c = tex("color", 'sRGB', (-600, 300))
        if c:
            mix = nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.location = (-300, 300)
            mix.inputs[0].default_value = 1.0
            links.new(c.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = tint
            links.new(mix.outputs[2], bsdf.inputs["Base Color"])
            if alpha:
                links.new(c.outputs["Alpha"], bsdf.inputs["Alpha"])
                mat.blend_method = 'HASHED' if hasattr(mat, "blend_method") else None
        r = tex("rough", 'Non-Color', (-600, 0))
        if r: links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
        m = tex("metal", 'Non-Color', (-600, -300))
        if m: links.new(m.outputs["Color"], bsdf.inputs["Metallic"])
        n = tex("normal", 'Non-Color', (-600, -600))
        if n:
            nm = nodes.new("ShaderNodeNormalMap"); nm.location = (-300, -600); nm.inputs["Strength"].default_value = normal_strength
            links.new(n.outputs["Color"], nm.inputs["Color"]); links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    mat.use_backface_culling = not backface and not alpha
    _mat_cache[key] = mat
    return mat

class _Mats:
    """material presets; each attribute builds lazily so reset() can clear the cache"""
    def __getattr__(self, n):
        spec = MATS[n]
        return make_material(n, **spec)

MATS = dict(
    wood=dict(texset="wood_planks"),
    wood_dark=dict(texset="wood_planks", tint=(0.55, 0.5, 0.45, 1)),
    wood_grey=dict(texset="wood_planks", tint=(0.6, 0.62, 0.65, 1)),
    plywood=dict(texset="plywood"),
    plywood_painted=dict(texset="plywood", tint=(0.35, 0.45, 0.6, 1)),
    plywood_red=dict(texset="plywood", tint=(0.6, 0.25, 0.2, 1)),
    corrugated=dict(texset="corrugated_metal"),
    corrugated_green=dict(texset="corrugated_metal", tint=(0.5, 0.7, 0.55, 1)),
    paint_oxide=dict(texset="paint_oxide"),
    paint_green=dict(texset="paint_green"),
    paint_blue=dict(texset="paint_blue"),
    snow=dict(texset="snow", normal_strength=0.6),
    ice=dict(texset="ice_black", normal_strength=0.8),
    ice_slab=dict(color=(0.28, 0.4, 0.55, 1), rough=0.12, transmission=0.7, ior=1.31),
    rock=dict(texset="rock"),
    canvas=dict(texset="canvas", backface=True),
    trim=dict(texset="trim_props"),
    bark=dict(texset="bark"),
    birch=dict(texset="birch"),
    spruce=dict(texset="spruce_branch", alpha=True, backface=True),
    roof=dict(texset="roof_shingle"),
    glass=dict(color=(0.08, 0.1, 0.12, 1), rough=0.25, metal=0.0, transmission=0.0, ior=1.5),
    glass_warm=dict(color=(0.9, 0.6, 0.3, 1), emission=((1.0, 0.62, 0.3, 1), 6.0)),
    lantern_glass=dict(color=(1, 0.75, 0.45, 1), emission=((1.0, 0.72, 0.4, 1), 14.0)),
    metal_dark=dict(color=(0.12, 0.12, 0.13, 1), rough=0.45, metal=0.9),
    metal_galv=dict(color=(0.55, 0.58, 0.6, 1), rough=0.4, metal=1.0),
    rubber=dict(color=(0.05, 0.05, 0.05, 1), rough=0.85),
    chrome=dict(color=(0.8, 0.8, 0.8, 1), rough=0.2, metal=1.0),
    plastic_white=dict(color=(0.85, 0.87, 0.9, 1), rough=0.5),
    fabric_dark=dict(color=(0.12, 0.13, 0.15, 1), rough=0.95),
    headlight=dict(color=(0.7, 0.8, 0.9, 1), emission=((0.75, 0.85, 1.0, 1), 25.0)),
    headlight_off=dict(color=(0.5, 0.55, 0.6, 1), rough=0.15, metal=0.3),
    taillight=dict(color=(0.5, 0.05, 0.05, 1), rough=0.15),
    water=dict(color=(0.01, 0.015, 0.02, 1), rough=0.05),
    stone_purple=dict(color=(0.25, 0.1, 0.4, 1), rough=0.5, emission=((0.4, 0.15, 0.9, 1), 1.5)),
    iron=dict(texset="trim_props"),
    sky=dict(texset="sky_storm", emission=((1, 1, 1, 1), 0.3)),
    clay=dict(color=(0.6, 0.6, 0.6, 1), rough=0.8),
)
M = _Mats()

# trim sheet strips
T_RUBBER, T_GALV, T_ORANGE, T_BRASS, T_ROPE, T_RED, T_RUST, T_WHITE = range(8)

# =============================================================================
# collision proxies
# =============================================================================
def col_boxes(asset, boxes):
    """boxes: list of (center_xyz, size_xyz, rot_deg). Returns one mesh named <asset>_COL."""
    bm = bmesh.new()
    for c, s, r in boxes:
        g = bmesh.ops.create_cube(bm, size=1.0)
        vs = g["verts"]
        rm = Matrix.Rotation(math.radians(r), 4, 'Z')
        for v in vs:
            v.co = rm @ Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + Vector(c)
    bm.normal_update()
    o = _obj_from_bm(f"{asset}_COL", bm, None)
    o.display_type = 'WIRE'; o.hide_render = True
    return o

# =============================================================================
# analysis
# =============================================================================
def tri_count(obj):
    me = obj.data
    return sum(len(p.vertices) - 2 for p in me.polygons)

def bbox(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi

# =============================================================================
# render rig
# =============================================================================
def _world(color, strength, image=None):
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = color; bg.inputs[1].default_value = strength

def _light(name, kind, loc, energy, color=(1, 1, 1), size=2.0, target=None, shadow_soft=1.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = shadow_soft
    if kind == 'SPOT': ld.spot_size = math.radians(70)
    o = bpy.data.objects.new(name, ld); _link(o); o.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc)
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

def _camera(name, loc, target, fov=38):
    cd = bpy.data.cameras.new(name); cd.angle = math.radians(fov)
    cd.clip_end = 5000
    o = bpy.data.objects.new(name, cd); _link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

def _frame_camera(lo, hi, azimuth, elevation, fov=38, pad=1.25):
    c = (lo + hi) / 2
    ext = hi - lo
    radius = max(ext.length / 2, 1.0)
    dist = radius * pad / math.tan(math.radians(fov) / 2)
    a = math.radians(azimuth); e = math.radians(elevation)
    loc = c + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist
    return _camera("Cam", loc, c, fov)

def _render(path, samples):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)

def render_views(name, parts, ground=True, ground_mat=None, views=None, rig="night", out=RENDERS, extra_lights=None, cam_fov=38, ground_z=0.0):
    """renders front-3/4, back-3/4, top in night lighting plus one clay render.
    Returns the list of PNG paths. Temporary rig objects are removed afterwards."""
    sc = bpy.context.scene
    lo, hi = bbox(parts)
    c = (lo + hi) / 2; ext = hi - lo
    temp = []
    gsize = max(ext.x, ext.y) * 3 + 20
    if ground:
        g = cyl("RigGround", gsize / 2, 0.2, (c.x, c.y, ground_z - 0.2), ground_mat or M.snow, segs=48, uv_scale=10)
        temp.append(g)
    views = views or [("front", -35, 22), ("back", 145, 24), ("top", -60, 72)]
    # scale reference: a 5-stud post (survivor height) with 1-stud bands, front-left of the asset
    px, py = lo.x - 1.5, lo.y - 1.5
    temp.append(cyl("RigRefPost", 0.25, 5.0, (px, py, ground_z), M.plastic_white, segs=10))
    for k in range(5):
        temp.append(cyl(f"RigRefBand{k}", 0.27, 0.5, (px, py, ground_z + k * 1.0 + (0.5 if k % 2 == 0 else 0.0)), M.trim, segs=10, uv_strip_idx=T_RED))
    temp.append(cyl("RigRefTop", 0.6, 0.15, (px, py, ground_z + 5.0), M.trim, segs=12, uv_strip_idx=T_RED))
    quick = os.environ.get("QUICK") == "1"
    if quick: views = views[:1]
    radius = max(ext.length / 2, 2.0)
    paths = []
    # ---- night rig
    _world((0.02, 0.03, 0.05, 1), 0.35)
    k = _light("Key", 'AREA', (c.x - radius * 1.2, c.y - radius * 1.6, hi.z + radius * 0.9), 900 * radius ** 1.3, (1.0, 0.72, 0.45), size=radius * 0.8, target=c)
    r = _light("Rim", 'AREA', (c.x + radius * 1.5, c.y + radius * 1.3, hi.z + radius * 1.1), 700 * radius ** 1.3, (0.45, 0.6, 1.0), size=radius * 1.2, target=c)
    t = _light("Top", 'AREA', (c.x, c.y, hi.z + radius * 2.2), 250 * radius ** 1.3, (0.6, 0.7, 0.95), size=radius * 2.5, target=c)
    temp += [k, r, t]
    if extra_lights:
        for spec in extra_lights: temp.append(_light(**spec))
    for vname, az, el in views:
        cam = _frame_camera(lo, hi, az, el, cam_fov); sc.camera = cam
        p = out / f"{name}_{vname}.png"; _render(p, 12 if quick else SAMPLES); paths.append(p)
        bpy.data.objects.remove(cam)
    # ---- clay rig
    for o in (k, r, t): o.hide_render = True
    _world((0.55, 0.55, 0.55, 1), 0.6)
    ck = _light("ClayKey", 'AREA', (c.x - radius * 1.5, c.y - radius * 1.5, hi.z + radius * 1.5), 1600 * radius ** 1.3, (1, 1, 1), size=radius, target=c)
    cf = _light("ClayFill", 'AREA', (c.x + radius * 2, c.y - radius * 0.5, hi.z + radius * 0.5), 500 * radius ** 1.3, (1, 1, 1), size=radius * 2, target=c)
    temp += [ck, cf]
    bpy.context.view_layer.material_override = M.clay
    cam = _frame_camera(lo, hi, -35, 22, cam_fov); sc.camera = cam
    p = out / f"{name}_clay.png"; _render(p, CLAY_SAMPLES); paths.append(p)
    bpy.context.view_layer.material_override = None
    bpy.data.objects.remove(cam)
    for o in temp: bpy.data.objects.remove(o)
    return paths

# =============================================================================
# export + manifest
# =============================================================================
def _load_manifest():
    if MANIFEST.exists():
        try: return json.loads(MANIFEST.read_text())
        except Exception: return {}
    return {}

def export_fbx(name, parts, col=None):
    """root empty named `name`, parts parented under it, FBX with only those objects."""
    root = bpy.data.objects.new(name, None); _link(root)
    objs = [p for p in parts if p is not None] + ([col] if col else [])
    for o in objs:
        o.parent = root
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = root
    path = FBX / f"{name}.fbx"
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', global_scale=1.0,
                             axis_forward='-Z', axis_up='Y', object_types={'EMPTY', 'MESH'},
                             mesh_smooth_type='FACE', use_mesh_modifiers=True, path_mode='RELATIVE',
                             add_leaf_bones=False, bake_anim=False)
    return path

def finish_asset(name, parts, col=None, render=True, ground=True, notes="", collision_note="", ground_mat=None,
                 views=None, extra_lights=None, cam_fov=38, save_blend=None, ground_z=0.0):
    """tri counts, pivot check, renders, FBX, manifest entry. Returns the manifest entry."""
    parts = [p for p in parts if p is not None]
    bpy.context.view_layer.update()
    lo, hi = bbox(parts)
    tris = {p.name: tri_count(p) for p in parts}
    total = sum(tris.values())
    over = [n for n, t in tris.items() if t > 10000]
    warn = []
    if over: warn.append(f"parts over 10k tris: {over}")
    if abs(lo.z) > 0.15: warn.append(f"base not at z=0 (lo.z={lo.z:.2f})")
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    if abs(cx) > 0.6 or abs(cy) > 0.6: warn.append(f"footprint not centred (cx={cx:.2f}, cy={cy:.2f})")
    t0 = time.time()
    if os.environ.get("RENDER") == "0": render = False
    renders = render_views(name, parts, ground=ground, ground_mat=ground_mat, views=views, extra_lights=extra_lights, cam_fov=cam_fov, ground_z=ground_z) if render else []
    fbx = export_fbx(name, parts, col)
    entry = dict(name=name, tris=total, parts=tris, size=[round(hi.x - lo.x, 2), round(hi.y - lo.y, 2), round(hi.z - lo.z, 2)],
                 lo=[round(lo.x, 3), round(lo.y, 3), round(lo.z, 3)], hi=[round(hi.x, 3), round(hi.y, 3), round(hi.z, 3)],
                 fbx=str(fbx.relative_to(ROOT)), renders=[str(Path(r).relative_to(ROOT)) for r in renders],
                 collision=(col.name if col else "box collision per part") + ((" - " + collision_note) if collision_note else ""),
                 notes=notes, warnings=warn, render_seconds=round(time.time() - t0, 1))
    man = _load_manifest()
    if not renders and name in man and man[name].get("renders"):   # no-render pass keeps the earlier render list
        entry["renders"] = man[name]["renders"]; entry["render_seconds"] = man[name].get("render_seconds", 0)
    man[name] = entry
    MANIFEST.write_text(json.dumps(man, indent=1))
    print(f"[{name}] tris={total} size={entry['size']} warn={warn} t={entry['render_seconds']}s")
    if save_blend:
        (SCENES / save_blend).mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / save_blend / f"{name}.blend"), relative_remap=True)
    return entry

def clear_asset(root_name):
    """remove the finished asset (root + children) so the next one starts clean in the same session"""
    root = bpy.data.objects.get(root_name)
    if root:
        for ch in list(root.children): bpy.data.objects.remove(ch, do_unlink=True)
        bpy.data.objects.remove(root, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type in ('MESH', 'LIGHT', 'CAMERA', 'EMPTY'): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0: bpy.data.meshes.remove(me)

# =============================================================================
# lofts (hulls, tyres, tapered bodies)
# =============================================================================
def loft(name, rings, mat=None, cap_start=True, cap_end=True, closed_rings=True, smooth=True, uv_scale=4.0):
    """rings: list of equal-length point lists. Faces bridge consecutive rings. Returns a mesh object."""
    bm = bmesh.new()
    vrings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vrings, vrings[1:]):
        rng = range(n) if closed_rings else range(n - 1)
        for i in rng:
            j = (i + 1) % n
            try: bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError: pass
    if cap_start and closed_rings:
        try: bm.faces.new(list(reversed(vrings[0])))
        except ValueError: pass
    if cap_end and closed_rings:
        try: bm.faces.new(vrings[-1])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uv_box(bm, uv_scale)
    if smooth: auto_smooth(bm, 50)
    return _obj_from_bm(name, bm, mat, smooth=smooth)

def torus(name, R, r, loc=(0, 0, 0), mat=None, segs=24, rings=12, axis='y', squash=1.0):
    """tyre-like torus; axis = the axle direction; loc is the centre"""
    rings_pts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for j in range(rings):
            b = 2 * math.pi * j / rings
            rad = R + r * math.cos(b)
            w = r * math.sin(b) * squash
            if axis == 'y':   p = (rad * math.cos(a), w, rad * math.sin(a))
            elif axis == 'x': p = (w, rad * math.cos(a), rad * math.sin(a))
            else:             p = (rad * math.cos(a), rad * math.sin(a), w)
            ring.append((p[0] + loc[0], p[1] + loc[1], p[2] + loc[2]))
        rings_pts.append(ring)
    rings_pts.append(rings_pts[0])
    return loft(name, rings_pts, mat, cap_start=False, cap_end=False)

def wheel(name, loc, R=1.3, width=0.9, axis='y', rim_mat=None, tyre_mat=None, hub=True):
    """tyre torus + rim disc + hub cap. loc = wheel centre"""
    tyre = torus(f"{name}_tyre", R - 0.35, 0.38, loc, tyre_mat or M.rubber, segs=28, rings=10, axis=axis, squash=width / 0.76)
    rot = (0, 0, 0) if axis == 'z' else ((90, 0, 0) if axis == 'y' else (0, 90, 0))
    off = Vector((0, 0, 0))
    if axis == 'y': base = (loc[0], loc[1] - width * 0.45, loc[2])
    elif axis == 'x': base = (loc[0] - width * 0.45, loc[1], loc[2])
    else: base = (loc[0], loc[1], loc[2] - width * 0.45)
    rim = cyl(f"{name}_rim", R - 0.45, width * 0.9, base, rim_mat or M.metal_galv, segs=20, rot=rot)
    parts = [tyre, rim]
    if hub:
        parts.append(cyl(f"{name}_hub", 0.35, width * 1.1, (loc[0], loc[1] - width * 0.55, loc[2]) if axis == 'y' else base, M.chrome, segs=12, rot=rot))
    return join(parts, name)

def segment(name, p0, p1, r, mat=None, segs=6, uv_strip_idx=None):
    """a cylinder from p0 to p1 (world points), built at the origin then placed, so rotation is about p0"""
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    c = cyl(name, r, d.length + 0.02, (0, 0, 0), mat, segs=segs, uv_strip_idx=uv_strip_idx)
    c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    c.location = p0
    apply_transforms([c])
    return c
