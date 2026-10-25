"""
village_mats.py - Saltmarsh Harbour material presets, shared by every build script.

    from hollow_lib import *
    import village_mats            # registers the presets below into hollow_lib.MATS
    ... M.stone, M.plaster, M.slate ...

Each preset points at a texture set in Village/textures/<texset>_{color,normal,rough,metal}.png written by
make_textures.py. A missing texture set falls back to the preset's flat colour.
"""
from hollow_lib import MATS

VILLAGE_MATS = dict(
    # masonry
    stone=dict(texset="stone_rubble", color=(0.3, 0.29, 0.27, 1), rough=0.85),
    stone_wet=dict(texset="stone_wet", color=(0.15, 0.15, 0.14, 1), rough=0.6),
    ashlar=dict(texset="stone_ashlar", color=(0.3, 0.29, 0.27, 1), rough=0.85),
    ashlar_dark=dict(texset="stone_ashlar", tint=(0.6, 0.62, 0.62, 1), color=(0.18, 0.18, 0.18, 1), rough=0.8),
    plaster=dict(texset="plaster", color=(0.4, 0.38, 0.33, 1), rough=0.85),
    plaster_blue=dict(texset="plaster", tint=(0.7, 0.85, 1.05, 1), color=(0.28, 0.33, 0.38, 1), rough=0.85),
    plaster_ochre=dict(texset="plaster", tint=(1.1, 0.95, 0.7, 1), color=(0.42, 0.34, 0.2, 1), rough=0.85),
    # roofs
    slate=dict(texset="slate_roof", color=(0.12, 0.13, 0.15, 1), rough=0.6),
    pantile=dict(texset="pantile_roof", tint=(0.75, 0.68, 0.62, 1), color=(0.2, 0.12, 0.09, 1), rough=0.75),
    tarfelt=dict(texset="wood_tar", tint=(0.8, 0.8, 0.8, 1), color=(0.04, 0.04, 0.04, 1), rough=0.8),
    # timber / metal
    tar=dict(texset="wood_tar", color=(0.06, 0.05, 0.04, 1), rough=0.75),
    wood=dict(texset="wood_grey", color=(0.2, 0.18, 0.15, 1), rough=0.8),
    wood_dark=dict(texset="wood_grey", tint=(0.55, 0.5, 0.45, 1), color=(0.1, 0.08, 0.07, 1), rough=0.8),
    wood_paint=dict(texset="wood_grey", tint=(0.35, 0.5, 0.55, 1), color=(0.1, 0.16, 0.18, 1), rough=0.7),
    iron=dict(texset="iron_rust", color=(0.1, 0.09, 0.09, 1), rough=0.6, metal=0.7),
    trim=dict(texset="trim_props", color=(0.2, 0.2, 0.2, 1), rough=0.6),
    rock=dict(texset="rock_sea", tint=(0.6, 0.62, 0.66, 1), color=(0.12, 0.13, 0.13, 1), rough=0.9),
    bark=dict(texset="bark", color=(0.1, 0.08, 0.07, 1), rough=0.9),
    canvas=dict(texset="canvas", color=(0.2, 0.2, 0.17, 1), rough=0.9, backface=True),
    # boats
    boat_blue=dict(texset="boat_paint", tint=(0.28, 0.42, 0.55, 1), color=(0.1, 0.16, 0.2, 1), rough=0.6),
    boat_red=dict(texset="boat_paint", tint=(0.5, 0.36, 0.22, 1), color=(0.16, 0.1, 0.06, 1), rough=0.6),   # oxide brown: red is reserved for the altars
    boat_green=dict(texset="boat_paint", tint=(0.25, 0.4, 0.3, 1), color=(0.08, 0.14, 0.1, 1), rough=0.6),
    boat_white=dict(texset="boat_paint", tint=(0.8, 0.8, 0.78, 1), color=(0.35, 0.35, 0.33, 1), rough=0.6),
    boat_black=dict(texset="boat_paint", tint=(0.25, 0.25, 0.27, 1), color=(0.05, 0.05, 0.05, 1), rough=0.6),
    boat_orange=dict(texset="boat_paint", tint=(0.8, 0.4, 0.15, 1), color=(0.3, 0.13, 0.05, 1), rough=0.6),
    # glass / light
    glass=dict(color=(0.03, 0.04, 0.045, 1), rough=0.2),
    glass_lit=dict(color=(0.9, 0.55, 0.25, 1), emission=((1.0, 0.58, 0.25, 1), 5.0)),
    lamp_lit=dict(color=(1.0, 0.7, 0.4, 1), emission=((1.0, 0.65, 0.3, 1), 8.0)),
    brass=dict(color=(0.35, 0.26, 0.1, 1), rough=0.4, metal=1.0),
    leaf=dict(color=(0.02, 0.03, 0.015, 1), rough=0.9),
    # cards (alpha)
    weed=dict(texset="weed_card", alpha=True, backface=True, color=(0.12, 0.14, 0.07, 1), rough=0.9),
    grass=dict(texset="grass_card", alpha=True, backface=True, color=(0.14, 0.17, 0.09, 1), rough=0.9),
    gorse=dict(texset="gorse_card", alpha=True, backface=True, color=(0.1, 0.13, 0.07, 1), rough=0.9),
    net=dict(texset="net_card", alpha=True, backface=True, color=(0.2, 0.18, 0.14, 1), rough=0.9),
    # faces and decals
    sign_anchor=dict(texset="sign_anchor", color=(0.2, 0.2, 0.2, 1), rough=0.6),
    clock_face=dict(texset="clock_face", color=(0.3, 0.3, 0.27, 1), rough=0.5),
    crate_fish=dict(texset="crate_fish", color=(0.25, 0.2, 0.15, 1), rough=0.8),
    veins_red=dict(texset="decal_veins_red", alpha=True, backface=True, color=(0.2, 0.02, 0.03, 1)),
    leak_purple=dict(texset="decal_leak_purple", alpha=True, backface=True, color=(0.2, 0.08, 0.35, 1), emission=((0.3, 0.1, 0.65, 1), 0.5)),
    # sky / boundary
    sky_cloud=dict(texset="sky_cloud", color=(0.03, 0.035, 0.045, 1), emission=((0.05, 0.06, 0.08, 1), 0.3)),
    hill_ring=dict(texset="hill_ring", alpha=True, backface=True, color=(0.02, 0.03, 0.03, 1)),
    headland_ring=dict(texset="headland_ring", alpha=True, backface=True, color=(0.03, 0.04, 0.05, 1)),
    surf=dict(texset="surf", alpha=True, backface=True, color=(0.5, 0.55, 0.57, 1), emission=((0.4, 0.45, 0.5, 1), 0.2)),
    mud=dict(color=(0.05, 0.045, 0.04, 1), rough=0.5),
    sea=dict(color=(0.005, 0.01, 0.015, 1), rough=0.1),
)
MATS.update(VILLAGE_MATS)
TEXTURE_SETS = sorted(set(v["texset"] for v in VILLAGE_MATS.values() if "texset" in v))
# trim sheet strips (trim_props): see textures/trim_props_layout.txt
T_ROPE, T_RUST, T_TAR, T_BRASS, T_GALV, T_RED, T_BLUE, T_LIME = range(8)
