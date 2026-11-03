#!/usr/bin/env python3
"""Checkpoint293: original post-alignment pose propagation into preview rosette.

The ELF's StandardRosette vptr +0x90 is resolved from ORIGINAL
R_AARCH64_RELATIVE relocations. Prove the finalizer's construction-time
snapshot and conditional post-alignment update are distinct. No claim of
whole-session execution or Android device rendering.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS = {
    0x11b8e0: "stp xzr, xzr, [sp, #8]",
    0x11b8e4: "add x1, sp, #8",
    0x11b8f4: "ldr x8, [x8, #0x70]",
    0x11b8f8: "blr x8",
    0x11b958: "add x1, sp, #8",
    0x11b960: "mov x2, x24",
    0x11b964: "bl #0x3440ec",
    0x11b96c: "ldr x0, [x21, #0x60]",
    0x11b970: "str x8, [x21, #0x60]",
    0x11b9a4: "ldr x24, [x21, #0x48]",
    0x11b9b0: "ldr x8, [x8, #0x50]",
    0x11b9b4: "blr x8",
    0x11b9bc: "mov x1, x0",
    0x11b9c0: "ldr x2, [x21, #0x60]",
    0x11b9c8: "ldr x8, [x8, #0x48]",
    0x11b9cc: "blr x8",
    0x11ba00: "tbz w0, #0, #0x11ba50",
    0x11ba04: "ldr x0, [x21, #0x48]",
    0x11ba08: "stp xzr, xzr, [sp, #8]",
    0x11ba14: "ldr x8, [x8, #0x50]",
    0x11ba18: "blr x8",
    0x11ba20: "add x1, sp, #8",
    0x11ba24: "ldr x8, [x8, #0x70]",
    0x11ba28: "blr x8",
    0x11ba2c: "ldr x0, [x21, #0x60]",
    0x11ba30: "add x1, sp, #8",
    0x11ba34: "ldr x8, [x0]",
    0x11ba38: "ldr x8, [x8, #0x90]",
    0x11ba3c: "blr x8",
    0x344104: "mov x21, x0",
    0x344110: "mov x20, x1",
    0x34419c: "add x1, sp, #8",
    0x3441a0: "mov x2, x20",
    0x3441a4: "mov x3, x19",
    0x3441ac: "bl #0x343e74",
    0x11ec98: "ldr x0, [x0, #0x70]",
    0x11ec9c: "mov x20, x2",
    0x11eca0: "mov x22, x1",
    0x11ed3c: "mov x1, x22",
    0x11ed40: "mov x2, x20",
    0x11ed4c: "blr x8",
}

def relocations(path):
    from elftools.elf.elffile import ELFFile
    rel = {}
    with path.open("rb") as h:
        elf = ELFFile(h)
        for sect in elf.iter_sections():
            if sect["sh_type"] != "SHT_RELA": continue
            for item in sect.iter_relocations():
                if item["r_info_type"] == 1027:
                    rel[int(item["r_offset"])] = int(item["r_addend"])
    return rel

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original_so", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint293-original-pose-handoff.json"))
    args = ap.parse_args()
    raw = args.original_so.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    dec = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    exact = {}
    for pc, expected in PINS.items():
        native = list(dec.disasm(raw[pc:pc + 4], pc))
        assert len(native) == 1, hex(pc)
        actual = native[0].mnemonic + " " + native[0].op_str
        assert actual == expected, (hex(pc), actual, expected)
        exact[hex(pc)] = actual
    rel = relocations(args.original_so)
    assert rel[0x3fdca0+0x48] == 0x11ec84
    assert rel[0x3fdca0+0x50] == 0x11eef4
    assert rel[0x40dc10+0x70] == 0x3454ec
    post_update = rel[0x40dc10+0x90]
    assert 0x10000 < post_update < 0x3fb000
    assert post_update != 0x3454ec
    assert post_update == 0x3456f4, ("original +0x90 moved",hex(post_update))
    # The original post-alignment setter checks element counts and falls into
    # the same 36-byte assignment helper on equal-count, non-alias paths.
    body_pins = {
      0x345704: "ldp x1, x2, [x1]",
      0x34570c: "ldp x10, x11, [x0, #0x10]!",
      0x345718: "sub x12, x2, x1",
      0x34571c: "sub x10, x11, x10",
      0x345730: "cmp x10, x9",
      0x345734: "b.ne #0x345758",
      0x345738: "cmp x0, x8",
      0x34573c: "b.eq #0x34574c",
      0x345748: "b #0x124510",
      0x345754: "ret",
    }
    for pc, expected in body_pins.items():
        ins = list(dec.disasm(raw[pc:pc+4], pc))
        assert len(ins) == 1
        actual = (ins[0].mnemonic + " " + ins[0].op_str).strip()
        assert actual == expected, (hex(pc), actual, expected)
    method = []
    for i in dec.disasm(raw[post_update:post_update+0x240], post_update):
        method.append({"pc": hex(i.address), "instruction": i.mnemonic+" "+i.op_str})
    assert len(method) >= 2 and method[0]["pc"] == hex(post_update)
    output = {
      "checkpoint": 293,
      "original_elf_sha256": SHA,
      "exact_original_instructions": exact,
      "relevant_method_slots": {
        "estimator_plus48": "0x11ec84",
        "estimator_plus50": "0x11eef4",
        "standard_rosette_plus70": "0x3454ec",
        "standard_rosette_plus90": hex(post_update),
      },
      "original_post_alignment_update_method_window": method,
      "construction_snapshot": {
        "snapshot": "estimator rosette +0x70 at 0x11b8f4",
        "builder": "0x3440ec(x0=selected camera,x1=local pose snapshot,x2=image accessor)",
        "published_at": "SessionImpl+0x60; 0x11b970",
      },
      "conditional_postalignment_update": {
        "alignment_handoff": "estimator+0x48 -> 0x11ec84 at 0x11b9cc",
        "guard": "0x11ba00 checks successful result bit from previous +0x10",
        "refresh_snapshot": "estimator rosette +0x70 at 0x11ba24",
        "destination": "SessionImpl+0x60 preview_rosette",
        "method_slot": "StandardRosette+0x90",
        "actual_native_method": hex(post_update),
        "same_count_native_helper": "0x124510",
        "count_mismatch_branch": "0x345758",
      },
      "performed_original_multiframe_execution": False,
      "exact_pose_rotation_output_claimed": False,
      "production_rust_selection_changed": False,
    }
    args.output.write_text(json.dumps(output, indent=2)+"\n")
    print("CHECKPOINT293_STANDARD_ROSETTE_PLUS90", hex(post_update))
    for ins in method[:100]:
        print("CHECKPOINT293_PLUS90_CODE",ins["pc"], ins["instruction"])
    print("CHECKPOINT293_ORIGINAL_POSTALIGNMENT_HANDOFF_PASSED",len(exact))
if __name__ == "__main__": main()
