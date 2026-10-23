#!/usr/bin/env python3
"""Pin the remaining selector receiver boundary without guessing its type."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "camera_probe", HERE.parent / "checkpoint186/render-camera-intrinsics.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
raw, stream, elf, loads, relocs, digest = module.load_image()
assert relocs[0x412030] == 0x4170D0
instructions = module.instruction_map(module.disassemble(raw, loads, 0xEE3F4, 0x24))
for pc, operands in [(0xEE3F4, "x22, #0x417000"), (0xEE3F8, "x22, x22, #0xd0"),
                     (0xEE3FC, "x0, [x22]"), (0xEE404, "x8, [x8, #0x98]"),
                     (0xEE410, "x8, [x8, #0x70]")]:
    assert instructions[pc]["operands"] == operands
candidate = relocs[0x3FDB10 + 0x98]
executable = any(segment["p_type"] == "PT_LOAD" and segment["p_flags"] & 1
                 and segment["p_vaddr"] <= candidate < segment["p_vaddr"] + segment["p_memsz"]
                 for segment in elf.iter_segments())
assert candidate == 0x4118B8 and not executable
assert relocs[0x3FDB10 + 0x70] == 0x11BE20
result = {
    "elf_sha256": digest, "finish_capture_global": "0x4170d0", "got_slot": "0x412030",
    "confirmed_dispatch_offsets": ["0x98", "0x70"],
    "session_impl_candidate_plus_0x98": hex(candidate),
    "candidate_is_executable": executable,
    "conclusion": "Do not extend the SessionImpl vtable using the adjacent relocation at +0x98. The global receiver and returned active selector remain dynamically untyped.",
    "selected_evidence": list(instructions.values())[:3] + [instructions[0xEE404], instructions[0xEE410]],
}
(HERE / "projection-selector-followup.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"ok": True, "global": result["finish_capture_global"], "active_selector": "unresolved"}))
