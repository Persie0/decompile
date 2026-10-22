#!/usr/bin/env python3
"""Pin the indexed mask-provider lookup and progress branch behavior."""
from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
SOURCE = ROOT / "native/liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
HELPER = ROOT / "photosphere/checkpoint186/render-camera-intrinsics.py"
spec = importlib.util.spec_from_file_location("elf_probe", HELPER)
probe = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(probe)

raw, stream, elf, loads, relocs, digest = probe.load_image()
assert digest == EXPECTED

GLOBAL_VT = 0x40D5F8
NO_MASK_VT = 0x40D680
FULL_PROJECTION_VT = 0x40D760
RLI_VT = 0x40ED00

def slots(vt, offsets):
    return {off: relocs.get(vt + off) for off in offsets}

global_slots = slots(GLOBAL_VT, [0x00,0x08,0x10,0x18,0x20,0x28,0x30,0x38,0x40])
no_mask_slots = slots(NO_MASK_VT, [0x00,0x08,0x10,0x18,0x20,0x28,0x30,0x38,0x40])
full_projection_slots = slots(FULL_PROJECTION_VT, [0x00,0x08,0x10,0x18,0x20,0x28,0x30,0x38,0x40])
rli_slots = slots(RLI_VT, [0x00,0x08,0x10,0x18,0x20,0x28,0x30,0x38,0x40,0x48])
assert global_slots[0x20] == 0x3325E4 and global_slots[0x28] == 0x33262C
assert no_mask_slots[0x20] == 0x332F64 and no_mask_slots[0x40] == 0x3327DC
assert full_projection_slots[0x20] == 0x334ED8 and full_projection_slots[0x28] == 0x334F20
assert probe.cstring(raw, loads, 0x8B81F).endswith("GlobalVoronoiMaskGeneratorE")
assert probe.cstring(raw, loads, 0x8B884).endswith("NoMaskGeneratorE")
assert probe.cstring(raw, loads, 0x8B8B9).endswith("FullProjectionMaskGeneratorE")
assert relocs.get(RLI_VT - 8) == 0x40EDA0
assert probe.cstring(raw, loads, 0x8EB4D).endswith("RunLengthImageE")
assert rli_slots[0x40] == 0x39C908

provider_get = probe.instruction_map(probe.disassemble(raw, loads, 0x3325E4, 0x50))
rli_empty = probe.instruction_map(probe.disassemble(raw, loads, 0x39C908, 0x78))
no_mask_get = probe.instruction_map(probe.disassemble(raw, loads, 0x332F64, 0x10))
full_projection_get = probe.instruction_map(probe.disassemble(raw, loads, 0x334ED8, 0x50))
full_projection_ctor = probe.instruction_map(probe.disassemble(raw, loads, 0x333294, 0x68))
main = probe.instruction_map(probe.disassemble(raw, loads, 0x31E8AC, 0x760))

# GlobalVoronoiMaskGenerator +0x20: validate against count of its +0x88
# pointer vector, copy one 16-byte +0x18 record to the out pointer, return item.
assert provider_get[0x3325EC]["operands"] == "x9, x8, [x0, #0x88]"
assert provider_get[0x3325F0]["operands"] == "w20, w1"
assert provider_get[0x3325FC]["operands"] == "x19, x2"
assert provider_get[0x332608]["operands"] == "#0x33638c"
assert provider_get[0x332610]["operands"] == "q0, [x8, w20, sxtw #4]"
assert provider_get[0x332614]["operands"] == "q0, [x19]"
assert provider_get[0x33261C]["operands"] == "x0, [x8, w20, sxtw #3]"
assert no_mask_get[0x332F64]["mnemonic"] == "mov" and no_mask_get[0x332F64]["operands"] == "x0, xzr"
assert no_mask_get[0x332F68]["mnemonic"] == "ret"
assert full_projection_ctor[0x3332B8]["operands"] == "xzr, x20, [x0, #0x70]"
assert full_projection_ctor[0x3332D0]["operands"] == "x9, [x0]"
assert full_projection_ctor[0x3332D4]["operands"] == "d0, [x0, #8]"
assert full_projection_get[0x334EE0]["operands"] == "x9, x8, [x0, #0x60]"
assert full_projection_get[0x334EF0]["operands"] == "x19, x2"
assert full_projection_get[0x334EFC]["operands"] == "#0x33638c"
assert full_projection_get[0x334F04]["operands"] == "q0, [x8, w20, sxtw #4]"
assert full_projection_get[0x334F08]["operands"] == "q0, [x19]"
assert full_projection_get[0x334F10]["operands"] == "x0, [x8, w20, sxtw #3]"

# RunLengthImage +0x40: number of 0x18-byte records; returns true for zero
# records or if each record's first two pointer fields are equal, false when
# any record has a non-empty [begin,end) pair.
assert rli_empty[0x39C908]["operands"] == "x10, x9, [x0, #8]"
assert rli_empty[0x39C918]["mnemonic"] == "asr"
assert rli_empty[0x39C91C]["mnemonic"] == "mul"
assert rli_empty[0x39C934]["operands"] == "w0, wzr"
assert rli_empty[0x39C938]["mnemonic"] == "ret"
assert rli_empty[0x39C93C]["operands"] == "w0, #1"
assert rli_empty[0x39C940]["mnemonic"] == "ret"
assert rli_empty[0x39C960]["operands"] == "x13, x14, [x10, #-8]"
assert rli_empty[0x39C968]["operands"] == "x10, x10, #0x18"
assert rli_empty[0x39C978]["operands"] == "w0, ge"

# Per-index caller and path checks.
assert main[0x31E9D8]["operands"] == "w27, #0, #0x31eb1c"
assert main[0x31EC50]["operands"] == "w28, [x8, x27, lsl #2]"
assert main[0x31EC58]["operands"] == "w1, w28"
assert main[0x31EC5C]["operands"] == "x8, [x9, #0x20]"
assert main[0x31EC60]["mnemonic"] == "blr"
assert main[0x31EC68]["operands"] == "x8, [x8, #0x40]"
assert main[0x31EC6C]["mnemonic"] == "blr"
assert main[0x31EC70]["operands"] == "w0, #0, #0x31ed20"
assert main[0x31EC80]["operands"] == "x8, [x8, #0x18]"
assert main[0x31EC88]["operands"] == "w0, #0, #0x31ed20"
assert main[0x31EC9C]["operands"] == "w1, w28"
assert main[0x31ECA0]["operands"] == "x8, [x8, #0x18]"
assert main[0x31ECAC]["operands"] == "w0, #0, #0x31ed44"
assert main[0x31ECC4]["operands"] == "x8, [x8, #0x28]"
assert main[0x31ECE8]["operands"] == "x8, [x8, #0x20]"
assert main[0x31ED50]["operands"] == "w2, #0x2f0"
assert main[0x31ED7C]["operands"] == "w28, [sp, #0x9c]"
assert main[0x31ED90]["operands"] == "xzr, xzr, [x8]"
assert main[0x31ED20]["operands"] == "x20, #0x31ec34"
assert main[0x31ED24]["operands"] == "w8, w27, #1"
assert main[0x31ED38]["mnemonic"] == "fdiv"
assert main[0x31ED3C]["mnemonic"] == "blr"
assert main[0x31EC24]["operands"] == "w24, wzr"
assert main[0x31ECF0]["operands"] == "w24, #1"
assert main[0x31EF2C]["operands"] == "w0, w24, #1"
assert probe.cstring(raw, loads, 0x4F8F0) == "Couldn't fetch image: "

result = {
    "elf_sha256": digest,
    "address_space": "ELF virtual addresses, ARM64 little-endian",
    "provider_types": {
        "GlobalVoronoiMaskGenerator": {"vptr": hex(GLOBAL_VT), "rtti_name_va": "0x8b81f",
            "slot_20": hex(global_slots[0x20]), "slot_28": hex(global_slots[0x28]),
            "slot_40": hex(global_slots[0x40])},
        "NoMaskGenerator": {"vptr": hex(NO_MASK_VT), "rtti_name_va": "0x8b884",
            "slot_20": hex(no_mask_slots[0x20]), "slot_20_behavior": "returns null",
            "slot_40": hex(no_mask_slots[0x40])},
        "FullProjectionMaskGenerator": {"vptr": hex(FULL_PROJECTION_VT), "rtti_name_va": "0x8b8b9",
            "constructor": "0x333294", "slot_20": hex(full_projection_slots[0x20]),
            "slot_28": hex(full_projection_slots[0x28])},
        "RunLengthImage": {"vptr": hex(RLI_VT), "rtti_name_va": "0x8eb4d",
            "slot_40": hex(rli_slots[0x40])},
    },
    "global_provider_lookup": {
        "implementation": "0x3325e4",
        "count_vector": "this+0x88, pointer stride 8",
        "metadata_vector": "this+0x18, copied 16 bytes per index to caller output",
        "bounds_check": "0x33638c(index, (end-begin)/8, out) before element access",
        "return": "this+0x88[index] as RunLengthImage*",
    },
    "full_projection_provider_lookup": {
        "factory": "config+0x34 == 2 branch at 0x31c6ec constructs the configured camera mapper, then FullProjectionMaskGenerator at 0x333294",
        "implementation": "0x334ed8",
        "count_vector": "this+0x60, pointer stride 8",
        "metadata_vector": "this+0x30, copied 16 bytes per index to caller output",
        "bounds_check": "0x33638c(index, (end-begin)/8, out) before element access",
        "return": "this+0x60[index] as RunLengthImage*",
    },
    "run_length_empty_predicate": {
        "implementation": "0x39c908",
        "records": "this+8 vector, 0x18-byte stride",
        "result": "true for zero records or when each record's first two pointer fields are equal; false on first unequal pair",
        "effect_in_high_loop": "true takes empty-data fast path to progress update; it bypasses image fetch and blender calls",
    },
    "high_loop": {
        "index": "int32 source ID at state+0x38 plus vector position x27",
        "provider_call": "0x31ec5c-0x31ec60: state+8 slot+0x20(index,&metadata)",
        "returned_predicate": "0x31ec64-0x31ec6c: returned object's slot+0x40",
        "loop_gate": "0x31e9d8: low bit of helper argument w3 must be set to reach per-index loop",
        "progress": "0x31ed20-0x31ed3c updates (x27+1)/count",
        "helper_result": "w24 initializes to 0 at 0x31ec24, becomes 1 only after provider+0x28 and processor+0x20 at 0x31ecf0, and is returned at 0x31ef2c",
    },
    "path_outcomes": {
        "empty_run_length_image": "continues to per-index progress callback; not an error",
        "nonempty_then_processor_slot_18_false": "also continues to per-index progress callback; false means later stages are bypassed, exact reason unresolved",
        "image_fetch_false": "log text `Couldn't fetch image: <index>` at 0x31ed44-0x31ed94, zeros caller result tuple, bypasses high child update",
        "mapping_and_processing_true": "provider slot+0x28 materializes mask data, processor slot+0x20 runs, then per-index progress callback",
        "bad_provider_index": "0x33638c bounds failure occurs before returned-object dispatch; no local progress update is on that failure path",
    },
    "negative_evidence": [
        "NoMaskGenerator slot+0x20 returns null; the high-loop body dereferences that return, so its runtime reachability must be guarded upstream. This probe does not join the w3 gate to factory mode 1.",
        "The boolean result from processor slot+0x18 has an early-progress branch, but its semantic contract is not named by RTTI or a recovered string.",
        "The per-entry denominator and RunLengthImage count do not imply a per-image blend completion percentage or a seam/blend weight.",
    ],
}
(HERE.with_suffix(".json")).write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"ok": True, "sha256": digest, "output": str(HERE.with_suffix('.json')),
                  "provider_getter": "0x3325e4", "rli_empty_predicate": "0x39c908",
                  "verified_paths": list(result["path_outcomes"])}))
