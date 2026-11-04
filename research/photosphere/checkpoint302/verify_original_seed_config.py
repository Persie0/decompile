#!/usr/bin/env python3
"""Checkpoint302: exact original ARM64 config-to-srand provenance.

Audits the SHA-pinned GCam ELF without assuming real-device capture reachability.
All addresses are ELF virtual addresses (matching file offsets for this binary).
"""
import argparse
import hashlib
import json
from pathlib import Path

ORIGINAL_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
# These pins describe original *instructions*, not inferred source types or runtime values.
PINNED = {
    0x2d3d98: ("sub", "sp, sp, #0x50"),
    0x2d3dac: ("mov", "x25, x1"),
    0x2d3db4: ("mov", "w24, w0"),
    0x2d3e10: ("b.eq", "#0x2d3e84"),
    0x2d3e14: ("cmp", "w24, #1"),
    0x2d3e18: ("b.eq", "#0x2d3f38"),
    0x2d3e1c: ("cbnz", "w24, #0x2d3fb8"),
    0x2d3e88: ("cbz", "x25, #0x2d4014"),
    0x2d3f3c: ("cbz", "x25, #0x2d42dc"),
    0x2d3fb0: ("cbnz", "x25, #0x2d3fd0"),
    0x2d3fb4: ("b", "#0x2d4054"),
    0x2d3fcc: ("cbz", "x25, #0x2d4054"),
    0x2d3fec: ("ldr", "x8, [x25, #0x40]"),
    0x2d3ff0: ("str", "x8, [x19, #0x60]"),
    0x2d4058: ("mov", "x10, #-1"),
    0x2d4068: ("str", "x10, [x19, #0x60]"),
    0x2d41cc: ("mov", "x20, x19"),
    0x2d41d0: ("str", "x0, [x20, #0xb0]!"),
    0x2d41d4: ("ldur", "x0, [x20, #-0x50]"),
    0x2d41d8: ("bl", "#0x2d70a4"),
    0x2d4e0c: ("mov", "w0, #2"),
    0x2d4e10: ("mov", "x1, x4"),
    0x2d4e28: ("bl", "#0x2d3d98"),
    0x2d4e2c: ("str", "x0, [sp]"),
    0x2d4e30: ("cbz", "x0, #0x2d4ec0"),
    0x2d4e38: ("ldr", "x0, [x0, #0x60]"),
    0x2d4e3c: ("bl", "#0x2d70a4"),
    0x2d70a4: ("mov", "w8, #0x10e1"),
    0x2d70a8: ("cmn", "x0, #1"),
    0x2d70ac: ("csel", "x0, x8, x0, eq"),
    0x2d70b0: ("b", "#0x2cbb90"),
}
TEXT_START = 0xed630
CONSTRUCTOR_START = 0x2d3d98
CONSTRUCTOR_SEED_CALL = 0x2d41d8
SECOND_SEED_CALL = 0x2d4e3c


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint302-seed-config.json"))
    args = parser.parse_args()
    data = args.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ORIGINAL_SHA256, "original ELF SHA mismatch"
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    with args.elf.open("rb") as src:
        image = ELFFile(src)
        sec = image.get_section_by_name(".text")
        assert sec is not None and int(sec["sh_addr"]) == TEXT_START, "unexpected ELF text mapping"
        assert int(sec["sh_offset"]) == TEXT_START, "ELF VA/file-offset mapping changed"
        end = TEXT_START + int(sec["sh_size"])
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    actual = {}
    for pc in PINNED:
        assert TEXT_START <= pc < end
        decoded = list(decoder.disasm(data[pc:pc + 4], pc))
        assert len(decoded) == 1
        actual[pc] = (decoded[0].mnemonic, decoded[0].op_str)
        assert actual[pc] == PINNED[pc], (
            f"original instruction changed at {pc:#x}: "
            f"{actual[pc]!r} != {PINNED[pc]!r}"
        )
    # Verify the entire original ELF's *direct* calls to the seed entry.
    # Does not rule out indirect calls or calls from other shared libraries.
    all_text = decoder.disasm(data[TEXT_START:end], TEXT_START)
    direct = [
        i.address for i in all_text
        if i.mnemonic == "bl" and i.op_str == "#0x2d70a4"
    ]
    assert direct == [CONSTRUCTOR_SEED_CALL, SECOND_SEED_CALL], (
        "original direct seeding callsites changed", [hex(a) for a in direct]
    )
    # Both verified constructor branches converge on one seed word:
    # x25 (incoming x1) non-null -> load full x25+0x40 into object+0x60;
    # x25 null -> store 64-bit -1 at object+0x60.
    # The mode-2 wrapper at 0x2d4e0c explicitly sets w0=2 and passes
    # x4 into the constructor's x1 before loading the returned object's
    # seed field. The constructor's own seed call also reads that field.
    result = {
        "checkpoint": 302,
        "original_elf_sha256": ORIGINAL_SHA256,
        "verified_original_instruction_count": len(PINNED),
        "constructor_entry": hex(CONSTRUCTOR_START),
        "constructor_config_input_register": "x1",
        "constructor_config_saved_register": "x25",
        "constructor_seed_field": "object+0x60",
        "configured_seed_source": "config+0x40",
        "null_config_raw_seed_u64": (1 << 64) - 1,
        "seed_sentinel_default_w0": 4321,
        "seed_entry": "0x2d70a4",
        "direct_seed_calls": [hex(pc) for pc in direct],
        "constructor_direct_call_seed_source": "[x19+0x60] via x20=x19+0xb0 and ldur [x20-0x50]",
        "second_direct_call_seed_source": "returned constructor object+0x60",
        "second_caller_constructor_mode": 2,
        "second_caller_constructor_config_register": "x4",
        "verified_mode_2_null_config_path": True,
        "configured_seed_is_full_width_until_sentinel": True,
        "normal_capture_reachability_proven": False,
        "actual_android_seed_or_rand_stream_observed": False,
        "same_capture_reseeding_proven": False,
        "limitations": (
            "This establishes two direct callsites and mode-2 config/default field provenance. "
            "It does not identify the Java/JNI creator of x4, prove routine reachability "
            "on an ordinary capture, rule out other DSO srand/rand calls or interleaving, "
            "or reproduce Android Bionic's process-global RNG."
        ),
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("CHECKPOINT302_ORIGINAL_SEED_PROVENANCE", json.dumps(result, sort_keys=True))
    print("CHECKPOINT302_ORIGINAL_SOURCE_PINS_PASSED", len(PINNED), len(direct))


if __name__ == "__main__":
    main()
