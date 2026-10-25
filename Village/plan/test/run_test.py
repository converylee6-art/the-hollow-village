#!/usr/bin/env python3
"""
Runs the generated builder in a real Luau VM against the Roblox mock, with a kit built from bounds.json.
Needs the small Rust host (mlua + vendored Luau) - build it once with:
    cargo build --release   (in a folder with the Cargo.toml / src/main.rs shown in README_TEST.md)
Usage: python3 run_test.py <builder.luau> <bounds.json> <KitName> <luauhost binary>
"""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
TMPDIR = os.environ.get("TEST_DUMP_DIR", "/tmp")

def lua(v):
    if isinstance(v, dict): return "{" + ", ".join(f'["{k}"] = {lua(x)}' for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)): return "{" + ", ".join(lua(x) for x in v) + "}"
    return repr(v)

def main(builder, bounds, kit, host):
    b = json.loads(Path(bounds).read_text())
    kitsrc = f"KIT_BOUNDS = {lua(b)}\nBUILD_KIT({kit!r}, KIT_BOUNDS, true)\n"
    with tempfile.TemporaryDirectory() as td:
        kp = Path(td) / "kit.luau"; kp.write_text(kitsrc)
        r = subprocess.run([host, str(HERE / "roblox_mock.luau"), str(kp), builder, str(HERE / "verify_build.luau")],
                           capture_output=True, text=True, timeout=600)
    out = r.stdout + r.stderr
    (Path(TMPDIR) / (Path(builder).stem + ".dump.txt")).write_text("\n".join(l for l in out.splitlines() if l.startswith(("TERR ", "PLACED "))))
    keep = [l for l in out.splitlines() if l.startswith(("VERIFY", "LUAU", "PLACEMENT", "WARN", "Clear", "CLEAR", "Parts", "Triangles", "Shadow", "Seating", "MISSING", "  lifted", "  warning", "  terrain", "  placed"))]
    print("\n".join(keep))
    return r.returncode

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
