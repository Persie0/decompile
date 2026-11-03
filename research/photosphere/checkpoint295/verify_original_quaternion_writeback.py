#!/usr/bin/env python3
"""Verify pinned original GlobalFocalLength quaternion-to-matrix writeback.

Checks exact AArch64 instructions, original relocations and the confirmed
receiver chain through estimator-owned StandardRosette +0x88. Arithmetic
observations are also compared with *executed native* fixtures in the public
Playground job; static checks alone cannot prove floating-point output.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS = {
    # Original estimator ownership of solver output rosette.
    0x123008: "ldr x4, [x22, #0x70]",
    0x1287f8: "mov x24, x4",
    0x128abc: "str x24, [sp, #0x20]",
    0x129764: "ldp x9, x23, [sp, #0x18]",
    0x129778: "add x22, x8, #0x10",
    0x129790: "ldr x8, [x23]",
    0x12979c: "mov w1, w21",
    0x1297ec: "ldr x8, [x8, #0x88]",
    0x12980c: "blr x8",
    # Same zero-based index immediately selects the rosette camera child,
    # then applies the shared focal pair and center pair to that camera.
    0x129810: "ldr x8, [x23]",
    0x129818: "ldr d0, [sp, #0x4a8]",
    0x12981c: "mov w1, w21",
    0x129820: "ldr x8, [x8, #0x20]",
    0x129824: "fcvt s9, d0",
    0x129828: "blr x8",
    0x12982c: "stp s9, s9, [sp, #0x68]",
    0x129830: "add x1, sp, #0x68",
    0x129838: "mov x20, x0",
    0x12983c: "ldr x8, [x8, #0x58]",
    0x129840: "blr x8",
    0x129848: "add x1, sp, #0x98",
    0x129850: "ldr x8, [x8, #0x60]",
    0x129854: "blr x8",
    0x344828: "sub sp, sp, #0x40",
    0x344834: "ldp x8, x9, [x0, #0x28]",
    0x34484c: "ldr x0, [x8, x0, lsl #3]",
    0x129858: "add x21, x21, #1",
    0x12985c: "add x22, x22, #0x20",
    0x129860: "cmp x19, x21",
    # Four f64 loaded and downcast to f32 *before* norm.
    0x129868: "ldp d0, d1, [x22, #-0x10]",
    0x12986c: "ldp d2, d3, [x22]",
    0x129870: "fcvt s0, d0",
    0x129874: "fcvt s1, d1",
    0x129878: "fcvt s2, d2",
    0x12987c: "fcvt s3, d3",
    # Original sequential f32 norm, sqrt, zero bypass and reciprocal.
    0x129880: "fmul s4, s0, s0",
    0x129884: "fmul s5, s1, s1",
    0x129888: "fadd s4, s4, s5",
    0x12988c: "fmul s5, s2, s2",
    0x129890: "fadd s4, s4, s5",
    0x129894: "fmul s5, s3, s3",
    0x129898: "fadd s4, s4, s5",
    0x12989c: "fsqrt s4, s4",
    0x1298a0: "fcmp s4, #0.0",
    0x1298a4: "b.eq #0x129784",
    0x1298a8: "fdiv s4, s8, s4",
    0x1298ac: "fmul s0, s4, s0",
    0x1298b0: "fmul s1, s4, s1",
    0x1298b4: "fmul s2, s4, s2",
    0x1298b8: "fmul s3, s4, s3",
    # Matrix built from normalized wxyz as f32 without fused operations.
    0x129784: "fadd s4, s2, s2",
    0x129788: "fadd s5, s3, s3",
    0x12978c: "fadd s6, s1, s1",
    0x1297a0: "fmul s7, s0, s4",
    0x1297a4: "fmul s16, s1, s5",
    0x1297c4: "fadd s6, s7, s16",
    0x1297c8: "fadd s5, s17, s3",
    0x1297cc: "fsub s7, s16, s7",
    0x1297e8: "fsub s5, s8, s5",
    0x1297f0: "fsub s3, s8, s3",
    0x1297f4: "fsub s1, s8, s1",
    0x1297f8: "stp s6, s16, [sp, #0x78]",
    0x1297fc: "stp s7, s17, [sp, #0x88]",
    0x129800: "stp s5, s4, [sp, #0x70]",
    0x129804: "stp s3, s0, [sp, #0x80]",
    0x129808: "str s1, [sp, #0x90]",
    # Original actual indexed 9-f32 setter.
    0x345688: "cmp w9, w1",
    0x34568c: "b.le #0x3456b8",
    0x345690: "mov w9, #0x24",
    0x3456a0: "madd x8, x0, x9, x8",
    0x3456a8: "stp q1, q0, [x8]",
    0x3456ac: "str w9, [x8, #0x20]",
}

def relocations(path):
    from elftools.elf.elffile import ELFFile
    rel = {}
    with path.open("rb") as f:
        elf = ELFFile(f)
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA":
                continue
            for r in sec.iter_relocations():
                if r["r_info_type"] == 1027:
                    rel[int(r["r_offset"])] = int(r["r_addend"])
    return rel

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("original_so", type=Path)
    parser.add_argument("--output", type=Path,
                        default=Path("checkpoint295-original-quaternion-writeback-verified.json"))
    args = parser.parse_args()
    raw = args.original_so.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    exact = {}
    for pc, expected in PINS.items():
        rows = list(decoder.disasm(raw[pc:pc + 4], pc))
        assert len(rows) == 1, hex(pc)
        actual = (rows[0].mnemonic + " " + rows[0].op_str).strip()
        assert actual == expected, (hex(pc), actual, expected)
        exact[hex(pc)] = actual
    rel = relocations(args.original_so)
    targets = {
        0x3fdca0 + 0x48: 0x11ec84,
        0x40dc10 + 0x20: 0x344828,
        0x40dc10 + 0x88: 0x34565c,
        0x40dc10 + 0x90: 0x3456f4,
    }
    for offset, target in targets.items():
        assert rel[offset] == target, (hex(offset), hex(rel.get(offset, 0)), hex(target))
    report = {
        "checkpoint": 295,
        "original_elf_sha256": SHA,
        "exact_original_instruction_assertions": exact,
        "relocated_virtual_method_slots": {hex(k): hex(v) for k, v in targets.items()},
        "proven": [
            "Four f64 operands downcast independently to f32 before norm calculation",
            "Norm square uses four f32 multiplications and sequential f32 additions, fsqrt",
            "A zero f32 norm bypasses reciprocal normalization (zero quaternion yields identity)",
            "Nonzero norm uses a single f32 reciprocal then four sequential multiplications",
            "The original constructs and stores nine f32 matrix words in row-major order",
            "Immediately after pose writeback, identical w21 indexes StandardRosette camera pointer at +0x20",
            "The indexed camera receiver is given shared optimized f32 focal pair at +0x58 and a center pair at +0x60",
            "Source rosette is original estimator child; indexed writeback increments without sorting",
        ],
        "limits": [
            "Proves source-backed register dataflow and instructions only; use native execution to verify matrix output",
            "Does not execute real Ceres optimization or confirm its actual quaternion values",
            "Does not prove capture JPEG index i is the same image as optimized pose slot i",
            "Does not establish the dynamic model subtype or exact effects of camera virtual +0x58/+0x60",
            "Does not verify device rendering, correction state or seam pixels",
        ],
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print("CHECKPOINT295_ORIGINAL_WRITEBACK_OPCODE_AND_VTABLE_PASSED", len(PINS))

if __name__ == "__main__":
    main()
