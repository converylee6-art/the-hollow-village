# Builder test harness

Runs the generated builder in a real Luau VM against a Roblox API mock, then checks the result.

```
cd luauhost && cargo build --release          # mlua + vendored Luau, ~1 minute
cd .. && python3 run_test.py ../../IceCampBuilder.luau ../../renders/bounds.json IceCampKit luauhost/target/release/luauhost
python3 preview.py $TEST_DUMP_DIR/IceCampBuilder.dump.txt ../markers.csv ../../renders/builder_preview.png
```

- `roblox_mock.luau`: Vector3, CFrame, Region3, Enum, Instance trees, Models, Terrain voxels, services.
  The kit is built from `bounds.json` with deliberately offset pivots.
- `verify_build.luau`: every model within 0.05 studs of the plan, markers sized/tagged/attributed,
  render-only parts removed, collision proxies invisible, everything anchored.
- Lint: `selene` with a minimal Roblox globals std (`std = "roblox_min"`).
