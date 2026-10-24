#!/usr/bin/env python3
"""Verify GCam's OUTPUT projection-camera selector table and constructor constants."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]  # archived decompile repository root
HELPER = ROOT / "research/photosphere/checkpoint186/render-camera-intrinsics.py"
if not HELPER.exists():  # sibling fallback for the combined local workspace
    HELPER = ROOT.parent / "decompile189/research/photosphere/checkpoint186/render-camera-intrinsics.py"
SPEC = importlib.util.spec_from_file_location("camera_probe", HELPER)
assert SPEC and SPEC.loader
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

raw, stream, elf, loads, relocs, digest = probe.load_image()
assert digest == EXPECTED
projection = probe.disassemble(raw, loads, 0x1189d8, 0xe0)
ins = probe.instruction_map(projection)
table = probe.image_bytes(raw, loads, 0x62e27, 6)
targets = [0x118a0c + value * 4 for value in table]
assert table == bytes.fromhex("0000060c1e00")
assert targets == [0x118a0c, 0x118a0c, 0x118a24, 0x118a3c, 0x118a84, 0x118a0c]
for address, operand in [(0x118a1c, "#0x3305bc"), (0x118a34, "#0x31b154"),
                         (0x118a78, "#0x331344"), (0x118aa0, "#0x330978")]:
    assert ins[address]["operands"] == operand
finish = probe.instruction_map(probe.disassemble(raw, loads, 0xee3f4, 0x130))
for address, operand in [(0xee404, "x8, [x8, #0x98]"), (0xee410, "x8, [x8, #0x70]"),
                         (0xee4b8, "#0x1189d8")]:
    assert finish[address]["operands"] == operand

result = {
    "elf_sha256": digest,
    "selector_table_va": "0x62e27",
    "selector_table_bytes": table.hex(),
    "selector_targets": [hex(target) for target in targets],
    "selectors": {"0": "equirectangular", "1": "equirectangular", "2": "rotated_vertical_equirectangular",
                   "3": "linear_perspective", "4": "fisheye", "5": "equirectangular"},
    "constructors": {"equirectangular": "0x3305bc", "rotated_vertical_equirectangular": "0x31b154",
                     "linear_perspective": "0x331344", "fisheye": "0x330978"},
    "selector_source": "FinishCapture global 0x4170d0 vtable+0x98 then returned object's vtable+0x70",
    "reset_id_0_provider_case": 0,
    "reset_id_0_to_output_selector_join_proven": False,
    "finish_capture_selector_dispatch": "0x4170d0 vtable+0x98 -> returned object vtable+0x70 -> w0 at 0xee414",
}
HERE.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"ok": True, "output": str(HERE.with_suffix('.json')), "sha256": digest,
                  "selector_mapping": result["selectors"]}, indent=2))
stream.close()
