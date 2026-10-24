# Build brief: "Saltmarsh Harbour", a new map for The Hollow

You are a senior level designer and 3D environment artist. You are building the next map for **The Hollow**, a Roblox asymmetric horror game in the spirit of **OG Dead by Daylight** (1 killer vs 4 survivors). Work slowly and carefully. Quality matters more than speed. The owner rejects anything that looks primitive, random or cheap.

You do **not** have Roblox Studio. You deliver:
- a layout plan;
- 3D models made in Blender, with renders;
- a Luau builder script.

Our team then imports your models and runs your script in Studio. After that, **we** place our own gameplay assets (obelisks, altars, exit gates, pallets, hatch, lockers, chests) on the **markers** you leave. You never model those assets. You only mark where they go.

---

## 1. The fantasy

A small fishing village on a cold northern coast, dragged out of the real world into The Hollow at low tide, with its harbour still half drained.

- **Time:** deep night. **No moon and no stars.** The sky is a low, heavy, near-black cloud ceiling.
- **Weather:** sea fog rolling in off the water, a light wind, wet stone everywhere. Distant waves you never see.
- **Feel:** a tight, steep little harbour town: stone cottages stacked up the slope, narrow lanes, slipways, nets and boats left mid-work. The harbour bed is exposed mud and weed, and a big old fishing trawler lies stranded on it, tilted on its side. It is the map's landmark.
- **Reference vibe:**
  - Real Cornish and Yorkshire harbour villages (Mousehole, Polperro, Staithes, Robin Hood's Bay), New England fishing towns (Gloucester, Stonington), and Scottish east-coast harbours.
  - The mood of *The Fog* (1980), *The Lighthouse* (2019) and *Dagon* (2001), without their monsters.
  - DBD's **Haddonfield** and **Léry's** for how a dense, built-up map plays. Never copy their layouts.
- **Light:** dim lamps in a few cottage windows, a guttering harbour lamp on the quay, the pub's sign lamp, and the slow sweep of a weak, dying lighthouse beam out at sea (it never lights the play area brightly). The strongest light on the map is the **deep purple glow of our obelisks**. The map must stay dark.

### Lore tie (The Hollow)
- **Red means evil:** the hungry force behind the hunt, plus the killers and the altars.
- **Purple means help and hope.**
- The village was taken mid-evening: a pot left on a stove, a half-mended net, a pint on the pub bar, the lifeboat doors open.
- The stranded trawler is the place everyone remembers. Its name board is blank where the name should be.
- Near each obelisk, a faint purple light leaks from cracks nearby, as if the light is trying to get out. Treat this as a subtle decal or emissive. It must be subtle.
- Near the altars, thin **dark red veins** run through the cracks in the ground. Keep it rare, not everywhere.

### Content rules (absolute)
- No blood, bones, gore or corpses of any kind.
- No human figures or faces: no mannequins, scarecrows, dolls, statues or portraits of people.
- No dead animals.
- No drowned bodies, no sea creatures, no fish guts or gutting tables with fish on them. Fish can appear only on signs, a weather vane or crates marked with a fish stencil.

---

## 2. Scale and units (Roblox)

- Work at **1 Blender unit = 1 Roblox stud**. Note the export scale in your README.
- **Reference sizes in studs:**

  | Object | Size in studs |
  |---|---|
  | Survivor (R6 character) | about 5 tall, 2 wide (shoulders 4) |
  | Killer | about 6–9 tall (some killers are big, some float) |
  | Altar (ours, replaces the hook) | a black stone pillar, up to about 5 tall and 5 wide. The hooked survivor **floats about 4 studs above its top**, so the whole altar plus survivor reaches about **11 studs**. The final size is still being tuned. |
  | Exit gate (ours, door width) | 14.5 |
  | Ceiling clearance in buildings | at least 12 (the killer camera must fit) |
  | Doorways | at least 6 wide, at least 9 tall |
  | Window vault opening | 6 wide, sill at 3 high |
  | Pallet gap | about 7 wide |
  | Free space around each obelisk marker | at least 7 × 6 × 7 (it is a tall stone pillar about 9–10 studs high) |
  | Free space around each altar marker | a circle of radius **6** on flat floor, with **16** studs of headroom (the killer stands beside it, a rescuer stands beside it, and the survivor floats above it) |
  | Corridors and lanes | at least 8 wide; main chase lanes 12+ |

- **Playable area:** about **380 × 380 studs**, surrounded by an unclimbable boundary: high sea cliffs and a rocky headland on one side, the steep wooded hill behind the village, and the sea wall plus impassable surf and fog on the water side. Put every layout number in a single `CONFIG` table at the top of the builder so we can rescale.
- **Only the ground floor is playable.** Cottages, the pub and the net lofts have real-looking upper floors from outside but are decoration only upstairs. Stairs inside may exist as set dressing if they are blocked logically (a collapsed landing, a boarded hatch).
- **Slopes:** the village climbs up from the harbour. Keep every playable lane and yard under 12 degrees, using steps only where both killer and survivor can still run them (wide, shallow flights with handrails), and put every marker on flat ground.

---

## 3. Layout (the most important part)

Design it like a **real DBD map**: deliberate tiles, fair loops, readable landmarks. Never scatter things at random. **Every object has a reason to be where it is.**

### Zones (landmarks)

**A. The Fish Market Hall (main building, about 70 × 40 studs).**
- A long stone and timber market hall on the quay, with a slate roof and a clock over the door.
- Ground floor: the open sale floor with empty stalls, an auction office, a cold store, an ice room, and a loading bay onto the quay.
- **At least three exits** on different sides.
- One strong but breakable **main-building loop**: a window-vault "God window" equivalent and one pallet inside.
- **The building must not be a safe infinite.**

**B. The Stranded Trawler (landmark).**
- A big wooden or steel-hulled fishing trawler (about 60 studs long), lying tilted on the drained harbour bed, propped on its side on old timber shores.
- A **breach in the hull** makes a walk-through tunnel: in one side, through the hold, out the other. It is a strong loop with one pallet at the breach and one vault through a split in the hull.
- Its deck and wheelhouse are not playable (too high and tilted). Make sure nobody can climb onto it.
- Ropes and chains run from it to the harbour wall rings, all properly attached.

**C. The Harbour Bed.**
- The exposed mud, weed, rocks and old mooring chains between the harbour walls. Small boats lie on their sides on the mud.
- Low, open and dangerous-looking: the map's main **dead zone**, broken up by the beached boats and the trawler.
- A stone **slipway** and two sets of stone harbour steps lead down from the quay, so the bed connects back up in several places.

**D. The Lanes (the village itself).**
- Rows of stone fishermen's cottages climbing the hill, with narrow lanes, alleys, small walled yards, outhouses, washing lines (empty) and low garden walls.
- Lanes at least 8 wide, the main street 12+.
- Alley shortcuts and walled yards make jungle-gym and T/L-wall loops.
- **The pub** ("The Anchor") on the main street: a smaller building with a bar room and a back yard of barrels. It is the **shack-style tile**: one window vault plus one pallet at its back door.

**E. The Boat Sheds and Net Lofts.**
- Along the far quay: tarred timber sheds where boats were repaired, net lofts, a chandlery, lobster pots stacked against walls, a slipway winch.
- Long sheds with doors at both ends make walk-through loops.

**F. The Lifeboat Station and Headland.**
- A stone lifeboat station on the headland, doors open, the boat ramp running down to the water.
- The headland path up to the coastguard lookout and the **lighthouse** (the lighthouse itself is outside the playable area, as a landmark on the point).
- Rocks, gorse and a low stone wall make filler loops here.

**G. The Hatch area.**
- Storm-drain grates, a cellar trapdoor behind the pub, a sluice cover on the harbour wall.
- Mark several candidate spots (at least 4). The game picks one.

### Gameplay counts and markers

Leave a marker for every one of these. **Do not model these objects.**

| Marker | Count | Rules |
|---|---|---|
| `Obelisk` | **7** | Spread so no two are within 70 studs, with no "3-gen" cluster. At least 1 in or beside the market hall, 1 by the trawler, 1 in the lanes, 1 by the pub, 1 at the boat sheds, 1 at the lifeboat station or headland. Each needs a 7×6×7 clear box and a short facing direction. |
| `Altar` | **14–16** | Even spread. No more than 3 within 40 studs of each other. On flat ground, never on slopes over 10 degrees. Each needs the radius-6, 16-headroom clear space from section 2, so not under low roofs or in narrow lanes. Give a facing direction (the side the killer approaches from). |
| `Pallet` | **12–14** | Each at a real gap between two solid things: cottage walls, yard gateways, the trawler breach, shed doors, a beached boat and a wall. Give the forward direction (the way it falls) and the gap width. |
| `Vault` | **8–10** | Cottage and market hall windows, the pub window, the trawler hull split, a low harbour wall. Give the centre, the forward direction across, and the width. |
| `ExitGate` | **2** | On opposite sides of the map, at least 200 studs apart: one at the top of the main street where the road leaves the village, one on the headland path. Leave a flat 22 × 22 stud pad. Give the direction pointing out of the map. |
| `HatchSpawn` | **4+** | Flat, clear 6 × 6 pads. |
| `Locker` | **5–7** | Against interior walls: the market hall, the pub, the lifeboat station, the chandlery. Give the wall-facing direction. |
| `Chest` | **4–6** | Inside or beside buildings, boats and sheds. |
| `KillerSpawn` | **1** | Centre-ish, but not on an obelisk. |
| `SurvivorSpawn` | **4 groups** | Spread around the edges, far from the killer spawn. |

### DBD balance rules
- About **30–40% of tiles are strong, 40% medium, the rest weak or dead zones**. The harbour bed is the intended dead zone.
- No two strong loops back-to-back, and no unbreakable infinites. The trawler loop is strong but must be breakable.
- The killer must be able to cross the map edge-to-edge in about **35–45 seconds at 18.4 studs/s**. Check this with your path lengths, including the slopes and steps.
- **Sightlines:** the fog and the tight lanes cut vision. Break sightlines at around 40–60 studs. The trawler's tilted hull and the lighthouse beam are the landmarks you can always find.

### Deliverable for this phase
- A **top-down plan** (PNG and SVG) on a 10-stud grid.
- Zones labelled, with every marker drawn using a legend.
- Arrows for pallet fall directions and vault directions.
- Loop outlines drawn and named.
- Sightline notes.
- A table listing every marker with X, Z and facing.

> **Phase 1 done: keep going.** Check the plan against this section, write what you checked and any gaps into `plan/AUDIT.md`, commit and push, then go straight on to Phase 2. **Do not stop or wait for approval.** The owner checks back only when every phase is finished.

---

## 4. Models (Blender)

Real, well-made models only. **No props built from plain boxes. No low-effort primitives.** Silhouettes must read in the dark.

### Asset list (minimum)

- **Buildings**
  - Fish market hall: modular stone and timber walls, windows, doors, roof with clock gable, stalls, auction office, cold-store door.
  - Fishermen's cottages: 5–6 distinct stone designs (render, slate or pantile roofs, chimneys, porches), modular so rows can be built.
  - The pub, with bar counter, settles, tables, barrels, sign bracket.
  - Boat sheds, net lofts, chandlery, lifeboat station with ramp.
  - The lighthouse and coastguard lookout (exterior only).
- **The trawler:** hull with the walk-through breach, wheelhouse, mast, winch, nets, the timber shores propping it.
- **Harbour:** quay walls, harbour steps, slipways, bollards, mooring rings and chains, ladders, small beached boats (3 designs), lobster pots, fish boxes (empty), buoys, coiled rope, a harbour crane.
- **Lanes:** garden walls, gates, outhouses, washing poles, benches, bins, a phone box, a post box, lamp posts (most dead), flower tubs gone to weeds.
- **Natural:** sea-cliff and headland rocks, gorse, rough grass, seaweed on the harbour bed, wind-bent trees on the hill.
- **Sky and boundary:** the sea and surf beyond the harbour mouth, the far headland silhouette, the cloud card.

### Technical rules (Roblox)
- **Triangles:** at most **10k triangles per mesh**, with a hard cap of 20k. Split big buildings into modules.
- **Materials:** PBR textures of colour, normal, roughness and metalness at **1024 px or less**, with shared trim sheets where you can (brick, stone, plaster, tile, wood, iron). Export the final Roblox versions at 512 px.
- Export **FBX**, one asset per file, with the pivot at the base centre. Name the parts clearly so we can find doors and windows: `Door_*`, `Window_*`, `Stairs_*`.
- **Collision:** collision must stay simple. For each asset, include a simple **collision proxy mesh** named `<Asset>_COL`, or state which parts should use box collision.
- **Age and wear:** salt crust, lichen on stone, rust streaks under every iron fitting, tar on timber, wet dark stone at the bottom of every wall, weed on the harbour bed. Make it look real, never a flat dirty texture.
- **Real-world logic:** check this before every render.
  - Nothing floats.
  - Every stair, ladder, beam, pipe, gutter and wire is supported and connected.
  - No stairs lead nowhere. Blocked stairs are blocked by something you can see.
  - No walls clip into each other.
  - Every door is a real opening.

### Deliverable for this phase
For each asset:
- 3 renders (front three-quarter, back three-quarter, top);
- the renders use dark "night" lighting **plus** one neutral clay render, so form can be judged;
- the triangle count;
- the file list.

> **Phase 2 done: keep going.** Check every render against sections 4 and 7, fix whatever fails, commit and push, then go straight on to Phase 3. **Do not stop or wait for approval.**

---

## 5. The builder script (Luau, run once in the Studio command bar)

Write **`VillageBuilder.luau`**. It assumes your FBX models are imported into `ServerStorage.VillageKit`, each under its file name.

**What it does, in order:**

1. **Safety**
   - Abort if `workspace.VillageMap` already exists. Never delete or move anything outside it.
   - Our team hand-edits maps, so the script must never touch other folders.
2. **Terrain.** The ground is **Roblox Terrain**, never an imported ground mesh.
   - Harbour bed: `Mud` with `Ground` and `Rock` patches; a thin sheet of terrain `Water` only in the deepest channel, below walking level and fenced or walled off.
   - Lanes and quays: `Cobblestone` and `Slate` for the old streets and quay tops, `Pavement` for the main street.
   - Hill and headland: `Grass`, `Ground` and `Rock` slopes, all playable areas under 12 degrees.
   - The sea beyond the boundary: terrain `Water`, unreachable.
   - Give the terrain helper functions clear names and comments.
3. **Placement**
   - Place every model at the coordinates from your Phase 1 plan, seated **on** the ground.
   - Raycast down to the terrain and set the model base about 0.05 studs into the surface.
   - **Lift, never carve:** never carve terrain to fit a building. If a corner floats, raise the terrain or add a footing.
   - Report any model whose base ends up more than 0.3 studs off the ground.
4. **Markers**
   - Create `workspace.VillageMap.Markers`.
   - For each marker, make an anchored, invisible, `CanCollide = false` Part named after its type (`Obelisk`, `Altar`, `Pallet`, `Vault`, `ExitGate`, `HatchSpawn`, `Locker`, `Chest`, `KillerSpawn`, `SurvivorSpawn`).
   - The Part's CFrame looks along the marker's forward direction, and its bottom face sits exactly on the floor.
   - Set these attributes:

     | Marker | Attributes |
     |---|---|
     | Pallet | `GapWidth` |
     | Vault | `Width` |
     | ExitGate | `OutDir` (Vector3) |

   - Also tag each marker with `CollectionService` as `Marker_<Type>`.
   - Marker sizes: Obelisk 7×6×7, Altar 12×16×12 (its clear space), the others 4×1×4, so they are easy to see when we toggle transparency.
5. **Lighting.** Put all values in one table so we can tune them. Starting values:
   - `ClockTime` 0
   - `Brightness` 0.6
   - `ExposureCompensation` -0.3
   - `Ambient` (14, 16, 20)
   - `OutdoorAmbient` (26, 30, 36)
   - `EnvironmentDiffuseScale` 0.3
   - `EnvironmentSpecularScale` 0.5 (wet stone should catch a little light)
   - `Atmosphere` density 0.45, `Color` (64, 72, 80), `Decay` (38, 44, 52), `Haze` 2.4, `Glare` 0
   - `Sky` with `CelestialBodiesShown = false` (no moon, no stars) and a near-black cloud skybox
   - `ColorCorrection`: slight desaturation, a cold blue-green tint, a little extra contrast
   - **Note:** our screenshots look darker than the owner's screen, so set every light by value and lean darker. Never brighten the scene for a screenshot or a demo.
6. **Lights**
   - Warm dim light in 4–6 cottage windows, not all.
   - The pub sign lamp and one dim lamp inside the bar.
   - A guttering harbour lamp on the quay.
   - The dying lighthouse beam: a slow-turning, weak, narrow beam out to sea that never floods the play area.
   - Keep `Shadows = true` only on 4–6 key lights. Everything else is shadowless.
7. **Weather and effects**
   - Sea fog: a few low, slow fog emitters over the harbour bed and the quay.
   - Fine spray at the harbour mouth, far from the play area.
   - No more than about 300 particles alive at once.
8. **Sound anchors.** Put empty `Attachment`s named `Snd_Waves`, `Snd_Wind`, `Snd_Gulls_Distant`, `Snd_Rigging`, `Snd_PubSign` and `Snd_Lighthouse` at sensible spots. We add the audio.
9. **Report.** Print a summary:
   - counts of every model and marker;
   - any seating warnings;
   - total part, MeshPart and triangle estimates.

### Performance (must run on phones)
- Keep **visible instances under about 6,000**.
- Use instancing-friendly reuse: the same mesh many times beats unique meshes.
- No unanchored parts.
- Set `CanTouch = false` and `CanQuery = false` on decoration.
- `CastShadow = false` on small props.

---

## 6. What we do after you (so you know what to leave room for)

- We swap the markers for our real assets:
  - purple stone obelisks;
  - **altars**: black stone pillars with glowing red cracks. The killer lays the survivor on top and they float up above it, held by red wisps, until someone rescues them;
  - our exit gates, which are 14.5 studs wide;
  - our pallet and vault systems;
  - lockers, chests and the hatch.
- Altars sit at true floor level: everything around an altar must be at the same floor height, with nothing overhead inside its clear space.
- Exit-gate pads, obelisk boxes and altar spaces must be **completely clear**: no props, hedges, overhangs or low ceilings.

---

## 7. Hard "never" list

- **No primitive-box props, and no random or procedural scattering** of props, rocks, trees or debris. Every placement is deliberate.
- **No floating or clipping.** No stairs, walkways, pipes or wires that lead nowhere.
- **No carving terrain to fit buildings.** Lift and seat them.
- **No playable upper floors**, and no way to climb onto the trawler's deck.
- **No bright lighting, sun, moon, stars or daytime feel.**
- No neon purple anywhere. Purple stays a deep, rich violet, and only where this brief puts it.
- Red is for evil only: the cracks near altars.
- No blood, bones, gore, corpses, human figures, faces or dead animals.
- **Don't copy DBD map layouts or buildings, or any film's real locations.** Take inspiration and make it ours.
- **Don't stop between phases to wait for approval.** Work through Phase 1, Phase 2 and Phase 3 one after another. The owner checks back when everything is done.

---

## 8. Final hand-off package

```
Village/
  README.md            import steps, export scale, asset list, known issues
  plan/                layout_plan.png, layout_plan.svg, markers.csv (type,x,z,facing,extra)
  blender/             .blend source files + the Python scripts you used
  fbx/                 one FBX per asset (+ _COL proxies)
  textures/            PBR maps, 1024 px max (512 px Roblox exports)
  renders/             review renders per asset + 6 in-map concept shots at night
  VillageBuilder.luau   the builder script
```

### Quality bar
At the end of each phase, audit your own work against this brief and list anything you could not meet, with the reason. Be honest about gaps. The owner checks every render for floating, clipping and illogical structure.
