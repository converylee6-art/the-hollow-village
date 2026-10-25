# Saltmarsh Harbour - hand-off package

Map for **The Hollow** (Roblox, OG Dead by Daylight style): a drowned fishing village on a cold northern coast, taken at low tide
with its harbour half drained. Built without Roblox Studio: layout plan, Blender models with renders and the `VillageBuilder.luau` builder.

```
Village/
  README.md             this file: import steps, export scale, asset list, known issues
  plan/                 layout_plan.png / .svg, markers.csv, PLAN.md, AUDIT.md, make_plan.py (source of truth),
                        layout_placements.py, make_builder.py, hollow_builder_engine.luau, test/ (Luau VM test + preview)
  blender/              Python scripts that generate every model, texture and render (build_*.py, make_textures.py)
    scenes/             one .blend per asset (group folders) + concept_map.blend
  fbx/                  one FBX per asset, with a <Asset>_COL collision proxy where it matters
  textures/             PBR maps, 1024 px: <set>_color / _normal / _rough / _metal (.png); roblox512/ has 512 px copies
  renders/              per-asset review renders (front, back, top, clay), contact sheets, RENDERS.md, concept_*.png
  VillageBuilder.luau   Phase 3 builder: run once in the Studio command bar (generated)
```

## Export scale and axes

- **1 Blender unit = 1 Roblox stud.** Doors are 7 x 10, the vault window 6 wide with a sill at 3, wall modules 10 long and 22 to the eave.
- FBX export: `apply_unit_scale=True`, `FBX_SCALE_ALL`, `global_scale=1`, forward `-Z`, up `Y`. In Studio use **Asset Manager > Bulk Import**
  with the importer scale at **1**. Check `Stone_Wall10_Door`: 10 studs long, door opening 7 wide x 10 tall.
- Every asset's pivot is the base centre (wall modules: the wall's centre line; the outside face is -Y). The builder places each model from its
  **visible-geometry bounds** (`CONFIG.Bounds`), so it does not depend on the pivot the importer assigns.
- Models are Z-up in Blender, the exporter writes Y-up.

## Import and run

1. Import every FBX in `fbx/` into **ServerStorage.VillageKit**, one Model per file, named after the file.
2. Paste `VillageBuilder.luau` into the command bar and run it once. It aborts without changing anything if `workspace.VillageMap` already
   exists or the map region already holds terrain (`CONFIG.OverwriteTerrain = true` to override).
3. Read the report in Output: model/marker counts, terrain lifted under footprints, seating warnings, the clear-space check for altars,
   obelisk boxes and exit-gate pads, parts, triangles, lights, particles.

## Materials and textures

Procedural and tileable (`blender/make_textures.py`), PBR (colour, normal OpenGL +Y, roughness, metalness), UVs in stud units.

| Set | Used on |
|---|---|
| stone_rubble / stone_wet / stone_ashlar | cottage and hall walls / wet plinths, quay foot / quoins, copings, quay walls, steps |
| plaster | upper storeys (limewash render), lighthouse bands |
| slate_roof / pantile_roof | hall, pub, cottage and station roofs / pantile cottages |
| wood_tar / wood_grey | tarred sheds and lofts / doors, shutters, stalls, furniture, partitions |
| iron_rust, trim_props | ironwork, gutters, ladders / 8-strip trim sheet: rope, rust, tar, brass, galvanised, red lead, harbour blue, limewash |
| rock_sea, bark, boat_paint (tinted per boat) | cliffs and boulders, trees, boats and the trawler hull |
| weed_card, grass_card, gorse_card, net_card | alpha cards: seaweed, rough grass, gorse, fishing nets |
| sign_anchor, clock_face, crate_fish | pub sign, hall clock, stencilled fish crates (a fish on a crate and a sign only) |
| decal_leak_purple, decal_veins_red | subtle deep-violet leaks by obelisks, dark red veins by 4 altars (A1, A5, A9, A14) |
| sky_cloud, hill_ring, headland_ring, surf | boundary cards (alpha) |

The alpha-card and sign / crate textures (weed, grass, gorse, net, anchor sign, fish crate) were generated for set dressing that was cut (see `../DONE.md`) and are unused by the 44 delivered assets.

Emissive parts (lamp glass, lantern core) use plain colours; the builder adds the lights.

## Named parts

`Door_*` (doors are modelled **open**), `Window_*`, `Window_Vault_*` (6-wide openings), `Window_Attic_*`, `Door_Loft_*`. To keep Roblox instance counts low
each asset is merged into one mesh per class and material (`Body_<mat>`, `Door_<mat>`, `Window_<mat>`); the class prefix is what you search for.

## Collision

`<Asset>_COL` boxes (walls split at door openings), sloped slabs for the steps / slipway / lifeboat ramp (11.3 degrees, the same plane as the
terrain ramps), vertical-walled boxes over the trawler footprint (the heeled hull cannot be climbed). Decoration ships without a COL mesh.

## The terrain (Phase 3, `CONFIG.Terrain`)

Spec from `plan/make_plan.py`, mirrored by `hollow_terrain.py`: harbour bed Mud (Y 0), quay Slate (Y 8), four Grass terraces (Y 8 / 13.5 / 19 / 24.5)
joined by graded bands (10.4 degrees), Pavement main street, Cobblestone lanes, Rock cliffs, sea = terrain Water (Y -3) beyond the sea wall,
the channel trench behind a kerb (thin Water sheet at Y -2.2, 3.5 below the bed), steep wooded-hill boundary banks and invisible barriers.
The engine gained two generic features for this map: `Terrain.Water` polygons (fill ground below a surface with Water) and `Terrain.Barriers`
(invisible walls), plus per-emitter settings and a sweeping spotlight (`sw`) for the lighthouse beam.

## Known issues and honest gaps

See `../DONE.md`.
