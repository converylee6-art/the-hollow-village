#!/usr/bin/env python3
"""
hollow_terrain.py - Python mirror of the terrain sampler in hollow_builder_engine.luau.

The same terrain spec (a dict) drives both: the plan checks flat floors, slopes and pads with sample(),
and make_builder.py writes the spec into CONFIG.Terrain for the Luau builder. Keep the two in step.

Spec keys: BaseY, BaseTop, Land[], Pads[] (Rect, Height or Grade=[h_at_z0, h_at_z1], Bank, Top), Ramps[]
(Points [[x, z, h]...], Width, Blend, Top), MaterialPolys[], Boundary[], Half.
"""
import math

def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def lerp(a, b, t): return a + (b - a) * t

def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz)), t

def poly_edge(px, pz, poly):
    return min(seg_dist(px, pz, *poly[i], *poly[(i + 1) % len(poly)])[0] for i in range(len(poly)))

def in_poly(px, pz, poly):
    ins = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > pz) != (b[1] > pz) and px < a[0] + (pz - a[1]) * (b[0] - a[0]) / (b[1] - a[1]): ins = not ins
    return ins

def rect_dist(px, pz, r):
    ex = max(r[0] - px, 0, px - r[2]); ez = max(r[1] - pz, 0, pz - r[3])
    return math.hypot(ex, ez)

def pad_height(pad, x, z):
    if "Grade" in pad:
        r = pad["Rect"]; t = max(0.0, min(1.0, (z - r[1]) / (r[3] - r[1])))
        return lerp(pad["Grade"][0], pad["Grade"][1], t)
    return pad["Height"]

def ramp_sample(px, pz, pts):
    best, bh = 1e18, 0.0
    for a, b in zip(pts, pts[1:]):
        d, t = seg_dist(px, pz, a[0], a[1], b[0], b[1])
        if d < best: best, bh = d, lerp(a[2], b[2], t)
    return best, bh

def sample(T, x, z, half):
    """height, top material name, land flag - identical logic to the Luau sample()"""
    h = T["BaseY"]; top = T["BaseTop"]; land = False
    for lp in T.get("Land", []):
        if in_poly(x, z, lp["Poly"]):
            d = poly_edge(x, z, lp["Poly"])
            hh = lerp(T["BaseY"], lp["Height"], smooth(d / lp["Bank"]))
            if hh > h: h, land, top = hh, True, lp["Top"]
    for pad in T.get("Pads", []):
        d = rect_dist(x, z, pad["Rect"])
        ph = pad_height(pad, x, z)
        if d <= 0:
            h = ph; land = ph > T["BaseY"] + 0.5; top = pad.get("Top", top)
        elif d < pad["Bank"]:
            h = lerp(ph, h, smooth(d / pad["Bank"]))
    on_ramp = False
    for ramp in T.get("Ramps", []):
        d, rh = ramp_sample(x, z, ramp["Points"])
        if d < ramp["Width"]:
            h = rh; on_ramp = True
            if ramp.get("Top"): top = ramp["Top"]
        elif d < ramp["Width"] + ramp["Blend"]:
            h = lerp(rh, h, smooth((d - ramp["Width"]) / ramp["Blend"]))
    if not on_ramp:
        for mp in T.get("MaterialPolys", []):
            if in_poly(x, z, mp["Poly"]): top = mp["Material"]
    for side in T.get("Boundary", []):
        e = {"N": -z - half, "S": z - half, "W": -x - half, "E": x - half}[side["Side"]]
        if e > -side["Inset"]:
            hb = lerp(h, side["Height"], smooth((e + side["Inset"]) / side["Ramp"]))
            if hb > h: h, top, land = hb, side["Top"], True
    return h, top, land

def height_fn(T, half):
    return lambda x, z: sample(T, x, z, half)[0]

def max_slope_deg(T, half, x, z, r=3.0):
    h0 = sample(T, x, z, half)[0]
    m = 0.0
    for a in range(8):
        ang = a * math.pi / 4
        h = sample(T, x + r * math.cos(ang), z + r * math.sin(ang), half)[0]
        m = max(m, math.degrees(math.atan(abs(h - h0) / r)))
    return m
