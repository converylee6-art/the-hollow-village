# Saltmarsh Harbour - Phase 1 layout plan

Files: `layout_plan.svg` / `layout_plan.png` (10-stud grid), `markers.csv`, `AUDIT.md`, and `make_plan.py`
(the single source of truth; every number on the drawing and in the builder comes from it).

Conventions: Roblox studs, 1 Blender unit = 1 stud. X east, Z south (down on the drawing); **north is the wooded hill, south is the sea**.
Facing: compass degrees (0 = north, 90 = east). Playable area 380 x 380.

## Ground

The ground is Roblox Terrain from the spec in `make_plan.py` (`TERRAIN`), checked by `hollow_terrain.py`:

| Level | Height (Y) | z range | Notes |
|---|---|---|---|
| Sea floor / sea surface | -8 / -3 | z > 138 | terrain Water, unreachable (sea wall + cliffs + invisible barriers) |
| Harbour bed (mud) | 0 | 82..124 | exposed mud, rock and ground patches; dead zone |
| Channel | -3.5 (Water to -2.2) | 124..132 | thin sheet of Water, below walking level, walled by a kerb and an invisible barrier |
| Sea wall | 8.4 | 132..138 | impassable |
| T0 quay terrace | 8 | 20..82 | market hall, chandlery, lofts, lower cottages |
| Band B1 | 8 -> 13.5 | -10..20 | 10.4 degrees; the main street, alleys |
| T1 terrace | 13.5 | -60..-10 | the Anchor, cottages, yards |
| Band B2 | 13.5 -> 19 | -90..-60 | 10.4 degrees |
| T2 terrace | 19 | -140..-90 | cottages, yards |
| Band B3 | 19 -> 24.5 | -170..-140 | 10.4 degrees |
| T3 top terrace | 24.5 | -190..-170 | gate G1; the wooded hill (boundary) rises behind it |
| West shelf | 8 | z 82..150, x < -92 | boat sheds, lofts, cliffs |
| East shelf / headland | 8 -> 16 | x > 68 | lifeboat station, rocks, path to the lookout; lighthouse on the point (off-map) |

Quay walls are 8 studs high so nobody can jump up them (jump height 7.2). The harbour connects back to the quay at four
places: the stone slipway, harbour steps A (lateral flight along the north wall), steps B (along the west wall) and
the lifeboat ramp. All four are 8 studs over 40, 11.3 degrees.

## Zones

**A. Fish Market Hall** (x 10..80, z 26..66, ceiling 22, on the quay). Open sale floor with four stall islands,
auction office, ice room and cold store along the north-east, loading bay on the quay with a roller door. Exits:
west door, north door, quay door and bay door (three sides). God window V1 (west wall), second window V2 (quay side),
one pallet inside (P1 between the stall islands). Altar A1 and obelisk O1 stand on the sale floor (tall room).

**B. The Stranded Trawler** (x -40..26, z 100..118, bow east). A 60-stud trawler heeled to the south on the drained
bed, propped on timber shores on its low side; the wheelhouse and deck are 10+ studs up and tilted, with no way up.
Two passages cross the hull: the breach tunnel (7 wide, pallet P3) amidships and the hull split with a keelson
(vault V4) near the bow. Ropes and chains run from the port rail to rings in the north quay wall.

**C. The Harbour Bed.** Mud, weed, rocks and mooring chains between the walls, five beached boats (three designs),
the slipway, two flights of steps and the lifeboat ramp down from the quay. Obelisk O2 west of the trawler, hatch
candidate under the breach, the crabber against the north wall (P9). The channel along the sea wall holds the only Water.

**D. The Lanes.** Three terraces of stone cottages (six designs: slate and pantile roofs, porches, chimneys), twelve
or so per side, with 12-wide cottage lanes, 10-12 wide alleys down the bands, walled yards with gateways (P7, P8, P13),
low garden walls (V9, V5) and tall yard walls. The main street (14 wide, pavement) climbs the hill from the quay to
the gate. **The Anchor** (x -2..28, z -60..-40) is the shack tile: bar window V3 onto the lane, back door pallet P2 into
a barrel yard that holds obelisk O4.

**E. Boat Sheds and Net Lofts.** Two 40-long tarred sheds with doors at both ends (P4, P5) on the far (west) quay,
three net lofts and a store, the winch at the head of the slipway, nets, pots and bollards on the quay.

**F. Lifeboat Station and Headland.** A stone station with open bay doors (P10) on the east quay, its ramp running down
into the harbour; the headland path climbs to the coastguard lookout; the lighthouse stands on the point south of the
map. Rocks and gorse (P12) make filler loops. Exit gate G2 at the east edge of the path.

**G. Hatch area.** Five candidate pads: the drain at the foot of the main street, the cellar trapdoor in the Anchor's
yard, the sluice cover under the trawler breach, a drain on the upper lane, a drain on the west quay.

## Loops and tiles

| Loop | Strength | Notes |
|---|---|---|
| L1 Fish Market Hall | strong | God window V1 on the west wall + west door + stall aisle (P1) + north door + quay doors. Four exits and a second window V2: breakable, not an infinite. |
| L2 Stranded Trawler | strong | Breach tunnel with P3, hull split with keelson vault V4, the south shores. Strong but breakable: the pallet drops, the vault blocks. |
| L3 The Anchor (shack tile) | strong | Bar window V3 + back door pallet P2 + yard gate; barrel yard holds obelisk O4. |
| L4 Boat Sheds | strong | Two long sheds with doors at both ends (P4, P5): walk-through loops, lane between them. |
| L5 Lifeboat Station | strong | Boat doors open to the ramp (P10), the boat cradle inside, station chimney-less gable. Obelisk O6 on the south apron. |
| L6 Upper west yards | strong | T2 walled yards: lane gates, tall south wall, end stub; obelisk O3, altar A8; cottage vault V8 and door pallet P13 on the lane. |
| L7 T1 west yards | medium | Gateways P7 and low wall V9; altar A4; stub wall and tall south wall. |
| L8 T1 east yards | medium | Gateway P8, gate runs and alleys, altar A6, obelisk O7. |
| L9 T2 east yards | medium | Gate runs with open alley modules; altars A10, A11 and A14. |
| L10 Chandlery + lofts | medium | Chandlery door P6, net loft doors P11, nets and pots on the quay lane. |
| L11 Slipway + crabber | medium | Beached crabber against the quay wall (P9), slipway, bollards and the winch. |
| L12 Market apron | medium | Low quay wall V5, crane and the loading bay door. |
| L13 Headland rocks | medium | Rock-to-rock pallet P12, low stone wall and gorse. Altars A15, A16. |
| L14 T0 cottage rows | weak | Cottage doors and vault V7; short alleys. |
| L15 Top terrace / gate | weak | Open top of the main street, G1 gate flank walls, altars A12 and A13. |
| L16 Lookout path | weak | Path to the coastguard lookout; gorse only. |
| D1 harbour bed (intended dead zone) | dead | Open mud between the walls. |
| D2 north wood edge | dead | Trees and rocks above the east cottages. |

Tile balance: 6 strong, 7 medium, 3 weak, 2 dead zones + the harbour bed = 18 areas
(33% strong).

## Checks (computed by make_plan.py)

- OK   Obelisk: 7 (rule 7-7)
- OK   Altar: 16 (rule 14-16)
- OK   Pallet: 13 (rule 12-14)
- OK   Vault: 9 (rule 8-10)
- OK   ExitGate: 2 (rule 2-2)
- OK   HatchSpawn: 5 (rule 4-99)
- OK   Locker: 6 (rule 5-7)
- OK   Chest: 5 (rule 4-6)
- OK   KillerSpawn: 1 (rule 1-1)
- OK   SurvivorSpawn: 4 (rule 4-4)
- OK   Obelisk minimum spacing 77 studs (rule >= 70)
- OK   No 3-obelisk cluster (three obelisks all within 120 of each other): 0 found
- OK   Obelisk O1 7x6x7 clear box
- OK   Obelisk O2 7x6x7 clear box
- OK   Obelisk O3 7x6x7 clear box
- OK   Obelisk O4 7x6x7 clear box
- OK   Obelisk O5 7x6x7 clear box
- OK   Obelisk O6 7x6x7 clear box
- OK   Obelisk O7 7x6x7 clear box
- OK   Altars: at most 1 within 40 studs of any altar, itself included (rule <= 3)
- OK   Altar A1 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A2 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A3 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A4 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A5 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A6 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A7 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A8 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A9 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A10 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A11 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A12 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A13 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A14 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A15 radius-6 / 16-headroom clear space on flat floor
- OK   Altar A16 radius-6 / 16-headroom clear space on flat floor
- OK   Exit gates 331 studs apart (rule >= 200)
- OK   ExitGate G1 22x22 flat clear pad
- OK   ExitGate G2 22x22 flat clear pad
- OK   HatchSpawn storm-drain grate at the foo 6x6 flat clear pad
- OK   HatchSpawn cellar trapdoor in the Ancho 6x6 flat clear pad
- OK   HatchSpawn sluice cover below the trawl 6x6 flat clear pad
- OK   HatchSpawn storm-drain grate on the upp 6x6 flat clear pad
- OK   HatchSpawn drain grate on the west quay 6x6 flat clear pad
- OK   Pallet P1 gap measured 7.0 (declared 7) between StallB and StallA
- OK   Pallet P2 gap measured 6.9 (declared 7) between Pub_S_0 and Pub_E_0
- OK   Pallet P3 gap measured 7.0 (declared 7) between Trawler_MidE and Trawler_MidW
- OK   Pallet P4 gap measured 6.9 (declared 7) between BoatShed1_W_0 and BoatShed1_N_1
- OK   Pallet P5 gap measured 6.9 (declared 7) between BoatShed2_E_0 and BoatShed2_S_1
- OK   Pallet P6 gap measured 6.9 (declared 7) between Chandlery_S_1 and Chandlery_W_0
- OK   Pallet P7 gap measured 7.0 (declared 7) between T1W_lane_5_1 and T1W_lane_5_0
- OK   Pallet P8 gap measured 7.0 (declared 7) between T1E_lane_1_1 and T1E_lane_1_0
- OK   Pallet P9 gap measured 7.0 (declared 7) between Boat_Crabber and QuayN_4_0
- OK   Pallet P10 gap measured 7.4 (declared 8) between Lifeboat_N_0 and Lifeboat_W_1
- OK   Pallet P11 gap measured 6.9 (declared 7) between NetLoft1_S_1 and NetLoft1_W_0
- OK   Pallet P12 gap measured 7.0 (declared 7) between HRock_B and HRock_A
- OK   Pallet P13 gap measured 7.0 (declared 7) between C_T2_W2_S_1 and C_T2_W2_S_0
- OK   Vault V1 sits in Hall, Hall_W_0
- OK   Vault V2 sits in Hall, Hall_S_0
- OK   Vault V3 sits in Pub, Pub_S_0
- OK   Vault V4 sits in Trawler_BowA
- OK   Vault V5 sits in ApronLow_0_0, ApronLow_1_0
- OK   Vault V6 sits in C_T1_W2, C_T1_W2_S_0
- OK   Vault V7 sits in C_T0_W4, C_T0_W4_S_0
- OK   Vault V8 sits in C_T2_W4, C_T2_W4_S_1
- OK   Vault V9 sits in T1W_lane_6_0
- OK   Killer spawn 45 studs from the nearest obelisk
- OK   Survivor spawns from the killer spawn: 239, 227, 204, 251

## Traversal and sightlines

- Route G1 -> G2 (gate to gate): 366 studs = 20 s at 18.4 studs/s
- Route NW corner -> SE headland: 540 studs = 29 s at 18.4 studs/s
- Route W -> E along the T1 lane: 374 studs = 20 s at 18.4 studs/s
- Route N -> S: main street to the quay: 264 studs = 14 s at 18.4 studs/s
- Sightline main street (3D: band crests + fog cut it): open for 254 of 254 studs
- Sightline quay lane: open for 11 of 150 studs (cut by Winch)
- Sightline T1 lanes: open for 49 of 372 studs (cut by T1W_end_0_0)
- Sightline harbour bed: open for 40 of 140 studs (cut by Trawler_Stern)
- Sightline hall to headland: open for 16 of 136 studs (cut by Crane)

## Marker table

| # | Type | X | Z | Facing | Forward (x, z) | Extra | Where |
|---|---|---|---|---|---|---|---|
| 1 | Obelisk | 22 | 34 | 90 | (1.0, -0.0) |  | O1 market hall sale floor, north-west bay (ceiling 22) |
| 2 | Obelisk | -47 | 109 | 90 | (1.0, -0.0) |  | O2 harbour bed, west of the stranded trawler |
| 3 | Obelisk | -76 | -99 | 90 | (1.0, -0.0) |  | O3 upper lanes: walled yard on the T2 terrace |
| 4 | Obelisk | 36 | -54 | 270 | (-1.0, 0.0) |  | O4 the Anchor's back yard of barrels |
| 5 | Obelisk | -118 | 139 | 0 | (0.0, -1.0) |  | O5 boat-shed yard, between the sheds and the cliff |
| 6 | Obelisk | 108 | 140 | 270 | (-1.0, 0.0) |  | O6 lifeboat station, south apron |
| 7 | Obelisk | 158 | -19 | 180 | (0.0, 1.0) |  | O7 east lanes: walled yard on the T1 terrace |
| 8 | Altar | 36 | 34 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A1 market hall sale floor (ceiling 22) |
| 9 | Altar | 92 | 74 | 270 | (-1.0, 0.0) | Radius=6; Headroom=16 | A2 quay apron east of the market hall |
| 10 | Altar | -146 | 66 | 90 | (1.0, -0.0) | Radius=6; Headroom=16 | A3 west quay plaza behind the net lofts |
| 11 | Altar | -116 | -19 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A4 T1 west yard |
| 12 | Altar | -31 | -19 | 0 | (0.0, -1.0) | Radius=6; Headroom=16 | A5 T1 yard beside the main street |
| 13 | Altar | 68 | -19 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A6 T1 east yard |
| 14 | Altar | -148 | 138 | 90 | (1.0, -0.0) | Radius=6; Headroom=16 | A7 west quay yard south of the boat sheds |
| 15 | Altar | -116 | -99 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A8 T2 west yard |
| 16 | Altar | -31 | -99 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A9 T2 yard beside the main street |
| 17 | Altar | 18 | -99 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A10 T2 east yard |
| 18 | Altar | 68 | -99 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A11 T2 east yard 2 |
| 19 | Altar | -70 | -176 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A12 top terrace, west of the gate |
| 20 | Altar | 46 | -176 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A13 top terrace, east of the gate |
| 21 | Altar | 156 | -99 | 180 | (0.0, 1.0) | Radius=6; Headroom=16 | A14 T2 far east yard |
| 22 | Altar | 140 | 104 | 270 | (-1.0, 0.0) | Radius=6; Headroom=16 | A15 east shore, below the headland path |
| 23 | Altar | 156 | 152 | 0 | (0.0, -1.0) | Radius=6; Headroom=16 | A16 headland, south of the rocks |
| 24 | Pallet | 31.5 | 48 | 0 | (0.0, -1.0) | GapWidth=7 | P1 market hall: aisle between the stall islands (the one pallet inside) |
| 25 | Pallet | 27.2 | -45 | 90 | (1.0, -0.0) | GapWidth=7 | P2 the Anchor: back door onto the barrel yard |
| 26 | Pallet | -6 | 105 | 0 | (0.0, -1.0) | GapWidth=7 | P3 stranded trawler: the hull breach |
| 27 | Pallet | -117 | 88.8 | 180 | (0.0, 1.0) | GapWidth=7 | P4 boat shed 1: north door |
| 28 | Pallet | -137 | 127.2 | 0 | (0.0, -1.0) | GapWidth=7 | P5 boat shed 2: south door |
| 29 | Pallet | -41 | 71.2 | 0 | (0.0, -1.0) | GapWidth=7 | P6 chandlery: shop door onto the quay lane |
| 30 | Pallet | -81 | -28 | 0 | (0.0, -1.0) | GapWidth=7 | P7 T1 west yard gateway |
| 31 | Pallet | 63 | -28 | 0 | (0.0, -1.0) | GapWidth=7 | P8 T1 east yard gateway |
| 32 | Pallet | -35 | 86.5 | 90 | (1.0, -0.0) | GapWidth=7 | P9 beached crabber against the quay wall |
| 33 | Pallet | 88.8 | 107 | 270 | (-1.0, 0.0) | GapWidth=8 | P10 lifeboat station: north bay door |
| 34 | Pallet | -81 | 71.2 | 0 | (0.0, -1.0) | GapWidth=7 | P11 net loft 1: loft door |
| 35 | Pallet | 146 | 135.5 | 90 | (1.0, -0.0) | GapWidth=7 | P12 headland: rock to rock |
| 36 | Pallet | -71 | -120.8 | 0 | (0.0, -1.0) | GapWidth=7 | P13 T2 cottage door on the upper lane |
| 37 | Vault | 10.8 | 41 | 270 | (-1.0, 0.0) | Width=6 | V1 market hall west window, the 'god window' |
| 38 | Vault | 25 | 65.2 | 180 | (0.0, 1.0) | Width=6 | V2 market hall quay window |
| 39 | Vault | 13 | -40.8 | 180 | (0.0, 1.0) | Width=6 | V3 the Anchor, bar window onto the lane |
| 40 | Vault | 12.0 | 109 | 0 | (0.0, -1.0) | Width=6 | V4 trawler hull split over the keelson |
| 41 | Vault | 50 | 74 | 0 | (0.0, -1.0) | Width=6 | V5 low quay wall on the market apron |
| 42 | Vault | -81 | -40.8 | 180 | (0.0, 1.0) | Width=6 | V6 cottage window, T1 west row |
| 43 | Vault | -161 | 39.2 | 180 | (0.0, 1.0) | Width=6 | V7 cottage window, T0 west row |
| 44 | Vault | -141 | -120.8 | 180 | (0.0, 1.0) | Width=6 | V8 cottage window, T2 west row |
| 45 | Vault | -71 | -28 | 0 | (0.0, -1.0) | Width=6 | V9 low yard wall, T1 west lane |
| 46 | ExitGate | -9 | -180 | 0 | (0.0, -1.0) | OutDir=0.0,0,-1.0; Pad=22x22 | G1 top of the main street, where the road leaves the village |
| 47 | ExitGate | 170 | 98 | 90 | (1.0, -0.0) | OutDir=1.0,0,-0.0; Pad=22x22 | G2 headland path, east edge |
| 48 | HatchSpawn | -9 | 76 | 0 | (0.0, -1.0) | Pad=6x6 | storm-drain grate at the foot of the main street |
| 49 | HatchSpawn | 43 | -46 | 0 | (0.0, -1.0) | Pad=6x6 | cellar trapdoor in the Anchor's yard |
| 50 | HatchSpawn | -6 | 119.5 | 0 | (0.0, -1.0) | Pad=6x6 | sluice cover below the trawler breach |
| 51 | HatchSpawn | 30 | -114 | 0 | (0.0, -1.0) | Pad=6x6 | storm-drain grate on the upper lane |
| 52 | HatchSpawn | -97 | 100 | 0 | (0.0, -1.0) | Pad=6x6 | drain grate on the west quay lane |
| 53 | Locker | 75 | 27.5 | 0 | (0.0, -1.0) |  | market hall cold store, north wall |
| 54 | Locker | 55 | 27.5 | 0 | (0.0, -1.0) |  | market hall auction office, north wall |
| 55 | Locker | 6 | -58.5 | 0 | (0.0, -1.0) |  | the Anchor bar room, north wall |
| 56 | Locker | 100 | 103.5 | 0 | (0.0, -1.0) |  | lifeboat station, north wall |
| 57 | Locker | -41 | 53.5 | 0 | (0.0, -1.0) |  | chandlery stock room, north wall |
| 58 | Locker | 68.5 | 30 | 90 | (1.0, -0.0) |  | market hall ice room, east wall |
| 59 | Chest | 62 | 64 | 0 | (0.0, -1.0) |  | market hall loading bay |
| 60 | Chest | 23 | -57 | 0 | (0.0, -1.0) |  | the Anchor snug |
| 61 | Chest | -112 | 125 | 0 | (0.0, -1.0) |  | boat shed 1 |
| 62 | Chest | 122 | 106 | 0 | (0.0, -1.0) |  | lifeboat station, beside the boat |
| 63 | Chest | -26 | 98 | 0 | (0.0, -1.0) |  | beside the beached crabber |
| 64 | KillerSpawn | 8 | -19 | 180 | (0.0, 1.0) |  | village green in front of the Anchor (T1 terrace) |
| 65 | SurvivorSpawn | -170 | -178 | 0 | (0.0, -1.0) |  | NW, top terrace by the hill |
| 66 | SurvivorSpawn | 170 | -178 | 0 | (0.0, -1.0) |  | NE, top terrace by the hill |
| 67 | SurvivorSpawn | -176 | 70 | 0 | (0.0, -1.0) |  | SW, west quay plaza |
| 68 | SurvivorSpawn | 176 | 168 | 0 | (0.0, -1.0) |  | SE, headland |
