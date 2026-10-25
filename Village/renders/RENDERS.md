# Phase 2 asset manifest

44 assets. Triangle counts are per exported FBX (sum of parts); the per-part maximum is listed when any part passes 5k.
Sizes are X x Y x Z in studs (Blender Z-up; the FBX is exported Y-up for Roblox). Pivot = base centre for every asset.

## Stone kit

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Stone_Chimney | 496 | 3.9 x 3.45 x 36.8 | Body_stone_wet (88), Body_stone (132), Body_ashlar (88), Body_ashlar_dark (44), Body_pantile (144) | Stone_Chimney_COL - box on the footing only | external chimney breast, 33.9 to the cap, two clay pots; sits against a gable's outer face | base not at z=0 (lo.z=-1.50); footprint not centred (cx=0.00, cy=-0.87) |
| Stone_Corner | 880 | 2.7 x 2.7 x 23.8 | Body_stone_wet (44), Body_ashlar (792), Body_ashlar_dark (44) | Stone_Corner_COL - one box | quoined corner post covering the wall-end overlap; base = wet plinth | base not at z=0 (lo.z=-1.50) |
| Stone_Gable20 | 504 | 20.21 x 2.0 x 7.46 | Body_stone (8), Window_wood_paint (308), Window_glass (12), Window_ashlar (44), Body_ashlar (132) | Stone_Gable20_COL - two boxes | gable infill triangle with attic window and verge copings | base not at z=0 (lo.z=-0.20) |
| Stone_Porch | 600 | 10.8 x 4.09 x 13.0 | Body_ashlar_dark (44), Body_stone (88), Body_stone_wet (88), Body_ashlar (88), Body_wood_dark (132), Body_slate (44), Body_iron (72), Body_glass_lit (44) | Stone_Porch_COL - two post boxes; the step is walkable (0.35 high) | stone post porch with slate lean-to, step and an unlit lantern; origin at the door centre on the outer face | base not at z=0 (lo.z=-0.15); footprint not centred (cx=0.00, cy=-2.06) |
| Stone_Roof20_Pantile | 892 | 10.04 x 24.0 x 9.95 | Body_pantile (132), Body_wood_dark (704), Body_iron (56) | Stone_Roof20_Pantile_COL - decor only (no collision needed above 22 studs); thin box proxy | pantile gable roof section 10 x 20, rise 7, 1.5 overhang, gutters, rafters | base not at z=0 (lo.z=-1.90) |
| Stone_Roof20_Slate | 892 | 10.04 x 24.0 x 9.95 | Body_slate (132), Body_wood_dark (704), Body_iron (56) | Stone_Roof20_Slate_COL - decor only (no collision needed above 22 studs); thin box proxy | slate gable roof section 10 x 20, rise 7, 1.5 overhang, gutters, rafters | base not at z=0 (lo.z=-1.90) |
| Stone_Wall10_Bay | 1868 | 10.0 x 5.3 x 23.5 | Body_stone_wet (132), Body_stone (132), Body_ashlar (88), Body_plaster (176), Body_iron (28), Window_wood_paint (308), Window_glass (12), Window_ashlar (88), Body_trim (12), Door_wood_dark (176), Door_wood_wood_dark_iron (672), Door_iron (44) | Stone_Wall10_Bay_COL - solid wall box; door/bay variants keep the opening free | two-storey stone/render wall module, bay | base not at z=0 (lo.z=-1.50); footprint not centred (cx=0.00, cy=-1.85) |
| Stone_Wall10_Door | 2208 | 10.0 x 4.64 x 23.7 | Body_stone_wet (132), Body_stone (132), Body_ashlar (88), Body_plaster (176), Body_iron (276), Window_wood_paint (308), Window_glass (12), Window_ashlar (88), Body_trim (60), Door_wood (132), Door_ashlar (44), Door_ashlar_dark (88), Door_wood_wood_dark_iron (672) | Stone_Wall10_Door_COL - solid wall box; door/bay variants keep the opening free | two-storey stone/render wall module, door | base not at z=0 (lo.z=-1.50); footprint not centred (cx=0.00, cy=-1.52) |
| Stone_Wall10_Plain | 1096 | 10.0 x 2.75 x 23.7 | Body_stone_wet (44), Body_stone (44), Body_ashlar (88), Body_plaster (176), Body_iron (276), Window_wood_paint (308), Window_glass (12), Window_ashlar (88), Body_trim (60) | Stone_Wall10_Plain_COL - solid wall box; door/bay variants keep the opening free | two-storey stone/render wall module, plain | base not at z=0 (lo.z=-1.50) |
| Stone_Wall10_Vault | 1956 | 10.0 x 5.25 x 23.5 | Body_stone_wet (132), Body_stone (132), Body_ashlar (88), Body_plaster (176), Body_iron (28), Window_wood_paint (308), Window_glass (12), Window_ashlar (176), Body_trim (12), Window_wood (176), Window_wood_paint_wood_dark_iron (672), Window_ashlar_dark (44) | Stone_Wall10_Vault_COL - solid wall box; door/bay variants keep the opening free | two-storey stone/render wall module, vault | base not at z=0 (lo.z=-1.50); footprint not centred (cx=0.00, cy=-1.18) |
| Stone_Wall10_Window | 2012 | 10.0 x 3.63 x 23.5 | Body_stone_wet (44), Body_stone (176), Body_ashlar (88), Body_plaster (176), Body_iron (28), Window_wood_paint (616), Window_glass (24), Window_ashlar (176), Body_trim (12), Window_wood_paint_wood_dark_iron (672) | Stone_Wall10_Window_COL - solid wall box; door/bay variants keep the opening free | two-storey stone/render wall module, window | base not at z=0 (lo.z=-1.50); footprint not centred (cx=0.00, cy=-1.02) |

## Hall

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Hall_ClockGable | 740 | 10.98 x 17.25 x 14.8 | Body_stone (16), Body_ashlar (268), Body_clock_face (124), Body_brass (124), Body_iron (68), Body_slate (140) | Hall_ClockGable_COL - decor box (above 22 studs) | wall-head clock gable with stone pediment, brass-rimmed dial, bell-cote and slate hood running back into the roof; sits on the quay-side cornice | base not at z=0 (lo.z=-0.40); footprint not centred (cx=0.00, cy=7.17) |
| Hall_Roof40 | 1192 | 10.04 x 44.42 x 15.04 | Body_slate (132), Body_wood_dark (916), Body_iron (144) | Hall_Roof40_COL - thin decor box (roof is above 22 studs) | slate roof section 10 x 40, rise 12, two king-post trusses, purlins, gutters | base not at z=0 (lo.z=-1.92) |
| Hall_RoofEnd40 | 1212 | 10.17 x 44.42 x 15.04 | Body_slate (132), Body_wood_dark (916), Body_iron (144), Body_stone (8), Body_glass (12) | Hall_RoofEnd40_COL - thin decor box (roof is above 22 studs) | gable-end slate roof section 10 x 40, rise 12, two king-post trusses, purlins, gutters | base not at z=0 (lo.z=-1.92) |
| Hall_Stall | 1092 | 8.4 x 8.38 x 8.1 | Body_wood_dark (220), Body_ashlar_dark (176), Body_wood (528), Body_iron (84), Body_brass (84) | Hall_Stall_COL - one 8 x 8 x 8 box | two empty market stalls back to back under one boarded canopy, slate-topped counters, blank name boards, hook rail |  |
| Wood_Partition10 | 320 | 10.0 x 0.9 x 14.0 | Body_wood (44), Body_wood_dark (264), Body_glass (12) | Wood_Partition10_COL - one box | timber stud partition 14 high with posts at both ends; doorways are left as gaps |  |

## Sheds

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Shed_Gable20 | 1124 | 20.67 x 3.72 x 6.44 | Body_tar (8), Door_wood_dark (176), Body_glass (12), Door_tar_wood_dark_iron (672), Body_wood_dark (176), Body_iron (68), Body_trim (12) | Shed_Gable20_COL - decor boxes | tarred-board gable with loft hatch (doors half open), hoist beam, wheel and chain, barge boards | base not at z=0 (lo.z=-0.20); footprint not centred (cx=0.00, cy=-1.36) |
| Shed_Roof20 | 968 | 10.04 x 23.56 x 7.71 | Body_tarfelt (88), Body_wood_dark (824), Body_iron (56) | Shed_Roof20_COL - thin decor box | tarred-felt roof section 10 x 20, rise 5.5, standing seams, gutters, rafters | base not at z=0 (lo.z=-1.39) |
| Shed_Wall10_Door | 1532 | 13.0 x 4.31 x 17.2 | Body_stone_wet (132), Body_tar (132), Body_wood_dark (264), Body_iron (88), Body_trim (24), Door_wood_dark (176), Door_tar_wood_dark_iron (672), Door_stone_wet (44) | Shed_Wall10_Door_COL - solid box; door variant keeps the 7-wide opening free | tarred vertical-board shed wall, 16 high, wet stone plinth, girts, 7 x 11 boat door (doors modelled open) | base not at z=0 (lo.z=-1.20); footprint not centred (cx=0.00, cy=-1.61) |
| Shed_Wall10_Plain | 928 | 10.0 x 1.6 x 17.2 | Body_stone_wet (44), Body_tar (44), Body_wood_dark (176), Window_wood_dark (528), Window_glass (24), Body_iron (88), Body_trim (24) | Shed_Wall10_Plain_COL - solid box; door variant keeps the 7-wide opening free | tarred vertical-board shed wall, 16 high, wet stone plinth, girts, clerestory windows | base not at z=0 (lo.z=-1.20) |

## Trawler

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Rope_Mooring | 780 | 0.7 x 21.1 x 17.79 | Body_trim (384), Body_iron (396) | box collision per part - no collision (decor) | 20.9-long hemp mooring rope with a sag, from the iron ring in the quay wall face (origin, ring at 5.4) to the bitt on the trawler's port rail (18.4 up); chain tail down the wall; runs towards -Y (south) | base not at z=0 (lo.z=0.85); footprint not centred (cx=0.00, cy=-10.73) |
| Trawler_Bow | 3916 | 30.53 x 17.77 x 31.95 | Body_boat_black_boat_red (400), Body_wood (180), Body_boat_red (1020), Body_wood_dark (1336), Body_iron (168), Body_boat_white (88), Body_boat_black (184), Window_glass (96), Window_wood_dark (352), Body_wood_paint (44), Body_trim (48) | Trawler_Bow_COL - hull boxes either side of the split, keelson box 3 high, deck slab above; split passage 6 wide | bow section: wheelhouse, funnel and mast, blank name board, anchor winch; the hull is split 6 wide (V4) with the keelson timber 3 high lying across the passage; two shores | footprint not centred (cx=1.20, cy=-1.72) |
| Trawler_Mid | 2680 | 20.06 x 16.96 x 21.76 | Body_boat_black_boat_red (332), Body_wood_dark (1228), Body_wood (128), Body_boat_red (880), Body_iron (100), Body_trim (12) | Trawler_Mid_COL - two cheek boxes + a deck slab above the passage; passage 7 wide, 10+ high | midship section: the breach. Two hull cheeks with exposed frames and floor timbers either side of a 7-wide walk-through passage; the deck bridges it 10 (low side) to 16 (high side) studs up | footprint not centred (cx=0.00, cy=-1.24) |
| Trawler_Stern | 3850 | 25.29 x 18.45 x 22.15 | Body_boat_black_boat_red (438), Body_wood (236), Body_boat_red (1100), Body_wood_dark (1328), Body_boat_black (88), Body_iron (388), Body_trim (216), Body_net (12), Body_boat_white (44) | Trawler_Stern_COL - vertical-walled box over the footprint (nobody can climb the heeled hull); shores and rigging are decor | stern section of the heeled trawler: gantry, winch, net coil, otter board, hatch, blank transom name board, two timber shores on the low side | footprint not centred (cx=-0.22, cy=-1.98) |

## Harbour

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Harbour_Slipway | 912 | 40.18 x 16.0 x 9.44 | Body_ashlar_dark (44), Body_stone_wet (228), Body_wood_dark (528), Body_ashlar (88), Body_iron (24) | Harbour_Slipway_COL - thin sloped slab on the walking plane | stone slipway 40 x 16 rising 8, timber skids with an iron track, kerbs and sleepers; high end +X. Also used for the lifeboat ramp (concrete underneath in the terrain) | base not at z=0 (lo.z=-0.40) |
| Harbour_Steps | 2024 | 40.3 x 12.0 x 10.92 | Body_ashlar (792), Body_ashlar_dark (704), Body_stone_wet (88), Body_iron (440) | Harbour_Steps_COL - thin sloped slab on the 11.3-degree plane (walk surface), rails are decor | 16 shallow stone steps (rise 0.5, tread 2.5 = 11.3 degrees), cheek walls, double iron handrails, weed at the foot; high end +X |  |
| Quay_Pier | 788 | 4.2 x 4.27 x 15.14 | Body_stone_wet (56), Body_ashlar (88), Body_ashlar_dark (44), Body_iron (564), Body_trim (36) | Quay_Pier_COL - one box | pier post with coping and a recessed iron ladder (rungs from the bed to the coping); caps wall ends, gaps and corners | base not at z=0 (lo.z=-6.00) |
| Quay_Wall10 | 876 | 10.0 x 3.54 x 14.55 | Body_stone_wet (88), Body_ashlar (264), Body_ashlar_dark (44), Body_iron (356), Body_trim (36), Body_wood_dark (88) | Quay_Wall10_COL - one box (collision from z -6.25 to 8.75) | ashlar harbour wall module 8.5 above the bed (+6 skirt), battered foot, coping, ring and fenders; also the sea wall facing the channel | base not at z=0 (lo.z=-6.00) |

## Boats

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Boat_Crabber | 2128 | 22.05 x 8.06 x 7.76 | Body_boat_blue_wood (896), Body_boat_blue (44), Body_wood_dark (776), Body_wood (44), Body_boat_white (44), Body_boat_red (44), Window_glass (48), Body_boat_black (36), Body_iron (144), Body_trim (52) | Boat_Crabber_COL - one box over the footprint | crab boat lying on its side: wheelhouse and mast forward, hauler davit and block, stanchions, rope coil; open side faces south |  |
| Boat_Dory | 2076 | 11.34 x 4.18 x 4.0 | Body_boat_green_wood (656), Body_wood (192), Body_wood_dark (1144), Body_iron (84) | Boat_Dory_COL - one box over the footprint | clinker dory lying on its side on the mud: thwarts, knees, keel, stem and sternpost, rowlocks, an oar on the ground; open side faces south (-Y) |  |
| Boat_Skiff | 1312 | 18.74 x 4.67 x 5.04 | Body_boat_blue_wood (716), Body_boat_blue (44), Body_wood (176), Body_wood_dark (88), Body_boat_white (88), Body_boat_black (88), Body_iron (52), Body_boat_red (44), Body_trim (16) | Boat_Skiff_COL - one box over the footprint | open skiff with transom and a tilted outboard, thwarts and floor, painter rope, lying on its side; open side faces south |  |
| Lifeboat | 3232 | 33.55 x 9.03 x 16.4 | Body_boat_blue_wood (896), Body_boat_orange (308), Body_wood_dark (220), Body_boat_blue (44), Window_glass (60), Body_iron (1616), Body_boat_black (88) | Lifeboat_COL - one box over the hull and carriage | 28-long lifeboat upright on a four-wheel launching carriage: orange cabin and strakes, radar arch, stanchions, rusted steel girders | footprint not centred (cx=2.27, cy=0.00) |

## Lanes

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Lane_LampPost | 336 | 1.9 x 1.9 x 15.9 | Body_iron (312), Body_glass (12), Body_trim (12) | Lane_LampPost_COL - one box | cast-iron street lamp 15.9 to the finial, fluted base, ladder bar, lantern with a dead glass; the builder lights only one or two |  |
| Wall_Garden10 | 704 | 10.0 x 1.7 x 3.95 | Body_stone_wet (88), Body_stone (44), Body_ashlar (440), Body_ashlar_dark (132) | Wall_Garden10_COL - one box | 3.5-high drystone garden wall: wet foot, rounded cope stones, through-stones (a vaultable low wall) | base not at z=0 (lo.z=-0.60) |
| Wall_Garden10_Gate | 924 | 10.4 x 5.11 x 6.7 | Body_stone (88), Body_stone_wet (88), Body_ashlar (176), Body_iron (572) | Wall_Garden10_Gate_COL - two post boxes; opening free | gateway module: two cap-stoned gateposts either side of a 7-wide opening, iron gate hung open (Door_Gate), hinge straps | base not at z=0 (lo.z=-0.60); footprint not centred (cx=0.00, cy=-1.56) |
| Wall_Yard10 | 356 | 10.2 x 2.4 x 8.85 | Body_stone_wet (88), Body_stone (44), Body_ashlar (44), Body_ashlar_dark (44), Body_iron (88), Body_trim (24), Body_glass (24) | Wall_Yard10_COL - one box | 8-high mortared yard wall: wet plinth, cope slab, iron wall ties with rust runs, weep holes | base not at z=0 (lo.z=-0.60) |

## Nature

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Decal_PurpleLeak | 2 | 12.0 x 12.0 x 0.0 | Body_leak_purple (2) | box collision per part - none (decor) | deep-violet light leaking from cracks (obelisks); single quad 12.0 x 12.0, alpha texture; subtle by design |  |
| Decal_RedVeins | 2 | 14.0 x 14.0 x 0.0 | Body_veins_red (2) | box collision per part - none (decor) | thin dark red veins through the ground (altars); single quad 14.0 x 14.0, alpha texture; subtle by design |  |
| Rock_L | 2124 | 14.52 x 11.2 x 10.26 | Body_rock (2000), Body_ashlar_dark (52), Body_weed (72) | Rock_L_COL - two boxes | sea-cliff boulder cluster 11 wide, 7.5 high: fractured main rock, side and shoulder boulders, salt band and weed skirt; scale 0.4-1.1 for smaller rocks | base not at z=0 (lo.z=-1.33); footprint not centred (cx=-0.77, cy=0.29) |
| Tree_Bent | 1699 | 10.84 x 6.96 x 14.06 | Body_bark (419), Body_leaf (1280) | Tree_Bent_COL - trunk box only | wind-bent coastal tree: trunk leaning 5 studs downwind (+X) over 13 high, five streaming branches with dark foliage lumps | footprint not centred (cx=3.67, cy=0.33) |

## Landmarks

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Lighthouse | 2728 | 36.65 x 29.11 x 63.54 | Body_rock (480), Body_stone_wet (92), Body_ashlar_dark (552), Body_plaster (184), Body_stone (260), Window_glass (48), Door_wood_dark (44), Door_wood (44), Door_stone_wet (44), Body_iron (848), Body_glass (76), Body_lamp_lit (44), Body_trim (12) | Lighthouse_COL - islet box only (outside the playable area) | 62-high lighthouse on a rock islet: five tapering courses, slit windows, arched keeper's door, gallery with 24 balusters, lantern room with a dim core, iron dome (outside the playable square; the builder adds the sweeping beam) | base not at z=0 (lo.z=-1.64); footprint not centred (cx=-0.03, cy=-0.84) |
| Lookout | 1776 | 12.8 x 13.1 x 35.0 | Body_stone_wet (44), Body_stone (44), Body_ashlar (264), Body_glass (60), Door_wood_dark (308), Door_wood (44), Door_stone_wet (44), Body_wood_dark (924), Body_slate (12), Body_iron (20), Body_canvas (12) | Lookout_COL - one box (not enterable: the door is boarded) | coastguard lookout, exterior only: 17-high stone tower with slit windows, boarded door, glazed watch room under a hipped slate roof, flagpole with a tattered flag | base not at z=0 (lo.z=-0.40) |

## Sky

| Asset | Tris | Size (studs) | Parts | Collision | Notes | Warnings |
|---|---|---|---|---|---|---|
| Sky_Cloud | 754 | 760.0 x 760.0 x 380.0 | Body_sky_cloud (754) | box collision per part - none (decor) | inward-facing cloud dome, radius 380, near-black cloud texture with a faint emissive lift |  |
| Sky_Ring | 360 | 599.99 x 630.0 x 170.0 | Body_hill_ring (144), Body_headland_ring (72), Body_surf (144) | box collision per part - none (decor) | boundary ring: wooded hill silhouette (N/E/W, r 300), far headland silhouette (S, r 330) and a surf-streak sheet on the sea; decor only | base not at z=0 (lo.z=-30.00); footprint not centred (cx=0.00, cy=-15.00) |

**Total triangles across all unique assets: 58851**
