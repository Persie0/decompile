#!/usr/bin/env python3
"""Verify the render-factory -> DirectPixelMapper -> StandardRosette join."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
PROBE_PATH = ROOT / "photosphere/checkpoint186/render-camera-intrinsics.py"
spec = importlib.util.spec_from_file_location("camera_probe", PROBE_PATH)
camera_probe = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(camera_probe)

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
MAPPER_VTABLE = 0x40DA58
ROSETTE_VTABLE = 0x40DC10
MAPPER_SLOTS = {
    0x00: 0x33F4A4, 0x08: 0x33F4F4, 0x10: 0x33F544,
    0x18: 0x33F600, 0x20: 0x33F678, 0x28: 0x33F860,
    0x30: 0x33F8A8, 0x38: 0x33F8E8, 0x40: 0x33F93C,
    0x48: 0x33F94C, 0x50: 0x33FA48,
}
ROSETTE_SLOTS = {0x18: 0x344818, 0x98: 0x345798, 0xA0: 0x34587C}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF hash {digest}")
    require(relocs.get(MAPPER_VTABLE - 8) == 0x40DAD8,
            "DirectPixelMapper RTTI reference changed")
    require(camera_probe.cstring(raw, loads, 0x8BC5A) ==
            "N9cityblock8portable12_GLOBAL__N_117DirectPixelMapperE",
            "DirectPixelMapper RTTI name changed")
    require(relocs.get(ROSETTE_VTABLE - 8) == 0x40DCD0,
            "StandardRosette RTTI reference changed")
    require(camera_probe.cstring(raw, loads, 0x8BE52) ==
            "N9cityblock8portable12_GLOBAL__N_115StandardRosetteE",
            "StandardRosette RTTI name changed")
    actual_mapper_slots = {off: relocs.get(MAPPER_VTABLE + off) for off in MAPPER_SLOTS}
    actual_rosette_slots = {off: relocs.get(ROSETTE_VTABLE + off) for off in ROSETTE_SLOTS}
    require(actual_mapper_slots == MAPPER_SLOTS, f"mapper vtable changed: {actual_mapper_slots}")
    require(actual_rosette_slots == ROSETTE_SLOTS, f"rosette vtable changed: {actual_rosette_slots}")

    factory_camera = camera_probe.disassemble(raw, loads, 0x31C6EC, 0x34)
    ctor = camera_probe.disassemble(raw, loads, 0x33F3E0, 0x78)
    forward = camera_probe.disassemble(raw, loads, 0x33F544, 0xBC)
    reverse = camera_probe.disassemble(raw, loads, 0x33F600, 0x78)
    rosette_count = camera_probe.disassemble(raw, loads, 0x344818, 0x10)
    rosette_project = camera_probe.disassemble(raw, loads, 0x345798, 0xA0)
    rosette_unproject = camera_probe.disassemble(raw, loads, 0x34587C, 0xBC)

    factory_map = camera_probe.instruction_map(factory_camera)
    require(factory_map[0x31C6F4]["mnemonic"] == "ldr" and
            factory_map[0x31C6F4]["operands"] == "x8, [x8, #0x10]" and
            factory_map[0x31C704]["operands"] == "w1, [x20, #0x38]" and
            factory_map[0x31C708]["operands"] == "x8, [x8, #0x68]" and
            factory_map[0x31C718]["operands"] == "#0x33f3e0",
            "render-factory camera acquisition/configuration path changed")
    ctor_map = camera_probe.instruction_map(ctor)
    require(ctor_map[0x33F414]["operands"] == "x19, [x0, #0x10]" and
            ctor_map[0x33F41C]["operands"] == "x9, x20, [x0]" and
            ctor_map[0x33F434]["operands"] == "x8, [x8, #0x20]" and
            ctor_map[0x33F438]["operands"] == "s0, [x21, #0x18]" and
            ctor_map[0x33F44C]["operands"] == "s0, [x21, #0x1c]",
            "DirectPixelMapper camera/rosette field layout changed")
    require(any(i["operands"] == "x8, [x8, #0x88]" for i in forward) and
            any(i["operands"] == "x8, [x8, #0x98]" for i in forward),
            "forward mapper no longer dispatches camera projection + rosette projection")
    require(any(i["operands"] == "x9, [x9, #0xa0]" for i in reverse) and
            any(i["operands"] == "x8, [x8, #0x80]" for i in reverse),
            "reverse mapper no longer dispatches rosette inverse + camera inverse")
    count_map = camera_probe.instruction_map(rosette_count)
    require(count_map[0x344818]["operands"] == "x9, x8, [x0, #0x28]" and
            count_map[0x344820]["operands"] == "x0, x8, #3",
            "StandardRosette count is no longer vector-size arithmetic")
    require(any(i["operands"] == "x8, [x8, #0x80]" for i in rosette_project) and
            any(i["operands"] == "x8, [x8, #0x88]" for i in rosette_unproject),
            "StandardRosette no longer dispatches to indexed camera-model projection methods")

    # This is only a direct-call check over the functions below; virtual calls
    # are intentionally kept open and are discussed in the report.
    functions = [factory_camera, ctor, forward, reverse, rosette_project, rosette_unproject]
    direct_dimension_calls = [i for function in functions for i in function
                              if i["mnemonic"] == "bl" and i["operands"] == "#0x346044"]
    result = {
        "elf_sha256": digest,
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "mapper": {
            "rtti": "cityblock::portable::{anonymous}::DirectPixelMapper",
            "rtti_va": "0x8bc5a",
            "vtable_address_point": hex(MAPPER_VTABLE),
            "slots": {hex(k): hex(v) for k, v in actual_mapper_slots.items()},
            "constructor": "0x33f3e0",
            "constructor_disassembly": ctor,
            "layout": {"+0x08": "StandardRosette pointer", "+0x10": "camera object",
                       "+0x18": "cached camera width", "+0x1c": "cached camera height"},
            "forward_projection": "0x33f544",
            "reverse_projection": "0x33f600",
        },
        "factory_camera_branch": {
            "address": "0x31c6ec",
            "semantics": "x25 virtual +0x10 returns a camera-interface object; factory calls its virtual +0x68 with config width at config+0x38, then passes it and x22 to DirectPixelMapper",
            "disassembly": factory_camera,
        },
        "standard_rosette": {
            "rtti": "cityblock::portable::{anonymous}::StandardRosette",
            "rtti_va": "0x8be52",
            "vtable_address_point": hex(ROSETTE_VTABLE),
            "slots": {hex(k): hex(v) for k, v in actual_rosette_slots.items()},
            "count": "0x344818: pointer-vector size at rosette+0x28",
            "project": "0x345798: indexed per-camera entry then camera-model virtual +0x80",
            "unproject": "0x34587c: indexed per-camera entry then camera-model virtual +0x88",
            "project_disassembly": rosette_project,
            "unproject_disassembly": rosette_unproject,
        },
        "jpeg_dimension_accessor_direct_calls_in_scoped_functions": len(direct_dimension_calls),
        "negative_check_scope": "direct BL targets in listed functions only; this is not a proof about every indirect call or object builder",
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "sha256": digest,
                      "mapper_vtable": hex(MAPPER_VTABLE),
                      "rosette_vtable": hex(ROSETTE_VTABLE),
                      "direct_jpeg_dimension_calls": len(direct_dimension_calls)}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
