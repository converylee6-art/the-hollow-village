#!/usr/bin/env python3
"""
hollow_plan.py - shared Phase 1 toolkit for The Hollow maps.

A map is described as data (a Map object): ground zones, features (buildings with rooms, walls, fences,
hedges, vehicles, trees, props), markers, loops and sightlines. This module turns that into:
  * layout_plan.svg (+ PNG via render_png.js), markers.csv, PLAN.md, AUDIT.md
  * checks: counts, obelisk spacing and 3-gen clusters, altar clear space (radius 6, headroom 16, flat floor,
    tall rooms only indoors), obelisk boxes, gate pads, pallet gaps measured by 2D raycasts, vaults sitting
    in a wall, killer/survivor spawn spacing, traversal times by A* over the obstacle map, sightlines.

Coordinates: Roblox studs, X = east, Z = south (down on the drawing). Facing in compass degrees:
0 = north (-Z), 90 = east (+X), 180 = south (+Z), 270 = west (-X).
"""
import math, csv, heapq
from pathlib import Path

# ============================================================================ geometry
def fwd(deg):
    r = math.radians(deg)
    return (round(math.sin(r), 4), 0, round(-math.cos(r), 4))

def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])

def seg_dist(p, a, b):
    ax, az = a; bx, bz = b; px, pz = p
    dx, dz = bx - ax, bz - az
    t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz + 1e-9)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))

def poly_dist(p, pl, closed=False):
    pts = list(pl) + ([pl[0]] if closed else [])
    return min(seg_dist(p, a, b) for a, b in zip(pts, pts[1:]))

def inside(p, poly):
    x, z = p; ins = False
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): ins = not ins
    return ins

def rot_pts(cx, cz, w, d, rot):
    """corners of a w (along local X) x d (along local Z) rectangle, rotated by `rot` degrees (yaw, like Roblox
    CFrame.Angles(0, rad, 0): +X turns toward -Z for positive angles)"""
    r = math.radians(rot); c, s = math.cos(r), math.sin(r)
    out = []
    for dx, dz in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        out.append((cx + dx * c + dz * s, cz - dx * s + dz * c))
    return out

def rect_dist(p, cx, cz, w, d, rot=0.0):
    r = math.radians(rot); x, z = p[0] - cx, p[1] - cz
    c, s = math.cos(r), math.sin(r)
    lx, lz = x * c - z * s, x * s + z * c
    ex, ez = max(abs(lx) - w / 2, 0), max(abs(lz) - d / 2, 0)
    return math.hypot(ex, ez)

def ray_seg(o, d, a, b):
    """distance along ray o + t*d to segment a-b, or None"""
    ex, ez = b[0] - a[0], b[1] - a[1]
    den = d[0] * ez - d[1] * ex
    if abs(den) < 1e-9: return None
    t = ((a[0] - o[0]) * ez - (a[1] - o[1]) * ex) / den
    u = ((a[0] - o[0]) * d[1] - (a[1] - o[1]) * d[0]) / den
    if t >= 0 and 0 <= u <= 1: return t
    return None

# ============================================================================ features
class Feature:
    """kind: building | wall | fence | hedge | vehicle | tree | prop | ridge | heap | water | floor
    shape: rect (cx, cz, w, d, rot) | line (pts, width) | circle (cx, cz, r)
    height: top height above the ground; canopy: overhead radius for trees (headroom)
    solid: blocks movement and pallets; see: blocks sight; ceiling: interior ceiling height for buildings"""
    def __init__(self, name, kind, shape, geom, height=8.0, solid=True, see=True, ceiling=None, canopy=0.0,
                 label=None, color=None, rooms=None, notes="", asset=None, open_sides=None):
        self.name, self.kind, self.shape, self.geom = name, kind, shape, geom
        self.height, self.solid, self.see, self.ceiling, self.canopy = height, solid, see, ceiling, canopy
        self.label, self.color, self.rooms, self.notes, self.asset = label, color, rooms or [], notes, asset
        self.open_sides = open_sides

    def dist(self, p):
        if self.shape == "rect": return rect_dist(p, *self.geom)
        if self.shape == "line":
            pts, w = self.geom
            return max(0.0, poly_dist(p, pts) - w / 2)
        if self.shape == "circle":
            cx, cz, r = self.geom
            return max(0.0, math.hypot(p[0] - cx, p[1] - cz) - r)
        if self.shape == "poly":
            return 0.0 if inside(p, self.geom) else poly_dist(p, self.geom, closed=True)
        raise ValueError(self.shape)

    def contains(self, p):
        if self.shape == "rect": return rect_dist(p, *self.geom) == 0
        if self.shape == "poly": return inside(p, self.geom)
        return False

    def segments(self):
        """outline segments for 2D raycasts"""
        if self.shape == "rect":
            c = rot_pts(*self.geom); return list(zip(c, c[1:] + c[:1]))
        if self.shape == "poly":
            c = self.geom; return list(zip(c, c[1:] + c[:1]))
        if self.shape == "line":
            pts, w = self.geom; segs = []
            for a, b in zip(pts, pts[1:]):
                L = dist(a, b); nx, nz = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2
                segs += [((a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz)), ((a[0] - nx, a[1] - nz), (b[0] - nx, b[1] - nz)),
                         ((a[0] + nx, a[1] + nz), (a[0] - nx, a[1] - nz)), ((b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz))]
            return segs
        if self.shape == "circle":
            cx, cz, r = self.geom; n = 12
            c = [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            return list(zip(c, c[1:] + c[:1]))
        return []

def Rect(name, kind, cx, cz, w, d, rot=0.0, **kw): return Feature(name, kind, "rect", (cx, cz, w, d, rot), **kw)
def Line(name, kind, pts, width=1.0, **kw): return Feature(name, kind, "line", (pts, width), **kw)
def Circle(name, kind, cx, cz, r, **kw): return Feature(name, kind, "circle", (cx, cz, r), **kw)
def Poly(name, kind, pts, **kw): return Feature(name, kind, "poly", pts, **kw)

# ============================================================================ the map
class Map:
    def __init__(self, name, title, half=190, grid=10, speed=18.4):
        self.name, self.title, self.half, self.grid, self.speed = name, title, half, grid, speed
        self.zones = []        # (name, poly, fill, label)
        self.features = []
        self.markers = []      # dict(type, x, z, facing, note, extra, inside)
        self.loops = []        # (name, strength, poly, notes)
        self.dead = []         # (name, poly, notes)
        self.sightlines = []   # (a, b, note)
        self.labels = []       # (x, z, text, size)
        self.routes = {}       # name -> (start, goal)
        self.height_fn = lambda x, z: 0.0
        self.rules = {}
        self.notes = []

    def add(self, f): self.features.append(f); return f
    def mk(self, t, x, z, facing, note, **extra):
        self.markers.append(dict(type=t, x=x, z=z, facing=facing, note=note, extra=extra)); return self.markers[-1]
    def by_type(self, t): return [m for m in self.markers if m["type"] == t]
    def feature(self, name): return next(f for f in self.features if f.name == name)

    # ------------------------------------------------------------------ clear-space tests
    def building_at(self, p):
        for f in self.features:
            if f.kind == "building" and f.contains(p): return f
        return None

    def clearance(self, p, radius, headroom, flat_tol=0.35, allow_indoor=True, ignore=()):
        """conflicts for a clear cylinder of `radius` and `headroom` at p"""
        c = []
        b = self.building_at(p)
        if b:
            if not allow_indoor: c.append(f"inside {b.name}")
            elif (b.ceiling or 0) < headroom: c.append(f"ceiling of {b.name} is {b.ceiling} (< {headroom})")
            # inside: distance to the outer walls
            if b.shape == "rect":
                cx, cz, w, d, rot = b.geom
                r = math.radians(rot); x, z = p[0] - cx, p[1] - cz
                lx, lz = x * math.cos(r) - z * math.sin(r), x * math.sin(r) + z * math.cos(r)
                wall = min(w / 2 - abs(lx), d / 2 - abs(lz))
                if wall < radius: c.append(f"{b.name} outer wall {wall:.1f} away")
        for f in self.features:
            if f is b or f.name in ignore or f.kind in ("floor", "zone"): continue
            if f.kind == "building":
                if f.dist(p) < radius: c.append(f.name)
                continue
            if f.kind in ("room",):
                continue
            reach = radius + (f.canopy if f.height >= headroom else 0) if f.kind == "tree" else radius
            if f.kind == "tree" and f.canopy: reach = radius + f.canopy
            if (f.solid or f.kind == "tree") and f.dist(p) < reach: c.append(f.name)
        # flat floor
        hs = [self.height_fn(p[0] + radius * math.cos(a), p[1] + radius * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]]
        hs.append(self.height_fn(*p))
        if max(hs) - min(hs) > flat_tol: c.append(f"floor not flat ({max(hs) - min(hs):.2f} studs over r{radius})")
        return sorted(set(c))

    def marker_clear(self, m, radius):
        ign = set(m["extra"].get("ignore", []))
        out = []
        for o in self.markers:
            if o is m or o["type"] in ("Locker", "Chest"): continue
            rr = {"Obelisk": 5, "Altar": 6, "ExitGate": 15.5, "HatchSpawn": 4.3, "Pallet": 3.5, "Vault": 3.5, "KillerSpawn": 3, "SurvivorSpawn": 3}[o["type"]]
            if dist((m["x"], m["z"]), (o["x"], o["z"])) < radius + rr: out.append(f"{o['type']} {o['note'].split()[0]}")
        return out

    # ------------------------------------------------------------------ 2D raycast for pallet gaps
    def raycast(self, o, d, maxd=30, ignore=()):
        best, who = maxd, None
        for f in self.features:
            if not f.solid or f.name in ignore or f.kind in ("floor", "room"): continue
            if f.contains(o) and f.kind != "building": continue
            for a, b in f.segments():
                t = ray_seg(o, d, a, b)
                if t is not None and t < best: best, who = t, f.name
        return best, who

    def pallet_gap(self, m):
        fx, _, fz = fwd(m["facing"])
        lat = (-fz, fx)
        o = (m["x"], m["z"])
        ign = set(m["extra"].get("ignore", []))
        t1, w1 = self.raycast(o, lat, ignore=ign)
        t2, w2 = self.raycast(o, (-lat[0], -lat[1]), ignore=ign)
        return t1 + t2, w1, w2

    # ------------------------------------------------------------------ traversal (A* on a 2-stud grid)
    def blocked_grid(self, cell=2.0, clearance=1.5):
        n = int(2 * self.half / cell)
        grid = [[False] * n for _ in range(n)]
        solids = [f for f in self.features if f.solid and f.kind not in ("floor", "room")]
        for i in range(n):
            for j in range(n):
                x = -self.half + (i + 0.5) * cell; z = -self.half + (j + 0.5) * cell
                for f in solids:
                    if f.kind == "building":
                        if f.dist((x, z)) < clearance and not getattr(f, "walkable", False): grid[i][j] = True; break
                    elif f.dist((x, z)) < clearance: grid[i][j] = True; break
        return grid, n, cell

    def astar(self, grid, n, cell, a, b):
        def idx(p): return (min(n - 1, max(0, int((p[0] + self.half) / cell))), min(n - 1, max(0, int((p[1] + self.half) / cell))))
        s, g = idx(a), idx(b)
        def free(c): return not grid[c[0]][c[1]]
        for c in (s, g):
            if not free(c): grid[c[0]][c[1]] = False
        openh = [(0, s)]; cost = {s: 0}
        while openh:
            _, cur = heapq.heappop(openh)
            if cur == g: return cost[cur] * cell
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dz == 0: continue
                    nb = (cur[0] + dx, cur[1] + dz)
                    if not (0 <= nb[0] < n and 0 <= nb[1] < n) or not free(nb): continue
                    nc = cost[cur] + (1.4142 if dx and dz else 1.0)
                    if nc < cost.get(nb, 1e18):
                        cost[nb] = nc
                        heapq.heappush(openh, (nc + math.hypot(g[0] - nb[0], g[1] - nb[1]), nb))
        return None

    # ------------------------------------------------------------------ all checks
    def checks(self):
        out = []; fails = []
        R = self.rules
        def chk(ok, text):
            out.append(("OK   " if ok else "FAIL ") + text)
            if not ok: fails.append(text)
        counts = {}
        for m in self.markers: counts[m["type"]] = counts.get(m["type"], 0) + 1
        for t, (lo, hi) in R["counts"].items():
            c = counts.get(t, 0); chk(lo <= c <= hi, f"{t}: {c} (rule {lo}-{hi})")
        ob = [(m["x"], m["z"]) for m in self.by_type("Obelisk")]
        worst = min(dist(a, b) for i, a in enumerate(ob) for b in ob[i + 1:])
        chk(worst >= R.get("obelisk_min", 70), f"Obelisk minimum spacing {worst:.0f} studs (rule >= {R.get('obelisk_min', 70)})")
        tri = [(a, b, c) for i, a in enumerate(ob) for j, b in enumerate(ob[i + 1:], i + 1) for c in ob[j + 1:]
               if dist(a, b) < 120 and dist(b, c) < 120 and dist(a, c) < 120]
        chk(not tri, f"No 3-obelisk cluster (three obelisks all within 120 of each other): {len(tri)} found")
        for m in self.by_type("Obelisk"):
            c = self.clearance((m["x"], m["z"]), 5.0, 10, flat_tol=0.6) + self.marker_clear(m, 5.0)
            chk(not c, f"Obelisk {m['note'].split()[0]} 7x6x7 clear box{': ' + ', '.join(c) if c else ''}")
        al = [(m["x"], m["z"]) for m in self.by_type("Altar")]
        cl = max(sum(1 for b in al if dist(a, b) <= 40) for a in al)
        chk(cl <= 3, f"Altars: at most {cl} within 40 studs of any altar, itself included (rule <= 3)")
        for m in self.by_type("Altar"):
            c = self.clearance((m["x"], m["z"]), R.get("altar_radius", 6), R.get("altar_headroom", 16)) + self.marker_clear(m, 6.0)
            chk(not c, f"Altar {m['note'].split()[0]} radius-6 / 16-headroom clear space on flat floor{': ' + ', '.join(c) if c else ''}")
        gates = self.by_type("ExitGate")
        if len(gates) == 2:
            dg = dist((gates[0]["x"], gates[0]["z"]), (gates[1]["x"], gates[1]["z"]))
            chk(dg >= 200, f"Exit gates {dg:.0f} studs apart (rule >= 200)")
        for g in gates:
            c = []
            for f in self.features:
                if f.kind in ("floor", "room") or f.name in g["extra"].get("ignore", []): continue
                if f.solid and rect_dist((f.geom[0], f.geom[1]) if f.shape in ("rect", "circle") else f.geom[0][0], g["x"], g["z"], 22, 22) == 0 and f.dist((g["x"], g["z"])) < 11:
                    c.append(f.name)
            hs = [self.height_fn(g["x"] + dx, g["z"] + dz) for dx in (-11, 0, 11) for dz in (-11, 0, 11)]
            if max(hs) - min(hs) > 0.4: c.append(f"pad not flat ({max(hs) - min(hs):.2f})")
            chk(not c, f"ExitGate {g['note'].split()[0]} 22x22 flat clear pad{': ' + ', '.join(c) if c else ''}")
        for m in self.by_type("HatchSpawn"):
            c = self.clearance((m["x"], m["z"]), 3.0, 6, flat_tol=0.3) + self.marker_clear(m, 3.0)
            chk(not c, f"HatchSpawn {m['note'][:28]} 6x6 flat clear pad{': ' + ', '.join(c) if c else ''}")
        for m in self.by_type("Pallet"):
            gap, w1, w2 = self.pallet_gap(m)
            want = m["extra"]["GapWidth"]
            ok = abs(gap - want) <= 1.0 and 6.0 <= gap <= 8.5
            chk(ok, f"Pallet {m['note'].split()[0]} gap measured {gap:.1f} (declared {want}) between {w1} and {w2}")
        for m in self.by_type("Vault"):
            near = [f for f in self.features if f.solid and f.kind not in ("floor", "room") and f.dist((m["x"], m["z"])) < 1.2]
            near += [f for f in self.features if f.kind == "building" and f.shape == "rect" and abs(rect_dist((m["x"], m["z"]), *f.geom)) < 1.2]
            chk(bool(near), f"Vault {m['note'].split()[0]} sits in {', '.join(sorted(set(f.name for f in near))) or 'NOTHING'}")
        ks = self.by_type("KillerSpawn")[0]
        dks = min(dist((ks["x"], ks["z"]), o) for o in ob)
        chk(dks > 20, f"Killer spawn {dks:.0f} studs from the nearest obelisk")
        ss = [dist((ks["x"], ks["z"]), (m["x"], m["z"])) for m in self.by_type("SurvivorSpawn")]
        chk(min(ss) > 120, "Survivor spawns from the killer spawn: " + ", ".join(f"{d:.0f}" for d in ss))
        # traversal
        grid, n, cell = self.blocked_grid()
        self.route_results = {}
        for name, (a, b) in self.routes.items():
            L = self.astar([row[:] for row in grid], n, cell, a, b)
            self.route_results[name] = L
            if L: out.append(f"INFO Route {name}: {L:.0f} studs = {L / self.speed:.0f} s at {self.speed} studs/s")
        # sightlines
        for a, b, note in self.sightlines:
            L = dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            best = L; who = None
            for f in self.features:
                if not f.see or f.kind in ("floor", "room") or f.height < 5: continue
                for s1, s2 in f.segments():
                    t = ray_seg(a, d, s1, s2)
                    if t is not None and 0.5 < t < best: best, who = t, f.name
            out.append(f"INFO Sightline {note}: open for {best:.0f} of {L:.0f} studs" + (f" (cut by {who})" if who else ""))
        return out, fails, counts

    # ------------------------------------------------------------------ outputs
    def write_csv(self, path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["type", "x", "z", "facing", "extra"])
            for m in self.markers:
                fx, _, fz = fwd(m["facing"])
                ex = [f"fwd={fx},0,{fz}"]
                for k, v in m["extra"].items():
                    if k in ("ignore", "y", "mode"): continue
                    if isinstance(v, (tuple, list)): v = ",".join(str(c) for c in v)
                    ex.append(f"{k}={v}")
                ex.append("note=" + m["note"].replace(",", ";"))
                w.writerow([m["type"], m["x"], m["z"], m["facing"], ";".join(ex)])

    def marker_table(self):
        rows = ["| # | Type | X | Z | Facing | Forward (x, z) | Extra | Where |", "|---|---|---|---|---|---|---|---|"]
        for i, m in enumerate(self.markers, 1):
            fx, _, fz = fwd(m["facing"])
            ex = "; ".join(f"{k}={','.join(str(c) for c in v) if isinstance(v, (tuple, list)) else v}" for k, v in m["extra"].items() if k not in ("ignore", "y", "mode"))
            rows.append(f"| {i} | {m['type']} | {m['x']} | {m['z']} | {m['facing']} | ({fx}, {fz}) | {ex} | {m['note']} |")
        return "\n".join(rows)

    # ------------------------------------------------------------------ SVG
    COL = dict(bg="#0f1218", text="#e6e9ef", note="#c9d4e6", grid="#ffffff",
               obelisk="#8b3fd9", altar="#d4262e", pallet="#f08a24", vault="#43c46a", gate="#f2d64b", hatch="#2fd3e0",
               locker="#a9743a", chest="#d7b56d", killer="#ff3b3b", surv="#4f8ef7", strong="#f04d4d", medium="#f0b84d", weak="#8fa0b8")
    KIND = dict(building="#7a5a40", wall="#9a6a52", fence="#b8b8c0", hedge="#2f5a33", vehicle="#5c6672", tree="#355a3e",
                prop="#8a7a60", heap="#2a2a2e", room="none", floor="#30343c", water="#0a1420", ridge="#8fa6c4")

    def svg(self, path, legend_extra=(), px=3.0):
        H = self.half; M = 70; T = 70; LW = 460; C = self.COL
        X = lambda x: M + (x + H) * px
        Y = lambda z: T + M + (z + H) * px
        P = lambda pts: " ".join(f"{X(x):.1f},{Y(z):.1f}" for x, z in pts)
        W = M * 2 + 2 * H * px + LW; HH = T + M * 2 + 2 * H * px + 40
        s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{HH:.0f}" viewBox="0 0 {W:.0f} {HH:.0f}" font-family="Helvetica, Arial, sans-serif">',
             f'<rect width="{W}" height="{HH}" fill="{C["bg"]}"/>',
             f'<text x="{M}" y="46" fill="{C["text"]}" font-size="30" font-weight="bold">{self.title}  -  Phase 1 layout plan</text>',
             f'<text x="{M}" y="66" fill="{C["note"]}" font-size="14">The Hollow  |  {2 * H} x {2 * H} studs, {self.grid}-stud grid, 1 Blender unit = 1 stud  |  X east, Z south (down)  |  altars replace hooks</text>',
             '<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="context-stroke"/></marker>'
             '<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8 L8 0" stroke="#ffffff" stroke-width="0.6" opacity="0.25"/></pattern></defs>']
        x0, y0, side = X(-H), Y(-H), 2 * H * px
        s.append(f'<rect x="{x0}" y="{y0}" width="{side}" height="{side}" fill="#1b2027"/>')
        for name, poly, fill, label in self.zones:
            s.append(f'<polygon points="{P(poly)}" fill="{fill}" stroke="none" opacity="0.95"/>')
        for v in range(-H, H + 1, self.grid):
            major = v % 50 == 0
            s.append(f'<line x1="{X(v)}" y1="{y0}" x2="{X(v)}" y2="{y0 + side}" stroke="#fff" stroke-width="{1.2 if major else 0.6}" opacity="{0.2 if major else 0.06}"/>')
            s.append(f'<line x1="{x0}" y1="{Y(v)}" x2="{x0 + side}" y2="{Y(v)}" stroke="#fff" stroke-width="{1.2 if major else 0.6}" opacity="{0.2 if major else 0.06}"/>')
        order = ["floor", "water", "heap", "building", "room", "hedge", "wall", "fence", "ridge", "vehicle", "prop", "tree"]
        for k in order:
            for f in self.features:
                if f.kind != k: continue
                col = f.color or self.KIND.get(k, "#888")
                if f.shape == "rect":
                    fill = "none" if k == "room" else col
                    stroke = "#e8d9c0" if k in ("building", "room") else "#dfe7f0"
                    sw = 2.2 if k == "building" else (0.9 if k == "room" else 1.0)
                    s.append(f'<polygon points="{P(rot_pts(*f.geom))}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{0.8 if k == "room" else 1}"/>')
                elif f.shape == "poly":
                    s.append(f'<polygon points="{P(f.geom)}" fill="{col}" stroke="#dfe7f0" stroke-width="1"/>')
                elif f.shape == "line":
                    pts, w = f.geom
                    dash = ' stroke-dasharray="5 3"' if k == "fence" else ""
                    s.append(f'<polyline points="{P(pts)}" fill="none" stroke="{col}" stroke-width="{max(1.5, w * px)}" stroke-linecap="square"{dash}/>')
                elif f.shape == "circle":
                    cx, cz, r = f.geom
                    if k == "tree":
                        if f.canopy: s.append(f'<circle cx="{X(cx)}" cy="{Y(cz)}" r="{f.canopy * px}" fill="{col}" opacity="0.35"/>')
                        s.append(f'<circle cx="{X(cx)}" cy="{Y(cz)}" r="{max(1.5, r * px)}" fill="#5a4630"/>')
                    else:
                        s.append(f'<circle cx="{X(cx)}" cy="{Y(cz)}" r="{r * px}" fill="{col}" stroke="#dfe7f0" stroke-width="0.8"/>')
                if f.label:
                    cx, cz = (f.geom[0], f.geom[1]) if f.shape in ("rect", "circle") else (f.geom[0][0] if f.shape == "line" else f.geom[0])
                    if f.shape == "poly": cx, cz = sum(p[0] for p in f.geom) / len(f.geom), sum(p[1] for p in f.geom) / len(f.geom)
                    size = 9 if k == "room" else 11
                    s.append(f'<text x="{X(cx)}" y="{Y(cz) + 4}" fill="{C["text"]}" font-size="{size}" font-weight="{"normal" if k == "room" else "bold"}" text-anchor="middle">{f.label}</text>')
        for x, z, text, size in self.labels:
            s.append(f'<text x="{X(x)}" y="{Y(z)}" fill="{C["text"]}" font-size="{size}" font-weight="bold" text-anchor="middle" opacity="0.9">{text}</text>')
        for name, poly, notes in self.dead:
            s.append(f'<polygon points="{P(poly)}" fill="url(#hatch)" stroke="#8fa0b8" stroke-width="1" stroke-dasharray="2 4"/>')
            cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
            s.append(f'<text x="{X(cx)}" y="{Y(cz)}" fill="#8fa0b8" font-size="11" font-style="italic" text-anchor="middle">{name}</text>')
        for name, strength, poly, notes in self.loops:
            col = C[strength]
            s.append(f'<polygon points="{P(poly)}" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="7 4"/>')
            s.append(f'<text x="{X(poly[0][0])}" y="{Y(poly[0][1]) - 4}" fill="{col}" font-size="10" font-weight="bold">{name} [{strength}]</text>')
        for a, b, note in self.sightlines:
            s.append(f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="#fff" stroke-width="1" stroke-dasharray="2 5" opacity="0.5"/>')
            s.append(f'<text x="{X((a[0] + b[0]) / 2) + 6}" y="{Y((a[1] + b[1]) / 2) - 4}" fill="#fff" font-size="8.5" opacity="0.75">sight: {note}</text>')
        for m in self.markers:
            t, x, z, f = m["type"], m["x"], m["z"], m["facing"]
            cx, cy = X(x), Y(z); fx, _, fz = fwd(f); lab = m["note"].split()[0]
            if t == "Obelisk":
                r = 3.5 * px
                pts = " ".join(f"{cx + r * math.cos(math.radians(60 * k - 30)):.1f},{cy + r * math.sin(math.radians(60 * k - 30)):.1f}" for k in range(6))
                s.append(f'<polygon points="{pts}" fill="{C["obelisk"]}" stroke="#e5ccff" stroke-width="1.5"/>')
                s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + fx * 14}" y2="{cy + fz * 14}" stroke="#e5ccff" stroke-width="1.5" marker-end="url(#arr)"/>')
                s.append(f'<text x="{cx}" y="{cy + 4}" fill="#fff" font-size="9" font-weight="bold" text-anchor="middle">{lab}</text>')
            elif t == "Altar":
                s.append(f'<circle cx="{cx}" cy="{cy}" r="{6 * px}" fill="{C["altar"]}" fill-opacity="0.18" stroke="{C["altar"]}" stroke-width="1"/>')
                s.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{C["altar"]}" stroke="#fff" stroke-width="1.2"/>')
                s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + fx * 22}" y2="{cy + fz * 22}" stroke="{C["altar"]}" stroke-width="1.2" marker-end="url(#arr)"/>')
                s.append(f'<text x="{cx}" y="{cy + 3.5}" fill="#fff" font-size="8" font-weight="bold" text-anchor="middle">{lab[1:]}</text>')
            elif t in ("Pallet", "Vault"):
                w = m["extra"].get("GapWidth", m["extra"].get("Width", 6)); col = C["pallet" if t == "Pallet" else "vault"]
                pxl, pzl = -fz, fx
                dash = '' if t == "Pallet" else ' stroke-dasharray="3 2"'
                s.append(f'<line x1="{cx - pxl * w / 2 * px}" y1="{cy - pzl * w / 2 * px}" x2="{cx + pxl * w / 2 * px}" y2="{cy + pzl * w / 2 * px}" stroke="{col}" stroke-width="5"{dash}/>')
                s.append(f'<line x1="{cx - (fx * 10 if t == "Vault" else 0)}" y1="{cy - (fz * 10 if t == "Vault" else 0)}" x2="{cx + fx * 16}" y2="{cy + fz * 16}" stroke="{col}" stroke-width="2" marker-end="url(#arr)"/>')
                s.append(f'<text x="{cx + pxl * w / 2 * px + (4 if pxl >= 0 else -4)}" y="{cy + pzl * w / 2 * px + 3}" fill="{col}" font-size="9" font-weight="bold" text-anchor="{"start" if pxl >= 0 else "end"}">{lab}</text>')
            elif t == "ExitGate":
                s.append(f'<rect x="{X(x - 11)}" y="{Y(z - 11)}" width="{22 * px}" height="{22 * px}" fill="{C["gate"]}" opacity="0.35" stroke="{C["gate"]}" stroke-width="2"/>')
                s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + fx * 30}" y2="{cy + fz * 30}" stroke="{C["gate"]}" stroke-width="3" marker-end="url(#arr)"/>')
                s.append(f'<text x="{cx}" y="{cy + 4}" fill="#fff" font-size="10" font-weight="bold" text-anchor="middle">{lab} EXIT</text>')
            elif t == "HatchSpawn":
                s.append(f'<rect x="{X(x - 3)}" y="{Y(z - 3)}" width="{6 * px}" height="{6 * px}" fill="none" stroke="{C["hatch"]}" stroke-width="2" stroke-dasharray="3 2"/><circle cx="{cx}" cy="{cy}" r="4" fill="{C["hatch"]}"/>')
            elif t == "Locker":
                s.append(f'<rect x="{cx - 4}" y="{cy - 6}" width="8" height="12" fill="{C["locker"]}" stroke="#fff" stroke-width="0.8"/><line x1="{cx}" y1="{cy}" x2="{cx + fx * 8}" y2="{cy + fz * 8}" stroke="#fff" stroke-width="1"/>')
            elif t == "Chest":
                s.append(f'<rect x="{cx - 5}" y="{cy - 4}" width="10" height="8" fill="{C["chest"]}" stroke="#5a4320" stroke-width="1"/>')
            elif t == "KillerSpawn":
                s.append(f'<line x1="{cx - 8}" y1="{cy - 8}" x2="{cx + 8}" y2="{cy + 8}" stroke="{C["killer"]}" stroke-width="3"/><line x1="{cx - 8}" y1="{cy + 8}" x2="{cx + 8}" y2="{cy - 8}" stroke="{C["killer"]}" stroke-width="3"/><text x="{cx + 10}" y="{cy + 4}" fill="{C["killer"]}" font-size="10" font-weight="bold">KILLER</text>')
            elif t == "SurvivorSpawn":
                s.append(f'<polygon points="{cx},{cy - 9} {cx - 8},{cy + 6} {cx + 8},{cy + 6}" fill="{C["surv"]}" stroke="#fff" stroke-width="1"/><text x="{cx + 10}" y="{cy + 4}" fill="{C["surv"]}" font-size="9" font-weight="bold">SURV x4</text>')
        s.append(f'<rect x="{x0}" y="{y0}" width="{side}" height="{side}" fill="none" stroke="#5b2a2a" stroke-width="10" opacity="0.6"/>')
        s.append(f'<g transform="translate({x0 + side - 40},{y0 + 42})"><circle r="18" fill="#0f1218" stroke="#fff"/><polygon points="0,-16 5,4 0,0 -5,4" fill="#fff"/><text y="-22" fill="#fff" font-size="10" text-anchor="middle">N (-Z)</text></g>')
        s.append(f'<line x1="{X(H - 110)}" y1="{Y(H - 14)}" x2="{X(H - 10)}" y2="{Y(H - 14)}" stroke="#fff" stroke-width="3"/><text x="{X(H - 60)}" y="{Y(H - 18)}" fill="#fff" font-size="10" text-anchor="middle">100 studs</text>')
        for v in range(-150, 151, 50):
            s.append(f'<text x="{X(v)}" y="{y0 - 6}" fill="{C["note"]}" font-size="10" text-anchor="middle">x {v}</text>')
            s.append(f'<text x="{x0 - 6}" y="{Y(v) + 3}" fill="{C["note"]}" font-size="10" text-anchor="end">z {v}</text>')
        lx = x0 + side + 30; ly = y0
        s.append(f'<text x="{lx}" y="{ly - 10}" fill="{C["text"]}" font-size="16" font-weight="bold">LEGEND</text>')
        items = [
            (f'<polygon points="7,-7 13,-3.5 13,3.5 7,7 1,3.5 1,-3.5" fill="{C["obelisk"]}" stroke="#e5ccff"/>', "Obelisk (7x6x7 clear) + facing"),
            (f'<circle cx="7" cy="0" r="7" fill="{C["altar"]}" fill-opacity="0.3" stroke="{C["altar"]}"/><circle cx="7" cy="0" r="4" fill="{C["altar"]}" stroke="#fff"/>', "Altar: radius 6 clear, 16 headroom, facing = killer side"),
            (f'<line x1="2" y1="-7" x2="2" y2="7" stroke="{C["pallet"]}" stroke-width="5"/><line x1="2" y1="0" x2="16" y2="0" stroke="{C["pallet"]}" stroke-width="2" marker-end="url(#arr)"/>', "Pallet: bar = gap, arrow = fall direction"),
            (f'<line x1="2" y1="-7" x2="2" y2="7" stroke="{C["vault"]}" stroke-width="5" stroke-dasharray="3 2"/><line x1="-6" y1="0" x2="16" y2="0" stroke="{C["vault"]}" stroke-width="2" marker-end="url(#arr)"/>', "Vault: bar = opening, arrow = across"),
            (f'<rect x="0" y="-7" width="14" height="14" fill="{C["gate"]}" opacity="0.5" stroke="{C["gate"]}"/>', "Exit gate pad 22x22, arrow = OutDir"),
            (f'<rect x="0" y="-7" width="14" height="14" fill="none" stroke="{C["hatch"]}" stroke-dasharray="3 2"/><circle cx="7" cy="0" r="3" fill="{C["hatch"]}"/>', "Hatch candidate 6x6 pad"),
            (f'<rect x="3" y="-6" width="8" height="12" fill="{C["locker"]}" stroke="#fff"/>', "Locker, tick = wall side"),
            (f'<rect x="2" y="-4" width="10" height="8" fill="{C["chest"]}" stroke="#5a4320"/>', "Chest"),
            (f'<line x1="0" y1="-7" x2="14" y2="7" stroke="{C["killer"]}" stroke-width="3"/><line x1="0" y1="7" x2="14" y2="-7" stroke="{C["killer"]}" stroke-width="3"/>', "Killer spawn"),
            (f'<polygon points="7,-8 0,6 14,6" fill="{C["surv"]}" stroke="#fff"/>', "Survivor spawn group (4)"),
            ("", ""),
        ] + list(legend_extra) + [("", ""),
            (f'<rect x="0" y="-6" width="14" height="12" rx="3" fill="none" stroke="{C["strong"]}" stroke-width="2" stroke-dasharray="5 3"/>', "Loop: STRONG"),
            (f'<rect x="0" y="-6" width="14" height="12" rx="3" fill="none" stroke="{C["medium"]}" stroke-width="2" stroke-dasharray="5 3"/>', "Loop: MEDIUM"),
            (f'<rect x="0" y="-6" width="14" height="12" rx="3" fill="none" stroke="{C["weak"]}" stroke-width="2" stroke-dasharray="5 3"/>', "Loop: WEAK"),
            (f'<rect x="0" y="-6" width="14" height="12" fill="url(#hatch)" stroke="#8fa0b8" stroke-dasharray="2 3"/>', "Dead zone"),
            (f'<line x1="0" y1="0" x2="14" y2="0" stroke="#fff" stroke-dasharray="2 5"/>', "Sightline note")]
        dy = 10
        for sym, label in items:
            if sym:
                s.append(f'<g transform="translate({lx},{ly + dy})">{sym}</g><text x="{lx + 24}" y="{ly + dy + 4}" fill="{C["text"]}" font-size="12">{label}</text>')
            dy += 21
        for title, lines in self.notes:
            dy += 8
            s.append(f'<text x="{lx}" y="{ly + dy}" fill="{C["text"]}" font-size="14" font-weight="bold">{title}</text>'); dy += 19
            for t in lines:
                s.append(f'<text x="{lx}" y="{ly + dy}" fill="{C["note"]}" font-size="11">- {t}</text>'); dy += 16
        s.append('</svg>')
        Path(path).write_text("\n".join(s))
